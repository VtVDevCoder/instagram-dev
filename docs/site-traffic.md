# Site traffic from Instagram

Source: the portfolio's visit sheet (`assets/analytics.js` → Apps Script), exported by the owner. The sheet is not
reachable from the cloud session (script.google.com is blocked): ask the owner for a CSV/TSV export.
Exclude every src starting with `teste` (e.g. `teste-claude`, `teste-dono`), `internal`, `/tests/fixtures/` paths and the owner's own visits.

## 2026-12-18 read (sheet up to 2026-12-18 10:26)
Shop Reel published 2026-12-17 12:01; bio link `/shop/?src=instagram`; story link `/shop/?src=ig-story` posted ~12:40.

| Time (BRT) | src | Landing | Seconds | Went deeper / clicked |
|---|---|---|---|---|
| 12:17 | instagram | /shop/ (3 views in 2 s, one visitor) | 6, 16 | no |
| 12:21 | instagram | / + /shop/ + /story/ (same minute) | 65 on /shop/ | no |
| 12:22 | facebook | /shop/ | 16 | no |
| 12:27 | instagram | /shop/ (2 views) | 3, 2 | no |
| 12:40 | instagram-story | /shop/ | – | no |

- About 4-5 visits from Instagram for 24 reached accounts; the owner says these were probably his own checks, so real visits from the shop Reel ≈ 0.
- 0 visits went past the landing page, 0 "Ver com a minha marca" (niche) events, 0 WhatsApp clicks, 0 keyword DMs.
- Conclusion: the link gets taps, the shop landing does not turn them into a try or a contact. The CTA that asks for
  a DM keyword stays the main path; the link is secondary.

## Data-quality problems (portfolio side, reported to "Portfólio · Orquestradora")
- Untagged test traffic: `src=whatsapp-condominio` views inside `teste-claude` bursts (2026-12-17 ~09:10);
  `/tests/fixtures/shop/...` views as `direct` (2026-12-16); repeated `internal` depth-1 views of `/negocios/` (2026-12-18).
- One visitor can log 2-3 `view` events within 2 s (in-app browser reloads): count visits as bursts, not rows.

## Reset (2026-12-18)
The owner clears the sheet before the booking Reel (2026-12-19 12:00) so Instagram measurement starts clean:
backup download first, data rows deleted, header row kept as is. From then on the owner does not tap his own
bio/story links (or tells Claude the time when he does).

## Counter changes requested (2026-12-18, conversation "Portfólio · Contador de visitas")
Any `teste*` src is test; a reload does not count again; a random per-browser `visitor` ID in localStorage
(MAC is unreadable from a browser and the Apps Script gets no IP, and an IP is shared on one Wi-Fi);
opening a `?src=teste-…` link marks that browser as test for later visits. One person on two browsers
(Instagram in-app vs Chrome) still counts as two visitors.
Added the same day: the test flag is permanent per browser (survives sessions; only clearing site data resets it) and
wins over any later link; person links `?p=<name>` store a `person` label per browser (own column, separate from
`src`), always with the `visitor` ID so same-name people or one person on two devices stay apart.

## Dashboard (2026-12-18)
The sheet's Apps Script builds a `dashboard` tab (hourly refresh, menu "Dashboard → Atualizar agora"): KPIs, last 30 days,
overlays (today vs yesterday by hour, this vs last month by day, this vs last year by month), weekdays, hours,
sources, a 30-day funnel (visit → 2nd page → demo tried → contact click) and top pages. Real traffic only.
Read the funnel first: it is the sales signal. Hour/weekday charts mean little until there are dozens of real visitors.
