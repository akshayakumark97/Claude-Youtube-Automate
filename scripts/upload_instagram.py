"""Publish a finished vertical video as an Instagram Reel.

Uses the Instagram API with Instagram Login (graph.instagram.com) and its
Content Publishing flow:

  1. create a REELS media container (upload_type=resumable)
  2. upload the local MP4 bytes to rupload.facebook.com
  3. poll the container until status_code == FINISHED
  4. media_publish -> the Reel goes PUBLIC immediately (Instagram has no
     private/draft state through the API)

The token lives in credentials/instagram_token.json, written only by
`--login` (which prompts for it without echo). This script never prints it.

Usage:
  python3 scripts/upload_instagram.py --login            # one-time, in a real terminal
  python3 scripts/upload_instagram.py --whoami           # check which account the token is for
  python3 scripts/upload_instagram.py --refresh-token    # extend the 60-day token
  python3 scripts/upload_instagram.py --file output/X.mp4 --caption-file output/X.instagram.txt --dry-run
  python3 scripts/upload_instagram.py --file output/X.mp4 --caption-file output/X.instagram.txt
"""

import argparse
import datetime
import getpass
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_VERSION = "v21.0"
GRAPH = f"https://graph.instagram.com/{API_VERSION}"
RUPLOAD = f"https://rupload.facebook.com/ig-api-upload/{API_VERSION}"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_FILE = os.path.join(BASE_DIR, "credentials", "instagram_token.json")

# The channel account. The user's personal account must never be posted to;
# publishing aborts unless the token's account matches this handle.
DEFAULT_ACCOUNT = "wonderframe.animation"

CAPTION_MAX = 2200
HASHTAG_MAX = 30
POLL_INTERVAL = 10
POLL_TIMEOUT = 15 * 60


class ApiError(RuntimeError):
    pass


def _redact(text, token):
    return text.replace(token, "***") if token else text


def _request(method, url, token, params=None, data=None, headers=None, timeout=120):
    """Call the API. The token travels in a header, never in a URL or a log."""
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    hdrs = {"Authorization": f"Bearer {token}"}
    if headers:
        hdrs.update(headers)
    body = data
    if isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode()
        hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
    req = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        try:
            err = json.loads(detail).get("error", {})
            detail = f"{err.get('type', '')} code={err.get('code')} " \
                     f"subcode={err.get('error_subcode')}: {err.get('message', detail)}"
        except (ValueError, AttributeError):
            pass
        raise ApiError(f"HTTP {e.code} on {method} {url.split('?')[0]}: "
                       f"{_redact(detail, token)}") from None
    except urllib.error.URLError as e:
        raise ApiError(f"network error on {method} {url.split('?')[0]}: {e.reason}") from None


# --- token storage -----------------------------------------------------------

def load_token():
    if not os.path.exists(TOKEN_FILE):
        sys.exit("No Instagram token. Run this once in your own terminal:\n"
                 "  .venv/bin/python3 scripts/upload_instagram.py --login")
    with open(TOKEN_FILE) as f:
        data = json.load(f)
    if not data.get("access_token") or not data.get("user_id"):
        sys.exit(f"{TOKEN_FILE} is incomplete; run --login again.")
    return data


def save_token(data):
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=2)


def whoami(token):
    me = _request("GET", f"{GRAPH}/me", token,
                  params={"fields": "user_id,username,account_type"})
    if not me.get("user_id"):
        raise ApiError("token did not return a user_id")
    return me


def expiry_note(data):
    exp = data.get("expires_at")
    if not exp:
        return "expiry unknown"
    left = datetime.datetime.fromtimestamp(exp) - datetime.datetime.now()
    return f"expires in {left.days} days ({datetime.datetime.fromtimestamp(exp):%Y-%m-%d})"


def cmd_login():
    if not sys.stdin.isatty():
        sys.exit("--login must be run in an interactive terminal (it prompts for the token).")
    print("Paste the access token from the Meta app dashboard "
          "(input is hidden), then press Enter.")
    token = getpass.getpass("Token: ").strip()
    if not token:
        sys.exit("No token entered.")
    me = whoami(token)
    data = {
        "access_token": token,
        "user_id": str(me["user_id"]),
        "username": me.get("username", ""),
        "account_type": me.get("account_type", ""),
        # Dashboard-generated Instagram Login tokens are long-lived (~60 days).
        "expires_at": int(time.time()) + 60 * 86400,
        "saved_at": int(time.time()),
    }
    save_token(data)
    print(f"Saved token for @{data['username']} ({data['account_type']}), "
          f"{expiry_note(data)}.")
    if data["username"] != DEFAULT_ACCOUNT:
        print(f"WARNING: this is not @{DEFAULT_ACCOUNT}. Publishing will refuse "
              f"unless --account matches.")


def cmd_refresh():
    data = load_token()
    resp = _request("GET", "https://graph.instagram.com/refresh_access_token",
                    data["access_token"],
                    # This endpoint reads the token from the query string;
                    # _request strips the query from any error it reports.
                    params={"grant_type": "ig_refresh_token",
                            "access_token": data["access_token"]})
    if not resp.get("access_token"):
        raise ApiError("refresh returned no token")
    data["access_token"] = resp["access_token"]
    data["expires_at"] = int(time.time()) + int(resp.get("expires_in", 60 * 86400))
    save_token(data)
    print(f"Token refreshed for @{data.get('username')}, {expiry_note(data)}.")


# --- publishing --------------------------------------------------------------

