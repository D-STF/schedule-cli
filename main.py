"""CLI-интерфейс утилиты schedule-cli для управления расписанием."""

import argparse
import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from schedulecli import (  # noqa: E402
    Schedule,
    ScheduleProcessor,
    create_category_filter,
    create_date_filter,
    create_duration_filter,
    setup_logging,
)


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="schedule-cli",
        description="Консольная утилита для фильтрации и анализа расписания.",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Путь к входному JSON-файлу с расписанием.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("data/output.json"),
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        type=str,
        required=True,
        choices=["process", "analyze", "stats"],
        help="Режим работы: process, analyze или stats.",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="Фильтр по категории события (например, учёба).",
    )
    parser.add_argument(
        "--after-date",
        type=str,
        default=None,
        help="Фильтр событий начиная с даты ГГГГ-ММ-ДД.",
    )
    parser.add_argument(
        "--min-duration",
        type=int,
        default=None,
        help="Минимальная длительность события в минутах.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробное логирование (уровень DEBUG).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI. Возвращает код завершения (0/1/2/3)."""
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = setup_logging(verbose=args.verbose)

    logger.info("Запуск schedule-cli в режиме '%s'", args.mode)

    try:
        schedule = Schedule.from_json(args.input)
    except FileNotFoundError as exc:
        logger.error("Ошибка доступа к файлу: %s", exc)
        return 1
    except (json.JSONDecodeError, ValueError, KeyError) as exc:
        logger.error("Ошибка формата данных во входном файле: %s", exc)
        return 2
    except Exception as exc:
        logger.error("Непредвиденная ошибка при чтении файла: %s", exc)
        return 3

    filters = []
    if args.category:
        filters.append(create_category_filter(args.category))
    if args.after_date:
        filters.append(create_date_filter(args.after_date))
    if args.min_duration is not None:
        filters.append(create_duration_filter(args.min_duration))

    processor = ScheduleProcessor(filters=filters)

    try:
        if args.mode == "process":
            result = processor.process(schedule)
        elif args.mode == "analyze":
            result = processor.analyze(schedule)
        else:
            result = processor.stats(schedule)

        processor.save_result(result, args.output)
        logger.info("Обработка успешно завершена. Итого событий: %d", result["total_events"])
        return 0
    except Exception as exc:
        logger.error("Ошибка при выполнении обработки: %s", exc)
        return 3


if __name__ == "__main__":
    sys.exit(main())
