# instagram-dev

Content kit and publishing tools for [@vitorhenrique.dev](https://instagram.com/vitorhenrique.dev).

- Skill: `.claude/skills/instagram-dev-manager/SKILL.md` — run `/instagram-dev-manager <project or idea>` in Claude Code.
- Scripts: `scripts/capture.js` (screenshots / Reel frames), `scripts/card.js` (text slides), `scripts/media.py` (convert, validate, encode Reels), `scripts/ig.py` (Graph API, dry run by default).
- Posts: `posts/YYYY-MM-DD-slug/` (media + `caption.md` + `post.json`), served by GitHub Pages for the API.
- Setup: `docs/meta-setup.md`.

Requirements: Node 18+ with Playwright (Chromium), Python 3.11+ with Pillow, ffmpeg.
