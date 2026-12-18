from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import schedule


def item(at: str, path: str, status: str = "scheduled", kind: str = "reel") -> dict[str, Any]:
    return {"at": at, "type": kind, "path": path, "approved": True, "status": status, "media_id": None}


def by_path(items: list[dict[str, Any]]) -> dict[str, str]:
    return {i["path"]: i["at"] for i in items}


NOW = datetime.fromisoformat("2026-12-19T20:00:00-03:00")


def test_on_time_items_are_left_alone() -> None:
    items = [item("2026-12-19T12:00:00-03:00", "reel/a"), item("2026-12-21T12:00:00-03:00", "reel/b")]
    moved = schedule.reschedule(items, datetime.fromisoformat("2026-12-19T13:00:00-03:00"))
    assert moved == []
    assert by_path(items)["reel/a"] == "2026-12-19T12:00:00-03:00"


def test_missed_reel_moves_to_next_slot_and_pushes_the_next_one() -> None:
    items = [
        item("2026-12-19T12:00:00-03:00", "reel/2026-12-18-a"),
        item("2026-12-19T12:15:00-03:00", "story/2026-12-18-a", status="manual", kind="story"),
        item("2026-12-18T18:30:00-03:00", "story/2026-12-18-a-teaser", status="manual", kind="story"),
        item("2026-12-21T12:00:00-03:00", "reel/b"),
    ]
    moved = schedule.reschedule(items, NOW)
    at = by_path(items)
    assert at["reel/2026-12-18-a"] == "2026-12-20T12:00:00-03:00"
    assert at["story/2026-12-18-a"] == "2026-12-20T12:15:00-03:00"
    assert at["story/2026-12-18-a-teaser"] == "2026-12-19T18:30:00-03:00"
    assert at["reel/b"] == "2026-12-22T12:00:00-03:00"  # keeps 2 days after the moved reel
    assert {m["path"] for m in moved} >= {"reel/2026-12-18-a", "reel/b"}
    assert items[0]["rescheduled_from"] == "2026-12-19T12:00:00-03:00"


def test_late_within_grace_is_not_moved() -> None:
    items = [item("2026-12-19T12:00:00-03:00", "reel/a")]
    assert schedule.reschedule(items, datetime.fromisoformat("2026-12-19T14:00:00-03:00")) == []


def test_failed_is_retried_once_then_left_failed() -> None:
    items = [item("2026-12-19T12:00:00-03:00", "reel/a", status="failed")]
    schedule.reschedule(items, NOW)
    assert items[0]["status"] == "scheduled"
    assert items[0]["at"] == "2026-12-20T12:00:00-03:00"
    items[0]["status"] = "failed"
    assert schedule.reschedule(items, datetime.fromisoformat("2026-12-21T20:00:00-03:00")) == []
    assert items[0]["status"] == "failed"


def test_published_and_unapproved_are_never_touched() -> None:
    items = [
        item("2026-12-17T12:00:00-03:00", "reel/a", status="published"),
        {**item("2026-12-17T12:00:00-03:00", "post/b", kind="carousel"), "approved": False},
    ]
    assert schedule.reschedule(items, NOW) == []
