"""Пакет консольной утилиты для управления расписанием."""

from schedulecli.analyzers import Schedule
from schedulecli.decorators import count_calls, log_calls, measure_time
from schedulecli.factories import (
    create_category_filter,
    create_date_filter,
    create_duration_filter,
    create_pipeline,
)
from schedulecli.logger import setup_logging
from schedulecli.pipeline import ScheduleProcessor

__version__ = "1.0.0"

__all__ = [
    "Schedule",
    "ScheduleProcessor",
    "count_calls",
    "create_category_filter",
    "create_date_filter",
    "create_duration_filter",
    "create_pipeline",
    "log_calls",
    "measure_time",
    "setup_logging",
]
