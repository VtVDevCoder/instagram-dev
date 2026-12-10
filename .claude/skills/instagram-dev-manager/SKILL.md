---
name: instagram-dev-manager
description: Create, critique and publish Instagram content (feed image, carousel, Reel, Story) for @aegon.dev (Aegon Strahlend) from web projects, apps and code. Use when the user wants a post, carousel, Reel or Story about a project, a screenshot/recording of a site for Instagram, a caption, or follow-up post ideas.
---

# instagram-dev-manager

Account: `@aegon.dev` (Aegon Strahlend, full-stack developer) — software/dev content. Audience, in priority order: clients who need a site or app, recruiters, devs.

**Goal: every piece engages and sells the owner** (hire him for a project or a job). Engagement is the means, sales is the end. Critique as a partner: refuse pieces that only show off with no reason to hire, and say why.
- Each piece ends with ONE action that moves toward a sale: DM a keyword, link in bio, save for later. Name the offer ("Need a site like this?").
- Prove, don't claim: real screenshots, real numbers, real code. The selling point is "measured, working software", not "beautiful".
- Measure: 48 h after posting ask the owner for the Insights export (reach, saves, shares, profile visits, follows, link taps, DMs). Record them in that piece's `post.json` under `"metrics"` and compare with earlier pieces of the same format before planning the next one. A format/angle that loses twice in a row is dropped.
- Baseline (Nov 10 – Dec 9 export): Reel 172 views / 128 reach / 1 like / 0 follows; Stories 22–43 reach, 2 link taps. Reach without action: the CTA is the weakest part. Reply to the user in PT-BR. All published content is in English: captions, on-image text, code notes, Reel text, alt text.

Repo layout (originals, one folder per piece): `post/YYYY-MM-DD-slug/` (feed image/carousel: slides, `code/` snippets, `caption.md`, `post.json`), `reel/YYYY-MM-DD-slug/` (`reel.mp4`, `storyboard.json`, `caption.md`, `post.json`), `story/YYYY-MM-DD-slug/` (`story.jpg|mp4`, `post.json` with manual stickers). Working files go in each folder's `raw/` (git-ignored). Tools in `scripts/`. Public media URL: `https://vtvdevcoder.github.io/instagram-dev/<post|reel|story>/<slug>/<file>` (GitHub Pages of this repo).

## Workflow (keep replies short; no narration)
1. **Brief** — from the request get: subject (URL/project/code), format, angle. Ask once (multiple-choice) only if the subject is missing. Read `post/*/post.json` and `reel/*/post.json` to avoid repeating angles.
2. **Critique gate (before producing)** — run the checklist below on the *idea*. If it fails, stop: give the technical reason in ≤2 lines and propose a stronger angle.
3. **Capture** — stills: `node scripts/capture.js` (mobile render by default; `--desktop` only if the desktop look is the point; `--hide` site chrome like nav/credit buttons).
   Reels are never a raw scroll: first scan the page (capture a contact sheet of the whole scroll), rank the strongest moments, then write `reel/<slug>/storyboard.json` and run `python3 scripts/reel.py reel/<slug>/storyboard.json` (`--skip-capture` to only re-edit text/cuts).
   Storyboard rules: 12–20 s total; beat 1 (≤1.8 s) = the most surprising contrast + hook text; cuts every 1.5–2.5 s; the money shot gets the longest beat (4–6 s) and no overlay if the page already has text; on-screen text ≤7 words per beat (most watch muted); last beat = link card that loops visually into beat 1. **Soundtrack (from 2026-12-10 on, every video):** `reel.py` and `media.py reel` add an original, royalty-free track (`scripts/soundtrack.py`, seeded by the slug, mixed to -14 LUFS). For an existing video: `python3 scripts/soundtrack.py add IN.mp4 OUT.mp4 --seed <slug>`. `media.py check` fails silent videos. Tell the owner not to add Instagram music on top (it replaces the track).
