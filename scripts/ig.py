#!/usr/bin/env python3
"""Minimal Instagram Graph API client (Instagram API with Instagram Login).

  python3 scripts/ig.py whoami
  python3 scripts/ig.py publish --type image|carousel|reel|story --media URL [URL ...]
                        [--caption-file FILE] [--cover URL] [--yes]

Without --yes, `publish` is a dry run: it prints the exact requests and sends nothing.
Media must be public HTTPS URLs (this repo's GitHub Pages).

Auth: the token is never stored in this repo. Either
  - save it as a network secret for graph.facebook.com in the cloud environment
    (the proxy injects the Authorization header), or
  - export IG_ACCESS_TOKEN in the shell for local runs.
Env: IG_API_BASE (default https://graph.facebook.com/v22.0, Instagram API with Facebook Login),
     IG_USER_ID (default 17841454991636098, the @aegon.dev Instagram account).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = os.environ.get("IG_API_BASE", "https://graph.facebook.com/v22.0").rstrip("/")
USER_ID = os.environ.get("IG_USER_ID", "17841454991636098")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
POLL_INTERVAL_S = 5
POLL_TIMEOUT_S = 600


class ApiError(RuntimeError):
    pass


def request(method: str, path: str, params: dict[str, str] | None = None) -> dict[str, Any]:
    params = dict(params or {})
    url = f"{API_BASE}/{path.lstrip('/')}"
    data = None
    if method == "GET" and params:
        url += "?" + urllib.parse.urlencode(params)
    elif params:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload: dict[str, Any] = json.loads(resp.read())
            return payload
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            message = json.loads(body)["error"]["message"]
        except (ValueError, KeyError):
            message = body[:300]
        raise ApiError(f"{e.code} {method} {path}: {message}") from None


def wait_until_ready(container_id: str) -> None:
    deadline = time.monotonic() + POLL_TIMEOUT_S
    while time.monotonic() < deadline:
        status = request("GET", container_id, {"fields": "status_code,status"})
        code = status.get("status_code")
        if code == "FINISHED":
            return
        if code in {"ERROR", "EXPIRED"}:
            raise ApiError(f"container {container_id} {code}: {status.get('status')}")
        time.sleep(POLL_INTERVAL_S)
    raise ApiError(f"container {container_id} not ready after {POLL_TIMEOUT_S}s")


def media_params(kind: str, url: str, caption: str, cover: str | None, child: bool) -> dict[str, str]:
    is_video = url.lower().endswith((".mp4", ".mov"))
    params: dict[str, str] = {}
    if kind == "reel":
        params = {"media_type": "REELS", "video_url": url, "share_to_feed": "true"}
        if cover:
            params["cover_url"] = cover
    elif kind == "story":
        params = {"media_type": "STORIES", ("video_url" if is_video else "image_url"): url}
    elif is_video:
        params = {"media_type": "VIDEO", "video_url": url}
    else:
        params = {"image_url": url}
    if child:
        params["is_carousel_item"] = "true"
    elif caption and kind != "story":
        params["caption"] = caption
    return params


def build_plan(kind: str, media: list[str], caption: str, cover: str | None) -> list[tuple[str, str, dict[str, str]]]:
    if kind == "carousel":
        if not 2 <= len(media) <= 10:
            raise ApiError("carousel needs 2-10 items")
        steps = [("POST", f"{USER_ID}/media", media_params(kind, m, "", None, child=True)) for m in media]
        steps.append(("POST", f"{USER_ID}/media", {"media_type": "CAROUSEL", "children": "<child ids>", "caption": caption}))
    else:
        if len(media) != 1:
            raise ApiError(f"{kind} takes exactly one media URL")
        steps = [("POST", f"{USER_ID}/media", media_params(kind, media[0], caption, cover, child=False))]
    steps.append(("POST", f"{USER_ID}/media_publish", {"creation_id": "<container id>"}))
    return steps


def publish(kind: str, media: list[str], caption: str, cover: str | None) -> str:
    if kind == "carousel":
        children = []
        for m in media:
            child = request("POST", f"{USER_ID}/media", media_params(kind, m, "", None, child=True))["id"]
            wait_until_ready(child)
            children.append(child)
        container = request("POST", f"{USER_ID}/media", {"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption})[
            "id"
        ]
    else:
        container = request("POST", f"{USER_ID}/media", media_params(kind, media[0], caption, cover, child=False))["id"]
    wait_until_ready(container)
    return str(request("POST", f"{USER_ID}/media_publish", {"creation_id": container})["id"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("whoami")
    p = sub.add_parser("publish")
    p.add_argument("--type", choices=["image", "carousel", "reel", "story"], required=True)
    p.add_argument("--media", nargs="+", required=True)
    p.add_argument("--caption-file")
    p.add_argument("--cover")
    p.add_argument("--yes", action="store_true", help="actually publish (default is a dry run)")
    args = parser.parse_args()
    try:
        if args.cmd == "whoami":
            me = request("GET", USER_ID, {"fields": "id,username,followers_count,media_count"})
            print(json.dumps(me, indent=2))
            return 0
        caption = Path(args.caption_file).read_text(encoding="utf-8").strip() if args.caption_file else ""
        if len(caption) > 2200:
            raise ApiError(f"caption has {len(caption)} chars (max 2200)")
        if caption.count("#") > 30:
            raise ApiError("more than 30 hashtags")
        plan = build_plan(args.type, args.media, caption, args.cover)
        if not args.yes:
            print("DRY RUN — nothing sent. Re-run with --yes to publish.")
            for method, path, params in plan:
                shown = {k: (v[:60] + "…" if len(v) > 60 else v) for k, v in params.items()}
                print(f"  {method} {API_BASE}/{path} {json.dumps(shown, ensure_ascii=False)}")
            return 0
        media_id = publish(args.type, args.media, caption, args.cover)
        permalink = request("GET", media_id, {"fields": "permalink"}).get("permalink", "")
        print(json.dumps({"id": media_id, "permalink": permalink}))
        return 0
    except ApiError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
