"""Фабрики-замыкания для фильтрации событий расписания."""

from typing import Any, Callable

from schedulecli.decorators import count_calls, log_calls

Event = dict[str, Any]
FilterFunc = Callable[[list[Event]], list[Event]]


def create_date_filter(after_date: str) -> FilterFunc:
    """Создаёт фильтр событий, происходящих начиная с даты after_date."""

    @log_calls
    @count_calls
    def date_filter(events: list[Event]) -> list[Event]:
        return [ev for ev in events if ev.get("date", "") >= after_date]

    return date_filter


def create_category_filter(category: str) -> FilterFunc:
    """Создаёт фильтр событий по категории (без учёта регистра)."""
    target = category.strip().lower()

    @log_calls
    @count_calls
    def category_filter(events: list[Event]) -> list[Event]:
        return [
            ev
            for ev in events
            if str(ev.get("category", "")).strip().lower() == target
        ]

    return category_filter


def create_duration_filter(min_duration: int) -> FilterFunc:
    """Создаёт фильтр событий с длительностью не меньше min_duration минут."""

    @log_calls
    @count_calls
    def duration_filter(events: list[Event]) -> list[Event]:
        return [
            ev for ev in events if int(ev.get("duration", 0)) >= min_duration
        ]

    return duration_filter


def create_pipeline(filters: list[FilterFunc]) -> FilterFunc:
    """Объединяет список фильтров-замыканий в единый конвейер."""

    @log_calls
    def pipeline_filter(events: list[Event]) -> list[Event]:
        result = list(events)
        for flt in filters:
            result = flt(result)
        return result

    return pipeline_filter