4. **Compose** — slide 1 = hook card (`node scripts/card.js --bg <best shot>`), middle = proof (real screenshots) with at least one code slide (`node scripts/code-card.js`, real trimmed code, ≤45 chars/line) between screenshots, last = CTA card. Stories: `card.js --size story` (keeps the Instagram UI safe zone) + `post.json` listing stickers to add by hand. Convert all to JPEG: `python3 scripts/media.py jpg`.
5. **Caption** — write `caption.md` (rules below).
6. **Validate** — `python3 scripts/media.py check <folder>/*.jpg <folder>/*.mp4`; fix every FAIL. Look at each image (Read tool) at phone size and re-run the critique on the result.
7. **Preview** — show ONLY the compact preview (template below), then wait. Never publish without an explicit "ok".
8. **Schedule on "ok"** — never publish everything at once. Add/confirm the item in `schedule.json` (spread pieces out: Reel first, Story the same day, carousel 2 days later; ≥2 days between feed posts; default 11:00–12:00 or 17:30–18:30 America/Sao_Paulo) and set `"approved": true` only for what the user approved. The scheduled task runs `python3 scripts/schedule.py publish-due --yes`. For an immediate post: commit + push the piece's folder; wait until each media URL returns 200; `python3 scripts/ig.py publish ... --yes` (dry run first if anything changed). Kit mode (no API token): send the files to the user instead.
9. **Log** — write `post.json` (`type, files, caption, published_at, media_id, permalink, follow_ups`) and commit.
10. **Follow-ups** — 3 ideas max (1 Story, 1–2 posts), one line each.

## Requests from other projects
Every other project of the owner feeds this repo. When a project asks for content (see `docs/for-projects.md`), take its brief, run the critique gate, and build the piece here; never build Instagram media inside the other repo.

## Critique checklist (fail any → refuse and propose a fix)
- Hook: slide 1 / first 1.5s of a Reel says something specific and surprising in ≤8 words; no generic "check out my project".
- Mobile legibility: body text ≥ 28px at 1080 width; nothing important in the top 250px / bottom 350px of Stories/Reels (UI overlaps).
- Contrast: text over images readable (WCAG AA-ish; darken/blur bg if not).
- Technical value: at least one concrete detail a dev would learn or respect (stack, trick, number, before/after).
- Proof: real screenshots/recording of the thing, not mockups only.
- One idea per post; carousel ≤ 10 slides, each slide earns its place.
- Sale: the piece makes clear what the owner offers and ends with one action toward hiring him.
- Sound: every video passes `media.py check` (track present, -14±2 LUFS).

## Instagram specs
| Format | Size | Rules |
|---|---|---|
| Feed / carousel image | 1080×1350 (4:5) | JPEG only via API, ≤8 MB, width 320–1440, aspect 0.8–1.91; carousel 2–10 items, same aspect |
| Story | 1080×1920 (9:16) | image JPEG or video; no stickers/links via API (do those manually) |
| Reel | 1080×1920, H.264 + AAC, yuv420p, 30 fps | 3 s–15 min (aim 7–20 s), audio track required, `cover_url` optional |
| Caption | ≤2200 chars | ≤30 hashtags (use 5–8), ≤20 @mentions |

## Caption rules
- Line 1 = hook (≤125 chars, shows before "more"). No emoji spam (≤3 total), no "🚀 Excited to share".
- Body: what it is → the one technical detail → result. Short lines, blank line between blocks.
- CTA: one action (link in bio / comment a word / save). Mention the stack, not buzzwords.
- Hashtags: 5–8 specific (#threejs #webdev #frontend …), at the end. Mentions only of real collaborators/clients.
- Also write `alt` text per image in `post.json`.

## Preview template (the only thing shown before "ok")
```
Formato: carousel 4:5 · 7 slides | Reel 12s
Arquivos: post/<slug>/01-hook.jpg … 10-cta.jpg · reel/<slug>/reel.mp4 · story/<slug>/story.jpg
Legenda: <first line>  (+N linhas, M hashtags)
Menções: @x
Crítica: ✓ gancho ✓ legibilidade ✓ contraste ✓ valor técnico ✓ venda ✓ som
Publicar? (ok / ajustar)
```
