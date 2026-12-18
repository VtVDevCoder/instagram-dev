#!/usr/bin/env python3
"""Publishing calendar for the originals in post/, reel/ and story/.

  python3 scripts/schedule.py list                  # the calendar, oldest first
  python3 scripts/schedule.py due [--now ISO]       # approved items whose time has come
  python3 scripts/schedule.py publish-due [--now ISO] [--yes]   # publish them (dry run without --yes)
  python3 scripts/schedule.py reschedule [--now ISO]  # move missed or failed feed posts to the next free slot

schedule.json items: {"at": ISO-8601 with offset, "type": "carousel|reel|story|image", "path": "reel/<slug>",
                      "approved": bool, "status": "scheduled|published|failed|manual|posted|on_hold|discarded", "media_id": str|null}
Only items with "approved": true are ever published; approval comes from the human "ok" on the preview.
scripts/publish-cron.sh (cron on the owner's computer) runs `reschedule`, then `publish-due --yes`;
Instagram's API has no native scheduling.

Rescheduling: a feed post more than GRACE late (computer off, failed once) moves to the next day its
time of day is still ahead, at least FEED_GAP_DAYS after the previous moved post; later posts shift to keep
the gap. Its share story (same slug) and teaser story (slug + "-teaser", the day before) move with it.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SCHEDULE = ROOT / "schedule.json"
PAGES_BASE = "https://vtvdevcoder.github.io/instagram-dev"
GRACE = timedelta(hours=3)
FEED_GAP_DAYS = 2
MAX_RETRIES = 1


def load() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = json.loads(SCHEDULE.read_text(encoding="utf-8"))
    return sorted(items, key=lambda i: datetime.fromisoformat(i["at"]))


def save(items: list[dict[str, Any]]) -> None:
    # One item per line, so a status change shows as a one-line diff.
    lines = ",\n".join("  " + json.dumps(i, ensure_ascii=False) for i in items)
    SCHEDULE.write_text("[\n" + lines + "\n]\n", encoding="utf-8")


def due(items: list[dict[str, Any]], now: datetime) -> list[dict[str, Any]]:
    return [i for i in items if i.get("approved") and i.get("status") == "scheduled" and datetime.fromisoformat(i["at"]) <= now]


def _on(day: date, at: datetime) -> datetime:
    """`at`'s time of day and offset, on another day."""
    return datetime.combine(day, at.timetz())


def _move(item: dict[str, Any], new: datetime) -> None:
    item.setdefault("rescheduled_from", item["at"])
    item["at"] = new.isoformat()


def reschedule(items: list[dict[str, Any]], now: datetime) -> list[dict[str, Any]]:
    """Move missed or once-failed feed posts (and their stories) forward. Returns the moved feed items."""
    stories = {i["path"].split("/", 1)[1]: i for i in items if i["type"] == "story" and i.get("status") == "manual"}
    feed = [i for i in items if i["type"] != "story" and i.get("approved")]
    feed.sort(key=lambda i: datetime.fromisoformat(i["at"]))
    moved: list[dict[str, Any]] = []
    last: date | None = None
    for item in feed:
        retry = item.get("status") == "failed" and item.get("retries", 0) < MAX_RETRIES
        if item.get("status") != "scheduled" and not retry:
            continue
        at = datetime.fromisoformat(item["at"])
        earliest = at.date()
        if retry or at + GRACE < now:
            local_now = now.astimezone(at.tzinfo)
            earliest = local_now.date() if _on(local_now.date(), at) > local_now else local_now.date() + timedelta(days=1)
        if last is not None:
            earliest = max(earliest, last + timedelta(days=FEED_GAP_DAYS))
        if earliest == at.date() and not retry:
            continue
        new = _on(earliest, at)
        _move(item, new)
        if retry:
            item["status"] = "scheduled"
            item["retries"] = item.get("retries", 0) + 1
        slug = item["path"].split("/", 1)[1]
        if slug in stories:
            share = stories[slug]
            _move(share, new + (datetime.fromisoformat(share["at"]) - at))
        if slug + "-teaser" in stories:
            teaser = stories[slug + "-teaser"]
            _move(teaser, _on(earliest - timedelta(days=1), datetime.fromisoformat(teaser["at"])))
        last = earliest
        moved.append(item)
    return moved


def media_args(item: dict[str, Any]) -> list[str]:
    folder = ROOT / item["path"]
    meta: dict[str, Any] = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    urls = [f"{PAGES_BASE}/{item['path']}/{name}" for name in meta["files"]]
    args = ["--type", item["type"], "--media", *urls]
    if (folder / "caption.md").exists() and item["type"] != "story":
        args += ["--caption-file", str(folder / "caption.md")]
    return args


def publish(item: dict[str, Any], really: bool) -> dict[str, Any] | None:
    cmd = [sys.executable, str(ROOT / "scripts" / "ig.py"), "publish", *media_args(item)]
    if really:
        cmd.append("--yes")
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)  # failures are reported per item
    print(result.stdout.strip() or result.stderr.strip())
    if result.returncode != 0:
        return {"status": "failed", "error": result.stderr.strip()[-300:]}
    if not really:
        return None
    published: dict[str, Any] = json.loads(result.stdout.strip().splitlines()[-1])
    return {"status": "published", "media_id": published["id"], "permalink": published.get("permalink"),
            "published_at": datetime.now().astimezone().isoformat(timespec="seconds")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cmd", choices=["list", "due", "publish-due", "reschedule"])
    parser.add_argument("--now", help="ISO time to evaluate against (default: current time)")
    parser.add_argument("--yes", action="store_true", help="actually publish (default is a dry run)")
    args = parser.parse_args()
    now = datetime.fromisoformat(args.now) if args.now else datetime.now(timezone.utc)
    items = load()
    if args.cmd == "list":
        for i in items:
            mark = "✓" if i.get("approved") else "·"
            print(f"{mark} {i['at']}  {i['type']:8} {i['path']:32} {i.get('status')}")
        return 0
    if args.cmd == "reschedule":
        for i in reschedule(items, now):
            print(f"moved {i['path']}: {i['rescheduled_from']} -> {i['at']}")
        save(items)
        return 0
    pending = due(items, now)
    if args.cmd == "due":
        for i in pending:
            print(f"{i['at']}  {i['type']} {i['path']}")
        return 0
    failed = False
    for item in pending:
        outcome = publish(item, args.yes)
        if outcome:
            item.update(outcome)
            failed = failed or outcome["status"] == "failed"
    if args.yes:
        save(items)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
