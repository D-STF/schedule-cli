"""Класс-конвейер для последовательной обработки и анализа расписания."""

import json
import logging
from pathlib import Path
from typing import Any, Callable

from schedulecli.analyzers.schedule import Schedule
from schedulecli.decorators import measure_time
from schedulecli.factories.filters import create_pipeline

logger = logging.getLogger("schedulecli")
Event = dict[str, Any]
FilterFunc = Callable[[list[Event]], list[Event]]


class ScheduleProcessor:
    """Конвейер: фильтрация -> сортировка -> анализ -> сохранение."""

    def __init__(self, filters: list[FilterFunc] | None = None) -> None:
        self._filters: list[FilterFunc] = list(filters) if filters else []
        self._pipeline = create_pipeline(self._filters)

    @measure_time
    def process(self, schedule: Schedule) -> dict[str, Any]:
        """Выполняет фильтрацию, сортировку и поиск пересечений."""
        filtered = self._pipeline(schedule.events)
        processed_schedule = Schedule.from_events_list(filtered)
        sorted_events = processed_schedule.sorted_by_datetime()
        overlaps = processed_schedule.find_overlaps()

        if overlaps:
            logger.warning("Обнаружено пересечений событий: %d", len(overlaps))

        return {
            "total_events": len(sorted_events),
            "events": sorted_events,
            "overlaps": overlaps,
        }

    def analyze(self, schedule: Schedule) -> dict[str, Any]:
        """Выполняет фильтрацию и группировку событий по дням."""
        filtered = self._pipeline(schedule.events)
        processed_schedule = Schedule.from_events_list(filtered)
        return {
            "total_events": len(processed_schedule),
            "by_day": processed_schedule.group_by_day(),
            "overlaps": processed_schedule.find_overlaps(),
        }

    def stats(self, schedule: Schedule) -> dict[str, Any]:
        """Вычисляет сводную статистику по длительности и категориям."""
        filtered = self._pipeline(schedule.events)
        processed_schedule = Schedule.from_events_list(filtered)
        by_category = processed_schedule.total_duration_by_category()
        total_minutes = sum(by_category.values())
        return {
            "total_events": len(processed_schedule),
            "total_minutes": total_minutes,
            "duration_by_category": by_category,
            "overlaps_count": len(processed_schedule.find_overlaps()),
        }

    @staticmethod
    def save_result(data: dict[str, Any], output_path: Path | str) -> None:
        """Сохраняет результат работы конвейера в JSON-файл."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info("Результат сохранён в %s", out)
