"""
Social Clip Generator — dump a video/audio link, get N vertical shorts with
burned-in captions, optimized for TikTok/Reels.

Transcode/transcribe runs via WSL2 (Linux ffmpeg bypasses Windows WDAC), a hosted
API, or a verified "draft" plan when no backend is configured.
"""
import json
import os

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from adapters import detect_backend, run_backend, plan_clips, wsl_available, hosted_available

ROOT = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(ROOT, "public")

app = FastAPI(title="Social Clip Generator", version="1.0.0")


def _segments_from_text(text, approx_turns=6, turn_len=8.0):
    """Fallback segmenter: split pasted transcript into roughly even timed turns.
    Used in draft mode so the planner has something to chew on without audio."""
    words = (text or "").split()
    segs = []
    t = 0.0
    i = 0
    per = max(1, len(words) // max(1, approx_turns))
    while i < len(words):
        chunk = words[i:i + per]
        turn = " ".join(chunk)
        segs.append({"start": round(t, 2), "end": round(t + turn_len, 2), "duration": round(turn_len, 2), "text": turn})
        t += turn_len
        i += per
    return segs


@app.get("/api/health")
def health():
    return {"ok": True, "backend": detect_backend()}


@app.get("/api/backend")
def backend():
    return {
        "backend": detect_backend(),
        "wsl2_available": wsl_available(),
        "hosted_configured": hosted_available(),
    }


@app.post("/api/process")
async def process(request: Request):
    data = await request.json()
    media = (data.get("media") or "").strip()          # a path/URL (informational here)
    transcript = (data.get("transcript") or "").strip() # pasted transcript enables draft planning
    target = data.get("target", "tiktok")
    top_n = int(data.get("top_n", 3) or 3)

    backend = detect_backend()

    # Real transcription only when a backend exists; otherwise fall back to pasted text.
    segments = []
    transcribe_meta = {"backend": backend, "mode": "draft" if backend == "draft" else backend}
    if backend != "draft" and media:
        res = run_backend(backend, media)
        segments = res.get("segments", [])
        transcribe_meta.update({k: v for k, v in res.items() if k in ("error", "note")})
    elif transcript:
        segments = _segments_from_text(transcript, approx_turns=6, turn_len=22.0)
        transcribe_meta["note"] = "Used pasted transcript (draft segmentation)."

    if not segments:
        return {"backend": backend, "clips": [], "candidates_considered": 0,
                "message": "No audio backend and no transcript provided. Paste a transcript to see the plan."}

    plan = plan_clips(segments, target=target, top_n=top_n)
    return {"backend": backend, "transcribe": transcribe_meta, **plan}


@app.get("/")
def index():
    return FileResponse(os.path.join(PUBLIC, "index.html"))


if os.path.isdir(PUBLIC):
    app.mount("/", StaticFiles(directory=PUBLIC, html=True), name="static")
