# Founder Vibe Check 🎮

A tiny interactive "choose your own adventure" about building a startup — the
**#5 "Vibe Check / Portfolio Game"** idea. One self-contained HTML file, no build
step, no dependencies, no external accounts.

## What it does
- Branching story (9 scenes): validate, build, ship, struggle, grow, raise.
- Live **vibe score** that changes with your choices.
- A **typing-rhythm bonus round** — type to the beat for a vibe boost.
- Multiple endings + a shareable "copy my result" card.

## Run
Just open `index.html` in a browser. Or serve it:
```bash
python -m http.server 8000 --directory vibe-check
# open http://127.0.0.1:8000
```

## Verify
Logic checks (scene-graph reachability, no dangling targets, scoring tiers) pass;
all assets serve 200 over HTTP.

## Files
```
vibe-check/
├── index.html
├── styles.css
└── app.js
```
