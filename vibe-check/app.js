"use strict";

// ---- Scene graph: a choose-your-own-adventure about building a startup ----
const SCENES = {
  start: {
    title: "Monday, 6:02am. The idea hits.",
    body: "<p>You wake up with a product idea so good you trip over the dog getting to your laptop. What do you do first?</p>",
    choices: [
      { k: "A", label: "Validate it with 10 strangers before writing code", to: "validate", score: 12 },
      { k: "B", label: "Build the whole thing this weekend, sleep is for later", to: "build", score: 4 },
      { k: "C", label: "Tweet 'should I build this?' and wait for replies", to: "tweet", score: 2 },
    ],
  },
  validate: {
    title: "You talk to users.",
    body: "<p>Nine of ten say 'nice' but none would pay. One says 'I'd pay $20/mo if it did X.'</p>",
    choices: [
      { k: "A", label: "Build exactly X for that one person", to: "shipX", score: 15 },
      { k: "B", label: "Ignore them, the masses will love the original vision", to: "build", score: 1 },
    ],
  },
  build: {
    title: "You ship a 4,000-line MVP at 3am.",
    body: "<p>It works on your machine. It works on your machine. It does NOT work for anyone else.</p>",
    choices: [
      { k: "A", label: "Add a 'it's a feature' error page", to: "struggle", score: 3 },
      { k: "B", label: "Actually fix the deploy + write one test", to: "shipX", score: 10 },
    ],
  },
  tweet: {
    title: "The timeline responds.",
    body: "<p>47 likes, 3 'love this', 0 customers. A VC DMs 'let's chat' then ghosts.</p>",
    choices: [
      { k: "A", label: "Pivot to building in public daily", to: "validate", score: 8 },
      { k: "B", label: "Buy 10k bots for social proof", to: "struggle", score: -5 },
    ],
  },
  shipX: {
    title: "First paying user. 🎉",
    body: "<p>They find three bugs in hour one. They're weirdly happy to tell you. This is real.</p>",
    choices: [
      { k: "A", label: "Fix fast, thank them, ask what's next", to: "rhythm", score: 14 },
      { k: "B", label: "Add a pricing page and a waitlist for v2", to: "growth", score: 9 },
    ],
  },
  struggle: {
    title: "The grind gets quiet.",
    body: "<p>No growth, no money, no hype. Just you and a dashboard that doesn't move.</p>",
    choices: [
      { k: "A", label: "Talk to 5 more users this week", to: "shipX", score: 11 },
      { k: "B", label: "Rewrite it in a hotter framework", to: "build", score: -2 },
    ],
  },
  growth: {
    title: "Word spreads.",
    body: "<p>A small newsletter features you. Signups trickle in. You could push further or cash out.</p>",
    choices: [
      { k: "A", label: "Double down on the channel that worked", to: "rhythm", score: 13 },
      { k: "B", label: "Raise a seed round and hire", to: "end_funded", score: 6 },
    ],
  },
  rhythm: {
    title: "Bonus: find your builder rhythm.",
    body: "<p class='flavor'>Before the end, a quick vibe check — type to the beat.</p>",
    choices: [], // rhythm handled specially
  },
  end_funded: {
    title: "Ending: Funded & figuring it out.",
    body: "<p>You took the round. New pressure, new runway. The game ends here — but the company doesn't.</p>",
    choices: [],
  },
};

// ---- State ----
let score = 0;
let path = [];
const $ = (s) => document.querySelector(s);

function showScene(id) {
  const sc = SCENES[id];
  $("#rhythm").classList.add("hidden");
  $("#choices").innerHTML = "";
  $("#scene").classList.remove("result-card");

  if (id === "rhythm") { startRhythm(); return; }
  if (id === "end_funded") { return endGame("💸", "Funded Founder", "You raised, you shipped, you're still in it. Respect."); }

  $("#scene").innerHTML = `<h2>${sc.title}</h2>${sc.body}`;
  sc.choices.forEach((c) => {
    const b = document.createElement("button");
    b.className = "choice";
    b.innerHTML = `<span class="k">${c.k}</span><span>${c.label}</span>`;
    b.addEventListener("click", () => {
      score += c.score;
      path.push(c.label);
      $("#score").textContent = score;
      showScene(c.to);
    });
    $("#choices").appendChild(b);
  });
}

// ---- Typing rhythm bonus ----
function startRhythm() {
  $("#scene").innerHTML = `<h2>Bonus round</h2><p class="flavor">Type the falling letters as they light up. Each hit = +vibe.</p>`;
  const rhythm = $("#rhythm");
  rhythm.classList.remove("hidden");
  const letters = "ASDFJKL;".split("");
  const seq = Array.from({ length: 8 }, () => letters[Math.floor(Math.random() * letters.length)]);
  const beat = $("#beat");
  beat.innerHTML = seq.map((ch) => `<div class="ch" data-ch="${ch}">${ch}</div>`).join("");
  const cells = [...beat.querySelectorAll(".ch")];
  const box = $("#typebox");
  let idx = 0, hits = 0;
  $("#rhythmScore").textContent = "";
  box.value = "";
  box.focus();

  const onKey = (e) => {
    if (idx >= seq.length) return;
    const expected = seq[idx];
    const got = e.key.toUpperCase();
    if (got === expected) {
      cells[idx].classList.add("hit");
      hits++; idx++;
      $("#rhythmScore").textContent = `Hits: ${hits}/${seq.length}`;
      if (idx >= seq.length) {
        score += hits * 3;
        $("#score").textContent = score;
        box.removeEventListener("keydown", onKey);
        setTimeout(() => endGame("🎹", "In the Pocket", `You hit ${hits}/8 on the beat. Builder rhythm confirmed.`), 600);
      }
    } else if (/^[A-Z;]$/.test(got)) {
      cells[idx].classList.add("miss");
      idx++;
      if (idx >= seq.length) {
        score += hits * 3;
        $("#score").textContent = score;
        box.removeEventListener("keydown", onKey);
        setTimeout(() => endGame("🎹", "Off-Beat But Shipping", `You hit ${hits}/8. Doesn't matter — you still ship.`), 600);
      }
    }
  };
  box.addEventListener("keydown", onKey);
}

// ---- Endings ----
function endGame(emoji, title, blurb) {
  $("#rhythm").classList.add("hidden");
  $("#choices").innerHTML = "";
  $("#scene").classList.add("result-card");
  const tier = score >= 60 ? "LEGENDARY VIBE" : score >= 35 ? "STRONG VIBE" : score >= 15 ? "OK VIBE" : "ROOKIE VIBE";
  $("#scene").innerHTML = `
    <div class="emoji">${emoji}</div>
    <h2>${title}</h2>
    <p>${blurb}</p>
    <p class="flavor">Final vibe score: <b style="color:var(--accent)">${score}</b> · ${tier}</p>
    <p class="flavor">Path: ${path.join(" → ")}</p>`;
  const share = document.createElement("div");
  share.className = "share";
  const btn = document.createElement("button");
  btn.className = "copy-share";
  btn.textContent = "Copy my result";
  const text = `Founder Vibe Check → ${title} (${tier}, score ${score}). Play: file://${location.pathname}`;
  btn.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(text); btn.textContent = "Copied!"; }
    catch (_) { btn.textContent = text; }
    setTimeout(() => (btn.textContent = "Copy my result"), 1400);
  });
  share.appendChild(btn);
  $("#choices").appendChild(share);
}

$("#restart").addEventListener("click", () => { score = 0; path = []; $("#score").textContent = 0; showScene("start"); });
showScene("start");
