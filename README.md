# Indie Builds — 5 apps from one idea list

Five working web apps built from a single "things to build" brief. Each is a
self-contained project in its own folder (and its own git repo). All run locally
with Python; no paid APIs required for the core experience.

| # | App | Folder | What it does | Stack |
|---|-----|--------|-------------|-------|
| 3 | **PromptVault** | [`promptvault`](./promptvault) | Niche prompt-library marketplace for indie hackers (browse, search, submit, vote, copy) | FastAPI + SQLite + vanilla-JS SPA |
| 2 | **Meeting-to-Action** | [`meeting-to-action`](./meeting-to-action) | Paste a transcript → structured action items → push to Linear/Jira | FastAPI + Ollama (local LLM) + adapters |
| 5 | **Founder Vibe Check** | [`vibe-check`](./vibe-check) | Tiny choose-your-own-adventure portfolio game with a rhythm bonus + share card | Single HTML file (no build) |
| 1 | **Screenshot-to-Code** | [`screenshot-to-code`](./screenshot-to-code) | Paste component HTML → clean HTML/React/Tailwind + live preview | FastAPI + Ollama + vanilla-JS SPA |
| 4 | **Social Clip Generator** | [`social-clips`](./social-clips) | Video/transcript → N vertical shorts with burned-in captions (ffmpeg plans) | FastAPI + WSL2/hosted/draft adapters |

## Quick start (most apps)
```bash
cd <folder>
pip install fastapi uvicorn
python -m uvicorn server:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```
- **vibe-check**: just open `index.html` (or `python -m http.server` in its folder).
- **meeting-to-action / screenshot-to-code** use a local Ollama LLM:
  `ollama pull phi4-mini:3.8b` then `ollama serve`.
- **social-clips** runs ffmpeg inside WSL2 (Windows WDAC blocks native ffmpeg);
  without WSL2 it returns the exact ffmpeg command plan in draft mode.

## Notes
- Each subfolder is an independent git repo with its own `README.md`.
- Two apps (Screenshot-to-Code live generation, Social-Clips real transcode) need
  Ollama / WSL2-ffmpeg respectively — both are wired but require those runtimes,
  which weren't available in the original build session.
