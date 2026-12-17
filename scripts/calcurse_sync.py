#!/usr/bin/env python3
"""Mirror schedule.json into the owner's calcurse calendar (runs on the owner's machine, from cron).

  python3 scripts/calcurse_sync.py            # rewrite the Instagram items in calcurse
  python3 scripts/calcurse_sync.py --dry-run  # print the lines, change nothing

Only appointment lines whose description starts with [reel], [story], [carousel], [image] or
[metrics] are replaced; every other calendar item is kept as is. A copy of the previous file is
kept next to it as `apts.instagram-bak`. Skips (exit 0) while calcurse is open, because calcurse
overwrites its data file when it quits.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TAG = re.compile(r"^\d{2}/\d{2}/\d{4} @ .*\|\[(reel|story|carousel|image|metrics)\] ")
METRICS_LINE = "12/11/2026 @ 17:41 -> 12/11/2026 @ 17:51 {1D} |[metrics] insights pull (automático)"
DURATION = timedelta(minutes=30)


def reach_of(path: str) -> Any:
    post = ROOT / path / "post.json"
    if not post.exists():
        return None
    return (json.loads(post.read_text(encoding="utf-8")).get("metrics") or {}).get("reach")


def label(item: dict[str, Any], reach: Any) -> str:
    status = item.get("status")
    planned = datetime.fromisoformat(item["at"])
    if item.get("published_at"):
        parts = ["postado"]
        real = datetime.fromisoformat(item["published_at"])
        if real.date() != planned.date():
            parts.append(f"era {planned:%d/%m}")
        if reach is not None:
            parts.append(f"alcance {reach}")
        return ", ".join(parts)
    if status == "discarded":
        return "descartado"
    if status == "failed":
        return "FALHOU, ver schedule.json"
    if item.get("approved") and status == "scheduled":
        return "agendado API"
    if item.get("approved") and status == "manual":
        return "a enviar à mão"
    return "rascunho, falta ok"


def line(item: dict[str, Any], reach: Any = None) -> str:
    start = datetime.fromisoformat(item.get("published_at") or item["at"])
    end = start + DURATION
    slug = item["path"].split("/", 1)[1]
    return f"{start:%m/%d/%Y @ %H:%M} -> {end:%m/%d/%Y @ %H:%M} |[{item['type']}] {slug} ({label(item, reach)})"


def build(items: list[dict[str, Any]]) -> list[str]:
    return [line(i, reach_of(i["path"])) for i in items] + [METRICS_LINE]


def merge(existing: list[str], new: list[str]) -> list[str]:
    return [ln for ln in existing if not TAG.match(ln)] + new


def apts_path() -> Path:
    xdg = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "calcurse/apts"
    return xdg if xdg.exists() else Path.home() / ".calcurse/apts"


def calcurse_running() -> bool:
    return subprocess.run(["pgrep", "-x", "calcurse"], capture_output=True, check=False).returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apts", type=Path, default=None)
    args = parser.parse_args()
    items = json.loads((ROOT / "schedule.json").read_text(encoding="utf-8"))
    new = build(items)
    if args.dry_run:
        print("\n".join(new))
        return 0
    if calcurse_running():
        print("calcurse is open; skipped (next cron run will sync)")
        return 0
    apts = args.apts or apts_path()
    if not apts.exists():
        print(f"error: {apts} not found", file=sys.stderr)
        return 1
    existing = apts.read_text(encoding="utf-8").splitlines()
    merged = merge(existing, new)
    if merged == existing:
        print(f"already in sync: {len(new)} Instagram items in {apts}")
        return 0
    shutil.copy2(apts, apts.with_name("apts.instagram-bak"))
    apts.write_text("\n".join(merged) + "\n", encoding="utf-8")
    print(f"synced {len(new)} Instagram items into {apts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
