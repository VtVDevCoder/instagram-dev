#!/usr/bin/env python3
"""One command that sets up and runs automatic Instagram publishing on this computer.

  python3 autopost.py            # set up (once) and run a publish pass now
  python3 autopost.py --dry-run  # same checks, prints what it would publish, sends nothing

What it does, every time (safe to re-run):
  1. pulls `develop`;
  2. makes sure the git-ignored .env has IG_ACCESS_TOKEN (asks for it, hidden, if missing) and that it works;
  3. installs the cron lines if missing, and replaces stale ones that point to another folder:
     scripts/publish-cron.sh every 5 minutes from 08:00 to 19:55, and the calcurse sync every 30 minutes;
  4. runs scripts/publish-cron.sh now: moves missed posts to the next free slot, publishes what is due,
     commits and pushes schedule.json;
  5. syncs calcurse and prints what is coming.
"""

from __future__ import annotations

import argparse
import getpass
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent
ENV = REPO / ".env"
PUBLISH = "scripts/publish-cron.sh"
CALCURSE = "scripts/calcurse_sync.py"
LOG = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state")) / "instagram-dev" / "publish.log"


def publish_line(repo: Path) -> str:
    return f"*/5 8-19 * * * {repo / PUBLISH}"


def calcurse_line(repo: Path) -> str:
    return f"*/30 * * * * cd {repo} && python3 {CALCURSE} >/dev/null 2>&1"


def merge_crontab(current: str, repo: Path, calcurse: bool) -> str:
    """Return the crontab with exactly one publish line (and one calcurse line) for `repo`; other lines kept."""
    keep: list[str] = []
    for line in current.splitlines():
        if PUBLISH in line and line.strip() != publish_line(repo):
            continue  # stale: another folder or another schedule
        if line in keep and (PUBLISH in line or CALCURSE in line):
            continue  # duplicate
        keep.append(line)
    if publish_line(repo) not in keep:
        keep.append(publish_line(repo))
    if calcurse and not any(CALCURSE in line for line in keep):
        keep.append(calcurse_line(repo))
    return "\n".join(keep) + "\n"


def run(*cmd: str, check: bool = True, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=REPO, text=True, capture_output=True, check=check, env=env)


def step(msg: str) -> None:
    print(f"\n== {msg}")


def fail(msg: str) -> int:
    print(f"ERROR: {msg}", file=sys.stderr)
    return 1


def read_env() -> dict[str, str]:
    values: dict[str, str] = {}
    if ENV.exists():
        for raw in ENV.read_text(encoding="utf-8").splitlines():
            key, sep, value = raw.strip().partition("=")
            if sep and not key.startswith("#"):
                values[key.strip()] = value.strip().strip("'\"")
    return values


def ensure_token() -> dict[str, str] | None:
    values = read_env()
    if not values.get("IG_ACCESS_TOKEN"):
        print("IG_ACCESS_TOKEN is missing from .env. Paste it (input is hidden; it stays on this computer).")
        token = getpass.getpass("Token: ").strip()
        if not token:
            return None
        lines = [line for line in ENV.read_text(encoding="utf-8").splitlines() if not line.startswith("IG_ACCESS_TOKEN=")] if ENV.exists() else []
        ENV.write_text("\n".join([*lines, f"IG_ACCESS_TOKEN={token}"]) + "\n", encoding="utf-8")
        ENV.chmod(0o600)
        values["IG_ACCESS_TOKEN"] = token
    env = {**os.environ, **values}
    who = run(sys.executable, "scripts/ig.py", "whoami", check=False, env=env)
    print(who.stdout.strip() or who.stderr.strip())
    return env if who.returncode == 0 else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="check everything, publish nothing")
    args = parser.parse_args()

    step("git")
    branch = run("git", "branch", "--show-current").stdout.strip()
    if branch != "develop":
        return fail(f"this clone is on '{branch}'; run: git checkout develop")
    pull = run("git", "pull", "-q", "--rebase", "--autostash", check=False)
    if pull.returncode != 0:
        return fail(f"git pull failed:\n{pull.stderr}")
    print("develop is up to date")

    step("token")
    env = ensure_token()
    if env is None:
        return fail("the token in .env does not work; generate a new one (docs/meta-setup.md) and run again")

    step("cron")
    if not shutil.which("crontab"):
        return fail("crontab not found; install cron (e.g. sudo apt install cron) and run again")
    current = run("crontab", "-l", check=False).stdout
    wanted = merge_crontab(current, REPO, calcurse=bool(shutil.which("calcurse")))
    if wanted != current:
        subprocess.run(["crontab", "-"], input=wanted, text=True, check=True)
        print("cron updated:")
    else:
        print("cron already set:")
    for line in wanted.splitlines():
        if PUBLISH in line or CALCURSE in line:
            print(f"  {line}")
    if not any(run("pgrep", "-x", name, check=False).returncode == 0 for name in ("cron", "crond")):
        print("WARNING: the cron service is not running; start it: sudo systemctl enable --now cron")

    step("publish pass" + (" (dry run)" if args.dry_run else ""))
    start = LOG.stat().st_size if LOG.exists() else 0
    run(str(REPO / PUBLISH), check=False, env={**env, "DRY_RUN": "1" if args.dry_run else "0"})
    new = LOG.read_text(encoding="utf-8")[start:].strip() if LOG.exists() else ""
    print(new or f"nothing due at {datetime.now(timezone.utc).astimezone():%H:%M}")

    if shutil.which("calcurse") and not args.dry_run:
        step("calcurse")
        sync = run(sys.executable, CALCURSE, check=False)
        print((sync.stdout or sync.stderr).strip())

    step("coming up")
    now = datetime.now(timezone.utc)
    for line in run(sys.executable, "scripts/schedule.py", "list").stdout.splitlines():
        stamp = line.split()[1]
        if datetime.fromisoformat(stamp) >= now and "on_hold" not in line:
            print(line)
    print("\nAll set: posts publish by themselves while this computer is on. Stories stay manual (docs/stories.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
