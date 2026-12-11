# Домашнее задание 6: статический анализ и CI

Публичный репозиторий: https://github.com/kapsul386/okit-homework6-static-analysis

## Запуск

Использовать Python 3.12 и Java 21. Из корня проекта выполнить:

```bash
python -m venv .venv
```

Активировать окружение:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Linux/macOS
source .venv/bin/activate
```

Установить зависимости и запустить всю цепочку:

```bash
python -m pip install -r requirements-dev.txt
python scripts/check.py all
```

Порядок: black, flake8, когнитивная сложность (порог 7), pyrefly, vulture, bandit,
pytest, дополнительный vulture для tests и дополнительный bandit для tests.
Ненулевой код любой проверки останавливает цепочку. Скрытия ошибок нет.

Для отдельного запуска всех тестов выполнить `python -m pytest -q`.
Java-сервер из `server/` запускается и останавливается тестовой фикстурой;
база и серверный лог создаются во временном каталоге pytest. Порт 7000 должен
быть свободен. Переменную `SERVER_URL` использовать только для намеренного
запуска системных тестов против уже работающего совместимого сервера.

## Результаты

- [Аналитический отчёт](REPORT.md): разбор ошибок, исправлений и исключений.
- `reports/baseline-original/`: вывод проверок исходного ZIP.
- `reports/baseline-parsable/`: вывод после единственного предварительного
  исправления отступа `call_register`, чтобы увидеть остальные ошибки.
- `reports/changes.diff`: полный diff исходных файлов src и tests.
- `reports/*-reviewed.*`: необработанные диагностики, разобранные в отчёте.
- `reports/current/report.md`: фактический отчёт последнего локального запуска;
  создаётся автоматически и не хранится в Git.
- `reports/github/report.md`: в архиве для сдачи - копия отчёта, скачанного
  из artifact успешного GitHub Actions; `run.json` содержит ссылку и commit SHA.

Открыть [GitHub Actions](https://github.com/kapsul386/okit-homework6-static-analysis/actions),
выбрать успешный запуск `Static analysis`, прочитать Job summary и скачать
artifact `static-analysis-report`. В нём находятся Markdown-отчёт, логи каждой
проверки, коды возврата и JUnit XML с результатами тестов.

Workflow: `.github/workflows/static-analysis.yml`. Запускать автоматически на
push и pull_request; при необходимости использовать ручной workflow_dispatch.

В архив для сдачи входят исходники, тесты, сервер с зависимостями, конфигурации,
скрипт проверок, отчёты и `GitHubURL.txt`. Кэши, виртуальное окружение и настройки
IDE не включаются.
