#!/usr/bin/env python3
"""Original, royalty-free soundtrack for Reels and video Stories: pad + arpeggio + soft kick.

  python3 scripts/soundtrack.py wav OUT.wav SECONDS [--seed SLUG] [--bpm 112]
  python3 scripts/soundtrack.py add VIDEO OUT.mp4 [--seed SLUG] [--bpm 112]   # replace the video's audio

The seed (use the post slug) picks the key and chord progression, so each post sounds different but rebuilds identically.
Output is mixed to TARGET_LUFS, the level `media.py check` requires.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

SAMPLE_RATE = 44100
TARGET_LUFS = -14.0
# Progressions as semitone offsets from the root, one chord (triad) per bar.
PROGRESSIONS: list[list[list[int]]] = [
    [[0, 3, 7], [-4, 0, 3], [-9, -5, -2], [-2, 2, 5]],  # i - VI - III - VII (minor, driving)
    [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]],  # I - vi - IV - V (major, bright)
    [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -2, 2]],  # i - VII - VI - v (minor, calm)
    [[0, 4, 7], [-5, -1, 2], [-3, 0, 4], [-7, -3, 0]],  # I - V - vi - IV (major, pop)
]
ROOTS = [57, 55, 60, 52, 53, 59]  # A3, G3, C4, E3, F3, B3
ARP_ORDER = [0, 1, 2, 3, 2, 1, 0, 2]

Signal = NDArray[np.float64]


def midi_hz(note: float) -> float:
    return float(440 * 2 ** ((note - 69) / 12))


def pick(seed: str) -> tuple[int, list[list[int]]]:
    digest = hashlib.sha256(seed.encode()).digest()
    return ROOTS[digest[0] % len(ROOTS)], PROGRESSIONS[digest[1] % len(PROGRESSIONS)]


def synth(seconds: float, seed: str = "", bpm: float = 112) -> Signal:
    """Mono signal in [-1, 1]."""
    root, progression = pick(seed)
    beat = 60 / bpm
    bar = 4 * beat
    n = int(SAMPLE_RATE * seconds)
    t = np.arange(n) / SAMPLE_RATE
    mix = np.zeros(n)
    for i in range(int(seconds / bar) + 1):
        start, end = int(i * bar * SAMPLE_RATE), min(int((i + 1) * bar * SAMPLE_RATE), n)
        if start >= n:
            break
        chord = [root + x for x in progression[i % len(progression)]]
        seg = t[start:end] - t[start]
        env = np.minimum(1, seg / 0.4) * np.minimum(1, (seg[-1] - seg + 1e-3) / 0.3)
        for note in chord:
            f = midi_hz(note)
            mix[start:end] += 0.08 * env * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * f * 1.003 * seg))
        arp = chord + [chord[0] + 12]
        step = beat / 2
        for k, idx in enumerate(ARP_ORDER):
            a = start + int(k * step * SAMPLE_RATE)
            b = min(a + int(step * SAMPLE_RATE), end)
            if a >= end:
                break
            st = t[a:b] - t[a]
            f = midi_hz(arp[idx] + 12)
            mix[a:b] += np.exp(-st * 9) * (0.03 * np.sign(np.sin(2 * np.pi * f * st)) + 0.05 * np.sin(2 * np.pi * f * st))
    for k in range(4, int(seconds / beat)):  # kick enters after the first bar
        a = int(k * beat * SAMPLE_RATE)
        b = min(a + int(0.25 * SAMPLE_RATE), n)
        st = t[a:b] - t[a]
        mix[a:b] += 0.35 * np.exp(-st * 18) * np.sin(2 * np.pi * (50 + 90 * np.exp(-st * 30)) * st)
    mix *= np.clip(np.minimum(t / 0.8, (seconds - t) / 1.5), 0, 1)
    peak = float(np.max(np.abs(mix))) or 1.0
    result: Signal = mix / (peak * 1.12)
    return result


def write_wav(dst: Path, seconds: float, seed: str = "", bpm: float = 112) -> None:
    mono = synth(seconds, seed, bpm)
    stereo = np.stack([mono, np.roll(mono, 200)], axis=1)
    with wave.open(str(dst), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes((stereo * 32767).astype("<i2").tobytes())


def loudnorm_args() -> list[str]:
    """ffmpeg audio filter + codec args that bring a soundtrack to TARGET_LUFS."""
    return ["-af", f"loudnorm=I={TARGET_LUFS}:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]


def video_seconds(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return float(out.strip())


def add_to_video(video: Path, dst: Path, seed: str = "", bpm: float = 112) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "track.wav"
        write_wav(wav, video_seconds(video), seed, bpm)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy"]
        subprocess.run([*cmd, *loudnorm_args(), "-shortest", "-movflags", "+faststart", str(dst)], check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("wav")
    w.add_argument("out")
    w.add_argument("seconds", type=float)
    a = sub.add_parser("add")
    a.add_argument("video")
    a.add_argument("out")
    for p in (w, a):
        p.add_argument("--seed", default="")
        p.add_argument("--bpm", type=float, default=112)
    args = parser.parse_args()
    if args.cmd == "wav":
        write_wav(Path(args.out), args.seconds, args.seed, args.bpm)
    else:
        add_to_video(Path(args.video), Path(args.out), args.seed, args.bpm)
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
