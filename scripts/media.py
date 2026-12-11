#!/usr/bin/env python3
"""Prepare and validate media for Instagram.

python3 scripts/media.py check FILE...                 # validate against Instagram specs (exit 1 on errors)
python3 scripts/media.py jpg IN OUT [--size feed]      # fit/crop to the format and save as JPEG
python3 scripts/media.py reel FRAMES_DIR OUT.mp4 [--fps 30] [--hook "text"]   # Reels-ready MP4, optional hook text
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont
from soundtrack import TARGET_LUFS, loudnorm_args, write_wav

SIZES: dict[str, tuple[int, int]] = {"feed": (1080, 1350), "story": (1080, 1920), "square": (1080, 1080)}
IMAGE_MAX_BYTES = 8 * 1024 * 1024
FEED_RATIO_MIN, FEED_RATIO_MAX = 4 / 5, 1.91
VIDEO_MIN_S, VIDEO_MAX_S = 3.0, 900.0
VIDEO_EXTS = {".mp4", ".mov"}
HOOK_FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
HOOK_SECONDS = 2.8
LUFS_TOLERANCE = 2.0  # muted/silent video reads as about -70 LUFS


@dataclass
class Report:
    path: Path
    errors: list[str]
    info: str


def check_image(path: Path) -> Report:
    errors: list[str] = []
    with Image.open(path) as img:
        width, height = img.size
        fmt = img.format or "?"
    ratio = width / height
    if fmt != "JPEG":
        errors.append(f"format {fmt}: the API only accepts JPEG images")
    if not (320 <= width <= 1440):
        errors.append(f"width {width}px outside 320-1440")
    is_story = abs(ratio - 9 / 16) < 0.01
    if not is_story and not (FEED_RATIO_MIN - 0.005 <= ratio <= FEED_RATIO_MAX):
        errors.append(f"aspect {ratio:.3f} outside feed range 0.8-1.91 (or 9:16 story)")
    if path.stat().st_size > IMAGE_MAX_BYTES:
        errors.append("larger than 8 MB")
    return Report(path, errors, f"{fmt} {width}x{height} ({path.stat().st_size // 1024} KB)")


def probe(path: Path) -> dict[str, Any]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    data: dict[str, Any] = json.loads(out)
    return data


def loudness(path: Path) -> float:
    """Integrated loudness (EBU R128) of the file's audio, in LUFS."""
    log = subprocess.run(
        ["ffmpeg", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "ebur128", "-f", "null", "-"],
        check=True,
        capture_output=True,
        text=True,
    ).stderr
    found = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", log)
    return float(found[-1]) if found else float("-inf")


def check_video(path: Path) -> Report:
    errors: list[str] = []
    data = probe(path)
    streams: list[dict[str, Any]] = data["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    duration = float(data["format"]["duration"])
    if video is None:
        return Report(path, ["no video stream"], "")
    width, height = int(video["width"]), int(video["height"])
    num, den = (int(x) for x in str(video["r_frame_rate"]).split("/"))
    fps = num / den if den else 0.0
    if video["codec_name"] != "h264":
        errors.append(f"video codec {video['codec_name']}: use h264")
    if video.get("pix_fmt") != "yuv420p":
        errors.append(f"pixel format {video.get('pix_fmt')}: use yuv420p")
    if abs(width / height - 9 / 16) > 0.01:
        errors.append(f"aspect {width}x{height}: Reels/Stories need 9:16")
    if not (23 <= fps <= 60):
        errors.append(f"{fps:.1f} fps outside 23-60")
    if not (VIDEO_MIN_S <= duration <= VIDEO_MAX_S):
        errors.append(f"duration {duration:.1f}s outside 3s-15min")
    if audio is None:
        errors.append("no audio track: run scripts/soundtrack.py add")
        return Report(path, errors, f"h264 {width}x{height} {fps:.0f}fps {duration:.1f}s")
    lufs = loudness(path)
    if abs(lufs - TARGET_LUFS) > LUFS_TOLERANCE:
        errors.append(f"audio {lufs:.1f} LUFS, need {TARGET_LUFS:.0f}±{LUFS_TOLERANCE:.0f}: run scripts/soundtrack.py add")
    return Report(path, errors, f"h264 {width}x{height} {fps:.0f}fps {duration:.1f}s {lufs:.1f} LUFS")


def cmd_check(files: list[str]) -> int:
    failed = False
    for name in files:
        path = Path(name)
        report = check_video(path) if path.suffix.lower() in VIDEO_EXTS else check_image(path)
        status = "FAIL" if report.errors else "ok"
        print(f"{status:4} {path.name}: {report.info}")
        for err in report.errors:
            print(f"     - {err}")
        failed = failed or bool(report.errors)
    return 1 if failed else 0


def cmd_jpg(src: str, dst: str, size: str) -> int:
    target_w, target_h = SIZES[size]
    with Image.open(src) as opened:
        img = opened.convert("RGB")
        scale = max(target_w / img.width, target_h / img.height)
        resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
        left = (resized.width - target_w) // 2
        top = (resized.height - target_h) // 2
        resized.crop((left, top, left + target_w, top + target_h)).save(dst, "JPEG", quality=92, optimize=True, progressive=True)
    print(dst)
    return 0


def render_hook(text: str, dst: Path) -> None:
    """Hook text box in the empty middle band, clear of the Reels UI at the top and bottom."""
    font = ImageFont.truetype(HOOK_FONT, 76)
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
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((60, 700, 1020, 770 + 92 * len(lines)), radius=36, fill=(5, 7, 13, 245))
    for i, text_line in enumerate(lines):
        draw.text((540, 735 + 92 * i), text_line, font=font, fill=(255, 255, 255, 255), anchor="ma")
    img.save(dst)


def cmd_reel(frames: str, dst: str, fps: int, hook: str = "") -> int:
    pattern = str(Path(frames) / "%05d.jpg")
    track = Path(frames) / "soundtrack.wav"
    write_wav(track, len(list(Path(frames).glob("[0-9]*.jpg"))) / fps, seed=Path(dst).parent.name)
    fit = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
    extra_inputs: list[str] = []
    graph = f"[0:v]{fit},format=yuv420p[v]"
    if hook:
        hook_png = Path(frames) / "hook.png"
        render_hook(hook, hook_png)
        extra_inputs = ["-i", str(hook_png)]
        graph = f"[0:v]{fit}[b];[b][2:v]overlay=0:0:enable='lt(t,{HOOK_SECONDS})',format=yuv420p[v]"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            pattern,
            "-i",
            str(track),
            *extra_inputs,
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "20",
            "-profile:v",
            "high",
            *loudnorm_args(),
            "-shortest",
            "-movflags",
            "+faststart",
            dst,
        ],
        check=True,
    )
    print(dst)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_check = sub.add_parser("check")
    p_check.add_argument("files", nargs="+")
    p_jpg = sub.add_parser("jpg")
    p_jpg.add_argument("src")
    p_jpg.add_argument("dst")
    p_jpg.add_argument("--size", choices=SIZES, default="feed")
    p_reel = sub.add_parser("reel")
    p_reel.add_argument("frames")
    p_reel.add_argument("dst")
    p_reel.add_argument("--fps", type=int, default=30)
    p_reel.add_argument("--hook", default="", help="text shown in the first seconds")
    args = parser.parse_args()
    if args.cmd == "check":
        return cmd_check(args.files)
    if args.cmd == "jpg":
        return cmd_jpg(args.src, args.dst, args.size)
    return cmd_reel(args.frames, args.dst, args.fps, args.hook)


if __name__ == "__main__":
    sys.exit(main())
