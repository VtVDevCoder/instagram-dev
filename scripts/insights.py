#!/usr/bin/env python3
"""Pull Instagram Insights into each piece's post.json and flag pieces below target.

  python3 scripts/insights.py pull      # fetch metrics for every published piece (needs the API token)
  python3 scripts/insights.py report    # print ratios; exit 1 if any judged piece misses a target

Targets come from docs/growth-plan.md. A format that misses a target on its two most
recent judged pieces is reported as DROP (the skill's "loses twice in a row" rule).
Stories are recorded but not judged.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("post", "reel", "story")

MIN_REACH = 300
MIN_SAVE_SHARE_RATE = 0.02
MIN_WATCH_RATIO = 0.60
STORY_TTL_H = 24

COMMON = ["reach", "views", "saved", "shares", "likes", "comments", "total_interactions"]
METRICS = {
    "reel": [*COMMON, "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"],
    "carousel": [*COMMON, "profile_visits", "follows"],
    "image": [*COMMON, "profile_visits", "follows"],
    "story": ["reach", "views", "shares", "replies", "navigation", "profile_visits", "follows"],
}


@dataclass(frozen=True)
class Fail:
    metric: str
    value: float
    target: float


def evaluate(kind: str, m: dict[str, Any]) -> list[Fail]:
    """Return the targets this piece misses. Stories are not judged."""
    if kind == "story":
        return []
    fails: list[Fail] = []
    reach = float(m.get("reach") or 0)
    if reach < MIN_REACH:
        fails.append(Fail("reach", reach, MIN_REACH))
    rate = (float(m.get("saved") or 0) + float(m.get("shares") or 0)) / reach if reach else 0.0
    if rate < MIN_SAVE_SHARE_RATE:
        fails.append(Fail("save_share_rate", round(rate, 4), MIN_SAVE_SHARE_RATE))
    if kind == "reel":
        duration = float(m.get("duration_s") or 0)
        watch_ms = m.get("ig_reels_avg_watch_time")
        if watch_ms is None and m.get("avg_watch_s") is not None:
            watch_ms = float(m["avg_watch_s"]) * 1000
        ratio = float(watch_ms or 0) / 1000 / duration if duration else 0.0
        if ratio < MIN_WATCH_RATIO:
            fails.append(Fail("watch_ratio", round(ratio, 3), MIN_WATCH_RATIO))
    return fails


def collect(root: Path) -> list[dict[str, Any]]:
    """Published pieces with metrics, oldest first."""
    rows = []
    for folder in FOLDERS:
        for p in sorted((root / folder).glob("*/post.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            if d.get("published_at") and d.get("metrics"):
                kind = d.get("type") or folder
                rows.append({"path": str(p.parent.relative_to(root)), "kind": kind,
                             "at": d["published_at"], "metrics": d["metrics"],
                             "fails": evaluate(kind, d["metrics"])})
    return sorted(rows, key=lambda r: datetime.fromisoformat(r["at"]))


def dropped_formats(rows: list[dict[str, Any]]) -> list[str]:
    out = []
    for kind in sorted({r["kind"] for r in rows if r["kind"] != "story"}):
        last = [r for r in rows if r["kind"] == kind][-2:]
        if len(last) == 2 and all(r["fails"] for r in last):
            out.append(kind)
    return out


def report(root: Path = ROOT) -> int:
    rows = collect(root)
    bad = False
    for r in rows:
        m = r["metrics"]
        status = "ok" if not r["fails"] else "FAIL " + ", ".join(f"{f.metric}={f.value}<{f.target}" for f in r["fails"])
        if r["kind"] == "story":
            status = "recorded"
        bad = bad or bool(r["fails"])
        print(f"{r['at'][:10]}  {r['kind']:8} reach={m.get('reach', '?'):>4}  {r['path']:40} {status}")
    for kind in dropped_formats(rows):
        print(f"DROP {kind}: missed targets on its last two pieces; change the angle before the next one")
    return 1 if bad else 0


def duration(folder: Path) -> float | None:
    video = folder / "reel.mp4"
    if not video.exists():
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True, check=False)
    return round(float(out.stdout.strip()), 1) if out.returncode == 0 and out.stdout.strip() else None


def backfill_ids(root: Path = ROOT) -> list[str]:
    """Copy media_id/permalink/published_at from schedule.json into post.json files that lack them.

    The owner's cron publishes and records ids only in schedule.json; insights need them in post.json.
    """
    sched = root / "schedule.json"
    if not sched.exists():
        return []
    filled = []
    for item in json.loads(sched.read_text(encoding="utf-8")):
        post = root / item["path"] / "post.json"
        if not item.get("media_id") or not post.exists():
            continue
        d = json.loads(post.read_text(encoding="utf-8"))
        if d.get("media_id"):
            continue
        for key in ("media_id", "permalink", "published_at"):
            if item.get(key):
                d[key] = item[key]
        post.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        filled.append(item["path"])
    return filled


def pull(root: Path = ROOT) -> int:
    import ig  # needs the network and the token; imported here so report/tests stay offline

    errors = 0
    for path in backfill_ids(root):
        print(f"ids from schedule.json -> {path}")
    for folder in FOLDERS:
        for p in sorted((root / folder).glob("*/post.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            media_id = d.get("media_id")
            if not media_id:
                continue
            kind = d.get("type") or folder
            age_h = (datetime.now(timezone.utc) - datetime.fromisoformat(d["published_at"])).total_seconds() / 3600
            if kind == "story" and age_h > STORY_TTL_H:
                continue  # Story insights exist only while the Story is live; pull within 24 h
            try:
                data = ig.request("GET", f"{media_id}/insights", {"metric": ",".join(METRICS.get(kind, COMMON))})
            except ig.ApiError as e:
                print(f"skip {p.parent.name} ({kind}): {e}", file=sys.stderr)
                errors += 1
                continue
            metrics = dict(d.get("metrics") or {})
            metrics.update({item["name"]: item["values"][0]["value"] for item in data.get("data", [])})
            if kind == "reel" and (dur := duration(p.parent)):
                metrics["duration_s"] = dur
            metrics["source"] = "Graph API"
            metrics["fetched_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            d["metrics"] = metrics
            p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"pulled {p.parent.relative_to(root)}")
    return 1 if errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cmd", choices=["pull", "report"])
    args = parser.parse_args()
    return pull() if args.cmd == "pull" else report()


if __name__ == "__main__":
    sys.exit(main())
