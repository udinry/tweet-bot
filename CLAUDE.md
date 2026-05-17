# tweet-bot

AI-generated geopolitical/macro Twitter thread poster. Two Claude routines post automatically at 12:00 PM and 8:00 PM IST every day via Anthropic's cloud (no local process needed).

## Architecture

Each routine runs fully in the cloud:
1. WebSearch — pulls today's top geopolitical and macro market headlines
2. Claude generates a 3-4 tweet thread (Asymmetry Rule: one non-obvious second-order effect retail is missing)
3. Bash runs inline Python (stdlib only, OAuth 1.0a) to post the reply chain to X

Credentials are embedded in the routine prompt (stored privately on Anthropic's cloud, not in this repo).

## Key files

| File | Role |
|---|---|
| `post_to_x.py` | Local test helper — post a single tweet or thread from CLI |
| `.env` | Local credentials (gitignored) — for manual testing only |
| `.env.example` | Credential template |

## Routines (managed at claude.ai/code/routines)

| Name | Schedule | ID |
|---|---|---|
| tweet-bot-noon | Daily 12:00 PM IST (06:30 UTC) | trig_01RkhW1oDvX2vZy1eTWBqU4C |
| tweet-bot-evening | Daily 8:00 PM IST (14:30 UTC) | trig_01R8f7K9zPEeeJtUoQJr6E8Q |

## Local test (manual posting)

```powershell
# Install deps (one-time)
pip install python-dotenv

# Dry test — print OAuth header without posting
python post_to_x.py "test tweet text"
```

The `post_to_x.py` helper reads credentials from `.env`. No Anthropic API key needed — content generation is handled by the Claude routine in the cloud.

## Content style (enforced by routine prompt)

- Hook first: data point or contrast, never fluff
- Asymmetry Rule: one theme with a non-obvious second-order market effect retail is missing
- No hype words, no emojis, no generic hashtags
- Clinical, authoritative, punchy — let data tell the story
- 3-4 tweets, each under 270 characters
