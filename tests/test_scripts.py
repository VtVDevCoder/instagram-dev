from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import ig
import media


def make_image(path: Path, size: tuple[int, int], fmt: str = "JPEG") -> Path:
    Image.new("RGB", size, (20, 30, 60)).save(path, fmt)
    return path


def test_check_image_accepts_feed_jpeg(tmp_path: Path) -> None:
    report = media.check_image(make_image(tmp_path / "a.jpg", (1080, 1350)))
    assert report.errors == []


def test_check_image_rejects_png_and_bad_aspect(tmp_path: Path) -> None:
    report = media.check_image(make_image(tmp_path / "a.png", (1080, 1500), "PNG"))
    assert any("JPEG" in e for e in report.errors)
    assert any("aspect" in e for e in report.errors)


def test_jpg_fits_target_size(tmp_path: Path) -> None:
    src = make_image(tmp_path / "src.png", (900, 2000), "PNG")
    dst = tmp_path / "out.jpg"
    media.cmd_jpg(str(src), str(dst), "feed")
    with Image.open(dst) as img:
        assert img.size == (1080, 1350)
        assert img.format == "JPEG"


def test_reel_encode_passes_check(tmp_path: Path) -> None:
    frames = tmp_path / "frames"
    frames.mkdir()
    for i in range(90):
        Image.new("RGB", (540, 960), (i, 40, 90)).save(frames / f"{i:05d}.jpg")
    out = tmp_path / "reel.mp4"
    media.cmd_reel(str(frames), str(out), 30)
    assert media.check_video(out).errors == []


def test_plan_carousel_marks_children_and_caption_on_parent() -> None:
    plan = ig.build_plan("carousel", ["https://x/a.jpg", "https://x/b.jpg"], "hello", None)
    assert [p[2].get("is_carousel_item") for p in plan[:2]] == ["true", "true"]
    assert plan[2][2]["media_type"] == "CAROUSEL" and plan[2][2]["caption"] == "hello"
    assert plan[-1][1].endswith("media_publish")


def test_plan_rejects_invalid_counts() -> None:
    with pytest.raises(ig.ApiError):
        ig.build_plan("carousel", ["https://x/a.jpg"], "", None)
    with pytest.raises(ig.ApiError):
        ig.build_plan("image", ["https://x/a.jpg", "https://x/b.jpg"], "", None)


def test_story_has_no_caption_and_reel_uses_video_url() -> None:
    story = ig.media_params("story", "https://x/s.jpg", "cap", None, child=False)
    assert "caption" not in story and story["media_type"] == "STORIES"
    reel = ig.media_params("reel", "https://x/r.mp4", "cap", "https://x/c.jpg", child=False)
    assert reel["video_url"].endswith(".mp4") and reel["cover_url"].endswith(".jpg")


def test_dry_run_sends_nothing() -> None:
    out = subprocess.run(
        [sys.executable, str(ROOT / "scripts/ig.py"), "publish", "--type", "image", "--media", "https://x/a.jpg"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert out.startswith("DRY RUN")


def test_reel_with_hook_passes_check(tmp_path: Path) -> None:
    frames = tmp_path / "frames"
    frames.mkdir()
    for i in range(120):
        Image.new("RGB", (540, 960), (10, 20, i)).save(frames / f"{i:05d}.jpg")
    out = tmp_path / "reel.mp4"
    media.cmd_reel(str(frames), str(out), 30, hook="Meu portfólio vira um jogo 3D")
    assert (frames / "hook.png").exists()
    assert media.check_video(out).errors == []


def test_storyboard_beats_join_with_text(tmp_path: Path) -> None:
    import reel

    for name, color in (("a", (200, 30, 30)), ("b", (30, 30, 200))):
        frames = tmp_path / f"{name}-frames"
        frames.mkdir()
        for i in range(60):
            Image.new("RGB", (432, 768), color).save(frames / f"{i:05d}.jpg")
    beats = [
        reel.render_beat({"name": "a", "target": "#x", "seconds": 2.0, "text": "Hook text", "position": "top"}, tmp_path, 30),
        reel.render_beat({"name": "b", "target": "#x", "seconds": 2.0}, tmp_path, 30),
    ]
    out = tmp_path / "edit.mp4"
    reel.join(beats, [2.0, 2.0], 0.2, out)
    report = media.check_video(out)
    assert report.errors == []
    assert "3.8s" in report.info


def test_schedule_due_only_returns_approved_past_items() -> None:
    from datetime import datetime

    import schedule

    items = [
        {"at": "2026-12-01T12:00:00-03:00", "approved": True, "status": "scheduled"},
        {"at": "2026-12-01T12:00:00-03:00", "approved": False, "status": "scheduled"},
        {"at": "2026-12-09T12:00:00-03:00", "approved": True, "status": "scheduled"},
        {"at": "2026-11-30T12:00:00-03:00", "approved": True, "status": "published"},
    ]
    now = datetime.fromisoformat("2026-12-02T00:00:00-03:00")
    assert schedule.due(items, now) == [items[0]]


def test_schedule_media_args_use_pages_urls() -> None:
    import schedule

    args = schedule.media_args({"type": "reel", "path": "reel/2026-11-29-portfolio"})
    assert args[:2] == ["--type", "reel"]
    assert args[3] == "https://vtvdevcoder.github.io/instagram-dev/reel/2026-11-29-portfolio/reel.mp4"
    assert "--caption-file" in args


def test_soundtrack_is_deterministic_per_seed_and_varies_between_seeds() -> None:
    import numpy as np
    import soundtrack

    a = soundtrack.synth(4.0, "post-a")
    assert np.array_equal(a, soundtrack.synth(4.0, "post-a"))
    assert len(a) == 4 * soundtrack.SAMPLE_RATE
    assert float(np.max(np.abs(a))) <= 1.0
    seeds = [f"post-{i}" for i in range(12)]
    assert len({soundtrack.pick(s)[0] for s in seeds}) > 1
    assert not np.array_equal(a, soundtrack.synth(4.0, "post-b"))


def test_check_rejects_silent_video(tmp_path: Path) -> None:
    silent = tmp_path / "silent.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=30:d=4",
         "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-shortest",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(silent)],
        check=True,
    )  # fmt: skip
    report = media.check_video(silent)
    assert any("LUFS" in e for e in report.errors)


def test_soundtrack_add_fixes_silent_video(tmp_path: Path) -> None:
    import soundtrack

    silent = tmp_path / "silent.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=30:d=6",
         "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-shortest",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(silent)],
        check=True,
    )  # fmt: skip
    out = tmp_path / "with-track.mp4"
    soundtrack.add_to_video(silent, out, seed="x")
    assert media.check_video(out).errors == []


def test_publish_records_published_at(monkeypatch: pytest.MonkeyPatch) -> None:
    import schedule

    done = subprocess.CompletedProcess([], 0, stdout='{"id": "1", "permalink": "p"}\n', stderr="")
    monkeypatch.setattr(schedule.subprocess, "run", lambda *a, **k: done)
    monkeypatch.setattr(schedule, "media_args", lambda item: [])
    outcome = schedule.publish({"path": "reel/x", "type": "reel"}, really=True)
    assert outcome is not None and outcome["status"] == "published"
    assert schedule.datetime.fromisoformat(outcome["published_at"]).tzinfo is not None
