# instagram-dev

Content kit and publishing tools for [@vitorhenrique.dev](https://instagram.com/vitorhenrique.dev).

- Skill: `.claude/skills/instagram-dev-manager/SKILL.md` — run `/instagram-dev-manager <project or idea>` in Claude Code.
- Scripts: `scripts/capture.js` (screenshots / Reel frames, virtual clock), `scripts/card.js` (text slides), `scripts/code-card.js` (code slides), `scripts/reel.py` (storyboard → edited Reel), `scripts/media.py` (convert, validate), `scripts/ig.py` (Graph API, dry run by default).
- Originals: `post/`, `reel/`, `story/` — one `YYYY-MM-DD-slug/` folder each (media + `caption.md` + `post.json`), served by GitHub Pages for the API. Working files in `raw/` are git-ignored.
- Setup: `docs/meta-setup.md`.

Requirements: Node 18+ with Playwright (Chromium) and `npm install` (highlight.js), Python 3.11+ with Pillow, ffmpeg.
