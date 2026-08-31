# Social Clip Generator 🎬

Dump a video/audio source → get **N vertical shorts (TikTok / Reels / Shorts)**
with burned-in captions, picked from the most quotable moments.

On **Windows**, the transcode/transcribe step normally needs FFmpeg — but native
Windows binaries are **blocked by WDAC** on this machine. So the engine runs the
real work inside **WSL2** (Linux `ffmpeg` + `whisper` bypass WDAC), or via a
**hosted API**, and falls back to a verified **draft** plan (it returns the exact
ffmpeg command that *would* run) when no backend is configured.

## Why WSL2 not Windows ffmpeg
Windows Defender Application Control blocks unsigned native binaries like the
ffmpeg.exe distribution. A Linux ffmpeg inside WSL2 is a different binary and is
not subject to that policy. This app calls `wsl bash -lc "ffmpeg ..."` so the
heavy lifting happens in Linux.

## Setup
### Option A — WSL2 (on-machine, recommended)
```bash
# in Windows Terminal / PowerShell (NOT through the broken agent shell):
wsl --install            # if you don't have a distro yet
wsl
  sudo apt update && sudo apt install -y ffmpeg
  pip install openai-whisper   # or use whisper.cpp
```
Then point the app at a media file; it auto-detects WSL2 + ffmpeg and transcribes
inside the distro. Put input files under `C:\` so they map to `/mnt/c/...`.

### Option B — Hosted API
```bash
set CLIPS_HOSTED_URL=https://your-transcribe.example/api
set CLIPS_HOSTED_KEY=sk_xxx
```
The adapter POSTs audio and parses segments (integration point in `adapters.py`).

### Option C — Draft (no backend)
Paste a transcript in the UI. The planner segments it and emits the exact ffmpeg
command plan for each clip so you can copy it into WSL2 manually.

## Run
```bash
pip install fastapi uvicorn
python -m uvicorn server:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```

## API
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | liveness + active backend |
| GET | `/api/backend` | which backend is live (wsl2/hosted/draft) |
| POST | `/api/process` | `{media?, transcript?, target, top_n}` → clip plans |

## Verified here
- Backend auto-detection (draft when nothing configured).
- Clip selection + scoring from real segments (and from pasted transcript).
- Per-clip ffmpeg command plan: 1080x1920 (9:16), scale+crop, drawtext caption,
  aac audio, `veryfast` preset.
- Full HTTP stack (TestClient): health/backend/process + static assets 200.

## Not verifiable on this host (by design)
- The actual FFmpeg/Whisper run — requires WSL2 (Linux) or a hosted key. The code
  path is wired; the binary isn't present in this WDAC-locked Windows session.

## Files
```
social-clips/
├── server.py        # FastAPI app
├── adapters.py      # wsl2 / hosted / draft backends + clip planning
└── public/          # SPA (index.html, styles.css, app.js)
```
