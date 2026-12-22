# Итоговый проект: `schedule-cli` — Система управления расписанием

> Разработка профессиональной консольной утилиты  
> Курс «Программирование на Python»

---

## 1. Титульная часть

| Поле | Значение                                        |
|---|-------------------------------------------------|
| Название проекта | `schedule-cli` — Система управления расписанием |
| Предметная область | Система управления расписанием (вариант 7)      |
| Автор | Беспутин Лев                                    |
| Группа | ИТ-1                                            |
| Репозиторий | https://github.com/D-STF/schedule-cli                       |
| Дата сдачи | 22.12.2026                                      |
| Версия | 1.0.0                                           |

---

## 2. Описание предметной области

### 2.1. Что делает проект
Консольная утилита `schedule-cli` предназначена для обработки, фильтрации и анализа расписания событий и встреч. Утилита позволяет отбирать события по дате, категории и минимальной длительности, автоматически выявлять накладки (пересечения) по времени в течение дня и рассчитывать суммарную нагрузку по категориям.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| `title` | `str` | Название события или встречи |
| `date` | `str` | Дата проведения в формате `ГГГГ-ММ-ДД` |
| `time` | `str` | Время начала в формате `ЧЧ:ММ` |
| `duration` | `int` | Длительность события в минутах |
| `category` | `str` | Категория события (`учёба`, `работа`, `спорт`) |

Формат входного файла: `.json`.  
Обоснование выбора формата: каждое событие представляет собой запись с набором разнотипных полей (строки и целые числа), поэтому формат JSON обеспечивает удобное хранение и стандартный разбор через модуль `json`.

### 2.3. Пример входных данных
```json
[
  {
    "title": "Язык программирования Python",
    "date": "2026-12-08",
    "time": "10:00",
    "duration": 90,
    "category": "учёба"
  },
  {
    "title": "Дискретная математика",
    "date": "2026-12-08",
    "time": "11:00",
    "duration": 90,
    "category": "учёба"
  },
  {
    "title": "Прикладная физическая культура",
    "date": "2026-12-08",
    "time": "18:00",
    "duration": 60,
    "category": "спорт"
  },
  {
    "title": "Стажировка в IT",
    "date": "2026-12-09",
    "time": "14:00",
    "duration": 45,
    "category": "работа"
  }
]
```

---

## 3. Архитектура проекта

### 3.1. Структура каталогов
```text
schedule-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   ├── schedule.json
│   ├── output.json
│   └── app.log
├── examples/
│   └── demo_usage.sh
├── src/
│   └── schedulecli/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── schedule.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    └── test_pipeline.py
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | Фабрики-замыкания для фильтрации событий | ЛР 8 |
| `decorators/` | Декораторы логирования, подсчёта вызовов и замера времени | ЛР 8 |
| `analyzers/` | Класс `Schedule` с магическими методами и `@classmethod` | ЛР 7, 9 |
| `pipeline/` | Класс-конвейер `ScheduleProcessor` | ЛР 8 |
| `logger.py` | Настройка логирования в консоль и файл `data/app.log` | ЛР 11 |
| `main.py` | CLI-интерфейс на `argparse` с кодами выхода (`0/1/2/3`) | ЛР 10 |
| `tests/` | Юнит-тесты на базе `pytest` | ЛР 12 |

### 3.3. Реализованные компоненты

**Фабрики-замыкания:**
- `create_date_filter(after_date)` — оставляет события начиная с указанной даты;
- `create_category_filter(category)` — фильтрует события по категории без учёта регистра;
- `create_duration_filter(min_duration)` — отбирает события длительностью не меньше заданной;
- `create_pipeline(filters)` — объединяет список фильтров-замыканий в единый конвейер.

**Декораторы:**
- `@log_calls` — логирует вызов функции и количество возвращённых элементов на уровне `DEBUG`;
- `@count_calls` — подсчитывает число вызовов функции в атрибуте `.calls`;
- `@measure_time` — собственный декоратор (сверх ЛР 8), измеряющий время выполнения функции в миллисекундах.

**Класс-методы:**
- `Schedule.from_json(path)` — альтернативный конструктор для загрузки расписания из JSON-файла через `pathlib`;
- `Schedule.from_events_list(events)` — альтернативный конструктор для создания расписания из списка словарей.

**Магические методы:**
- `__len__`, `__str__`, `__iter__`, `__call__`.

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `Path` | Путь к входному JSON-файлу |
| `--output` | `-o` | `Path` | Путь к выходному JSON-файлу (по умолчанию `data/output.json`) |
| `--mode` | `-m` | `str` | Режим работы (`process` / `analyze` / `stats`) |
| `--verbose` | `-v` | флаг | Подробный вывод сообщений уровня `DEBUG` в консоль |
| `--category` | — | `str` | Фильтрация событий по категории |
| `--after-date` | — | `str` | Фильтрация событий начиная с даты `ГГГГ-ММ-ДД` |
| `--min-duration` | — | `int` | Фильтрация событий по минимальной длительности в минутах |

---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 14 |
| Пройдено | 14 |
| Провалено | 0 |
| Покрытие кода | 99% |

### 4.2. Вывод запуска тестов
```text
platform win32 -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0
collected 14 items

