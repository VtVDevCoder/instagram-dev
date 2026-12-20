from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import insights

GOOD_REEL = {"reach": 400, "saved": 6, "shares": 4, "ig_reels_avg_watch_time": 6000, "duration_s": 8.0}
BAD_REEL = {"reach": 76, "saved": 0, "shares": 0, "ig_reels_avg_watch_time": 2703, "duration_s": 18.4}


def test_good_reel_passes() -> None:
    assert insights.evaluate("reel", GOOD_REEL) == []


def test_bad_reel_fails_every_target() -> None:
    fails = insights.evaluate("reel", BAD_REEL)
    assert {f.metric for f in fails} == {"reach", "save_share_rate", "watch_ratio"}


def test_zero_saves_alone_must_fail() -> None:
    # Negative control: a piece that is fine except for 0 saves/shares must fail.
    metrics = dict(GOOD_REEL, saved=0, shares=0)
    assert [f.metric for f in insights.evaluate("reel", metrics)] == ["save_share_rate"]


def test_carousel_has_no_watch_target() -> None:
    metrics = {"reach": 350, "saved": 5, "shares": 3}
    assert insights.evaluate("carousel", metrics) == []


def test_stories_are_not_judged() -> None:
    assert insights.evaluate("story", {"reach": 10}) == []


def test_two_fails_in_a_row_drop_the_format(tmp_path: Path) -> None:
    for i, (day, m) in enumerate([("2026-12-01", GOOD_REEL), ("2026-12-05", BAD_REEL), ("2026-12-10", BAD_REEL)]):
        folder = tmp_path / "reel" / f"{day}-x{i}"
        folder.mkdir(parents=True)
        (folder / "post.json").write_text(json.dumps({"type": "reel", "published_at": f"{day}T12:00:00-03:00", "metrics": m}))
    rows = insights.collect(tmp_path)
    assert insights.dropped_formats(rows) == ["reel"]


def test_report_exit_code(tmp_path: Path) -> None:
    folder = tmp_path / "reel" / "2026-12-10-x"
    folder.mkdir(parents=True)
    (folder / "post.json").write_text(json.dumps({"type": "reel", "published_at": "2026-12-10T12:00:00-03:00", "metrics": BAD_REEL}))
    assert insights.report(tmp_path) == 1
    (folder / "post.json").write_text(json.dumps({"type": "reel", "published_at": "2026-12-10T12:00:00-03:00", "metrics": GOOD_REEL}))
    assert insights.report(tmp_path) == 0


def test_backfill_ids_copies_cron_ids_into_post_json(tmp_path):
    import json as _json

    from insights import backfill_ids
    (tmp_path / "reel" / "a").mkdir(parents=True)
    (tmp_path / "reel" / "b").mkdir(parents=True)
    (tmp_path / "reel" / "a" / "post.json").write_text('{"type": "reel"}')
    (tmp_path / "reel" / "b" / "post.json").write_text('{"type": "reel"}')
    (tmp_path / "schedule.json").write_text(_json.dumps([
        {"path": "reel/a", "media_id": "1", "permalink": "u", "published_at": "2026-12-19T12:00:45-03:00"},
        {"path": "reel/b", "media_id": None},
    ]))
    assert backfill_ids(tmp_path) == ["reel/a"]
    a = _json.loads((tmp_path / "reel" / "a" / "post.json").read_text())
    assert a["media_id"] == "1" and a["published_at"].startswith("2026-12-19")
    # negative control: an item without media_id is left alone, and a second run changes nothing
    assert "media_id" not in _json.loads((tmp_path / "reel" / "b" / "post.json").read_text())
    assert backfill_ids(tmp_path) == []
