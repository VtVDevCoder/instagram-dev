# Status

Last update: 2026-12-10 12:40 (America/Sao_Paulo)

Phase: operating in kit mode (no Meta token; the owner posts by hand).
Quiet hours: on, 20:00–08:00 America/Sao_Paulo.

## Pending
| # | Item | Waits on | Next step |
|---|---|---|---|
| 1 | Reel `reel/2026-11-30-outcortex`, posted by hand 2026-12-10 ~12:30 | owner: permalink | fill `published_at`/`permalink`; Insights on 2026-12-12 → `metrics` |
| 2 | Story `story/2026-11-30-outcortex`, 2026-12-10 18:30, manual | owner: post it | before posting, open the link sticker URL and check the 3D logo is still at `/` (`/outcortex/story/` returned 404 on 2026-12-10) |
| 3 | Carousel `post/2026-12-10-portfolio-redesign`, approved for 2026-12-11 12:00, manual | owner: post it | permalink; Insights 2026-12-13; compare with the 2026-12-10 Reel |
| 4 | Carousel `post/2026-11-30-outcortex` (approved: false) | owner: decision | critique below; not on 2026-12-12 |
| 5 | Reconcile `schedule.json` items 2026-11-29 → 2026-12-08 | owner: both CSVs | set status/published_at/permalink from the CSVs |
| 6 | Full read of the Insights CSVs (posts: 31 rows) + followers + profile visits | owner: resend CSVs | conclusions by format, hour and hook |
| 7 | Copy `docs/for-projects.md` block into other projects' `CLAUDE.md` | owner: which projects | — |
| 8 | Old handle `vitorhenrique` | — | done 2026-12-10 (`package.json`, `docs/meta-setup.md`) |
| 9 | Graph API auto-publishing | token via request_credential + develop in main | later |
| 10 | Next ideas (theme poll Story; failing-test carousel; theme/language Reel) | — | after the metrics cycle |

## Critique: carousel `post/2026-11-30-outcortex` (2026-12-10)
- Same hook as the OutCortex Reel posted today ("the logo is a 3D object that opens as you scroll"): two days later the same people see the same idea.
- 2026-12-12 is one day after the portfolio carousel; the skill asks for ≥2 days between feed posts.
- Sale is weak: the CTA is "try the form", not an offer.
- Slides capture `/` of the live site; if the OutCortex site moves the 3D logo to `/story/`, screenshots and URLs go stale.
- Proposed angle: "A contact form that sends real email with no server" (cost argument for clients), ≤7 slides, CTA "Need a site with a working contact form? DM 'SITE'". Date: decide after the Reel's Insights on 2026-12-12; earliest 2026-12-14.

## Decisions
- 2026-12-10: quiet hours on (20:00–08:00).
