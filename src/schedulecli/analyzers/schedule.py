"""Класс Schedule для хранения, анализа и проверки расписания."""

from collections import defaultdict
import json
import logging
from pathlib import Path
from typing import Any, Iterator

from schedulecli.decorators import measure_time

logger = logging.getLogger("schedulecli")
Event = dict[str, Any]


def _time_to_minutes(time_str: str) -> int:
    """Переводит время формата ЧЧ:ММ в минуты от начала суток."""
    hours, minutes = map(int, time_str.split(":"))
    return hours * 60 + minutes


class Schedule:
    """Класс расписания с поддержкой альтернативных конструкторов и анализа."""

    def __init__(self, events: list[Event] | None = None) -> None:
        self._events: list[Event] = list(events) if events else []

    @property
    def events(self) -> list[Event]:
        """Возвращает копию списка событий."""
        return list(self._events)

    @classmethod
    def from_json(cls, path: Path | str) -> "Schedule":
        """Загружает расписание из JSON-файла."""
        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        raw = file_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        if not isinstance(data, list):
            raise ValueError("JSON-файл должен содержать список событий.")
        logger.debug("Загружено %d событий из %s", len(data), file_path)
        return cls(data)

    @classmethod
    def from_events_list(cls, events: list[Event]) -> "Schedule":
        """Создаёт экземпляр расписания из списка словарей."""
        return cls(events)

    def __len__(self) -> int:
        return len(self._events)

    def __str__(self) -> str:
        return f"Schedule(events={len(self._events)})"

    def __iter__(self) -> Iterator[Event]:
        return iter(self._events)

    def __call__(self, category: str | None = None) -> list[Event]:
        """Позволяет вызывать объект как функцию для выборки по категории."""
        if category is None:
            return self.events
        target = category.strip().lower()
        return [
            ev
            for ev in self._events
            if str(ev.get("category", "")).strip().lower() == target
        ]

    def sorted_by_datetime(self) -> list[Event]:
        """Возвращает события, отсортированные по дате и времени начала."""
        return sorted(
            self._events,
            key=lambda ev: (ev.get("date", ""), ev.get("time", "")),
        )

    @measure_time
    def find_overlaps(self) -> list[dict[str, Any]]:
        """Находит все пары пересекающихся по времени событий в один день."""
        by_day = self.group_by_day()
        overlaps: list[dict[str, Any]] = []

        for day, day_events in sorted(by_day.items()):
            ordered = sorted(
                day_events, key=lambda ev: _time_to_minutes(ev["time"])
            )
            for i in range(len(ordered)):
                start_a = _time_to_minutes(ordered[i]["time"])
                end_a = start_a + int(ordered[i]["duration"])
                for j in range(i + 1, len(ordered)):
                    start_b = _time_to_minutes(ordered[j]["time"])
                    if start_b < end_a:
                        end_b = start_b + int(ordered[j]["duration"])
                        overlap_mins = min(end_a, end_b) - start_b
                        overlaps.append(
                            {
                                "date": day,
                                "first": ordered[i]["title"],
                                "second": ordered[j]["title"],
                                "overlap_minutes": overlap_mins,
                            }
                        )
                    else:
                        break
        return overlaps

    def group_by_day(self) -> dict[str, list[Event]]:
        """Группирует события по дате."""
        grouped: dict[str, list[Event]] = defaultdict(list)
        for ev in self.sorted_by_datetime():
            grouped[ev["date"]].append(ev)
        return dict(grouped)

    def total_duration_by_category(self) -> dict[str, int]:
        """Подсчитывает суммарную длительность (в минутах) по категориям."""
        totals: dict[str, int] = defaultdict(int)
        for ev in self._events:
            cat = str(ev.get("category", "без категории"))
            totals[cat] += int(ev.get("duration", 0))
        return dict(totals)
