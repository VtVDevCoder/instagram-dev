# Meta / Instagram setup (one time)

Uses the **Instagram API with Facebook Login** (`graph.facebook.com`) and a **System User token** that never expires.

1. Instagram app → Settings → Account type → `@aegon.dev` is a **Creator** (or Business) account.
2. developers.facebook.com → app `auto-post-bot` (type Business).
3. Business settings → Users → **System users** → the app's system user → **Generate token** for `auto-post-bot` with:
   `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights` (comments/messages optional). Expiry: **Never**.
   Give the system user the `@aegon.dev` Instagram account as an asset.
4. Check the token in the Access Token Debugger (developers.facebook.com/tools/debug/accesstoken): type System User, scopes above.
5. Give the token to the cloud environment `instagram-dev` as a **network secret** for host `graph.facebook.com`
   (Claude opens a secure form; never paste it in chat or commit it). For local runs: put `IG_ACCESS_TOKEN=...` in `.env` (git-ignored).
6. Check: `python3 scripts/ig.py whoami` → `aegon.dev`.

Defaults in `scripts/ig.py`: `IG_API_BASE=https://graph.facebook.com/v22.0`, `IG_USER_ID=17841454991636098` (the Instagram account id, also in the Insights CSV export).
If a token leaks: Business settings → System users → revoke it, generate a new one and replace the secret.

GitHub Pages: repo Settings → Pages → Source "Deploy from a branch" → `main` / root. Media is then served at `https://vtvdevcoder.github.io/instagram-dev/...` (the API downloads media from public URLs only).

## Publishing from your own computer (cron)

One command, safe to re-run, from your clone on `develop`:

    python3 autopost.py            # add --dry-run to check everything and publish nothing

It pulls `develop`, asks for the token once (hidden; saved in the git-ignored `.env`) and checks it, installs or
repairs the cron lines (publish every 5 minutes from 08:00 to 19:55, calcurse sync every 30 minutes), runs a
publish pass now and prints what is coming.

Each cron run (`scripts/publish-cron.sh`) pulls `develop`, moves feed posts that are more than 3 hours late
(computer off) to the next free day at the same time, keeping 2 days between posts and moving their stories
along, publishes what is due, then commits and pushes `schedule.json`.
A failed post is retried once at the next free slot; after that it stays `failed` for you to look at.
Log: `~/.local/state/instagram-dev/publish.log`.
