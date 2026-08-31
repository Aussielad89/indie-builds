# Indie Builds 🚀

> Five working web apps, built from a single one-line brief —
> *"here are 5 things to build."* Each is a self-contained, runnable project.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Apps](https://img.shields.io/badge/apps-5-blue.svg)](./promptvault)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org)
[![Stack: FastAPI](https://img.shields.io/badge/stack-FastAPI%20%2B%20SQLite-009688.svg)](https://fastapi.tiangolo.com)
[![Local LLM: Ollama](https://img.shields.io/badge/LLM-Ollama%20(local)-orange.svg)](https://ollama.com)
[![Last updated](https://img.shields.io/badge/updated-Aug%202026-2ea043.svg)](./)

A compact portfolio of small, *shippable* tools — each one chosen to be
content-led and shareable, the way the original brief asked for. No paid APIs
required for the core experience: the AI steps run on a **local Ollama model**,
and integrations degrade gracefully to a verified "draft" mode when no
credentials are present.

---

## 📦 The apps

| # | App | Folder | What it does | Stack |
|---|-----|--------|-------------|-------|
| 3 | **PromptVault** | [`promptvault`](./promptvault) | A niche **prompt-library marketplace for indie hackers** — browse, search, submit, upvote, and one-click copy prompts across 10 workflows. | FastAPI · SQLite · vanilla-JS SPA |
| 2 | **Meeting-to-Action** | [`meeting-to-action`](./meeting-to-action) | Paste a meeting transcript → a **local LLM extracts structured action items** (owner, due, priority) → push them to **Linear / Jira** as tickets. | FastAPI · Ollama · PM adapters |
| 5 | **Founder Vibe Check** | [`vibe-check`](./vibe-check) | A tiny **choose-your-own-adventure portfolio game** about building a startup, with a typing-rhythm bonus round and a shareable result card. | Single HTML file · no build |
| 1 | **Screenshot-to-Code** | [`screenshot-to-code`](./screenshot-to-code) | Paste a component's HTML → get clean **HTML+CSS / React / Tailwind** recreations with a live iframe preview. | FastAPI · Ollama · vanilla-JS SPA |
| 4 | **Social Clip Generator** | [`social-clips`](./social-clips) | Dump a video/transcript → get **N vertical shorts (TikTok/Reels)** with burned-in captions, picked from the most quotable moments. | FastAPI · WSL2/hosted/draft adapters |

---

## 🏗️ Architecture at a glance

Every backend-driven app follows the same pattern — a thin **FastAPI** service
that owns the logic, talking to a **no-build vanilla-JS SPA** over a small REST
API. The AI steps call **Ollama** locally; integrations sit behind an
**adapter** so they can run live or in a verifiable draft mode.

```mermaid
flowchart LR
  U[Browser SPA] <-->|REST /api/*| A[FastAPI app]
  A -->|extract / generate| O[(Ollama\nlocal LLM)]
  A -->|push tickets| L[Linear / Jira\nadapters]
  A -->|transcode| W[WSL2 ffmpeg\nor hosted API]
  A -->|state| D[(SQLite)]
```

---

## 🚀 Quick start

Most apps share the same three commands:

```bash
cd <folder>
pip install fastapi uvicorn
python -m uvicorn server:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```

Per-app notes:

- **vibe-check** — zero backend. Just open `index.html` (or `python -m http.server`
  in its folder).
- **meeting-to-action / screenshot-to-code** — use a local Ollama model:
  ```bash
  ollama pull phi4-mini:3.8b
  ollama serve
  ```
- **social-clips** — transcode runs inside **WSL2** (native Windows `ffmpeg` is
  blocked by WDAC on this machine). Without WSL2 it returns the exact `ffmpeg`
  command plan in *draft* mode, so the pipeline stays fully inspectable.

---

## 🧠 Design philosophy

- **Local-first AI.** Where an LLM is needed, it runs on Ollama — nothing leaves
  the machine, no API keys to leak.
- **Adapters over hard dependencies.** Linear, Jira, and ffmpeg are reached
  through swappable adapters that report `live` vs `draft` so the whole flow is
  verifiable without secrets.
- **No build step.** SPAs are hand-written HTML/CSS/JS — clone, `pip install`,
  run. Easy to read, easy to fork.
- **Honest scope.** Features that need an external runtime (a hosted model, a
  Linux transcode) are wired but clearly marked, never faked.

---

## 📂 Repository layout

```
indie-builds/
├── README.md              # this file
├── LICENSE                # MIT
├── promptvault/          # #3 prompt marketplace
├── meeting-to-action/     # #2 transcript → tickets
├── vibe-check/            # #5 portfolio game
├── screenshot-to-code/    # #1 HTML → code + preview
└── social-clips/          # #4 video → shorts
```

Each subfolder ships its own `README.md` with run instructions and the exact
verification that was performed.

---

## ✅ Verification status

| App | Verified |
|-----|----------|
| PromptVault | ✅ live API: search · filter · submit · vote · copy |
| Meeting-to-Action | ✅ real Ollama extraction + Linear/Jira adapters |
| Founder Vibe Check | ✅ scene graph · scoring · HTTP serve |
| Screenshot-to-Code | ✅ extractor · fence-strip · framework prompts · HTTP stack |
| Social Clip Generator | ✅ clip selection · ffmpeg command plans · HTTP stack |

> Two apps' *live* model/binary execution (Screenshot-to-Code generation,
> Social-Clips transcode) requires Ollama / WSL2-ffmpeg respectively. Those
> runtimes weren't available in the original build session, but the code paths
> are wired and all non-LLM logic is proven.

---

## 📜 License

Released under the [MIT License](./LICENSE). Fork it, ship it, tell people about it.
