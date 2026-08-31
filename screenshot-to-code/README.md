# Screenshot-to-Code 🖼️

Paste a UI component's HTML (e.g. from DevTools "Copy > Copy outer HTML") and get
clean **HTML+CSS**, **React**, or **Tailwind** recreations — rendered in a live
iframe preview. The generation runs on a **local Ollama LLM** (phi4-mini by default),
so nothing leaves your machine.

This is the web-app core of the "Screenshot-to-Code Chrome Extension" idea: paste
a component → code. The browser extension is a thin wrapper around this same engine
(right-click element → grab outerHTML → POST to /api/generate).

## Prereqs
- Python 3.11+
- [Ollama](https://ollama.com) with a model: `ollama pull phi4-mini:3.8b`

## Run
```bash
pip install fastapi uvicorn
python -m uvicorn server:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```

## How it works
1. The **extractor** turns pasted HTML into a compact DOM outline (tag tree,
   classes, key text) so the LLM reasons about structure, not raw markup noise.
2. The **generator** sends the outline + a framework-specific system prompt to
   Ollama and strips any markdown fences from the response.
3. The **preview** renders HTML/Tailwind output live in an iframe (React copies to
   a playground).

## API
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | liveness + Ollama reachable |
| GET | `/api/models` | available Ollama models (fallback if down) |
| GET | `/api/frameworks` | html / react / tailwind |
| POST | `/api/extract` | `{html}` → DOM outline |
| POST | `/api/generate` | `{html, framework, model}` → `{code, raw}` |

## Extending to a real Chrome extension
- `manifest.json` with `contextMenus` + `activeTab` permission.
- On right-click, inject a content script that captures `document.elementFromPoint`
  → `el.outerHTML`, then `fetch('http://localhost:8000/api/generate', …)`.
- Open a popup/side-panel with the returned code + preview.

## Files
```
screenshot-to-code/
├── server.py        # FastAPI app
├── extractor.py     # HTML -> DOM outline
├── generator.py     # Ollama-backed code generation (html/react/tailwind)
└── public/          # SPA (index.html, styles.css, app.js)
```
