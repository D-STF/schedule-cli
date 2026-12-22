"""Тесты фабрик-замыканий фильтрации."""

from schedulecli.factories import (
    create_category_filter,
    create_date_filter,
    create_duration_filter,
    create_pipeline,
)

SAMPLE_EVENTS = [
    {"title": "A", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
    {"title": "B", "date": "2026-12-09", "time": "12:00", "duration": 30, "category": "спорт"},
    {"title": "C", "date": "2026-12-10", "time": "15:00", "duration": 60, "category": "Учёба"},
]


def test_category_filter_case_insensitive() -> None:
    flt = create_category_filter("учёба")
    res = flt(SAMPLE_EVENTS)
    assert len(res) == 2
    assert [e["title"] for e in res] == ["A", "C"]


def test_date_filter() -> None:
    flt = create_date_filter("2026-12-09")
    res = flt(SAMPLE_EVENTS)
    assert len(res) == 2
    assert [e["title"] for e in res] == ["B", "C"]


def test_duration_filter() -> None:
    flt = create_duration_filter(60)
    res = flt(SAMPLE_EVENTS)
    assert len(res) == 2
    assert [e["title"] for e in res] == ["A", "C"]


def test_pipeline_combines_filters() -> None:
    pipe = create_pipeline([create_category_filter("учёба"), create_date_filter("2026-12-09")])
    res = pipe(SAMPLE_EVENTS)
    assert len(res) == 1
    assert res[0]["title"] == "C"


def test_filters_on_empty_list() -> None:
    pipe = create_pipeline([create_category_filter("спорт")])
    assert pipe([]) == []
