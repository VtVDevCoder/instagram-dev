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
| 12 | Visit counter 2.11.0 live 2026-12-18 (visitor H, person I, teste* = test, test device flag, reload dedupe); links in the portfolio's `docs/links.md` | owner | open `?src=teste-dono` once per browser (Chrome, Instagram in-app, Firefox) and check the row in the sheet has `visitor` filled; paste the deployed Code.gs (dashboard) into "Portfólio · Contador de visitas" |
| 10 | Copy `docs/for-projects.md` block into other projects' `CLAUDE.md` | owner: which projects | — |
| 11 | Next ideas (theme poll Story; failing-test carousel; theme/language Reel) | — | after the metrics cycle |

## Analysis: shop Reel vs earlier Reels (2026-12-18, 24 h after posting)
| Reel | Length | Reach | Views/reach | Avg watch | Watch % | Saves+shares |
|---|---|---|---|---|---|---|
| portfolio 12-01 | 19.9 s | 129 | 1.35 | 6.6 s | 33 % | 0 |
| onigloo 12-05 | 16.6 s | 12 | 2.17 | 6.4 s | 39 % | 0 |
| outcortex 12-10 | 18.4 s | 82 | 1.29 | 3.3 s | 18 % | 0 |
| shop 12-17 | 7.4 s | 24 | 1.75 | 5.6 s | 76 % | 0 |
- Retention is solved by length: first piece over the 60 % target; people rewatch (loop works).
- Reach is now the only bottleneck: 24, with 0 saves/shares. Followers (acquaintances) see it first, nobody interacts, so Instagram does not push it to non-followers. Reach n is too small to judge the language test.
- `report` fires DROP reel (2 misses in a row, both on reach). Booking and menu Reels repeat the same angle ("Uma X. Qualquer Y."): change the hook to the viewer's problem before 19/12, and add a share prompt.
- Proposed to the owner: problem-first hook on the booking Reel; small paid boost (local business owners) to test whether the content sells when shown to non-followers.

## Analysis: booking Reel (2026-12-20, 24 h)
Reach 8, views 13, avg watch 7.0 s of 7.4 s (95 %), 1 like, 0 saves/shares. Reach per Reel: 129 → 12 → 82 → 26 → 8.
Retention is no longer the problem (76 % and 95 % on the short Reels); Instagram is not distributing the account,
not even to its 172 followers. Every format fails on reach, so this is the account, not the format.
- Decision: menu Reel moved to 2026-12-23 12:00 (hook "Ainda anota pedido por áudio?" + share prompt) while the owner
  checks Account Status (recommendation eligibility). If something is restricted, fix that before posting more.
- Account level (API, 2026-12-20): 28 days reach 243 (189 non-followers, 54 followers); last 7 days reach 30,
  views 123, profile visits 13, accounts engaged 2, website taps 0; followers 170 (was 172). The account did reach
  non-followers earlier (portfolio and OutCortex Reels); in the last week the test pool shrank with no interaction.
- Lever with no budget: interaction in the first hour from real local business owners (owner sends the Reel to
  5-10 of them on WhatsApp asking for an opinion) and the owner commenting on local business accounts; API cannot
  comment on others' posts or add trending audio.
- Bug fixed: the cron records ids only in schedule.json; `insights.py pull` now backfills post.json first.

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
- 2026-12-18: no paid boost for now (no budget); 0 keyword DMs from the shop Reel. Booking Reel hook changed to "Ainda marca horário por áudio?" + share prompt in caption; merged to main (PR #4), Pages serves the new file, dry-run ok; cron posts it 2026-12-19 12:00.
- 2026-12-18: the owner delegated Instagram decisions to Claude ("you decide whether to create, publish, change the date; I don't post like you"). Claude now approves and schedules pieces itself and informs the owner; this replaces the "explicit ok" rule. Stories are still posted by the owner by hand.
- 2026-12-18: site visits from the shop Reel: ~4-5 visits, 0 went deeper, 0 contact clicks (`docs/site-traffic.md`).
- 2026-12-17: bio keeps a single link (shop); GitHub removed.
- 2026-12-18: calcurse view cleaned (`scripts/calcurse_sync.py`): hides `on_hold` and `discarded` items and items older than 14 days;
  `status: published|posted` counts as posted, time taken from `post.json` when schedule.json lacks it; daily `[metrics]` line removed
  (insights pulled by hand). The sync never writes schedule.json (a local change would block cron's `git pull --ff-only`).
- 2026-12-18: root cause fixed: `schedule.py publish` now records `published_at`. Manual stories posted by the owner get `status: posted`
  (portfolio-redesign 11/12 and shop 17/12 confirmed). Owner's calendar had no untagged leftovers or duplicates; nothing personal removed.
- 2026-12-18: `schedule_to_calcurse.py` (old exporter, still on main's root) goes away with the next develop → main release.
