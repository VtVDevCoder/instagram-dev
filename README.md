# instagram-dev

Content kit and publishing tools for [@aegon.dev](https://instagram.com/aegon.dev). Goal: engage and sell the owner's work.

- Skill: `.claude/skills/instagram-dev-manager/SKILL.md` — run `/instagram-dev-manager <project or idea>` in Claude Code.
- Scripts: `scripts/capture.js` (screenshots / Reel frames, virtual clock), `scripts/card.js` (text slides), `scripts/code-card.js` (code slides), `scripts/reel.py` (storyboard → edited Reel), `scripts/media.py` (convert, validate, incl. loudness), `scripts/soundtrack.py` (original soundtrack), `scripts/ig.py` (Graph API, dry run by default).
- Originals: `post/`, `reel/`, `story/` — one `YYYY-MM-DD-slug/` folder each (media + `caption.md` + `post.json`), served by GitHub Pages for the API. Working files in `raw/` are git-ignored.
- Setup: `docs/meta-setup.md`.
- Automatic publishing on your computer: `python3 autopost.py` (cron; reschedules missed posts). Stories by day: `docs/stories.md`.
- Other projects: `docs/for-projects.md` — how any project of the owner asks for content.

Requirements: Node 18+ with Playwright (Chromium) and `npm install` (highlight.js), Python 3.11+ with Pillow and NumPy, ffmpeg.
