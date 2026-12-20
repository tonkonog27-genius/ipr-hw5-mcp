# ДЗ 5. Аудитории клубов

Тонконог Иван · ПМИ

Я нарешал на **10**.

[Журнал проверки в GitHub Actions](https://github.com/tonkonog27-genius/ipr-hw5-mcp/actions/runs/50639493326) · [Код сервера](starter/server.py) · [Код клиента](demo.py)

Проверку провёл на временной ВМ Ubuntu в GitHub Actions. Сначала сервер работал напрямую на localhost, затем в Docker на той же ВМ. Клиент подключался к локальному порту, поэтому SSH-туннель не требовался.

## 4. Проверка ping

Временная копия starter без регистрации поиска. Запуск — python server.py.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","id":1,"params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"club-client","version":"1.0"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:14 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```text
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 14:48:14 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

HTTP 202, тело ответа пустое. У уведомления нет id.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","id":2}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:14 GMT
server: uvicorn
content-type: application/json
content-length: 334

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}}]}}
```

У ping в inputSchema нет обязательных полей. Передаю пустой объект {}.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","id":3,"params":{"name":"ping","arguments":{}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:14 GMT
server: uvicorn
content-type: application/json
content-length: 131

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"pong","type":"text"}],"isError":false,"structuredContent":{"result":"pong"}}}
```

## 6. Поиск аудитории

Сравниваю club_id целиком, с учётом регистра. Если совпадения нет, возвращаю обычную строку.

```text
$ python -m unittest discover -s tests -v
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","id":1,"params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"club-client","version":"1.0"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:15 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```text
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 14:48:15 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

HTTP 202, тело ответа пустое. У уведомления нет id.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","id":2}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:15 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","id":3,"params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:15 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"Б-204","type":"text"}],"isError":false,"structuredContent":{"result":"Б-204"}}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","id":4,"params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:15 GMT
server: uvicorn
content-type: application/json
content-length: 175

{"jsonrpc":"2.0","id":4,"result":{"content":[{"text":"Клуб не найден","type":"text"}],"isError":false,"structuredContent":{"result":"Клуб не найден"}}}
```

## 8. Docker на ВМ GitHub Actions (Ubuntu)

Команды выполнены в starter. Порт опубликован только на loopback.

```bash
docker build -t hw5-clubs .
```

```text
$ docker run -d --rm -p 127.0.0.1:8000:8000 hw5-clubs
7ef88599036feed3dce6e0610344084f377ab484410f116b1e9924093fbc3222
```

```text
$ docker ps --filter id=7ef88599036feed3dce6e0610344084f377ab484410f116b1e9924093fbc3222
CONTAINER ID   IMAGE       COMMAND                  CREATED        STATUS        PORTS                      NAMES
7ef88599036f   hw5-clubs   "python server.py --…"   1 second ago   Up 1 second   127.0.0.1:8000->8000/tcp   objective_noyce
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","id":1,"params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"club-client","version":"1.0"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```text
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

HTTP 202, тело ответа пустое. У уведомления нет id.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","id":2}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","id":3,"params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"Б-204","type":"text"}],"isError":false,"structuredContent":{"result":"Б-204"}}}
```

## 10. Диалог с ассистентом

Клиент club-client (demo.py), Ollama с qwen3:4b. MCP по Streamable HTTP на http://127.0.0.1:8000/mcp внутри той же машины.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","id":1,"params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"club-client","version":"1.0"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```text
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

HTTP 202, тело ответа пустое. У уведомления нет id.

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","id":2}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:48:30 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
```

**Вопрос** — В какой аудитории встречается клуб с идентификатором rook?

```json
{
  "index": 0,
  "name": "lookup_club_room",
  "arguments": {
    "club_id": "rook"
  }
}
```

```bash
curl -sS -i --max-time 10 http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","id":3,"params":{"name":"lookup_club_room","arguments":{"club_id":"rook"}}}'
```

```text
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 14:49:15 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"А-112","type":"text"}],"isError":false,"structuredContent":{"result":"А-112"}}}
```

**Итоговый ответ ассистента** — А-112
