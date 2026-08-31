# Meeting-to-Action 🎯

Paste a meeting transcript → get structured action items (owner, due, priority,
tags) → push them straight to **Linear** or **Jira** as tickets.

The extraction runs on a **real local LLM via Ollama** (phi4-mini by default) —
no OpenAI key, no cloud, nothing leaves your machine. PM integration posts for
real when you set credentials, and runs in a verified **draft** mode (returns the
exact payload it would send) when you don't.

Stack: FastAPI + vanilla-JS SPA. Zero build step.

## Prereqs
- Python 3.11+
- [Ollama](https://ollama.com) running locally with a model pulled:
  ```
  ollama pull phi4-mini:3.8b
  ollama serve   # already running if you use it elsewhere
  ```

## Run
```bash
pip install fastapi uvicorn
python -m uvicorn server:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```

## How it works
1. Paste a transcript and click **Extract**. A real Ollama call returns JSON
   action items (`parser.py`).
2. Review items; each shows assignee, due, priority badge, tags.
3. Pick a target (Linear/Jira) and **Push selected**. If credentials are set,
   it POSTs for real; otherwise it returns the draft payloads so you can verify
   the exact ticket that would be created.

## API
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | liveness + Ollama reachable |
| GET | `/api/models` | available Ollama models |
| GET | `/api/targets` | Linear/Jira config status (live/draft) |
| POST | `/api/process` | `{transcript, model}` → action items (real LLM) |
| POST | `/api/push` | `{target, items[]}` → live POST or draft payloads |

## Going live with Linear / Jira
Set env vars, then restart the server:
```bash
# Linear
export LINEAR_API_KEY=lin_api_xxx
export LINEAR_TEAM_ID=team_xxx

# Jira
export JIRA_BASE_URL=https://your-domain.atlassian.net
export JIRA_EMAIL=you@example.com
export JIRA_API_TOKEN=xxxx
export JIRA_PROJECT_KEY=PROJ
```
`/api/targets` flips from `draft` to `live` and Push performs the real call.

## Files
```
meeting-to-action/
├── server.py          # FastAPI app + endpoints
├── parser.py          # Ollama-backed transcript -> action items
├── integrations.py    # Linear + Jira adapters (live/draft)
└── public/            # SPA (index.html, styles.css, app.js)
```
