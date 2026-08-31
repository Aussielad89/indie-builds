"""
Screenshot-to-Code (web app). Paste component HTML/DOM -> get HTML/CSS or React,
rendered in a live iframe preview. LLM runs locally via Ollama.
"""
import json
import os
import urllib.request

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from extractor import extract_outline
from generator import generate, FRAMEWORKS

ROOT = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(ROOT, "public")

app = FastAPI(title="Screenshot-to-Code", version="1.0.0")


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


@app.get("/api/frameworks")
def frameworks():
    return {"frameworks": list(FRAMEWORKS.keys())}


@app.post("/api/extract")
async def extract(request: Request):
    data = await request.json()
    html = data.get("html", "")
    return {"outline": extract_outline(html)}


@app.post("/api/generate")
async def gen(request: Request):
    data = await request.json()
    html = data.get("html", "")
    framework = data.get("framework", "html")
    model = data.get("model", "phi4-mini:3.8b")
    return generate(html, framework=framework, model=model)


@app.get("/")
def index():
    return FileResponse(os.path.join(PUBLIC, "index.html"))


if os.path.isdir(PUBLIC):
    app.mount("/", StaticFiles(directory=PUBLIC, html=True), name="static")
