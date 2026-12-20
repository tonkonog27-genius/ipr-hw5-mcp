"""Run from the repository root with the starter dependencies installed."""
import json
import shlex
import subprocess as sp
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen, Request

root = Path(__file__).resolve().parent
src = root / "starter"
url = "http://127.0.0.1:8000/mcp"
version = "2025-11-25"
report = []
fence = chr(96) * 3


def block(data, lang="text"):
    report.append(f"{fence}{lang}\n{data.rstrip()}\n{fence}")


def run(args, cwd=src):
    output = sp.check_output(args, cwd=cwd, stderr=sp.STDOUT, encoding="utf-8")
    block("$ " + shlex.join(args) + "\n" + output)
    return output


def rpc(method, number=None, params=None):
    msg = {"jsonrpc": "2.0", "method": method}
    if number is not None:
        msg["id"] = number
    if params is not None:
        msg["params"] = params
    cmd = ["curl", "-sS", "-i", "--max-time", "10", url, "-H", "Content-Type: application/json",
           "-H", "Accept: application/json, text/event-stream"]
    if method != "initialize":
        cmd += ["-H", "MCP-Protocol-Version: " + version]
    cmd += ["--data", json.dumps(msg, ensure_ascii=False, separators=(",", ":"))]
    block(shlex.join(cmd), "bash")
    raw = sp.check_output(cmd).decode().replace("\r\n", "\n")
    head, body = raw.split("\n\n", 1)
    block(raw)
    if number is None:
        assert head.split()[1] == "202" and body == ""
        report.append("HTTP 202, тело ответа пустое. У уведомления нет id.")
        return
    reply = json.loads(body)
    assert head.split()[1] == "200" and reply["id"] == number
    return reply["result"]


def start_session():
    info = rpc("initialize", 1, {"protocolVersion": version, "capabilities": {},
                                 "clientInfo": {"name": "club-client", "version": "1.0"}})
    assert info["protocolVersion"] == version
    rpc("notifications/initialized")
    return {t["name"]: t for t in rpc("tools/list", 2)["tools"]}


def call(name, args, number):
    res = rpc("tools/call", number, {"name": name, "arguments": args})
    assert not res.get("isError", False)
    return res["content"][0]["text"]


def ready(proc=None):
    for _ in range(100):
        if proc and proc.poll() is not None:
            raise RuntimeError("Server exited")
        try:
            with urlopen(url.replace("/mcp", "/healthz"), timeout=1) as r:
                if json.load(r)["status"] == "ok":
                    return
        except OSError:
            time.sleep(.2)
    raise RuntimeError("Server unavailable")


def save(score):
    title = f"# ДЗ 5. Аудитории клубов\n\nТонконог Иван · ПМИ\n\nЯ нарешал на **{score}**."
    (root / "report.md").write_text("\n\n".join([title] + report) + "\n", encoding="utf-8")


def local(folder, original):
    proc = sp.Popen([sys.executable, "server.py"], cwd=folder)
    try:
        ready(proc)
        tools = start_session()
        if original:
            assert set(tools) == {"ping"} and not tools["ping"]["inputSchema"].get("required")
            report.append("У ping в inputSchema нет обязательных полей. Передаю пустой объект {}.")
            assert call("ping", {}, 3) == "pong"
        else:
            assert {"ping", "lookup_club_room"} <= tools.keys()
            for i, (key, answer) in enumerate([("orbit", "Б-204"), ("ORBIT", "Клуб не найден")], 3):
                assert call("lookup_club_room", {"club_id": key}, i) == answer
    finally:
        proc.terminate()
        proc.wait()


def main():
    report.append("## 4. Проверка ping\n\nВременная копия starter без регистрации поиска. Запуск — python server.py.")
    with TemporaryDirectory() as tmp:
        import shutil
        for f in ("server.py", "tools.py", "schedule.json"):
            shutil.copy(src / f, tmp)
        p = Path(tmp) / "server.py"
        p.write_text(p.read_text(encoding="utf-8").replace("    mcp.tool()(lookup_club_room)", ""), encoding="utf-8")
        local(tmp, True)
    save(4)
    report.append("## 6. Поиск аудитории\n\nСравниваю club_id целиком, с учётом регистра. Если совпадения нет, возвращаю обычную строку.")
    run(["python", "-m", "unittest", "discover", "-s", "tests", "-v"])
    local(src, False)
    save(6)
    report.append("## 8. Docker на ВМ GitHub Actions (Ubuntu)\n\nКоманды выполнены в starter. Порт опубликован только на loopback.")
    block("docker build -t hw5-clubs .", "bash")
    sp.run(["docker", "build", "-t", "hw5-clubs", "."], cwd=src, check=True)
    cid = run(["docker", "run", "-d", "--rm", "-p", "127.0.0.1:8000:8000", "hw5-clubs"]).strip().splitlines()[-1]
    try:
        ready()
        run(["docker", "ps", "--filter", "id=" + cid])
        assert "lookup_club_room" in start_session()
        assert call("lookup_club_room", {"club_id": "orbit"}, 3) == "Б-204"
        save(8)
        dialogue()
        save(10)
    finally:
        sp.run(["docker", "stop", cid], check=True)


def dialogue():
    report.append("## 10. Диалог с ассистентом\n\nКлиент club-client (demo.py), Ollama с qwen3:4b. MCP по Streamable HTTP на http://127.0.0.1:8000/mcp внутри той же машины.")
    tools = start_session()
    question = "В какой аудитории встречается клуб с идентификатором rook?"
    report.append("**Вопрос** — " + question)
    messages = [{"role": "system", "content": "Узнай ответ через доступные инструменты. Ответь кратко по-русски, указав номер аудитории."},
                {"role": "user", "content": question}]

    def ask(first):
        payload = {"model": "qwen3:4b", "stream": False, "think": False,
                   "messages": messages, "options": {"temperature": 0, "num_ctx": 4096}}
        if first:
            payload["tools"] = [{"type": "function", "function": {
                "name": t["name"], "description": t.get("description", ""),
                "parameters": t["inputSchema"]}} for t in tools.values()]
        req = Request("http://127.0.0.1:11434/api/chat", json.dumps(payload).encode(),
                      {"Content-Type": "application/json"})
        with urlopen(req, timeout=300) as r:
            return json.load(r)["message"]

    msg = ask(True)
    messages.append(msg)
    fn = msg["tool_calls"][0]["function"]
    block(json.dumps(fn, ensure_ascii=False, indent=2), "json")
    assert fn["name"] == "lookup_club_room" and fn["arguments"] == {"club_id": "rook"}
    result = call(fn["name"], fn["arguments"], 3)
    messages.append({"role": "tool", "tool_name": fn["name"], "content": result})
    answer = ask(False)["content"]
    assert result == "А-112" and result in answer
    report.append("**Ответ ассистента** — " + answer)


if __name__ == "__main__":
    main()
