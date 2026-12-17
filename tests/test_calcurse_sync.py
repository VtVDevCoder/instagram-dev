from __future__ import annotations

import sys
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
    assert cs.label({**base, "approved": False, "status": "discarded"}, None) == "descartado"
    assert cs.label({**base, "approved": False, "status": "draft"}, None) == "rascunho, falta ok"
    assert cs.label({**base, "approved": True, "status": "failed"}, None).startswith("FALHOU")


def test_sync_is_idempotent(tmp_path: Path) -> None:
    apts = tmp_path / "apts"
    apts.write_text("\n".join(OLD) + "\n")
    new = cs.build([{"at": "2026-12-15T12:00:00-03:00", "type": "carousel", "path": "post/2026-11-30-outcortex",
                     "approved": False, "status": "on_hold"}])
    once = cs.merge(apts.read_text().splitlines(), new)
    assert cs.merge(once, new) == once
