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

Сервер запускается и останавливается автоматически. Переменная `SERVER_URL` нужна только
для проверки уже запущенного совместимого сервера.

## Где посмотреть результаты

- После локального запуска отчёт сохраняется в `reports/current/report.md`.
  Если проверка завершилась с ошибкой, в конце отчёта видны команда и текст ошибки.
- На GitHub результаты доступны во вкладке [Actions](https://github.com/kapsul386/okit-homework6-static-analysis/actions).
  На странице нужного запуска можно скачать архив `static-analysis-report` с отчётом, логами и результатами pytest.
- Изменения относительно исходного задания собраны в [changes.diff](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/changes.diff).
  Знак `-` отмечает удалённые строки, а `+` добавленные.
