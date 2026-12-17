from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import autopost

REPO = Path("/home/me/instagram-dev")


def test_adds_lines_to_empty_crontab() -> None:
    out = autopost.merge_crontab("", REPO, calcurse=True)
    assert autopost.publish_line(REPO) in out
    assert autopost.calcurse_line(REPO) in out


def test_keeps_other_lines_and_existing_calcurse_sync() -> None:
    current = "0 3 * * * backup.sh\n*/30 * * * * cd ~/x && python3 scripts/calcurse_sync.py\n"
    out = autopost.merge_crontab(current, REPO, calcurse=True)
    assert "backup.sh" in out
    assert out.count("calcurse_sync.py") == 1


def test_replaces_stale_and_duplicate_publish_lines() -> None:
    current = "*/5 8-19 * * * /old/path/scripts/publish-cron.sh\n" + autopost.publish_line(REPO) + "\n" + autopost.publish_line(REPO) + "\n"
    out = autopost.merge_crontab(current, REPO, calcurse=False)
    assert "/old/path" not in out
    assert out.count("publish-cron.sh") == 1


def test_is_idempotent() -> None:
    once = autopost.merge_crontab("", REPO, calcurse=True)
    assert autopost.merge_crontab(once, REPO, calcurse=True) == once
