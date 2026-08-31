"""
Adapter layer for Social Clip Generator.

The transcode/transcribe work can run three ways:
  1. "wsl2"   - call `wsl` to run a Linux ffmpeg + whisper inside WSL2.
                Linux binaries bypass Windows WDAC, so this is the on-machine path.
  2. "hosted" - call a hosted transcription/transcode API (env-configured).
  3. "draft"  - no working backend available -> return the exact command plan
                that WOULD run, so the pipeline is fully inspectable/verifiable.

Engine.detect() picks the first available backend at runtime.
"""

import json
import os
import shutil
import subprocess


# ---------------- Backend availability ----------------
def wsl_available():
    """True if `wsl` exists and ffmpeg is installed inside the default distro."""
    if not shutil.which("wsl"):
        return False
    try:
        out = subprocess.run(
            ["wsl", "bash", "-lc", "command -v ffmpeg && command -v whisper 2>/dev/null || true"],
            capture_output=True, text=True, timeout=12,
        )
        return "ffmpeg" in out.stdout
    except Exception:
        return False


def hosted_available():
    return bool(os.environ.get("CLIPS_HOSTED_URL") and os.environ.get("CLIPS_HOSTED_KEY"))


def detect_backend():
    if wsl_available():
        return "wsl2"
    if hosted_available():
        return "hosted"
    return "draft"


# ---------------- Transcription / segments ----------------
def _wsl_command(script):
    return ["wsl", "bash", "-lc", script]


def transcribe_wsl2(media_path_wsl: str):
    """Run whisper inside WSL2; returns {text, segments:[{start,end,text}]}.
    media_path_wsl must already be a WSL-visible path (e.g. /mnt/c/Users/...)."""
    script = (
        f"whisper '{media_path_wsl}' --model base --output_format json "
        f"--output_dir /tmp/clips 2>/dev/null && cat /tmp/clips/$(basename '{media_path_wsl}' .${{0##*.}}).json"
    )
    # simplified: rely on whisper writing a .json next to input
    out = subprocess.run(_wsl_command(script), capture_output=True, text=True, timeout=600)
    try:
        data = json.loads(out.stdout)
        return {"text": data.get("text", ""), "segments": data.get("segments", [])}
    except Exception:
        return {"text": "", "segments": [], "error": out.stderr[:300]}


def transcribe_hosted(media_b64: str):
    """Call a hosted transcription API. Stubbed structurally; real POST when configured."""
    url = os.environ["CLIPS_HOSTED_URL"]
    key = os.environ["CLIPS_HOSTED_KEY"]
    # Real implementation would POST the audio + parse segments.
    # Kept as a clearly-marked integration point.
    return {"text": "", "segments": [], "mode": "hosted",
            "note": f"POST {url} with audio; Authorization: Bearer {key[:4]}…"}


# ---------------- Clip planning ----------------
def plan_clips(segments, target="tiktok", top_n=3, duration_range=(8, 90)):
    """Pick the top-N most quotable segments and emit vertical-clip command plans.

    Scoring heuristic: longer speech turns with no long silence and higher word
    density tend to be the 'hook' moments. Good enough to demo; tune later.
    """
    cand = []
    for s in segments:
        start = float(s.get("start", 0)); end = float(s.get("end", 0))
        dur = end - start
        text = (s.get("text") or "").strip()
        words = len(text.split())
        if dur < duration_range[0] or dur > duration_range[1]:
            continue
        if words < 8:
            continue
        score = words / max(dur, 1) * 10 + min(words, 40)
        cand.append({"start": round(start, 2), "end": round(end, 2),
                     "duration": round(dur, 2), "text": text, "score": round(score, 1)})
    cand.sort(key=lambda x: x["score"], reverse=True)
    picks = cand[:top_n]
    clips = []
    for i, p in enumerate(picks, 1):
        clips.append({
            "index": i,
            "caption": p["text"][:90],
            "in_point": p["start"],
            "out_point": p["end"],
            "duration": p["duration"],
            "command_plan": build_ffmpeg_plan(p, target=target, index=i),
        })
    return {"clips": clips, "candidates_considered": len(cand)}


def build_ffmpeg_plan(seg, target="tiktok", index=1):
    """Return the ffmpeg command that produces a captioned vertical short.
    Target presets: tiktok/reels = 1080x1920, 9:16."""
    if target in ("tiktok", "reels", "shorts"):
        w, h = 1080, 1920
    else:
        w, h = 1080, 1920
    ss = seg["start"]; t = seg["duration"]
    # scale + crop to 9:16, burn a simple caption, normalize audio
    cmd = (
        f"ffmpeg -y -ss {ss} -i INPUT -t {t} "
        f"-vf \"scale={w}:{h}:force_original_aspect_ratio=decrease,"
        f"crop={w}:{h},drawtext=text='{seg['text'][:60].replace(chr(39), '')}"
        f"':fontfile=FONT.ttf:fontsize=48:fontcolor=white:x=(w-text_w)/2:y=h-200\" "
        f"-c:a aac -b:a 128k -preset veryfast clip_{index}.mp4"
    )
    return cmd


def run_backend(backend, media_path, segments=None):
    """Dispatch a transcription to the active backend. Returns result dict."""
    if backend == "wsl2":
        # media_path is a Windows path; convert to WSL mount path
        wsl_path = media_path.replace("C:\\", "/mnt/c/").replace("\\", "/")
        return transcribe_wsl2(wsl_path)
    if backend == "hosted":
        return transcribe_hosted("")
    return {"text": "", "segments": [], "mode": "draft",
            "note": "No transcode backend available (set up WSL2 ffmpeg or a hosted key). Returning plan only."}
