"""
PromptVault — a niche Prompt Library Marketplace for indie hackers.
FastAPI + SQLite, zero external services. Serves a vanilla-JS SPA from /public.

Run:  python server.py   (listens on http://0.0.0.0:8000)
"""

import json
import os
import sqlite3
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "promptvault.db"
PUBLIC_DIR = ROOT / "public"

CATEGORIES = [
    "Idea Validation",
    "Landing Page & Copy",
    "Cold Outreach",
    "SEO & Content",
    "Fundraising",
    "Productivity",
    "Customer Support",
    "Pricing",
    "Social Media",
    "Coding & Shipping",
]

# (title, body, category, tags, author) seed prompts
SEED = [
    ("Kill-the-Idea Validator",
     "You are a brutally honest indie-hacker skeptic. My startup idea: \"{{IDEA}}\".\n\nBefore telling me it's good, attack it. Give me the 5 most likely reasons this fails in the first 90 days (market size, cold-start, incumbent moat, pricing, founder-market fit). Then tell me the single cheapest experiment that would prove me wrong fastest. Be specific, not motivational.",
     "Idea Validation", "validation,market-fit,mvp", "PromptVault"),

    ("Tiny Market Sizing in 10 Minutes",
     "Estimate the realistic addressable market for \"{{PRODUCT}}\" without me doing spreadsheet work. Use a top-down then bottom-up sanity check. Output: (1) who actually pays, (2) a credible per-year revenue ceiling if I capture 1% of that segment, (3) the three sub-niches most likely to convert first. Flag any assumption you had to invent.",
     "Idea Validation", "market-size,tam,research", "PromptVault"),

    ("Pre-Launch Landing Page Teardown",
     "Critique this landing page copy like a conversion consultant who gets paid only if revenue moves: \"{{PAGE_COPY}}\".\n\nFor each section (headline, subhead, CTA, social proof, pricing) give a one-line verdict (keep / fix / cut) and a rewritten alternative. End with the 3 changes that would most likely move signups.",
     "Landing Page & Copy", "landing-page,conversion,copywriting", "PromptVault"),

    ("Pain-Agitate-Solve Headline Pack",
     "Generate 12 homepage headline variants for \"{{PRODUCT}}\" using the Pain-Agitate-Solution pattern. Each must name a specific frustration the user feels at 9pm when the current alternatives fail. Vary length from 4 words to a full sentence. No buzzwords (no 'leverage', 'synergy', 'seamless').",
     "Landing Page & Copy", "headlines,copywriting,hook", "PromptVault"),

    ("Cold Email That Gets Replies",
     "Write a 70-word cold email from me ({{MY_NAME}}, founder of {{MY_COMPANY}}) to {{TARGET_ROLE}} at {{COMPANY}}. One specific observation about their business, one ask (a 15-min call, not a demo), zero links in the body. Tone: peer, not vendor. If it sounds like a template, rewrite it.",
     "Cold Outreach", "cold-email,outreach,sales", "PromptVault"),

    ("LinkedIn DM Follow-up Sequence",
     "I met {{PROSPECT}} at {{EVENT}} and we discussed {{TOPIC}}. Write a 3-message LinkedIn follow-up sequence spaced over 2 weeks. Message 1 references the chat, message 2 shares one useful thing (no pitch), message 3 makes a soft offer. Each under 90 words. Goal: a call, not a sale.",
     "Cold Outreach", "linkedin,networking,follow-up", "PromptVault"),

    ("Programmatic SEO Article Outline",
     "I run \"{{SITE}}\" targeting the \"{{NICHE}}\" niche. Give me 10 programmatic SEO page templates (e.g. 'best X for Y', 'X alternatives', 'X vs Y') with: search intent, the data source I'd need, and a 6-section outline. Prioritise templates a solo founder can generate with a script, not a writer.",
     "SEO & Content", "seo,content,programmatic", "PromptVault"),

    ("Newsletter That Doesn't Get Skipped",
     "Turn my rough notes from this week into a 250-word indie-hacker newsletter issue. Notes: \"{{NOTES}}\". Structure: one hard lesson, one thing I shipped, one link worth clicking. Voice: candid, numbers included, no 'hope you're well'. Give me a subject line with a curiosity gap but no clickbait.",
     "SEO & Content", "newsletter,writing,audience", "PromptVault"),

    ("Accelerator Application Shortener",
     "Tighten my accelerator answers to the word limit without losing the substance. Here are my drafts: \"{{DRAFTS}}\". For each: keep the risk, the traction, and the why-now. Cut filler. Return the edited version and a one-line note on what I lost if anything.",
     "Fundraising", "pitch,fundraising,accelerator", "PromptVault"),

    ("Investor Update That Builds Trust",
     "Draft my monthly investor update. Facts: {{METRICS}}, wins {{WINS}}, misses {{MISSES}}, ask {{ASK}}. Format: 4 bullet start (metrics), 3 bullets what shipped, 1 paragraph honest blocker, 1 line ask. Tone: confident about progress, transparent about risk. No hockey-stick emojis.",
     "Fundraising", "investor-update,communication,metrics", "PromptVault"),

    ("Daily Plan From a Messy Brain",
     "I'm a solo founder. Here's everything in my head right now: \"{{BRAIN_DUMP}}\". Turn it into today's plan: max 3 deep-work blocks, each with one outcome, plus a 'never mind' list of things I should NOT do today. Respect that I have ~4 real focus hours. Be ruthless about cutting.",
     "Productivity", "planning,focus,founder", "PromptVault"),

    ("Turn Support Tickets Into a FAQ",
     "These are the last 20 support messages I got: \"{{TICKETS}}\". Cluster them into the 5 most common questions, write a crisp FAQ answer for each (under 40 words), and tell me which one I should fix in the product instead of documenting. Output as markdown.",
     "Customer Support", "support,faq,operations", "PromptVault"),

    ("Refund-Proof Reply Writer",
     "A customer wants a refund because \"{{REASON}}\". Write a reply that (a) acknowledges without groveling, (b) offers a real alternative to a refund if one exists, (c) processes the refund gracefully if they still want out. Keep it under 120 words. Protect the relationship, not just the revenue.",
     "Customer Support", "refunds,support,tone", "PromptVault"),

    ("Pricing Page A/B Variants",
     "My SaaS currently charges {{CURRENT_PRICING}}. Propose 3 pricing restructurings (different anchor, different tier count, different billing default) each with the psychological lever it pulls and the risk. Pick the one I should test first and the exact metric that proves it worked.",
     "Pricing", "pricing,saas,experiment", "PromptVault"),

    ("'Why Is This $X' Objection Handler",
     "Customers push back that {{PRICE_POINT}} is too expensive for {{PRODUCT}}. Give me 4 ways to respond that reframe value (cost-per-day, alternative they're already paying, outcome worth, risk of doing nothing) without discounting. Make each sound like a human, not a brochure.",
     "Pricing", "objections,sales,value", "PromptVault"),

    ("Tweet Thread That Actually Lands",
     "From this one insight: \"{{INSIGHT}}\", write a 7-tweet thread for indie hackers. Hook tweet states a contrarian claim. Each subsequent tweet delivers proof or a tactic. End with a soft profile follow CTA. No 'thread 🧵' gimmick, no unearned confidence. Plain language.",
     "Social Media", "twitter,thread,growth", "PromptVault"),

    ("Product Hunt Launch Copy Kit",
     "I'm launching {{PRODUCT}} on Product Hunt in 5 days. Produce: (1) the 60-char tagline, (2) the first comment (sets the narrative), (3) 3 hunter-outreach DMs, (4) a 'what to post each launch day' checklist. Voice: builder-owned, specific, not hypey.",
     "Social Media", "product-hunt,launch,growth", "PromptVault"),

    ("Vibe-Code Review Assistant",
     "Act as a senior reviewer of code generated by an AI coding agent. Review this diff: \"{{DIFF}}\". Report: bugs that will bite in prod, security issues (especially unvalidated input), and anything that silently breaks when traffic is real. Give a fixed version of the worst offender. No style nitpicks.",
     "Coding & Shipping", "code-review,security,shipping", "PromptVault"),

    ("Ship-or-Sink Scope Cutter",
     "My feature scope is \"{{SCOPE}}\". I'm one founder. Cut it to the smallest version that proves the value. List: must-build (MVP), nice-to-have (v2), and delete. For each deleted item, the risk I'm accepting. Be willing to tell me the feature is wrong entirely.",
     "Coding & Shipping", "scoping,mvp,shipping", "PromptVault"),

    ("Churn Prediction From Behavior",
     "My product logs these recent user events: \"{{EVENTS}}\". Identify the 3 behavioral signals that most predict a user will churn in 14 days, and write the exact in-app message or email I should trigger for each. Keep each intervention under 2 sentences and one clear next action.",
     "Customer Support", "churn,retention,lifecycle", "PromptVault"),
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    conn = get_conn()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS prompts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            category TEXT NOT NULL,
            tags TEXT NOT NULL DEFAULT '',
            author TEXT NOT NULL DEFAULT 'anon',
            votes INTEGER NOT NULL DEFAULT 0,
            copies INTEGER NOT NULL DEFAULT 0,
            source TEXT NOT NULL DEFAULT 'curated',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    cur = conn.execute("SELECT COUNT(*) AS c FROM prompts")
    if cur.fetchone()["c"] == 0:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        conn.executemany(
            "INSERT INTO prompts (title, body, category, tags, author, source, created_at) "
            "VALUES (?, ?, ?, ?, ?, 'curated', ?)",
            [(t, b, c, tg, a, now) for (t, b, c, tg, a) in SEED],
        )
        conn.commit()
    conn.close()


def row_to_dict(r: sqlite3.Row) -> dict:
    d = dict(r)
    d["tags"] = [t for t in (d["tags"] or "").split(",") if t]
    return d


app = FastAPI(title="PromptVault", version="1.0.0")


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


@app.get("/api/categories")
def categories() -> dict:
    conn = get_conn()
    rows = conn.execute(
        "SELECT category, COUNT(*) AS count FROM prompts GROUP BY category ORDER BY category"
    ).fetchall()
    conn.close()
    return {"categories": [dict(r) for r in rows]}


@app.get("/api/prompts")
def list_prompts(category: str = None, q: str = None, sort: str = "top") -> dict:
    sql = "SELECT * FROM prompts WHERE 1=1"
    args: list = []
    if category:
        sql += " AND category = ?"
        args.append(category)
    if q:
        sql += " AND (title LIKE ? OR body LIKE ? OR tags LIKE ?)"
        like = f"%{q}%"
        args += [like, like, like]
    if sort == "new":
        sql += " ORDER BY created_at DESC, votes DESC"
    else:
        sql += " ORDER BY votes DESC, copies DESC, created_at DESC"
    conn = get_conn()
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return {"prompts": [row_to_dict(r) for r in rows]}


@app.get("/api/prompts/{prompt_id}")
def get_prompt(prompt_id: int) -> dict:
    conn = get_conn()
    row = conn.execute("SELECT * FROM prompts WHERE id = ?", (prompt_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="prompt not found")
    return {"prompt": row_to_dict(row)}


@app.post("/api/prompts")
async def create_prompt(request: Request) -> dict:
    data = await request.json()
    title = (data.get("title") or "").strip()
    body = (data.get("body") or "").strip()
    category = (data.get("category") or "").strip()
    tags = (data.get("tags") or "").strip()
    author = (data.get("author") or "anon").strip() or "anon"
    if not title or not body:
        raise HTTPException(status_code=400, detail="title and body are required")
    if category and category not in CATEGORIES:
        raise HTTPException(status_code=400, detail=f"unknown category: {category}")
    if not category:
        category = "Coding & Shipping"
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO prompts (title, body, category, tags, author, source, created_at) "
        "VALUES (?, ?, ?, ?, ?, 'community', ?)",
        (title, body, category, tags, author, now),
    )
    pid = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM prompts WHERE id = ?", (pid,)).fetchone()
    conn.close()
    return {"prompt": row_to_dict(row)}


@app.post("/api/prompts/{prompt_id}/vote")
def vote_prompt(prompt_id: int) -> dict:
    conn = get_conn()
    cur = conn.execute(
        "UPDATE prompts SET votes = votes + 1 WHERE id = ?", (prompt_id,)
    )
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="prompt not found")
    row = conn.execute("SELECT votes FROM prompts WHERE id = ?", (prompt_id,)).fetchone()
    conn.commit()
    conn.close()
    return {"votes": row["votes"]}


@app.post("/api/prompts/{prompt_id}/copy")
def copy_prompt(prompt_id: int) -> dict:
    conn = get_conn()
    cur = conn.execute(
        "UPDATE prompts SET copies = copies + 1 WHERE id = ?", (prompt_id,)
    )
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="prompt not found")
    row = conn.execute("SELECT copies FROM prompts WHERE id = ?", (prompt_id,)).fetchone()
    conn.commit()
    conn.close()
    return {"copies": row["copies"]}


@app.get("/api/categories/list")
def category_list() -> dict:
    return {"categories": CATEGORIES}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(PUBLIC_DIR / "index.html")


# Serve the SPA assets (index.html, app.js, styles.css) and any static files.
app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="static")
