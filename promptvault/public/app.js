"use strict";

const state = {
  category: null,
  q: "",
  sort: "top",
  prompts: [],
};

const $ = (sel) => document.querySelector(sel);
const grid = $("#grid");
const catsEl = $("#cats");
const countEl = $("#count");
const emptyEl = $("#empty");

async function api(path, opts) {
  const res = await fetch(path, opts);
  if (!res.ok) {
    let msg = res.statusText;
    try { msg = (await res.json()).detail || msg; } catch (_) {}
    throw new Error(msg);
  }
  return res.json();
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.add("hidden"), 1800);
}

async function loadCategories() {
  const [{ categories: counts }, { categories: all }] = await Promise.all([
    api("/api/categories"),
    api("/api/categories/list"),
  ]);
  const countMap = Object.fromEntries(counts.map((c) => [c.category, c.count]));
  let html = `<button class="chip ${!state.category ? "active" : ""}" data-cat="">All (${all.reduce((a, c) => a + (countMap[c] || 0), 0)})</button>`;
  html += all.map((c) =>
    `<button class="chip ${state.category === c ? "active" : ""}" data-cat="${escapeHtml(c)}">${escapeHtml(c)} (${countMap[c] || 0})</button>`
  ).join("");
  catsEl.innerHTML = html;
  catsEl.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.category = btn.dataset.cat || null;
      loadCategories();
      loadPrompts();
    });
  });
}

async function loadPrompts() {
  const params = new URLSearchParams();
  if (state.category) params.set("category", state.category);
  if (state.q) params.set("q", state.q);
  if (state.sort) params.set("sort", state.sort);
  const { prompts } = await api("/api/prompts?" + params.toString());
  state.prompts = prompts;
  render();
}

function render() {
  const n = state.prompts.length;
  countEl.textContent = `${n} prompt${n === 1 ? "" : "s"}${state.category ? " in " + state.category : ""}`;
  emptyEl.classList.toggle("hidden", n > 0);
  grid.innerHTML = state.prompts.map(cardHtml).join("");
  grid.querySelectorAll(".card").forEach((card) => wireCard(card));
}

function cardHtml(p) {
  const tags = (p.tags || []).map((t) => `<span class="tag">#${escapeHtml(t)}</span>`).join("");
  return `
  <article class="card" data-id="${p.id}">
    <div class="ctop">
      <h3>${escapeHtml(p.title)}</h3>
      <span class="cat-tag">${escapeHtml(p.category)}</span>
    </div>
    <div class="pbody">${escapeHtml(p.body)}</div>
    <div class="tags">${tags}</div>
    <div class="cfoot">
      <button class="vote" title="Upvote"><span class="arrow">▲</span><span class="vcount">${p.votes}</span></button>
      <button class="copy" title="Copy prompt">Copy</button>
      <button class="expand" title="Show more">More</button>
      <div class="meta"><span class="v">${p.copies} copies</span><span class="by">by ${escapeHtml(p.author)}</span></div>
    </div>
  </article>`;
}

function wireCard(card) {
  const id = Number(card.dataset.id);
  const body = card.querySelector(".pbody");
  const expand = card.querySelector(".expand");
  expand.addEventListener("click", () => {
    const open = body.classList.toggle("expanded");
    expand.textContent = open ? "Less" : "More";
  });
  card.querySelector(".vote").addEventListener("click", async () => {
    try {
      const { votes } = await api(`/api/prompts/${id}/vote`, { method: "POST" });
      card.querySelector(".vcount").textContent = votes;
    } catch (e) { toast("Vote failed: " + e.message); }
  });
  const copyBtn = card.querySelector(".copy");
  copyBtn.addEventListener("click", async () => {
    try {
      const { prompt } = await api(`/api/prompts/${id}`);
      await navigator.clipboard.writeText(prompt.body);
      await api(`/api/prompts/${id}/copy`, { method: "POST" });
      copyBtn.textContent = "Copied!";
      copyBtn.classList.add("done");
      const meta = card.querySelector(".v");
      const m = /^(\d+) copies$/.exec(meta.textContent);
      meta.textContent = (m ? Number(m[1]) + 1 : 1) + " copies";
      toast("Prompt copied to clipboard");
      setTimeout(() => { copyBtn.textContent = "Copy"; copyBtn.classList.remove("done"); }, 1400);
    } catch (e) { toast("Copy failed: " + e.message); }
  });
}

// Search (debounced)
let searchTimer;
$("#search").addEventListener("input", (e) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => { state.q = e.target.value.trim(); loadPrompts(); }, 220);
});
$("#sort").addEventListener("change", (e) => { state.sort = e.target.value; loadPrompts(); });

// Submit modal
const modal = $("#modal");
function openModal() {
  const sel = $("#f-category");
  if (!sel.options.length) {
    // populate from /api/categories/list
    api("/api/categories/list").then(({ categories }) => {
      sel.innerHTML = categories.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join("");
    });
  }
  modal.classList.remove("hidden");
  $("#f-title").focus();
}
function closeModal() { modal.classList.add("hidden"); $("#form-msg").textContent = ""; }
$("#submit-btn").addEventListener("click", openModal);
$("#modal-close").addEventListener("click", closeModal);
modal.addEventListener("click", (e) => { if (e.target === modal) closeModal(); });

$("#submit-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    title: $("#f-title").value.trim(),
    body: $("#f-body").value.trim(),
    category: $("#f-category").value,
    tags: $("#f-tags").value.trim(),
    author: $("#f-author").value.trim() || "anon",
  };
  const msg = $("#form-msg");
  try {
    await api("/api/prompts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    msg.style.color = "var(--accent-2)";
    msg.textContent = "Published!";
    e.target.reset();
    closeModal();
    toast("Prompt published");
    await loadCategories();
    await loadPrompts();
  } catch (err) {
    msg.style.color = "var(--danger)";
    msg.textContent = err.message;
  }
});

(async function init() {
  try {
    await loadCategories();
    await loadPrompts();
  } catch (e) {
    emptyEl.classList.remove("hidden");
    emptyEl.textContent = "Failed to load: " + e.message;
  }
})();
