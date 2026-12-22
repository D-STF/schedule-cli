"""Тесты конвейера ScheduleProcessor и CLI."""

from pathlib import Path

from main import main
from schedulecli.analyzers import Schedule
from schedulecli.factories import create_category_filter
from schedulecli.pipeline import ScheduleProcessor


def test_processor_modes_and_save(tmp_path: Path) -> None:
    events = [
        {"title": "Лекция", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
        {"title": "Бег", "date": "2026-12-08", "time": "18:00", "duration": 45, "category": "спорт"},
    ]
    sched = Schedule.from_events_list(events)
    proc = ScheduleProcessor(filters=[create_category_filter("учёба")])

    res_process = proc.process(sched)
    assert res_process["total_events"] == 1

    res_analyze = proc.analyze(sched)
    assert "2026-12-08" in res_analyze["by_day"]

    res_stats = proc.stats(sched)
    assert res_stats["total_minutes"] == 90

    out_file = tmp_path / "out.json"
    proc.save_result(res_stats, out_file)
    assert out_file.exists()


def test_cli_exit_codes(tmp_path: Path) -> None:
    assert main(["-i", "missing.json", "--mode", "process"]) == 1

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{broken", encoding="utf-8")
    assert main(["-i", str(bad_json), "--mode", "process"]) == 2

    out_json = tmp_path / "result.json"
    code = main([
        "-i", "data/schedule.json",
        "-o", str(out_json),
        "--mode", "stats",
        "--min-duration", "60",
        "-v",
    ])
    assert code == 0
    assert out_json.exists()
