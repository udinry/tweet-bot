#!/usr/bin/env python3
"""
Post a tweet (or a thread) to X via API v2 with OAuth 1.0a.
Uses only Python stdlib — no pip required.

Usage:
  # Single tweet
  python post_to_x.py "tweet text"

  # Thread — pipe newline-separated tweets
  printf "1/ First\n2/ Second\n3/ Third" | python post_to_x.py --thread

Credentials read from env: X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET
"""
import base64, hashlib, hmac, json, os, secrets, sys, time, urllib.parse, urllib.request


def _oauth_header(method: str, url: str) -> str:
    ck  = os.environ["X_API_KEY"]
    cs  = os.environ["X_API_SECRET"]
    at  = os.environ["X_ACCESS_TOKEN"]
    ats = os.environ["X_ACCESS_TOKEN_SECRET"]

    p = {
        "oauth_consumer_key":     ck,
        "oauth_nonce":            secrets.token_hex(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp":        str(int(time.time())),
        "oauth_token":            at,
        "oauth_version":          "1.0",
    }

    q = urllib.parse.quote
    param_str = "&".join(f"{q(k,'')}={q(v,'')}" for k, v in sorted(p.items()))
    base_str  = f"{method}&{q(url,'')}&{q(param_str,'')}"
    sign_key  = f"{q(cs,'')}&{q(ats,'')}"

    sig = base64.b64encode(
        hmac.new(sign_key.encode(), base_str.encode(), hashlib.sha1).digest()
    ).decode()

    p["oauth_signature"] = sig
    return "OAuth " + ", ".join(f'{k}="{q(v,"")}"' for k, v in sorted(p.items()))


def post_tweet(text: str, reply_to: str | None = None) -> str:
    url  = "https://api.twitter.com/2/tweets"
    body: dict = {"text": text}
    if reply_to:
        body["reply"] = {"in_reply_to_tweet_id": reply_to}

    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={
            "Authorization": _oauth_header("POST", url),
            "Content-Type":  "application/json",
        },
        method="POST",
    )

    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())["data"]["id"]


def post_thread(tweets: list[str]) -> None:
    prev_id = None
    for i, text in enumerate(tweets):
        if len(text) > 280:
            text = text[:277] + "..."
        prev_id = post_tweet(text, reply_to=prev_id)
        print(f"  {i + 1}/{len(tweets)} posted (id {prev_id}): {text[:55]}...")


if __name__ == "__main__":
    if "--thread" in sys.argv:
        lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
        post_thread(lines)
    elif len(sys.argv) >= 2:
        tweet_id = post_tweet(sys.argv[1], reply_to=sys.argv[2] if len(sys.argv) > 2 else None)
        print(tweet_id)
    else:
        print(__doc__)
        sys.exit(1)
