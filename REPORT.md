# Домашняя работа 6. Что пришлось исправить

В первом запуске pytest не дошёл ни до одного теста. После исправления
отступа прошли 11 из 71. В конце прошли все 71 исходный сценарий и ещё
23 новых. [Результаты GitHub Actions](https://github.com/kapsul386/okit-homework6-static-analysis/actions/workflows/static-analysis.yml)

## 1. С чего всё началось

В `AccountManager.py` метод `call_register` начинался с первой колонки.
Следующий метод снова шёл с отступом, и Python выдавал `IndentationError`.

| Состояние проекта | Что показали проверки |
|---|---|
| Исходный архив | [Black](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-original/01-black.txt) вернул 123, [flake8](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-original/02-flake8.txt) указал место ошибки, [pytest](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-original/07-pytest.txt) остановился при сборе с кодом 2 |
| Исправлен только отступ | [60 тестов упали](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/07-pytest.txt), 11 прошли. [Pyrefly](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/04-pyrefly.txt) нашёл 18 ошибок |

Для сравнения подходит второй запуск. В нём уже видны ошибки,
которые скрывал неправильный отступ.

### После исправлений

Проверки шли в таком порядке на Python 3.12 и Java 21.

| Шаг | Команда после `python -m` | Итог локального прогона |
|---|---|---|
| 1 | `black --check --diff src tests scripts vulture_whitelist.py` | 0 |
| 2 | `flake8 src --extend-ignore=CCR001` | 0 |
| 3 | `flake8 src --select=CCR001 --max-cognitive-complexity=7` | 0 |
| 4 | `pyrefly check --python-interpreter-path <python>` | 0 errors, код 0 |
| 5 | `vulture src vulture_whitelist.py` | 0 |
| 6 | `bandit -r src` | 0, без фильтра по severity |

Затем запустились pytest, Vulture для `src` и `tests` вместе и Bandit для `tests`.
У всех трёх код возврата 0.

В архиве для сдачи полный вывод проверок находится в `reports/github/report.md`.
Ссылки на исходные логи и сравнение кода ведут на GitHub.

<details>
<summary>Примеры вывода до и после исправлений</summary>

После правки одного отступа

```text
13 files would be reformatted, 3 files would be left unchanged.
src\ru\hse\Account.py:1:1: F401 'string' imported but unused
src\ru\hse\Account.py:25:5: CCR001 Cognitive complexity is too high (11 > 7)
 INFO 18 errors
src\ru\hse\Account.py:60: unreachable code after 'return' (100% confidence)
>> Issue: [B311:blacklist] Standard pseudo-random generators are not suitable for security/cryptographic purposes.
60 failed, 11 passed in 13.73s
```

Фрагменты вывода GitHub Actions после исправлений. Время выполнения зависит от запуска.

```text
19 files would be left unchanged.
 INFO 0 errors
	No issues identified.
94 passed in 5.44s
	No issues identified.
```

Flake8, проверка сложности и Vulture завершились без сообщений с кодом 0.
Bandit запускался дважды, для клиента и для тестов.

</details>

В логах первых запусков личные пути заменены на относительные, а каталог
интерпретатора обозначен как `<Python312>`. Тексты ошибок и коды возврата сохранены.

## 2. Форматирование и flake8

Полный вывод до исправления: [black](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/01-black.txt),
[flake8](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/02-flake8.txt).
Итоговый вывод находится в автоматически сформированном фактическом отчёте.

| Замечание | Количество до | Исправление |
|---|---:|---|
| E501: длинные строки | 58 | Black перенёс длинные строки. В `.flake8` выставлен тот же лимит 88. Один комментарий пришлось сократить |
| F401: неиспользуемые импорты | 11 | Удалены string, Optional/Union, javaobj/JavaInt, atexit, threading, collections, Dict, closing, urlencode там, где они не использовались |
| F821: неизвестное имя | 2 | Удалены неиспользуемая генерация `_private_key` с `random` и ошибочная ветка с `timeout` |
| F811: повторный Lock | 1 | Оставлен один импорт `Lock` |
| W292: нет перевода строки в конце | 7 | Файлы отформатированы black |
| E203, E305, E225, E303, W293 | по 1 | Нормализованы пробелы, разделение методов/классов и пустые строки |

`.flake8` содержит только `max-line-length = 88` и `extend-ignore = E203`.
88 соответствует стандартному лимиту black. E203 конфликтует с форматированием
сложных срезов black. Исключение относится только к пробелу перед двоеточием,
а не к функциональным ошибкам. Проверки F и остальные E/W не отключены.
CCR001 исключается только на шаге 2, затем отдельно проверяется на шаге 3.

## 3. Когнитивная сложность

До исправления [проверка CCR001](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/03-complexity.txt)
показывала четыре метода выше порога:

| Метод | До | Изменение |
|---|---:|---|
| Account.withdraw | 11 | Общая обработка ответов вынесена в `_balance_response` |
| Account.deposit | 8 | Используется тот же обработчик с отдельным набором допустимых кодов |
| Account.get_balance | 9 | Проверка состояния и обработка ответа отделены от запроса |
| OperationResponse.from_string | 8 | Разбор тела вынесен в `_parse_body`, строка делится максимум два раза |

После изменений ни один метод не вышел за предел в 7 баллов.

В AccountManager дополнительно выделены `_authorize`, `_authorize_remote`,
`_account_response`, `_record_error`, `_logout_remote`: проверка аргументов,
кэш и обработка серверного результата теперь разделены. В Client повторяющиеся
циклы обработки ошибок и преобразования баланса заменены `_raise_errors_since`
и `_balance_result`. Это сохраняет различающиеся наборы кодов для операций.
Когнитивная сложность проверяется для всех методов src, включая новые.

## 4. Какие ошибки нашёл Pyrefly

Полный вывод: [pyrefly до](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/04-pyrefly.txt).
Номера строк ниже относятся к этому логу, до форматирования.

| Файл и строка | Ошибка до | Исправление |
|---|---|---|
| Account:15 | unknown-name: random | Удалён неиспользуемый блок генерации ключа |
| Account:17 | запись str в list[None] | Удалён тот же неиспользуемый массив |
| OperationResponse:103 | not-callable: `sb()` | Возвращается строка `sb` |
| OperationResponse:114 | метод без self | Неиспользуемый helper_function удалён целиком |
| AccountManager:52 | str или None вместо str | Результат кодирования сужается проверкой `is None` |
| AccountManager:65 | два аргумента OperationException | Сначала создаётся OperationResponse, затем OperationException |
| AccountManager:80 | str или None вместо str | Та же проверка в общем пути авторизации |
| AccountManager:94 | два аргумента OperationException | Исправлен общий обработчик ошибок |
| AccountManager:142 | сессия может быть None | Сессия сохраняется в локальную переменную и проверяется `is None` |
| AccountManager:174 | отсутствует resp | Используется корректный конструктор в `_record_error` |
| AccountManager:174 | неожиданный keyword code | code передаётся в OperationResponse |
| AccountManager:174 | неожиданный keyword body | body передаётся в OperationResponse |
| ApiClient:31 | unknown-name: timeout | Ошибочная ветка удалена, задан реальный timeout HTTP-запроса |
| ApiClient:33 | sleep получает строку | Ненужный sleep удалён вместе с веткой |
| ApiClient:41 | override amount вместо balance | Имя параметра deposit согласовано с интерфейсом |
| Client:23 | срез Collection недоступен | get_exceptions возвращает конкретный list[OperationException] |
| Client:40 | срез Collection недоступен | Тот же тип результата и общий обработчик |
| Client:58 | срез Collection недоступен | Тот же тип результата и общий обработчик |

### Где понадобились проверки типов

- Номер сессии имеет тип `int | None`, хранилище счёта - `IAccountDataSource | None`.
  Перед обращением к ним проверяется, есть ли значение.
- В кэше хранятся счета (`dict[str, Account]`), в очереди ошибок - исключения
  (`deque[OperationException]`). В `OperationException` вызывается конструктор `Exception`.
- Константы с готовыми ответами объявлены через `ClassVar`. Создать экземпляры
  `OperationResponse` можно после объявления самого класса.
- У `OperationResponse.body` остался тип `Any`. В теле может прийти строка, число,
  вложенный ответ или счёт. Поэтому при авторизации проверяется тип `Account`,
  для номера сессии нужен `int`, а для баланса при успешном ответе нужен `float`.

В [pyrefly.toml](pyrefly.toml) изменились только переводы строк. Все шесть категорий
ошибок и исходные настройки поиска остались прежними. Флаг `--python-interpreter-path`
указывает, где искать установленные зависимости. Директив `# type: ignore` в коде нет.

## 5. Мёртвый код и vulture

До: [vulture src](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/05-vulture.txt),
[vulture src и tests](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/08-vulture-tests.txt).
После, без белого списка: [разобранные остаточные замечания](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/vulture-reviewed.txt).

Реальный мёртвый код удалён:

- `return 42` после `return` в Account.deposit
- `elif False: return 42` в OperationResponse.from_string
- `helper_function` и недостижимый print после return
- неиспользуемые импорты и дублированный Lock
- `ping_server`: не вызываемый дубликат ping с опечаткой `-1` и shell=True
- `_private_key`: массив не читался ни клиентом, ни тестами, ни протоколом.
  Его генерация дополнительно падала из-за неизвестного random и не была
  корректной криптографической реализацией
- неиспользуемые локальные переменные encoded_password, encodedIncorrect,
  manager и другие неиспользуемые значения подготовки в тестах. Удалены только
  присваивания без влияния на сценарий, проверки и вызовы действий сохранены.

`vulture_whitelist.py` перечисляет конкретные ложные срабатывания:

- Client, get_account_manager и ping: публичные точки входа. Вызовы внешнего
  пользователя не видны при анализе одного src. ping дополнительно используется
  регрессионными тестами.
- Именованные экземпляры ответов: публичные константы исходного API. Их список
  перечислен по именам. Не все они обязаны использоваться внутри src.
- `Mock.return_value` и `Mock.side_effect`: читаются механизмом unittest.mock
  при вызове мока, хотя обычной операции чтения этих атрибутов в тесте нет.
- `server_for_tests`: фикстура вызывается pytest через autouse=True.

Белый список анализируется vulture как код, но не исполняется приложением.
Порог confidence не повышался, каталоги с кодом не исключались.

## 6. Что нашёл Bandit в клиенте

До: [bandit src](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/06-bandit.txt).
Полный повторный анализ src с `--ignore-nosec`:
[bandit-src-reviewed.json](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/bandit-src-reviewed.json).

| Правило | Причина | Решение |
|---|---|---|
| B311 | random для неиспользуемого private_key | Блок удалён как мёртвый и некорректный |
| B107 | Пустая строка вместо пароля по умолчанию | Теперь по умолчанию передаётся `None`. Результат вызова без пароля остался прежним |
| B101 | assert для проверки сервиса в рабочем коде | Явная проверка с OperationException работает и при Python -O |
| B113 | шесть запросов requests без timeout | Общий `_post` задаёт timeout=10 всем запросам |
| B501 | verify=False при deposit | Удалён параметр, проверка TLS включена по умолчанию |
| B602 | интерполяция host в shell=True | Дубликат удалён. Теперь ping запускается списком аргументов без shell |
| B403 | импорт pickle | Точечное исключение только на импорте, обоснование ниже |
| B404 | импорт subprocess | Точечное исключение только на импорте, обоснование ниже |
| B603 после исправления shell | subprocess.run без shell | Адрес проверяется до запуска команды |

У ping есть проверка допустимых символов host (без пробелов, переводов строк,
разделителей shell и ведущего `-`), путь к ping определяется shutil.which,
параметры передаются отдельным списком, timeout=10, число попыток задаёт `retry_count`.
Флаг числа пакетов выбирается по платформе. Выходной код проверяется.

### Почему остались три исключения

В [повторной проверке](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/bandit-src-reviewed.json) с `--ignore-nosec`
видны все три предупреждения. Для `src` нет фильтра по уровню риска или уверенности.

- **B403 в OperationResponse.py.** Метод `_response_to_string` использует
  `pickle.dumps` для записи. Входящие данные читает `javaobj`. Вызовов
  `pickle.load` и `pickle.loads` в проекте нет. Смена формата сломала бы
  совместимость. Для `mode=2` запись и чтение используют разные форматы,
  так что восстановить произвольный ответ из записанной строки получится не всегда.
- **B404 в ApiClient.py.** Для метода `ping` нужен импорт `subprocess`.
- **B603 там же.** В `subprocess.run` аргументы передаются списком.
  Проверка адреса исключает ведущий дефис, поэтому адрес не станет опцией команды.

## 7. Что нашлось в тестах

Исходные необработанные замечания: [bandit tests до](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/baseline-parsable/09-bandit-tests.txt).
После изменений, без учёта директив и без тестовой конфигурации:
[bandit-tests-reviewed.json](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/bandit-tests-reviewed.json).

После исправлений Bandit запустили ещё раз без `bandit-tests.yaml` и с `--ignore-nosec`.
В JSON осталось 202 предупреждения. У каждого указаны строка и фрагмент кода.

- 167 предупреждений B101 приходятся на `assert`. Через них pytest сравнивает
  результат с ожидаемым. Тесты запускаются без `-O`, поэтому проверки выполняются.
  В `bandit-tests.yaml` исключение для `assert_used` действует только в `tests`.
- 33 предупреждения B105 относятся к тестовым паролям вроде `somePassword`
  и `wrongPassword`. Это вымышленные значения для сценариев входа и моков.
  Правило отключено только при отдельном запуске Bandit для тестов.
- По одному B404 и B603 пришлось на импорт `subprocess` и запуск Java-сервера
  в фикстуре. На этих строках оставлены два адресных `nosec`. Путь к Java
  определяется через `shutil.which`, поэтому B607 больше нет. Фикстура запускает
  конкретный JAR без оболочки и не подставляет в команду пользовательский ввод.

Два замечания из исходного запуска помогли исправить сами тесты. Из-за
`randint(0, 2000)` разные тесты могли получить одинаковый логин (B311).
С `uuid4` вероятность совпадения пренебрежимо мала. Ещё при остановке сервера
`except` с `pass` скрывал ошибки (B110). Теперь блок `finally` вызывает
`terminate` и ждёт завершения процесса. Если время вышло (`TimeoutExpired`),
фикстура вызывает `kill` и снова ждёт завершения.

Дополнительный vulture запускается на src и tests вместе: так видны обращения
тестов к публичному API. Настройки Mock и pytest-фикстура разобраны в разделе 5.
Реальные неиспользуемые переменные удалены, а не внесены в белый список.

## 8. Что выяснилось при запуске тестов

Сохранены операции регистрации, входа, выхода, баланса, пополнения и снятия,
коды ответов и формат HTTP-запросов. Общий `_post` сохраняет различие
CONNECTION_ERROR для отказа соединения и UNDEFINED_ERROR для других ошибок.
Проверки типов баланса и серверной сессии защищают от некорректного ответа.
Чтение и изменение локального кэша авторизации защищены accounts_lock,
получение копии списка исключений сохраняет exceptions_lock.

### Почему первая сессия считалась недействительной

На пустой базе HSQLDB сервер вернул для первой сессии `0`. В Python проверка
`if answer` для нуля даёт ложь, поэтому клиент отклонял успешную регистрацию.
При выходе та же проблема возникала с `if not session`.

Теперь при регистрации клиент проверяет, что ответ целочисленный, а при выходе
сравнивает сессию с `None`. В двух системных тестах по той же причине стоит
`is not None`. Отдельный тест проходит регистрацию и выход с `session=0`
и проверяет, какие аргументы получил сервис.

### Откуда взялся 404 в GitHub Actions

На Linux сервер уже принимал TCP-соединения, но на запросы ещё отвечал 404.
Оказалось, что Javalin открывает порт раньше, чем успевает зарегистрировать
все маршруты. Последним регистрируется `/account/balance`. Теперь фикстура
запрашивает баланс для заведомо несуществующей сессии и ждёт HTTP 200 с кодом
`NOT_LOGGED`. Такой ответ означает, что обработчик уже работает. Данные на
сервере при этом не меняются.

Время ожидания отсчитывается по монотонным часам. Если сервер завершился
раньше времени, фикстура это замечает. При отсутствии Java тесты падают.

Для каждого запуска фикстура копирует JAR-файлы во временный каталог pytest
и оттуда запускает сервер. Так база не остаётся между прогонами, а JVM
в Windows не приходится передавать абсолютный путь с кириллицей. Вывод
`stdout` и `stderr` идёт в файл. Раньше никто не читал данные из `PIPE`,
и при заполнении буфера сервер мог зависнуть.

В одном из тестов заодно исправлено имя поля с `activeSession` на
`active_session`. Все исходные сценарии сохранены.

### Что проверяют новые тесты

23 регрессионных сценария проверяют нулевую сессию, неожиданный код выхода,
неверный тип баланса, TLS и timeout для всех шести маршрутов, ошибки HTTP,
инъекцию команды в ping и повторы, строковое представление ответа с телом,
некорректные данные протокола и вложенный ответ с символами `|` в строке.

## 9. Как устроен запуск на GitHub

[Workflow](.github/workflows/static-analysis.yml) запускается при `push`
и `pull_request`. Вручную его можно запустить через `workflow_dispatch`.
Все шаги идут в одном задании с Python 3.12 и Temurin Java 21.

[check.py](scripts/check.py) сначала сохраняет вывод и код возврата, затем
возвращает этот код GitHub Actions. Если шаг упал, цепочка останавливается.
У двух шагов публикации стоит `if: always()`, чтобы можно было прочитать
лог даже при ошибке.

В Job summary видны команды, время UTC, вывод и коды возврата.
В `static-analysis-report` дополнительно попадают отдельные логи и JUnit XML.
Срок хранения задан на 90 дней.

### Зачем нужны остальные настройки

| Файл | Что даёт |
|---|---|
| `static-analysis.yml` | SHA фиксируют версии checkout v7, setup-python v7, setup-java v6 и upload-artifact v7. Токену хватает `contents: read`, поскольку workflow только читает репозиторий |
| `requirements.txt` | Сохраняет версии трёх библиотек из задания |
| `requirements-dev.txt` | Добавляет конкретные версии анализаторов, их зависимостей и типов для requests, чтобы локально и в CI использовались одинаковые версии |
| `pytest.ini` | pytest видит и исходные `Test*.py`, и новые `test_*.py`, а также находит импорты из `src` |
| `.gitignore` | Кэши, файлы IDE, базы, окружение и результаты отдельных запусков остаются вне Git |
| `.gitattributes` | Задаёт LF для Python, YAML и TOML. Git хранит JAR как двоичные файлы |

В [сравнении с исходником](https://github.com/kapsul386/okit-homework6-static-analysis/blob/5eb76a0111ec9aae77aa8accbbba0a9832d73cf5/reports/changes.diff) видны изменения в `src` и `tests`,
включая форматирование и удаление старых комментариев к тестам.
Все 66 JAR-файлов остались исходными.

## 10. Ссылки на документацию

- [Black: совместимость с flake8 и E203](https://black.readthedocs.io/en/stable/the_black_code_style/current_style.html#slices).
- [Pyrefly: конфигурация](https://pyrefly.org/en/docs/configuration/).
- [Vulture: белые списки и ложные срабатывания](https://github.com/jendrikseipp/vulture#handling-false-positives).
- [Bandit: конфигурация](https://bandit.readthedocs.io/en/latest/config.html)
  и [B101](https://bandit.readthedocs.io/en/latest/plugins/b101_assert_used.html).
- Официальные Actions: [checkout](https://github.com/actions/checkout),
  [setup-python](https://github.com/actions/setup-python),
  [setup-java](https://github.com/actions/setup-java),
  [upload-artifact](https://github.com/actions/upload-artifact).
