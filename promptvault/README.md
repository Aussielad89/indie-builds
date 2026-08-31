# PromptVault ⚡

A niche **prompt library marketplace for indie hackers** — a real, working web app
you can run, click through, and deploy. Curated prompts across 10 indie-hacker
workflows (idea validation, landing-page copy, cold outreach, fundraising, pricing…),
plus community submissions, upvoting, and one-click **Copy & ship**.

Stack: **FastAPI + SQLite** backend, **vanilla-JS SPA** frontend (no build step).
Zero external accounts, zero paid APIs. Runs on Windows, macOS, Linux.

## Why this one
Of the five ideas in the brief, this is the only one shippable as a *full working
app with real persistence* that doesn't depend on Chrome Web Store publishing,
Linear/Jira OAuth, or a native FFmpeg/Whisper video stack (which Windows WDAC
blocks). It proves the same "content-led, shareable" growth loop the brief wants.

## Run it (local)

```bash
# 1. install (pure-Python, no native binaries)
pip install fastapi uvicorn

# 2. start
python -m uvicorn server:app --host 127.0.0.1 --port 8000

# 3. open
#    http://127.0.0.1:8000
```

First run auto-creates `promptvault.db` and seeds 20 curated prompts.
Delete that file to reset.

## What works (verified end-to-end)
- Browse all prompts as cards, grouped by category chips with live counts.
- Search box (title/body/tags), sort by **Top voted** or **Newest**.
- Expand/collapse long prompts.
- **Copy** a prompt to clipboard → increments a copy counter.
- **Upvote** → persists vote count.
- **Submit a prompt** via modal → stored as `source=community`, appears instantly.
- All state is real SQLite — survives restart.

## API reference
| Method | Path | Notes |
|--------|------|-------|
| GET | `/api/health` | liveness |
| GET | `/api/categories` | per-category counts |
| GET | `/api/categories/list` | full category list |
| GET | `/api/prompts?category=&q=&sort=top\|new` | filter/search/sort |
| GET | `/api/prompts/{id}` | single prompt (full body) |
| POST | `/api/prompts` | submit `{title, body, category, tags, author}` |
| POST | `/api/prompts/{id}/vote` | +1 vote |
| POST | `/api/prompts/{id}/copy` | +1 copy |

## Deploy
- **Fly.io / Render / Railway**: `pip install fastapi uvicorn` + start
  `uvicorn server:app --host 0.0.0.0 --port $PORT`. Add a `Procfile`/`start`
  command; mount a volume for `promptvault.db` if you want persistence across
  deploys.
- **Docker** (optional):
  ```dockerfile
  FROM python:3.11-slim
  WORKDIR /app
  COPY . .
  RUN pip install --no-cache-dir fastapi uvicorn
  EXPOSE 8000
  CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8000"]
  ```
- **Static export**: the SPA lives in `public/` and talks to the API over
  `/api/*` — you can serve it from any CDN and point it at a hosted backend.

## Project layout
```
promptvault/
├── server.py            # FastAPI app + SQLite + seed data
├── promptvault.db       # created on first run (gitignored)
├── public/
│   ├── index.html
│   ├── styles.css
│   └── app.js           # SPA: cards, filter, search, vote, copy, submit
└── README.md
```

## Next steps to make it a business
- Add auth + per-user submitted prompts / edit / delete.
- Add "copy-with-my-variables" templating (`{{PLACEHOLDERS}}` → form fields).
- RSS / "prompt of the day" for content-led growth.
- Stripe one-time tip jar or a curated paid tier.
- OG image per prompt so shared links render rich cards.
