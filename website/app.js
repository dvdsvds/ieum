const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.body.dataset.root;

const toggle = (button, target) => button && (button.onclick = () => button.setAttribute("aria-expanded", target.classList.toggle("open")));
toggle($(".menu"), $("#nav"));
toggle($(".toc-toggle"), $("#side"));
addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  $$(".open").forEach((el) => el.classList.remove("open"));
  $$("[aria-expanded=true]").forEach((b) => b.setAttribute("aria-expanded", "false"));
});

const theme = $("#theme");
theme.value = document.documentElement.dataset.theme;
theme.onchange = () => { document.documentElement.dataset.theme = theme.value; try { localStorage.setItem("ieum-theme", theme.value); } catch {} };

$$(".copy").forEach((button) => button.onclick = async () => {
  const box = button.closest(".code"), code = $("[role=tabpanel]:not([hidden]) code", box) || $("code", box);
  try { await navigator.clipboard.writeText(code.textContent); button.textContent = "Copied"; } catch { button.textContent = "Failed"; }
  setTimeout(() => button.textContent = "Copy", 1500);
});

$$("[role=tablist]").forEach((list) => {
  const tabs = $$("[role=tab]", list);
  const select = (tab) => tabs.forEach((t) => {
    const on = t === tab;
    t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
  });
  tabs.forEach((tab, i) => {
    tab.onclick = () => select(tab);
    tab.onkeydown = (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length];
      select(next); next.focus();
    };
  });
});

const filter = $(".filter");
if (filter) {
  const items = $$(".tree a"), none = $(".tree-none"), opened = $$(".tree details").map((d) => d.open);
  filter.oninput = () => {
    const q = filter.value.trim().toLowerCase();
    $$(".tree details").forEach((d, i) => d.open = q ? true : opened[i]);
    items.forEach((a) => a.parentElement.hidden = q && !a.textContent.toLowerCase().includes(q));
    $$(".tree details").reverse().forEach((d) => d.parentElement.hidden = q && !$$(":scope > ul > li:not([hidden])", d).length);
    none.hidden = !q || items.some((a) => !a.parentElement.hidden);
  };
  $(".tree a[aria-current]")?.scrollIntoView({ block: "center" });
}

const links = $$(".rail a"), heads = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))));
if (links.length) {
  const mark = () => {
    let current = 0;
    heads.forEach((h, i) => { if (h.getBoundingClientRect().top < 140) current = i; });
    if (innerHeight + scrollY >= document.body.scrollHeight - 2) current = heads.length - 1;
    links.forEach((a, i) => a.classList.toggle("on", i === current));
  };
  addEventListener("scroll", mark, { passive: true }); mark();
}

const dialog = $("#search"), query = $("#q"), hits = $("#hits"), none = $("#none");
const open = () => { dialog.showModal(); query.select(); };
$(".find").onclick = open;
$(".close", dialog).onclick = () => dialog.close();
dialog.onclick = (e) => { if (e.target === dialog || e.target.closest("a")) dialog.close(); };
addEventListener("keydown", (e) => {
  const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
  if ((e.key === "/" && !typing) || (e.key === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); if (!dialog.open) open(); }
});
let active = -1;
const move = (to) => {
  const all = $$("a", hits);
  if (!all.length) return;
  active = (to + all.length) % all.length;
  all.forEach((a, i) => a.classList.toggle("on", i === active));
  all[active].scrollIntoView({ block: "nearest" });
};
query.onkeydown = (e) => {
  if (e.key === "ArrowDown") { e.preventDefault(); move(active + 1); }
  if (e.key === "ArrowUp") { e.preventDefault(); move(active - 1); }
  if (e.key === "Enter") { const a = $$("a", hits)[Math.max(active, 0)]; if (a) location.href = a.href; }
};
query.oninput = () => {
  const words = query.value.toLowerCase().split(/\s+/).filter(Boolean);
  const found = words.length ? window.SEARCH_INDEX
    .map((e) => ({ e, head: (e.t + " " + e.h).toLowerCase(), all: (e.t + " " + e.h + " " + e.s).toLowerCase() }))
    .filter((x) => words.every((w) => x.all.includes(w)))
    .sort((a, b) => words.filter((w) => b.head.includes(w)).length - words.filter((w) => a.head.includes(w)).length)
    .slice(0, 12) : [];
  active = -1;
  hits.replaceChildren(...found.map(({ e }) => {
    const li = document.createElement("li"), a = document.createElement("a"), g = document.createElement("span"), small = document.createElement("small");
    a.href = root + e.u; g.className = "g"; g.textContent = e.g; small.textContent = e.s.slice(0, 120);
    a.append(g, e.h ? `${e.t}: ${e.h}` : e.t, small); li.append(a); return li;
  }));
  none.hidden = !words.length || found.length > 0;
};
