# Growth plan: retention, reach and sales

Status: approved 2026-12-11. Claude owns retention: plan, measurement, format decisions and critique. The owner keeps the final "ok" on every publish.
Source: Insights export 2026-11-10..2026-12-09 (4 feed pieces, 3 Stories) + in-app screenshots.

## Diagnosis (data, not impression)
| Piece | Date (BRT) | Reach | Views | Saves | Shares | Follows |
|---|---|---|---|---|---|---|
| Reel portfolio (19.9 s) | 12-01 12:01 | 128 | 172 | 0 | 0 | 0 |
| Carousel portfolio (10 slides) | 12-03 12:00 | 17 | 52 | 0 | 0 | 0 |
| Reel Onigloo (16.6 s) | 12-05 11:00 | 10 | 17 | 0 | 0 | 0 |
| Carousel Onigloo | 12-07 18:54 | 14 | 37 | 0 | 0 | 0 |
| Stories (3) | 12-01, 12-06 | 22–43 | 36–55 | – | 0 | – |
Funnel in 30 days: 5 profile visits, 2 link taps, 0 follows, 0 DMs.

1. **Reach is the first bottleneck, not only retention.** After the first Reel (128), every piece stayed at 10–17: Instagram stopped showing them to non-followers. Retention read on 10–17 people is noise.
2. **Retention we can measure:** first Reel, 6 s average watch of 19.9 s = 30 %. The payoff (the fall into 3D) comes after most people left.
3. **Every Reel was silent** (−70 LUFS). Fixed on 2026-12-10 (`soundtrack.py`, `media.py check`).
4. **Same angle three times** ("my 3D site in three.js"). It talks to devs (#threejs) and gives a client nothing to save or send: 0 saves and 0 shares on every piece.
5. **Carousels waste slide 2.** Instagram shows slide 2 again to people who did not swipe; ours is a plain screenshot or a near copy of slide 1. 10 slides is long for a cold audience.
6. **The sale cannot be measured.** "Link in bio" leads to the portfolio, but nothing counts visits from Instagram or contact clicks.

7. **Wrong language for the audience.** Followers (API, 2026-12-11): 146 of 172 in Brazil, 108 in Greater Florianópolis (São José 77). Every caption and on-screen text is in English.
   The owner notes the followers are acquaintances, not prospects: buyers must come from non-follower reach (Reels, local hashtags, location tag). Test from 2026-12-11: PT-BR content (+1 English line for recruiters), judged after 2 pieces.
8. **Sales tracking already exists.** The portfolio loads `/assets/analytics.js` (no cookies) and reads `?src=`: the bio link should be `https://vtvdevcoder.github.io/?src=instagram`.

## Targets (by 2027-01-10, per piece unless stated)
"Viral" is an outcome of shares, not a target. The lever is the share/save rate.
| Metric | Baseline | Target |
|---|---|---|
| Reel average watch / duration | 30 % | ≥ 60 % |
| Reach per Reel | 10–128 | ≥ 300 |
| (Saves + shares) / reach | 0 % | ≥ 2 % |
| Profile visits / reach | ~2 % | ≥ 3 % |
| Keyword DMs ("SITE") | 0 | ≥ 1 per week |
| Portfolio visits from Instagram | unknown | counted (any number) |

## Changes
### Reels
- 7–10 s instead of 16–20 s: a 6 s average becomes 60–85 %.
- Payoff in the first second (show the end state, then how it happened). The text makes a promise that the last frame keeps.
- No link card at the end: the last frame loops into the first (rewatches count). CTA goes in the caption and a pinned comment.
- Hook about the viewer's problem ("Your contact form doesn't need a server"), not "my portfolio".

### Carousels
- 5–7 slides. Slide 2 is a second hook that works alone. Headline ≥ 40 px at 1080 width. Each slide ends on an open line that pulls to the next.
- Last slide: one keyword CTA ("DM me SITE"), not "link in bio" alone.

### Topics (from showcase to client value)
- 50 % client problems solved with proof from my own work ("why visitors leave a site in 3 s", "a form that emails you with no server").
- 30 % before/after cases with numbers (portfolio 36 → 4 screens, Lighthouse 100).
- 20 % build/dev process (recruiters and devs).

### Distribution
- Share every feed piece to Stories within 1 h, with a poll or slider (interaction signal).
- Reply to every comment in the first hour.
- Collab posts only with real clients who have an account.
- Change one variable per piece, keep the 12:00 slot, so results are comparable.

### Sales tracking
- Link in bio → portfolio with `?utm_source=instagram&utm_content=<slug>`.
- A visit counter on the portfolio (change in the portfolio repo; tool to decide).
- A ready reply for the "SITE" keyword DM (offer, price range or call link).

## Measurement (reports a breach by itself)
- `scripts/insights.py pull`: Graph API → each published piece's `post.json` `metrics` (Stories only while live, ≤24 h).
- `scripts/insights.py report`: prints ratios per piece and `FAIL` for any below target; exits non-zero. A format/angle with two `FAIL`s in a row is dropped (existing rule).
- Negative control: `tests/test_insights.py` — a Reel good on every target except 0 saves/shares must fail.
- Average watch time comes from the API (`ig_reels_avg_watch_time`). Completion rate and the retention curve are in-app only.

## Next pieces (one variable each)
| Date | Piece | Tests |
|---|---|---|
| 2026-12-11 12:00 | Carousel portfolio redesign (approved) | client-value angle on carousel |
| 2026-12-13 12:00 | Reel 8 s: the customizable store (`/shop/`): same store, another brand, niche and palette | short Reel, payoff first, PT-BR |
| 2026-12-15 12:00 | Carousel OutCortex rebuilt: "a contact form that emails you, no server", 6 slides | slide-2 re-hook + keyword CTA |
| daily | Story with poll/slider ("light or dark theme?") | interaction signal |