def read_caption(args):
    if args.caption_file:
        with open(args.caption_file, encoding="utf-8") as f:
            caption = f.read().strip()
    else:
        caption = (args.caption or "").strip()
    if not caption:
        sys.exit("A caption is required (--caption or --caption-file).")
    if len(caption) > CAPTION_MAX:
        sys.exit(f"Caption is {len(caption)} chars; Instagram allows {CAPTION_MAX}.")
    tags = sum(1 for w in caption.split() if w.startswith("#"))
    if tags > HASHTAG_MAX:
        sys.exit(f"Caption has {tags} hashtags; Instagram allows {HASHTAG_MAX}.")
    return caption


def publish_reel(data, path, caption, share_to_feed, thumb_offset_ms, cover_url):
    token, uid = data["access_token"], data["user_id"]
    size = os.path.getsize(path)

    params = {
        "media_type": "REELS",
        "upload_type": "resumable",
        "caption": caption,
        "share_to_feed": "true" if share_to_feed else "false",
    }
    if cover_url:
        params["cover_url"] = cover_url
    elif thumb_offset_ms is not None:
        params["thumb_offset"] = str(thumb_offset_ms)

    print("Creating Reel container...")
    container = _request("POST", f"{GRAPH}/{uid}/media", token, data=params)
    cid = container.get("id")
    if not cid:
        raise ApiError(f"container creation returned no id: {container}")
    upload_uri = container.get("uri") or f"{RUPLOAD}/{cid}"

    print(f"Uploading {size / 1e6:.1f} MB...")
    with open(path, "rb") as f:
        blob = f.read()
    up = _request("POST", upload_uri, token, data=blob, timeout=1800, headers={
        "Authorization": f"OAuth {token}",
        "offset": "0",
        "file_size": str(size),
        "Content-Type": "application/octet-stream",
    })
    if up.get("success") is False:
        raise ApiError(f"upload rejected: {up}")

    print("Waiting for Instagram to process the video...")
    deadline = time.time() + POLL_TIMEOUT
    while True:
        st = _request("GET", f"{GRAPH}/{cid}", token,
                      params={"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise ApiError(f"processing failed: {code} {st.get('status', '')}")
        if time.time() > deadline:
            raise ApiError(f"processing still {code} after {POLL_TIMEOUT // 60} min; "
                           f"container {cid} was not published")
        print(f"  status: {code}")
        time.sleep(POLL_INTERVAL)

    print("Publishing...")
    pub = _request("POST", f"{GRAPH}/{uid}/media_publish", token,
                   data={"creation_id": cid})
    media_id = pub.get("id")
    if not media_id:
        raise ApiError(f"publish returned no media id: {pub}")
    try:
        link = _request("GET", f"{GRAPH}/{media_id}", token,
                        params={"fields": "permalink"}).get("permalink")
    except ApiError:
        link = None
    return media_id, link


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--login", action="store_true",
                   help="prompt for a token (hidden), verify it, save it")
    p.add_argument("--whoami", action="store_true",
                   help="show which account the saved token belongs to")
    p.add_argument("--refresh-token", action="store_true",
                   help="extend the saved long-lived token by ~60 days")
    p.add_argument("--file", help="vertical MP4 to publish")
    p.add_argument("--caption", help="caption text")
    p.add_argument("--caption-file", help="read the caption from this file "
                   "(e.g. output/<stem>.instagram.txt)")
    p.add_argument("--account", default=DEFAULT_ACCOUNT,
                   help=f"username the token must belong to (default {DEFAULT_ACCOUNT})")
    p.add_argument("--no-feed", action="store_true",
                   help="Reels tab only; don't also show it in the profile grid")
    p.add_argument("--thumb-offset-ms", type=int,
                   help="cover frame, in ms from the start")
    p.add_argument("--cover-url",
                   help="public https URL of a cover image (overrides --thumb-offset-ms)")
    p.add_argument("--dry-run", action="store_true",
                   help="check token, account, file and caption; publish nothing")
    args = p.parse_args()

    try:
        if args.login:
            return cmd_login()
        if args.refresh_token:
            return cmd_refresh()

        data = load_token()
        if args.whoami:
            me = whoami(data["access_token"])
            print(f"@{me.get('username')} ({me.get('account_type')}), "
                  f"user_id {me.get('user_id')}, {expiry_note(data)}")
            return

        if not args.file:
            p.error("--file is required to publish")
        if not os.path.isfile(args.file):
            sys.exit(f"No such file: {args.file}")
        caption = read_caption(args)

        me = whoami(data["access_token"])
        if me.get("username") != args.account:
            sys.exit(f"Token belongs to @{me.get('username')}, not @{args.account}. "
                     f"Refusing to publish.")
        exp = data.get("expires_at")
        if exp and exp - time.time() < 7 * 86400:
            print(f"Note: token {expiry_note(data)}; run --refresh-token soon.")

        print(f"Account : @{me['username']} ({me.get('account_type')})")
        print(f"File    : {args.file} ({os.path.getsize(args.file) / 1e6:.1f} MB)")
        print(f"Caption : {len(caption)} chars, first line: {caption.splitlines()[0]}")
        if args.dry_run:
            print("Dry run: nothing published.")
            return

        media_id, link = publish_reel(
            data, args.file, caption,
            share_to_feed=not args.no_feed,
            thumb_offset_ms=args.thumb_offset_ms,
            cover_url=args.cover_url,
        )
        print(f"Published Reel (public). media_id={media_id}")
        if link:
            print(link)
    except ApiError as e:
        sys.exit(f"Instagram API error: {e}")


if __name__ == "__main__":
    main()
