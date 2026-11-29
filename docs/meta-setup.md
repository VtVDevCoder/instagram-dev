# Meta / Instagram setup (one time)

Uses **Instagram API with Instagram Login** — no Facebook Page required.

1. Instagram app → Settings → Account type → switch `@vitorhenrique.dev` to **Creator** (or Business).
2. developers.facebook.com → My Apps → **Create app** → use case "Other" → type **Business**.
3. In the app: Add product **Instagram** → "API setup with Instagram login".
4. Permissions: `instagram_business_basic`, `instagram_business_content_publish`.
5. Roles → Instagram testers: add `@vitorhenrique.dev`, then accept in Instagram (Settings → Website permissions → Apps and websites → Tester invites). Development mode is enough for your own account; no App Review needed.
6. API setup → "Generate access tokens" → add the account → **Generate token** (long-lived, 60 days).
7. Give the token to the cloud environment as a **network secret** for host `graph.instagram.com` (Claude asks with a secure form; never paste it in chat). For local runs: `export IG_ACCESS_TOKEN=...` (never commit it; `.env` is git-ignored).
8. Check: `python3 scripts/ig.py whoami`.

Renewal: long-lived tokens last 60 days and can be refreshed after 24 h:
`GET https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=TOKEN` → save the new token in the same secret.

GitHub Pages: repo Settings → Pages → Source "Deploy from a branch" → `main` / root. Media is then served at `https://vtvdevcoder.github.io/instagram-dev/...` (the API downloads media from public URLs only).
