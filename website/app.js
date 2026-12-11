const $ = (s) => document.querySelector(s), $$ = (s) => document.querySelectorAll(s);

const menu = $(".menu");
menu.onclick = () => menu.setAttribute("aria-expanded", $("#nav").classList.toggle("open"));
if (matchMedia("(max-width: 48rem)").matches && $(".side details")) $(".side details").open = false;

$$(".copy").forEach((button) => button.onclick = async () => {
  const code = button.closest("figure").querySelector("code").textContent;
  try { await navigator.clipboard.writeText(code); button.textContent = "Copied"; } catch { button.textContent = "Copy failed"; }
  setTimeout(() => button.textContent = "Copy", 1500);
});

const links = [...$$(".toc a")], heads = links.map((a) => document.getElementById(a.hash.slice(1)));
const mark = () => {
  let current = 0;
  heads.forEach((h, i) => { if (h.getBoundingClientRect().top < 120) current = i; });
  if (innerHeight + scrollY >= document.body.scrollHeight - 2) current = heads.length - 1;
  links.forEach((a, i) => a.classList.toggle("on", i === current));
};
if (links.length) { addEventListener("scroll", mark, { passive: true }); mark(); }

const dialog = $("#search"), query = $("#q"), hits = $("#hits"), none = $("#none"), root = document.body.dataset.root;
const open = () => { dialog.showModal(); query.select(); };
$(".find").onclick = open;
addEventListener("keydown", (e) => {
  const typing = /INPUT|TEXTAREA/.test(document.activeElement.tagName);
  if ((e.key === "/" && !typing) || (e.key === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); if (!dialog.open) open(); }
});
dialog.onclick = (e) => { if (e.target === dialog || e.target.closest("a")) dialog.close(); };
query.oninput = () => {
  const words = query.value.toLowerCase().split(/\s+/).filter(Boolean);
  const found = words.length ? window.SEARCH_INDEX
    .map((e) => ({ e, head: (e.t + " " + e.h).toLowerCase(), all: (e.t + " " + e.h + " " + e.s).toLowerCase() }))
    .filter((x) => words.every((w) => x.all.includes(w)))
    .sort((a, b) => words.filter((w) => b.head.includes(w)).length - words.filter((w) => a.head.includes(w)).length)
    .slice(0, 12) : [];
  hits.replaceChildren(...found.map(({ e }) => {
    const li = document.createElement("li"), a = document.createElement("a"), small = document.createElement("small");
    a.href = root + e.u; a.textContent = e.h ? `${e.t}: ${e.h}` : e.t; small.textContent = e.s.slice(0, 100);
    a.append(small); li.append(a); return li;
  }));
  none.hidden = !words.length || found.length > 0;
};
