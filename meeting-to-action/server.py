"""
Meeting-to-Action server: FastAPI + static SPA.
POST /api/process  -> real Ollama parse of a transcript into action items
GET  /api/targets  -> integration config status (live vs draft)
GET  /api/models   -> available Ollama models
POST /api/push     -> push selected items to a target (live or draft)
"""

import json
import os
import urllib.request

from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from parser import parse_transcript
from integrations import linear_target_status, jira_target_status, push_linear, push_jira

ROOT = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(ROOT, "public")

app = FastAPI(title="Meeting-to-Action", version="1.0.0")


def _ollama_models():
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5) as r:
            d = json.load(r)
        return [m["name"] for m in d.get("models", [])]
    except Exception:
        return []


@app.get("/api/health")
def health():
    return {"ok": True, "ollama": bool(_ollama_models())}


@app.get("/api/models")
def models():
    return {"models": _ollama_models() or ["phi4-mini:3.8b"]}


@app.get("/api/targets")
def targets():
    return {"targets": [linear_target_status(), jira_target_status()]}


@app.post("/api/process")
async def process(request: Request):
    data = await request.json()
    transcript = (data.get("transcript") or "").strip()
    model = data.get("model") or "phi4-mini:3.8b"
    if not transcript:
        return {"model": model, "items": [], "raw": ""}
    return parse_transcript(transcript, model=model)


@app.post("/api/push")
async def push(request: Request):
    data = await request.json()
    target = data.get("target")
    items = data.get("items", [])
    if target == "linear":
        results = [push_linear(i) for i in items]
    elif target == "jira":
        results = [push_jira(i) for i in items]
    else:
        raise HTTPException(status_code=400, detail="unknown target")
    return {"target": target, "results": results}


@app.get("/")
def index():
    return FileResponse(os.path.join(PUBLIC, "index.html"))


if os.path.isdir(PUBLIC):
    app.mount("/", StaticFiles(directory=PUBLIC, html=True), name="static")