tests/test_analyzers.py::test_from_json_and_magic_methods PASSED          [  7%]
tests/test_analyzers.py::test_from_json_missing_file_raises PASSED       [ 14%]
tests/test_analyzers.py::test_from_json_invalid_root_type_raises PASSED  [ 21%]
tests/test_analyzers.py::test_find_overlaps_detects_conflict PASSED      [ 28%]
tests/test_analyzers.py::test_group_by_day_and_total_duration PASSED     [ 35%]
tests/test_decorators.py::test_count_calls_increments_and_preserves_name PASSED [ 42%]
tests/test_decorators.py::test_log_calls_and_measure_time_preserve_result PASSED [ 50%]
tests/test_factories.py::test_category_filter_case_insensitive PASSED    [ 57%]
tests/test_factories.py::test_date_filter PASSED                         [ 64%]
tests/test_factories.py::test_duration_filter PASSED                     [ 71%]
tests/test_factories.py::test_pipeline_combines_filters PASSED           [ 78%]
tests/test_factories.py::test_filters_on_empty_list PASSED               [ 85%]
tests/test_pipeline.py::test_processor_modes_and_save PASSED             [ 92%]
tests/test_pipeline.py::test_cli_exit_codes PASSED                       [100%]

============================== 14 passed in 0.17s ==============================
```

### 4.3. Отчёт о покрытии кода
```text
Name                                          Stmts   Miss  Cover   Missing
---------------------------------------------------------------------------
src\schedulecli\__init__.py                       7      0   100%
src\schedulecli\analyzers\__init__.py             2      0   100%
src\schedulecli\analyzers\schedule.py            72      0   100%
src\schedulecli\decorators\__init__.py            2      0   100%
src\schedulecli\decorators\tools.py              30      0   100%
src\schedulecli\factories\__init__.py             2      0   100%
src\schedulecli\factories\filters.py             31      0   100%
src\schedulecli\logger.py                        18      0   100%
src\schedulecli\pipeline\__init__.py              2      0   100%
src\schedulecli\pipeline\processor.py            39      1    97%   33
---------------------------------------------------------------------------
TOTAL                                           205      1    99%
```

### 4.4. Что покрывают тесты

| Модуль | Количество тестов | Что проверяется |
|---|:---:|---|
| Фабрики (`factories`) | 5 | Фильтрация по категории (без учёта регистра), дате, длительности, работа конвейера и пустой список |
| Декораторы (`decorators`) | 2 | Подсчёт вызовов, логирование, замер времени и сохранение метаданных через `functools.wraps` |
| Класс-анализатор (`analyzers`) | 5 | Загрузка из JSON, магические методы (`__len__`, `__str__`, `__iter__`, `__call__`), поиск пересечений, группировка |
| Конвейер и CLI (`pipeline`) | 2 | Режимы `process`/`analyze`/`stats`, сохранение результата в файл и коды выхода CLI (`0`, `1`, `2`) |
| Граничные случаи | 3 | Отсутствующий файл (`FileNotFoundError`), некорректная структура JSON (`ValueError`), пустой список событий |

---

## 5. Результаты профилирования

### 5.1. Профилирование через `cProfile`
Команда запуска:
```bash
py -m cProfile -s cumulative main.py -i data/schedule.json --mode process
```
Общее время выполнения: **0.041 сек** (27 543 вызовов функций).

Топ-5 функций по кумулятивному времени выполнения:

| Функция | Вызовов | Общее время (сек) |
|---|:---:|:---:|
| `main.py:70(main)` | 1 | 0.011 |
| `main.py:23(build_parser)` | 1 | 0.008 |
| `argparse.py:1759(__init__)` | 1 | 0.008 |
| `<frozen importlib._bootstrap>:1349(_find_and_load)` | 9/2 | 0.007 |
| `<frozen importlib._bootstrap>:1304(_find_and_load_unlocked)` | 9/2 | 0.007 |

### 5.2. Профилирование через `timeit`

| Функция | 1000 вызовов (сек) | Один вызов (мкс) |
|---|:---:|:---:|
| `Schedule.find_overlaps()` | 0.00695 | 6.95 |
| `create_category_filter('учёба')` | 0.00122 | 1.22 |

### 5.3. Сравнение режимов работы (по 100 запусков)

| Режим | Время выполнения 1 цикла (мс) |
|---|:---:|
| `process` | 2.38 |
| `analyze` | 2.23 |
| `stats` | 2.21 |

### 5.4. Узкое место и рекомендация по оптимизации
Найденное узкое место: по результатам замеров `timeit` метод `Schedule.find_overlaps()` выполняется примерно в **5.7 раза дольше** (`6.95 мкс` против `1.22 мкс`), чем фильтрация по категории. Это связано с вложенным перебором пар событий внутри каждого дня и повторным парсингом строк времени `ЧЧ:ММ` через функцию `_time_to_minutes()`.  
Рекомендация: предварительно преобразовывать время начала и конца каждого события в целые числа минут `(start_min, end_min)` за один проход перед сравнением интервалов, а также кэшировать разбор строк времени с помощью декоратора `@functools.lru_cache`.

---

## 6. Выводы

### 6.1. Что удалось
- Разработана модульная консольная утилита `schedule-cli` с чётким разделением на пакеты (`factories`, `decorators`, `analyzers`, `pipeline`) и реэкспортом через `__all__`.
- Реализованы 4 фабрики-замыкания, 3 декоратора (включая новый `@measure_time`), класс `Schedule` с двумя класс-методами и четырьмя магическими методами.
- Настроено двухуровневое логирование в консоль и файл `data/app.log` с поддержкой флага `--verbose`.
- Написано 14 юнит-тестов на `pytest`, достигнуто покрытие кода **99%** по отчёту `coverage`.

### 6.2. Что не удалось / возникшие трудности
- При настройке тестового окружения в Windows потребовалось явно задавать переменную окружения `PYTHONPATH=src` для корректного импорта пакета из каталога `src/`.

### 6.3. Что можно улучшить в будущем
- Добавить поддержку импорта и экспорта расписания в форматах `.csv` и `.ics` (iCalendar).
- Реализовать поиск свободных временных интервалов («окон») заданной длительности между запланированными событиями.

---

## Приложение А. Примеры запуска
```bash
py main.py --help
py main.py -i data/schedule.json -o data/output.json --mode process --category "учёба" -v
py main.py -i data/schedule.json --mode analyze --after-date 2026-12-08
py main.py -i data/schedule.json --mode stats --min-duration 60
```

## Приложение Б. Пример содержимого `data/app.log`
```text
[2026-12-22 11:32:57] [DEBUG] Загружено 4 событий из data\schedule.json
[2026-12-22 11:32:57] [DEBUG] Вызов pipeline_filter
[2026-12-22 11:32:57] [DEBUG] [pipeline_filter] элементов: 4
[2026-12-22 11:32:57] [DEBUG] [find_overlaps] выполнено за 0.050 мс
[2026-12-22 11:32:57] [WARNING] Обнаружено пересечений событий: 1
[2026-12-22 11:32:57] [DEBUG] [process] выполнено за 0.610 мс
[2026-12-22 11:32:57] [INFO] Результат сохранён в data\output.json
[2026-12-22 11:32:57] [INFO] Обработка успешно завершена. Итого событий: 4
```

## Приложение В. История коммитов
```text
*   2b0376b (HEAD -> main) merge: integrate feature/cli-and-tests into main
|\
| * a0cb9b9 (feature/cli-and-tests) test: add 14 unit tests with 99% coverage
| * f21ce28 feat: implement CLI interface with argparse and exit codes
|/
*   f8aa2fc merge: integrate feature/core-domain into main
|\
| * a31da43 (feature/core-domain) feat: implement Schedule analyzer, pipeline processor and logging
| * 27419e5 feat: add closure factories and monitoring decorators
|/
* 2bcad59 chore: init project structure and sample schedule data
```

---

