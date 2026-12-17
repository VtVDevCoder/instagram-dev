#!/usr/bin/env python3
"""Build an edited Reel from a storyboard: capture each beat, add its on-screen text, cut them together.

  python3 scripts/reel.py reel/<slug>/storyboard.json [--skip-capture]

storyboard.json:
{
  "url": "https://...", "out": "reel-edit.mp4", "fps": 30, "hide": "#nav,.credit", "wait": 1200,
  "transition": 0.25, "seed": "<slug, picks the soundtrack key>", "bpm": 112,
  "beats": [
    {"name": "hook", "target": "#hero", "from": 0, "to": 0.5, "seconds": 1.6,
     "text": "Meu portfólio começa assim", "position": "top|middle|bottom", "zoom": false},
    {"name": "end", "card": {"title": "...", "body": "...", "kicker": "..."}, "seconds": 1.8}
  ]
}
A beat is either a page clip (target/from/to, optional "url" and "storage" overrides; "storage" is localStorage set before load) or a text card (card). Text goes in the band chosen by
"position", clear of the Reels UI (top 250px, bottom 350px).
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from media import HOOK_FONT
from PIL import Image, ImageDraw, ImageFont
from soundtrack import loudnorm_args, write_wav

ROOT = Path(__file__).resolve().parent
BANDS = {"top": 300, "middle": 760, "bottom": 1240}
W, H = 1080, 1920


def text_overlay(text: str, position: str, dst: Path) -> None:
    font = ImageFont.truetype(HOOK_FONT, 70)
    lines: list[str] = []
    line = ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if font.getlength(trial) > 880 and line:
            lines.append(line)
            line = word
        else:
            line = trial
    lines.append(line)
    top = BANDS[position]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((60, top, W - 60, top + 64 + 86 * len(lines)), radius=34, fill=(5, 7, 13, 240))
    for i, text_line in enumerate(lines):
        draw.text((W // 2, top + 32 + 86 * i), text_line, font=font, fill=(255, 255, 255, 255), anchor="ma")
    img.save(dst)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def capture(board: dict[str, Any], work: Path) -> None:
    # One browser session per URL; a beat may override the board "url" (e.g. a sub-page).
    # Beats with different "storage" (localStorage set before load, e.g. a brand preview) need their own session.
    by_url: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for b in board["beats"]:
        if "target" in b:
            storage = {**board.get("storage", {}), **b.get("storage", {})}
            key = (b.get("url", board["url"]), json.dumps(storage, sort_keys=True))
            by_url.setdefault(key, []).append(b)
    for (url, storage_json), clips in by_url.items():
        cmd = ["node", str(ROOT / "capture.js"), "--url", url, "--out", str(work), "--size", "story", "--fps", str(board["fps"])]
        if storage_json != "{}":
            cmd += ["--storage", storage_json]
        cmd += ["--wait", str(board.get("wait", 1200))]
        if board.get("hide"):
            cmd += ["--hide", board["hide"]]
        for b in clips:
            cmd += ["--reel", f"{b['name']}={b['target']}:{b['from']}-{b['to']}:{b['seconds']}"]
        run(cmd)


def render_cards(board: dict[str, Any], work: Path) -> None:
    for b in board["beats"]:
        if "card" in b:
            card = b["card"]
            card_cmd = ["node", str(ROOT / "card.js"), "--out", str(work / f"{b['name']}.png"), "--size", "story", "--title", card["title"]]
            for key in ("kicker", "body", "bg", "accent"):
                if card.get(key):
                    card_cmd += [f"--{key}", str(card[key])]
            run(card_cmd)


def render_beat(beat: dict[str, Any], work: Path, fps: int) -> Path:
    dst = work / f"beat-{beat['name']}.mp4"
    seconds = float(beat["seconds"])
    fit = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1"
    if beat.get("zoom"):
        fit += f",zoompan=z='min(zoom+0.0012,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps}"
    if "card" in beat:
        inputs = ["-loop", "1", "-t", str(seconds), "-framerate", str(fps), "-i", str(work / f"{beat['name']}.png")]
    else:
        inputs = ["-framerate", str(fps), "-i", str(work / f"{beat['name']}-frames" / "%05d.jpg")]
    graph = f"[0:v]{fit},fps={fps}[b]"
    if beat.get("text"):
        overlay = work / f"text-{beat['name']}.png"
        text_overlay(beat["text"], beat.get("position", "top"), overlay)
        inputs += ["-i", str(overlay)]
        graph += ";[b][1:v]overlay=0:0[v]"
    else:
        graph += ";[b]null[v]"
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph + ";[v]format=yuv420p[o]", "-map", "[o]",
         "-t", str(seconds), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(fps), str(dst)])  # fmt: skip
    return dst


def join(beats: list[Path], durations: list[float], transition: float, dst: Path, seed: str = "", bpm: float = 112) -> None:
    inputs: list[str] = []
    for path in beats:
        inputs += ["-i", str(path)]
    if len(beats) == 1:
        graph = "[0:v]null[v]"
    else:
        parts, prev, offset = [], "[0:v]", 0.0
        for i in range(1, len(beats)):
            offset += durations[i - 1] - transition
            out = "[v]" if i == len(beats) - 1 else f"[x{i}]"
            parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={transition}:offset={offset:.3f}{out}")
            prev = out
        graph = ";".join(parts)
    total = sum(durations) - transition * (len(beats) - 1)
    track = dst.with_suffix(".soundtrack.wav")
    write_wav(track, total, seed, bpm)
    audio = ["-i", str(track)]
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, *audio, "-filter_complex", graph, "-map", "[v]", "-map", f"{len(beats)}:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p",
         *loudnorm_args(), "-shortest", "-movflags", "+faststart", str(dst)])  # fmt: skip
    track.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("storyboard")
    parser.add_argument(
        "--skip-capture", action="store_true", help="reuse page frames from a previous run (text and cards are re-rendered)"
    )
    args = parser.parse_args()
    board_path = Path(args.storyboard)
    board: dict[str, Any] = json.loads(board_path.read_text(encoding="utf-8"))
    board.setdefault("fps", 30)
    work = board_path.parent / "raw" / "storyboard"
    if not args.skip_capture:
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        capture(board, work)
    render_cards(board, work)
    beats = [render_beat(b, work, board["fps"]) for b in board["beats"]]
    out = board_path.parent / board.get("out", "reel-edit.mp4")
    seconds = [float(b["seconds"]) for b in board["beats"]]
    seed = str(board.get("seed", board_path.parent.name))
    join(beats, seconds, float(board.get("transition", 0.25)), out, seed, float(board.get("bpm", 112)))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
