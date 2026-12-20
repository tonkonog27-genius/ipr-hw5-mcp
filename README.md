# ДЗ 5 · Поиск аудитории клуба

Тонконог Иван · ПМИ

[Отчёт](report.md) · [Сервер](starter/server.py) · [Поиск](starter/tools.py) · [Условие](https://github.com/Nikfilk2030/missing_semester_hse_cs/tree/main/2026/amcs/year_1/hw_5)

В каталоге starter лежат исходные данные и тесты курса. Поиск сравнивает идентификаторы без преобразования регистра.

## Запуск проверки в Linux или WSL

Нужны Python 3.14, curl и свободный порт 8000. Для контейнера нужен работающий Docker, для диалога — запущенный Ollama с моделью qwen3:4b (загрузка около 2,5 ГБ). Команды из корня проекта:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r starter/requirements.txt
ollama pull qwen3:4b
python demo.py
```

Скрипт перезаписывает report.md после каждого успешно пройденного этапа. Контейнер удаляется после остановки. Если понадобится запустить сервер вручную, выполните `python starter/server.py` из активированного окружения.
