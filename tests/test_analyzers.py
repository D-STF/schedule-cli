"""Тесты класса Schedule, класс-методов и магических методов."""

import json
from pathlib import Path
import pytest

from schedulecli.analyzers import Schedule


def test_from_json_and_magic_methods(tmp_path: Path) -> None:
    file_path = tmp_path / "sched.json"
    data = [
        {"title": "Событие 1", "date": "2026-12-08", "time": "10:00", "duration": 60, "category": "работа"},
        {"title": "Событие 2", "date": "2026-12-08", "time": "12:00", "duration": 45, "category": "учёба"},
    ]
    file_path.write_text(json.dumps(data), encoding="utf-8")

    sched = Schedule.from_json(file_path)
    assert len(sched) == 2
    assert str(sched) == "Schedule(events=2)"
    assert [e["title"] for e in sched] == ["Событие 1", "Событие 2"]
    assert len(sched("работа")) == 1
    assert len(sched()) == 2


def test_from_json_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        Schedule.from_json("non_existent_file.json")


def test_from_json_invalid_root_type_raises(tmp_path: Path) -> None:
    file_path = tmp_path / "bad.json"
    file_path.write_text('{"not": "a list"}', encoding="utf-8")
    with pytest.raises(ValueError):
        Schedule.from_json(file_path)


def test_find_overlaps_detects_conflict() -> None:
    events = [
        {"title": "Лекция", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
        {"title": "Семинар", "date": "2026-12-08", "time": "11:00", "duration": 60, "category": "учёба"},
        {"title": "Спорт", "date": "2026-12-08", "time": "13:00", "duration": 60, "category": "спорт"},
    ]
    sched = Schedule.from_events_list(events)
    overlaps = sched.find_overlaps()
    assert len(overlaps) == 1
    assert overlaps[0]["overlap_minutes"] == 30


def test_group_by_day_and_total_duration() -> None:
    events = [
        {"title": "A", "date": "2026-12-08", "time": "10:00", "duration": 60, "category": "учёба"},
        {"title": "B", "date": "2026-12-09", "time": "11:00", "duration": 40, "category": "учёба"},
        {"title": "C", "date": "2026-12-09", "time": "15:00", "duration": 50, "category": "спорт"},
    ]
    sched = Schedule.from_events_list(events)
    assert list(sched.group_by_day().keys()) == ["2026-12-08", "2026-12-09"]
    assert sched.total_duration_by_category() == {"учёба": 100, "спорт": 50}
