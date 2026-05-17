import os
import re
import sys
from datetime import datetime, timezone, timedelta

import feedparser
import tweepy
import anthropic
from dotenv import load_dotenv

load_dotenv()

RSS_FEEDS = [
    "https://feeds.reuters.com/reuters/businessNews",
    "https://feeds.reuters.com/reuters/worldNews",
    "https://www.ft.com/rss/home/uk",
    "https://feeds.content.dowjones.io/public/rss/mw_realtimeheadlines",
]

SYSTEM_PROMPT = """You are an institutional-grade market analyst and ghostwriter.

Scan the provided headlines. Identify the ONE highest-leverage intersection between geopolitics and macro markets from the past 24 hours. Apply the Asymmetry Rule: the event must have a non-obvious, second-order effect on markets that the general retail public is currently misinterpreting or overlooking.

Then write a 3-4 part Twitter thread.

STRICT RULES:
- Hook first: open with a data point, an unexpected contrast, or an undeniable reality
- Short sentences. No dense paragraphs. Use bullet character (•) for lists — never emojis as bullets
- No hype words: never use "Insane", "Mind-blowing", "Shocking", "Revolutionary", "Wild", "Crazy"
- No generic hashtags
- No emojis anywhere
- No ChatGPT tropes (no "In today's world", no "It's important to note", no trailing summaries)
- Clinical, authoritative, punchy tone
- Let data tell the story

Format: output ONLY the thread. Use markers 1/, 2/, 3/, 4/ at the start of each tweet. Each tweet must be under 280 characters. No preamble, no metadata, just the thread."""


def fetch_headlines() -> str:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    headlines = []

    for url in RSS_FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:12]:
                pub = entry.get("published_parsed")
                if pub:
                    pub_dt = datetime(*pub[:6], tzinfo=timezone.utc)
                    if pub_dt < cutoff:
                        continue
                title = entry.get("title", "").strip()
                summary = entry.get("summary", "")[:200].strip()
                if title:
                    headlines.append(f"- {title}: {summary}" if summary else f"- {title}")
        except Exception as e:
            print(f"Feed error ({url}): {e}", file=sys.stderr)

    return "\n".join(headlines[:35]) if headlines else ""


def generate_thread(headlines: str) -> str:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    today = datetime.now().strftime("%B %d, %Y")

    user_msg = f"""Today is {today}. Top geopolitical and financial headlines from the past 24 hours:

{headlines if headlines else "No live headlines available — use your knowledge of current macro conditions to identify a high-leverage geopolitical-market intersection."}

Generate the thread now."""

    message = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1200,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )

    return message.content[0].text.strip()


def split_thread(thread_text: str) -> list[str]:
    parts = re.split(r"(?=\b\d+/)", thread_text.strip())
    return [p.strip() for p in parts if p.strip()]


def post_thread(tweets: list[str], dry_run: bool = False) -> None:
    if dry_run:
        print("\n[DRY RUN — not posting]\n")
        for i, t in enumerate(tweets):
            print(f"  Tweet {i + 1} ({len(t)} chars):\n  {t}\n")
        return

    client = tweepy.Client(
        consumer_key=os.environ["X_API_KEY"],
        consumer_secret=os.environ["X_API_SECRET"],
        access_token=os.environ["X_ACCESS_TOKEN"],
        access_token_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )

    prev_id = None
    for i, text in enumerate(tweets):
        if len(text) > 280:
            print(f"Warning: tweet {i + 1} is {len(text)} chars, truncating.", file=sys.stderr)
            text = text[:277] + "..."

        kwargs = {"text": text}
        if prev_id:
            kwargs["in_reply_to_tweet_id"] = prev_id

        response = client.create_tweet(**kwargs)
        prev_id = response.data["id"]
        print(f"  Posted {i + 1}/{len(tweets)}: {text[:60]}...")

    print(f"\nThread live. {len(tweets)} tweets posted.")


def main():
    dry_run = "--dry-run" in sys.argv
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"[{timestamp}] tweet_bot starting...")

    headlines = fetch_headlines()
    print(f"  Headlines fetched: {len(headlines.splitlines())}")

    thread_text = generate_thread(headlines)
    tweets = split_thread(thread_text)
    print(f"  Thread generated: {len(tweets)} tweets")

    post_thread(tweets, dry_run=dry_run)


if __name__ == "__main__":
    main()
