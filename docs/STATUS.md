# Status

Last update: 2026-12-18 11:40 (America/Sao_Paulo)

Phase: automatic publishing runs on the owner's computer. `python3 autopost.py` (installed 2026-12-17) set up cron:
`scripts/publish-cron.sh` every 5 min 08:00-19:55 publishes due reels from `schedule.json`, reschedules posts >3 h late,
commits and pushes `develop`. No Claude scheduled task publishes anymore. Stories stay manual (`docs/stories.md`).
Quiet hours: on, 20:00–08:00 America/Sao_Paulo.

## Where things are
- Access: Instagram API with Facebook Login, System User token (never expires) of app `auto-post-bot`; IG user 17841454991636098.
  Token lives in the owner's local `.env` (clone `~/Documents/repos/private/instagram_dev`) and as a cloud network secret for
  graph.facebook.com (environment `instagram-dev`). Never in the repo or the chat.
- Owner's calcurse is synced from a second clone (`~/Documents/repos/public/instagram-dev`, cron every 30 min, pulls develop).
- Metrics: `scripts/insights.py pull` then `report` (targets: reach ≥300, (saves+shares)/reach ≥2 %, Reel watch ≥60 %).
- Plan: `docs/growth-plan.md` (approved 2026-12-11; Claude owns retention). Bio (2026-12-17): only link = `/shop/?src=instagram`.

## Pending
| # | Item | Waits on | Next step |
|---|---|---|---|
| 1 | Reel `reel/2026-12-13-shop`, published 2026-12-17 12:01 via API (media 18091182620705948, https://www.instagram.com/reel/DhDc3ONsTZb/) | 24-48 h | pull insights 2026-12-18/19; compare with OutCortex Reel (15 % watch); pinned comment posted and pinned by owner |
| 2 | Calendar cleanup (calcurse) | owner | after the next cron sync (:00/:30) open calcurse and confirm: no on_hold/discarded/metrics lines, shop Reel and both past stories "postado" |
| 3 | Reels booking 2026-12-19 12:00 and menu 2026-12-21 12:00 (approved, scheduled) | owner's cron | teaser stories 18/12 and 20/12 18:30 and share stories 12:15, all manual (`docs/stories.md`) |
| 5 | Language test (PT-BR + 1 EN line) | shop + booking Reels | review after the booking Reel's insights |
| 6 | Bio text and profile name in Portuguese | owner | proposed 2026-12-17: bio "Faço sites, lojas e agendas online para negócios de São José e Floripa. / O pedido ou o horário cai direto no seu WhatsApp. / 👇 Teste com a sua marca"; name "Aegon \| Sites e apps para negócios" |
| 7 | Carousel format DROPPED (2 misses in a row) | new angle | `post/2026-11-30-outcortex` stays on_hold |
| 8 | Bio link to `/negocios/?src=instagram` (sales page) | after the shop week | propose to owner |
| 9 | Daily insights scheduled task `trig_01LxSrkrV9XBwn6hKjVp2qyU` cannot push (fresh session) | owner | add the repo to its sources in the routines UI, or delete it and pull insights by hand |
| 10 | Copy `docs/for-projects.md` block into other projects' `CLAUDE.md` | owner: which projects | — |
| 11 | Next ideas (theme poll Story; failing-test carousel; theme/language Reel) | — | after the metrics cycle |

## Critique: carousel `post/2026-11-30-outcortex` (2026-12-10)
- Same hook as the OutCortex Reel posted today ("the logo is a 3D object that opens as you scroll"): two days later the same people see the same idea.
- 2026-12-12 is one day after the portfolio carousel; the skill asks for ≥2 days between feed posts.
- Sale is weak: the CTA is "try the form", not an offer.
- Slides capture `/` of the live site; if the OutCortex site moves the 3D logo to `/story/`, screenshots and URLs go stale.
- Proposed angle: "A contact form that sends real email with no server" (cost argument for clients), ≤7 slides, CTA "Need a site with a working contact form? DM 'SITE'". Date: decide after the Reel's Insights on 2026-12-12; earliest 2026-12-14.

## Decisions
- 2026-12-10: quiet hours on (20:00–08:00); set by Claude, confirmed by the owner 2026-12-17.
- 2026-12-11: language test: PT-BR + one English caption line; review after 2 pieces. Sal & Linho is a demo store (say so in posts).
- 2026-12-11: API path = Instagram API with Facebook Login + System User token (never expires); see `docs/meta-setup.md`.
- 2026-12-10: OutCortex carousel not posted as drafted (repeats the Reel's hook, 10 slides, weak CTA); rebuilt per growth plan. Decided by Claude at the owner's request.
- 2026-12-17: publishing moved to the owner's computer (`autopost.py` + cron); cloud scheduled tasks deleted. Missed posts move to the next free day, keeping 2 days between feed posts.
- 2026-12-17: booking and menu Reels approved for 19/12 and 21/12 12:00, with countdown teaser stories the evening before.
- 2026-12-17: owner confirmed the private clone pushes without a password (`GIT_TERMINAL_PROMPT=0 git push --dry-run` passed).
- 2026-12-17: bio keeps a single link (shop); GitHub removed.
- 2026-12-18: calcurse view cleaned (`scripts/calcurse_sync.py`): hides `on_hold` and `discarded` items and items older than 14 days;
  `status: published|posted` counts as posted, time taken from `post.json` when schedule.json lacks it; daily `[metrics]` line removed
  (insights pulled by hand). The sync never writes schedule.json (a local change would block cron's `git pull --ff-only`).
- 2026-12-18: root cause fixed: `schedule.py publish` now records `published_at`. Manual stories posted by the owner get `status: posted`
  (portfolio-redesign 11/12 and shop 17/12 confirmed). Owner's calendar had no untagged leftovers or duplicates; nothing personal removed.
- 2026-12-18: `schedule_to_calcurse.py` (old exporter, still on main's root) goes away with the next develop → main release.
