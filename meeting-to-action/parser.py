"""
Meeting-to-Action - transcript -> structured action items, via local Ollama.

Extraction uses a real LLM call (phi4-mini by default) and returns JSON the
API layer can turn into Linear/Jira tickets. No external API keys required.
"""

import json
import re
import urllib.request

DEFAULT_MODEL = "phi4-mini:3.8b"
OLLAMA_URL = "http://localhost:11434/api/generate"

SYSTEM_PROMPT = """You are an operations assistant that converts meeting transcripts into
action items. Read the transcript and extract every concrete task, decision,
or follow-up. For each, identify:
- title: a short imperative task (<= 12 words)
- assignee: the person responsible, inferred from the transcript ("@Name"). If unclear, use "Unassigned".
- due: relative deadline if mentioned (e.g. "Friday", "next sprint", "EOW"). Empty string if none.
- priority: one of High / Medium / Low based on urgency/phrasing.
- tags: 1-3 lowercase keywords.
- notes: one sentence of context (optional).

Return ONLY a JSON object: {"items": [ ... ]}. No markdown, no commentary.
If there are no actionable items, return {"items": []}."""

_USER_TMPL = "Transcript:\n<<<\n{transcript}\n>>>\n\nExtract the action items as JSON."


def _generate(model, prompt, timeout=120):
    payload = json.dumps(
        {"model": model, "prompt": prompt, "system": SYSTEM_PROMPT, "stream": False,
         "format": "json", "options": {"temperature": 0.2}}
    ).encode()
    req = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.load(r)
    return data.get("response", "")


def _coerce(item):
    """Normalize one LLM item into a strict schema."""
    pri = str(item.get("priority", "Medium")).strip().title()
    if pri not in ("High", "Medium", "Low"):
        pri = "Medium"
    tags = item.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip().lower() for t in tags.split(",") if t.strip()]
    return {
        "title": str(item.get("title", "")).strip(),
        "assignee": str(item.get("assignee", "Unassigned")).strip() or "Unassigned",
        "due": str(item.get("due", "")).strip(),
        "priority": pri,
        "tags": tags[:3],
        "notes": str(item.get("notes", "")).strip(),
    }


def parse_transcript(transcript, model=DEFAULT_MODEL, timeout=150):
    """Return {"model":..., "items":[...], "raw":...} using a real Ollama call."""
    transcript = (transcript or "").strip()
    if not transcript:
        return {"model": model, "items": [], "raw": ""}
    raw = _generate(model, _USER_TMPL.format(transcript=transcript[:12000]), timeout=timeout)
    items = []
    try:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        obj = json.loads(m.group(0)) if m else {}
        items = obj.get("items", []) if isinstance(obj, dict) else []
    except Exception:
        items = []
    cleaned = [_coerce(i) for i in items if isinstance(i, dict) and i.get("title")]
    return {"model": model, "items": cleaned, "raw": raw}
