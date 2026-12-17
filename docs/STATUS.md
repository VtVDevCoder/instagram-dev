# Status

Last update: 2026-12-11 11:30 (America/Sao_Paulo)

Phase: API token working (cloud environment `instagram-dev`, secret for graph.facebook.com). Auto-publishing needs develop in main (GitHub Pages URLs).
Quiet hours: on, 20:00–08:00 America/Sao_Paulo.

## Pending
| # | Item | Waits on | Next step |
|---|---|---|---|
| 1 | Reel `reel/2026-11-30-outcortex` | — | published 2026-12-10 13:30; ids and metrics via API (reach 76, avg watch 2.7 s of 18.4 s = 15 %) |
| 2 | Story `story/2026-11-30-outcortex`, 2026-12-10 18:30, manual | owner: post it | before posting, open the link sticker URL and check the 3D logo is still at `/` (`/outcortex/story/` returned 404 on 2026-12-10) |
| 3 | Carousel `post/2026-12-10-portfolio-redesign`, approved for 2026-12-11 12:00, manual | owner: post it | permalink; Insights 2026-12-13; compare with the 2026-12-10 Reel |
| 4 | Carousel `post/2026-11-30-outcortex` (on_hold) | 2026-12-12 Insights | rebuild per `docs/growth-plan.md`; earliest 2026-12-15 |
| 5 | Reconcile `schedule.json` 2026-11-29 → 2026-12-08 | — | done 2026-12-10 from the CSVs (Onigloo Story matched by date only; an extra Story 2026-12-01 19:54 is not in the repo) |
| 6 | Insights CSVs | — | read 2026-12-10: 4 feed pieces + 3 Stories (the "31 rows" were multi-line captions). Conclusions in `docs/growth-plan.md` |
| 6b | Retention/reach/sales plan | — | approved 2026-12-11; Claude owns retention; `scripts/insights.py` pull/report |
| 7 | Copy `docs/for-projects.md` block into other projects' `CLAUDE.md` | owner: which projects | — |
| 8 | Old handle `vitorhenrique` | — | done 2026-12-10 (`package.json`, `docs/meta-setup.md`) |
| 9 | Graph API auto-publishing | owner: "ok" per piece | token works; develop merged into main 2026-12-11 (PR #1), Pages serves the new media |
| 11 | Portfolio news (2026-12-11): `/shop/` (Sal & Linho store, orders by WhatsApp), smart menu and booking in progress, old index moved to `/story/` | — | Reel 2026-12-13 = shop as a customizable demo store (brand, niche, palette), not a client; PT-BR test; bio link `?src=instagram` (owner); menu/booking posted only once shipped |
| 12 | Publishing moved to the owner's computer (2026-12-17) | owner: run `python3 autopost.py` with the token | cloud scheduled tasks deleted; cron publishes reels 17/19/21 12:00 and reschedules anything >3 h late (stories move with it); bio link to `/shop/?src=instagram` (owner) |
| 13 | Carousel format DROPPED (2 misses) | new angle | `post/2026-11-30-outcortex` stays on_hold until it has one |
| 10 | Next ideas (theme poll Story; failing-test carousel; theme/language Reel) | — | after the metrics cycle |

## Critique: carousel `post/2026-11-30-outcortex` (2026-12-10)
- Same hook as the OutCortex Reel posted today ("the logo is a 3D object that opens as you scroll"): two days later the same people see the same idea.
- 2026-12-12 is one day after the portfolio carousel; the skill asks for ≥2 days between feed posts.
- Sale is weak: the CTA is "try the form", not an offer.
- Slides capture `/` of the live site; if the OutCortex site moves the 3D logo to `/story/`, screenshots and URLs go stale.
- Proposed angle: "A contact form that sends real email with no server" (cost argument for clients), ≤7 slides, CTA "Need a site with a working contact form? DM 'SITE'". Date: decide after the Reel's Insights on 2026-12-12; earliest 2026-12-14.

## Decisions
- 2026-12-10: quiet hours on (20:00–08:00).
- 2026-12-11: language test: PT-BR + one English caption line; review after 2 pieces. Sal & Linho is a demo store (say so in posts).
- 2026-12-11: API path = Instagram API with Facebook Login + System User token (never expires); see `docs/meta-setup.md`.
- 2026-12-10: OutCortex carousel not posted as drafted (repeats the Reel's hook, 10 slides, weak CTA); rebuilt per growth plan. Decided by Claude at the owner's request.
