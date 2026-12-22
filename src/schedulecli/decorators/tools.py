"""Декораторы для мониторинга и профилирования функций."""

import functools
import logging
import time
from typing import Any, Callable

logger = logging.getLogger("schedulecli")


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Логирует вызов функции и количество возвращённых элементов."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s", func.__name__)
        result = func(*args, **kwargs)
        if isinstance(result, (list, dict, tuple, set)):
            logger.debug("[%s] элементов: %d", func.__name__, len(result))
        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Подсчитывает количество вызовов декорируемой функции в атрибуте calls."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


def measure_time(func: Callable[..., Any]) -> Callable[..., Any]:
    """Новый декоратор измеряет время выполнения функции в мс."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.debug("[%s] выполнено за %.3f мс", func.__name__, elapsed_ms)
        return result

    return wrapper
