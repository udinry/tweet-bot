# tweet-bot

Daily AI-generated geopolitical/macro Twitter thread poster. Runs twice a day (12 PM and 8 PM IST) via Windows Task Scheduler.

## What it does

1. Pulls RSS headlines from Reuters Business, Reuters World, FT, MarketWatch (past 24h)
2. Sends headlines to Claude Opus via Anthropic API with a strict ghostwriter system prompt
3. Parses the generated 3-4 tweet thread and posts as a reply chain on X via Tweepy

## Key files

| File | Role |
|---|---|
| `tweet_bot.py` | Single entry point: fetch → generate → post |
| `requirements.txt` | Python deps |
| `.env` | Secrets (gitignored) — copy from `.env.example` |
| `setup_scheduler.ps1` | Registers Windows Task Scheduler jobs (run once as admin) |

## Setup

```powershell
pip install -r requirements.txt
cp .env.example .env   # then fill in credentials
```

### X API credentials
1. Go to developer.x.com — create a project and app
2. Set app permissions to "Read and Write"
3. Generate: API Key, API Key Secret, Access Token, Access Token Secret
4. Paste into `.env`

### Schedule

```powershell
# Run once as Administrator
.\setup_scheduler.ps1
```

Posts at 12:00 PM and 8:00 PM IST daily.

## Commands

```powershell
python tweet_bot.py --dry-run   # generate + print, skip posting
python tweet_bot.py             # full run: generate + post to X
```

## Content style (enforced by system prompt)

- Hook-first: data point or contrast, never fluff
- Asymmetry Rule: one theme with a non-obvious second-order market effect
- No hype words, no emojis, no generic hashtags, clinical tone
- 3-4 tweets, each under 280 characters
