"""
Generator: outline (or raw HTML) + a framework choice -> clean code via local Ollama.
Returns {model, framework, code, raw}. The code is rendered live in an iframe preview.
"""

import json
import re
import urllib.request

DEFAULT_MODEL = "phi4-mini:3.8b"
OLLAMA_URL = "http://localhost:11434/api/generate"

FRAMEWORKS = {
    "html": "Plain HTML + CSS (single file, inline <style>, responsive).",
    "react": "React (functional components, inline styles or a small CSS block, no external deps).",
    "tailwind": "HTML with Tailwind utility classes (CDN script tag included).",
}

PROMPTS = {
    "html": (
        "You are a front-end engineer. Recreate the described UI component as a single self-contained HTML file. "
        "Use a <style> block with clean, modern CSS (flexbox/grid, system font stack, subtle shadows, rounded corners). "
        "Keep the same structure, text, and visual hierarchy. Output ONLY the HTML code, no markdown fences, no commentary."
    ),
    "react": (
        "You are a React engineer. Recreate the described UI component as a single React file using functional components "
        "and hooks only. Use inline styles or one <style> block. No external libraries. "
        "Output ONLY the JSX/JS code, no markdown fences, no commentary."
    ),
    "tailwind": (
        "You are a front-end engineer. Recreate the described UI component as HTML using Tailwind utility classes via CDN "
        "(include <script src='https://cdn.tailwindcss.com'></script>). Keep the same structure and text. "
        "Output ONLY the HTML code, no markdown fences, no commentary."
    ),
}


def _generate(model, system, user, timeout=150):
    payload = json.dumps(
        {"model": model, "prompt": user, "system": system, "stream": False,
         "options": {"temperature": 0.3}}
    ).encode()
    req = urllib.request.Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r).get("response", "")


def _strip_fences(text):
    # remove ```lang ... ``` wrappers if the model added them
    t = text.strip()
    m = re.match(r"^```[a-zA-Z0-9]*\n(.*)\n```$", t, re.DOTALL)
    if m:
        return m.group(1).strip()
    # also handle leading/trailing ``` without lang
    if t.startswith("```") and t.endswith("```"):
        return t[3:-3].strip()
    return t


def generate(input_html: str, framework: str = "html", model: str = DEFAULT_MODEL, timeout: int = 180) -> dict:
    framework = framework if framework in FRAMEWORKS else "html"
    outline = input_html.strip()
    if not outline:
        return {"model": model, "framework": framework, "code": "", "raw": ""}
    user = f"Target framework: {FRAMEWORKS[framework]}\n\nComponent description / DOM outline:\n<<<\n{outline[:9000]}\n>>>\n\nProduce the code now."
    raw = _generate(model, PROMPTS[framework], user, timeout=timeout)
    code = _strip_fences(raw)
    return {"model": model, "framework": framework, "code": code, "raw": raw}
