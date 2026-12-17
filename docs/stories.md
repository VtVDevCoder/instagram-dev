# Stories by day

Stories are posted by hand (stickers need the app). Each line points to the folder whose
`post.json` holds the sticker positions. The screen has 10 horizontal bands; bands 1, 9 and 10 stay empty.

| Day | Time (BRT) | Story | What goes in it |
|---|---|---|---|
| 2026-12-17 Thu | 12:15 | `story/2026-12-13-shop` | Share the shop Reel (bands 3-7), question "Qual seria o nicho da sua loja?" (band 2), link `/shop/?src=ig-story` "Ponha a sua marca" (band 8) |
| 2026-12-18 Fri | 18:30 | `story/2026-12-18-booking-teaser` | `background.jpg`, text "Amanhã 12h: uma agenda que serve para qualquer negócio" (band 2), countdown "Reel da agenda" to 19/12 12:00 (band 7) |
| 2026-12-19 Sat | 12:15 | `story/2026-12-18-booking` | Share the booking Reel (bands 3-7), question "Que serviço você agenda hoje por WhatsApp?" (band 2), link `/booking/?src=ig-story` "Ponha a sua marca" (band 8) |
| 2026-12-20 Sun | 18:30 | `story/2026-12-18-menu-teaser` | `background.jpg`, text "Amanhã 12h: pedido que chega pronto no WhatsApp" (band 2), countdown "Reel do cardápio" to 21/12 12:00 (band 7) |
| 2026-12-21 Mon | 12:15 | `story/2026-12-18-menu` | Share the menu Reel (bands 3-7), poll "Seu cliente pede por..." Áudio / Cardápio (band 2), link `/menu/?src=ig-story` "Ponha a sua marca" (band 8) |

Reels at 12:00 on 17, 19 and 21 are published by the owner's local cron (`autopost.py`, `scripts/publish-cron.sh`).
Keep this table in sync with `schedule.json`.
