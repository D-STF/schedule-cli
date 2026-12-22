"""Тесты декораторов."""

from schedulecli.decorators import count_calls, log_calls, measure_time


def test_count_calls_increments_and_preserves_name() -> None:
    @count_calls
    def sample(x: int) -> int:
        return x * 2

    assert sample.__name__ == "sample"
    assert sample.calls == 0  # type: ignore[attr-defined]
    assert sample(3) == 6
    assert sample(4) == 8
    assert sample.calls == 2  # type: ignore[attr-defined]


def test_log_calls_and_measure_time_preserve_result() -> None:
    @log_calls
    @measure_time
    def get_items() -> list[int]:
        return [1, 2, 3]

    assert get_items.__name__ == "get_items"
    assert get_items() == [1, 2, 3]
