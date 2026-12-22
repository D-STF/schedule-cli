# schedule-cli

Консольная утилита (CLI) для фильтрации, сортировки, анализа пересечений и расчёта статистики расписания событий и встреч, разработанная на базе модульного пакета `schedulecli`.

## Вариант и предметная область
* **Вариант итогового проекта:** №7 (Средний уровень)
* **Предметная область:** Система управления расписанием (`list[dict]`).

## Обоснование формата входных данных
Для хранения входных и выходных данных выбран формат **`.json`**, так как каждое событие расписания представляет собой структурированную запись с набором разнотипных полей (`title`, `date`, `time`, `duration`, `category` — строки и целые числа), требующую удобной сериализации.

## Структура проекта
```text
schedule-cli/
├── README.md                  # Документация проекта и инструкция по запуску
├── REPORT.md                  # Итоговый отчёт о разработке, тестах и профилировании
├── LICENSE                    # Открытая лицензия MIT
├── requirements.txt           # Зависимости проекта (pytest, coverage)
├── .gitignore                 # Исключения системы контроля версий
├── main.py                    # Точка входа CLI-приложения (argparse)
├── data/
│   ├── schedule.json          # Пример входного расписания (в репозитории)
│   ├── output.json            # Результат работы утилиты (игнорируется Git)
│   └── app.log                # Журнал событий утилиты (игнорируется Git)
├── src/
│   └── schedulecli/           # Основной пакет управления расписанием
│       ├── __init__.py        # Реэкспорт публичных классов и функций (__all__)
│       ├── logger.py          # Настройка логирования в консоль и файл (ЛР 11)
│       ├── factories/         # Фабрики-замыкания фильтрации событий (ЛР 8)
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── decorators/        # Декораторы логирования, счётчика и замера времени (ЛР 8)
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/         # Класс Schedule с @classmethod и магическими методами (ЛР 7, 9)
│       │   ├── __init__.py
│       │   └── schedule.py
│       └── pipeline/          # Класс-конвейер ScheduleProcessor (ЛР 8)
│           ├── __init__.py
│           └── processor.py
├── tests/                     # Юнит-тесты на pytest (ЛР 12)
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh          # Примеры запуска утилиты
```

## Установка и требования
* **Требования:** Python 3.10 или выше.
* Для запуска самой утилиты внешние библиотеки не требуются; для запуска тестов и замера покрытия используются `pytest` и `coverage`.

Клонирование репозитория и установка зависимостей для тестирования:
```bash
git clone https://github.com/D-STF/schedule-cli
cd schedule-cli
pip install -r requirements.txt
```

## Примеры запуска

1. **Просмотр встроенной справки:**
   ```bash
   python main.py --help
   ```
2. **Фильтрация событий по категории с поиском пересечений и подробным выводом (`process`):**
   ```bash
   python main.py -i data/schedule.json -o data/output.json --mode process --category "учёба" -v
   ```
3. **Группировка расписания по дням начиная с заданной даты (`analyze`):**
   ```bash
   python main.py -i data/schedule.json --mode analyze --after-date 2026-12-08
   ```
4. **Расчёт суммарной длительности событий по категориям (`stats`):**
   ```bash
   python main.py -i data/schedule.json --mode stats --min-duration 60
   ```

## Формат входного файла
Входной файл (`data/schedule.json`) представляет собой JSON-массив объектов событий в кодировке `UTF-8`:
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
  }
]
```

## Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Описание |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `--input` | `-i` | `Path` | Да | — | Путь к входному JSON-файлу с расписанием |
| `--output` | `-o` | `Path` | Нет | `data/output.json` | Путь для сохранения результата в формате JSON |
| `--mode` | `-m` | `str` | Да | — | Режим работы: `process`, `analyze` или `stats` |
| `--category` | — | `str` | Нет | `None` | Фильтрует события по указанной категории |
| `--after-date` | — | `str` | Нет | `None` | Оставляет события начиная с даты `ГГГГ-ММ-ДД` |
| `--min-duration`| — | `int` | Нет | `None` | Оставляет события длительностью не меньше `N` минут |
| `--verbose` | `-v` | `flag` | Нет | `False` | Включает подробный вывод уровня `DEBUG` в консоль |
| `--help` | `-h` | — | — | — | Выводит справку по аргументам и завершает работу |

## Логирование

В проекте используется стандартный модуль `logging` (настройка вынесена в `src/schedulecli/logger.py`, функция `setup_logging()`):
* **Куда пишутся логи:** одновременно в консоль (`StreamHandler`) и в файл `data/app.log` (`FileHandler` в режиме дозаписи `"a"`, кодировка `UTF-8`).
* **Формат записей:** `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.
* **Уровни логирования:**
  * `DEBUG` — вызовы функций и фильтров (`@log_calls`), время выполнения (`@measure_time`), число загруженных записей;
  * `INFO` — запуск и завершение утилиты, сохранение выходного JSON-файла, итоговое количество событий;
  * `WARNING` — предупреждение об обнаружении накладок (пересечений) по времени в расписании;
  * `ERROR` — ошибки отсутствия входного файла (код выхода `1`), некорректного JSON (код `2`) или непредвиденные сбои (код `3`).
* **Управление детализацией:** без флага `-v` в консоль выводятся сообщения уровня `INFO` и выше; флаг `-v` / `--verbose` включает вывод `DEBUG`-сообщений в консоль (в файл `data/app.log` уровень `DEBUG` пишется всегда).

## Тестирование и покрытие кода

Модульное тестирование реализовано на базе `pytest` (`tests/`): проверены все 4 фабрики-замыкания, декораторы (`@log_calls`, `@count_calls`, `@measure_time`), класс-методы `Schedule.from_json` / `Schedule.from_events_list`, магические методы, конвейер `ScheduleProcessor`, коды выхода CLI и граничные случаи.

Запуск тестов и замер покрытия из корня проекта:
```bash
PYTHONPATH=src coverage run --source=src/schedulecli -m pytest tests/ -v
coverage report -m
```
*(Для Windows PowerShell: `$env:PYTHONPATH="src"; coverage run --source=src/schedulecli -m pytest tests/ -v; coverage report -m`)*

## Профилирование

Замер производительности и поиск узких мест выполняются с помощью стандартных модулей `cProfile` и `timeit`:

* **Профилирование CLI-утилиты через `cProfile`:**
  ```bash
  python -m cProfile -s cumulative main.py -i data/schedule.json --mode process
  ```
* **Замер времени выполнения отдельных функций через `timeit`:**
  ```bash
  PYTHONPATH=src python -m timeit -n 1000 -s "from schedulecli import Schedule; s = Schedule.from_json('data/schedule.json')" "s.find_overlaps()"
  PYTHONPATH=src python -m timeit -n 1000 -s "from schedulecli import Schedule, create_category_filter; s = Schedule.from_json('data/schedule.json'); f = create_category_filter('учёба')" "f(s.events)"
  ```

Подробные таблицы замеров, вывод тестов и рекомендации по оптимизации приведены в отчёте [REPORT.md](REPORT.md).

## Автор и репозиторий
* **Автор:** Беспутин Лев
* **Группа:** ИТ-1
* **GitHub:** https://github.com/D-STF
