from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import calcurse_sync as cs

OLD = [
    "12/01/2026 @ 12:00 -> 12/01/2026 @ 12:30 |[reel] 2026-11-29-portfolio (a enviar)",
    "12/09/2026 @ 09:00 -> 12/09/2026 @ 10:00 |Dentista",
    "[1] 12/20/2026 |Natal",
    "12/11/2026 @ 17:41 -> 12/11/2026 @ 17:51 {1D} |[metrics] insights pull (automático)",
]


def test_merge_replaces_only_instagram_lines() -> None:
    merged = cs.merge(OLD, ["NEW"])
    assert merged == [OLD[1], OLD[2], "NEW"]


def test_published_late_shows_real_time_and_planned_day() -> None:
    item = {"at": "2026-12-08T12:00:00-03:00", "type": "carousel", "path": "post/2026-11-30-onigloo",
            "approved": True, "status": "manual", "published_at": "2026-12-07T18:54:00-03:00"}
    assert cs.line(item, 14) == ("12/07/2026 @ 18:54 -> 12/07/2026 @ 19:24 |[carousel] 2026-11-30-onigloo "
                                 "(postado, era 08/12, alcance 14)")


def test_labels() -> None:
    base = {"at": "2026-12-13T12:00:00-03:00", "type": "reel", "path": "reel/x"}
    assert cs.label({**base, "approved": True, "status": "scheduled"}, None) == "agendado API"
    assert cs.label({**base, "approved": True, "status": "manual"}, None) == "a enviar à mão"
    assert cs.label({**base, "approved": False, "status": "draft"}, None) == "rascunho, falta ok"
    assert cs.label({**base, "approved": True, "status": "failed"}, None).startswith("FALHOU")


def test_sync_is_idempotent(tmp_path: Path) -> None:
    apts = tmp_path / "apts"
    apts.write_text("\n".join(OLD) + "\n")
    new = cs.build([{"at": "2026-12-15T12:00:00-03:00", "type": "carousel", "path": "post/2026-11-30-outcortex",
                     "approved": False, "status": "on_hold"}])
    once = cs.merge(apts.read_text().splitlines(), new)
    assert cs.merge(once, new) == once


TODAY = date(2026, 12, 18)


def item(at: str, status: str, kind: str = "reel", path: str = "reel/x", approved: bool = True) -> dict:
    return {"at": at, "type": kind, "path": path, "approved": approved, "status": status}


def test_published_status_takes_time_from_post_json(tmp_path: Path, monkeypatch) -> None:
    (tmp_path / "reel/x").mkdir(parents=True)
    (tmp_path / "reel/x/post.json").write_text('{"published_at": "2026-12-17T12:01:18-03:00"}')
    monkeypatch.setattr(cs, "ROOT", tmp_path)
    shop = item("2026-12-17T12:00:00-03:00", "published")
    assert cs.line(shop) == "12/17/2026 @ 12:01 -> 12/17/2026 @ 12:31 |[reel] x (postado)"


def test_published_status_without_any_time_is_still_posted(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(cs, "ROOT", tmp_path)
    assert cs.label(item("2026-12-17T12:00:00-03:00", "published"), None) == "postado"


def test_manual_story_marked_posted() -> None:
    story = item("2026-12-11T12:15:00-03:00", "posted", kind="story", path="story/x")
    assert cs.label(story, None) == "postado"


def test_build_skips_on_hold_discarded_and_old(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(cs, "ROOT", tmp_path)
    items = [
        item("2026-12-19T12:00:00-03:00", "on_hold", approved=False, path="post/a", kind="carousel"),
        item("2026-12-10T18:30:00-03:00", "discarded", approved=False, path="story/b", kind="story"),
        item("2026-12-03T12:00:00-03:00", "manual", path="reel/old"),
        item("2026-12-04T12:00:00-03:00", "manual", path="reel/edge"),
        item("2026-12-19T12:00:00-03:00", "scheduled", path="reel/keep"),
    ]
    slugs = [ln.split("] ", 1)[1].split(" ")[0] for ln in cs.build(items, TODAY)]
    assert slugs == ["edge", "keep"]


def test_build_has_no_metrics_line_and_merge_drops_old_one() -> None:
    new = cs.build([], TODAY)
    assert new == []
    merged = cs.merge(OLD, new)
    assert not any("[metrics]" in ln for ln in merged)


def test_negative_control_owner_lines_survive_cleanup() -> None:
    owner = ["12/19/2026 @ 12:00 -> 12/19/2026 @ 13:00 |Almoço reel/2026-12-18-booking"]
    assert cs.merge(OLD + owner, []) == [OLD[1], OLD[2], *owner]
