# Домашняя работа 6. Статический анализ и CI

[Разбор ошибок](REPORT.md) · [Запуск на GitHub](https://github.com/kapsul386/okit-homework6-static-analysis/actions/workflows/static-analysis.yml)

Проект проверяет клиент банковского счёта. В большинстве тестов ответы сервера
задают заранее. Системные тесты запускают Java-сервер из папки `server/`.

## Как запустить

Нужны Python 3.12, Java 21 и свободный порт 7000. Команды для PowerShell
выполняются из папки с этим файлом.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe scripts/check.py all
```

В Linux и macOS вместо `.venv\Scripts\python.exe` подойдёт `.venv/bin/python`.
Если нужны только тесты, последнюю команду можно заменить на
`.venv\Scripts\python.exe -m pytest -q`.

## Где смотреть результат

- После локального запуска открой `reports/current/report.md`. Если что-то
  упало, последняя запись покажет команду и ошибку.
- На GitHub открой [Actions](https://github.com/kapsul386/okit-homework6-static-analysis/actions)
  и выбери запуск. В `static-analysis-report` лежат отчёт, логи и результаты pytest.
- Чтобы сравнить код с исходным заданием, открой [changes.diff](reports/changes.diff).
  Строки со знаком `-` удалены, а со знаком `+` добавлены.

Сервер запускается и останавливается сам. Переменная `SERVER_URL` нужна только
для проверки уже запущенного совместимого сервера.
