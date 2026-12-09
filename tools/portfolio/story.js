// The story timeline: one lane per thread, one bar per repository, one tick per lab notebook
// entry. Hover or focus a bar for detail; click it to open the repository's page. While the
// reader scrolls through the experiments, the bars of the one in view stay lit.
// Served under a CSP with no inline script or style attributes: data comes from a JSON script
// element, and positions are set through the DOM, never through style attributes in markup.
(() => {
  const host = document.getElementById("tl");
  const tip = document.getElementById("tip");
  const src = document.getElementById("story-data");
  if (!host || !src) return;
  const D = JSON.parse(src.textContent);
  const NS = "http://www.w3.org/2000/svg";
  const day = (s) => new Date(s + "T12:00:00Z").getTime();
  const fmt = (s) => new Date(s + "T12:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
  const exps = Object.fromEntries(D.exps.map((x) => [x.id, x]));
  const el = (name, attrs, parent, text) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (text !== undefined) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  };
  const dated = D.repos.filter((r) => r.from && r.to);
  const lo = new Date(Math.min(...dated.map((r) => day(r.from))));
  const hi = new Date(Math.max(...dated.map((r) => day(r.to))));
  const t0 = Date.UTC(lo.getUTCFullYear(), lo.getUTCMonth(), 1);
  const t1 = Date.UTC(hi.getUTCFullYear(), hi.getUTCMonth() + 1, 1);
  let active = null;

  const draw = () => {
    const W = host.clientWidth;
    if (!W) return;
    const narrow = W < 600;
    const L = narrow ? 112 : 200, R = narrow ? 8 : 20, top = 30, rowH = narrow ? 24 : 27, laneH = narrow ? 24 : 28;
    const rows = [];
    for (const lane of D.lanes) {
      const rs = D.repos.filter((r) => r.lane === lane.id);
      if (!rs.length) continue;
      rows.push({ lane });
      rs.forEach((r) => rows.push({ lane, r }));
    }
    const H = top + rows.reduce((h, row) => h + (row.r ? rowH : laneH), 0) + 30;
    const x = (t) => L + ((W - L - R) * (t - t0)) / (t1 - t0);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: "tlsvg" });
    // months and years
    for (let t = t0; t < t1; ) {
      const d = new Date(t), m = d.getUTCMonth(), X = x(t);
      el("line", { x1: X, y1: top - 4, x2: X, y2: H - 24, class: m === 0 ? "yr" : "mo" }, svg);
      if (m === 0) el("text", { x: X + 4, y: top - 10, class: "tx yl" }, svg, String(d.getUTCFullYear()));
      else if (!narrow && m % 3 === 0) el("text", { x: X + 4, y: top - 10, class: "tx" }, svg, d.toLocaleDateString("en-GB", { month: "short", timeZone: "UTC" }));
      t = Date.UTC(d.getUTCFullYear(), m + 1, 1);
    }
    let y = top;
    for (const row of rows) {
      if (!row.r) {
        el("rect", { x: 0, y, width: W, height: laneH, class: `lb lane-${row.lane.id}` }, svg);
        el("text", { x: 8, y: y + laneH * 0.68, class: `ln lane-${row.lane.id}` }, svg, row.lane.title);
        y += laneH;
        continue;
      }
      const r = row.r;
      const g = el("g", { class: "rbar", tabindex: "0", role: "link", "data-exp": r.exp, "aria-label": `${r.name}, ${exps[r.exp].title}` }, svg);
      g.dataset.name = r.name;
      const name = narrow && r.name.length > 15 ? r.name.slice(0, 14) + "…" : r.name;
      el("text", { x: 12, y: y + rowH * 0.66, class: "rn" }, g, name);
      if (r.from && r.to) {
        const a = x(day(r.from)), b = Math.max(x(day(r.to)), a + 4), bh = Math.min(12, rowH * 0.5), by = y + (rowH - bh) / 2;
        el("rect", { x: L - 4, y, width: W - L + 4, height: rowH, class: "hit" }, g);
        el("rect", { x: a, y: by, width: b - a, height: bh, rx: 2, class: `b lane-${r.lane}${r.private ? " priv" : ""}` }, g);
        for (const t of r.ticks) {
          const X = x(day(t));
          el("line", { x1: X, y1: by - 3, x2: X, y2: by + bh + 3, class: "tk" }, g);
        }
      }
      y += rowH;
    }
    D.markers.forEach((m, i) => {
      const X = x(day(m.date)), right = X > W * 0.62;
      el("line", { x1: X, y1: top, x2: X, y2: H - 22, class: "mk" }, svg);
      el("text", { x: X + (right ? -5 : 5), y: H - 8, "text-anchor": right ? "end" : "start", class: "mkl" }, svg, narrow ? String(i + 1) : `${i + 1}  ${m.label}`);
    });
    host.replaceChildren(svg);
    light();
  };

  const repoOf = (g) => D.repos.find((r) => r.name === g.dataset.name);
  const show = (g, ev) => {
    const r = repoOf(g), x = exps[r.exp];
    tip.replaceChildren();
    const b = document.createElement("b"); b.textContent = r.name; tip.appendChild(b);
    const lines = [`Experiment ${x.n}: ${x.title}`,
                   r.from ? (r.from === r.to ? fmt(r.from) : `${fmt(r.from)} – ${fmt(r.to)}`) : "",
                   r.private ? "private repository" : `${r.n} lab notebook ${r.n === 1 ? "entry" : "entries"}`];
    for (const l of lines.filter(Boolean)) { const s = document.createElement("span"); s.textContent = l; tip.appendChild(s); }
    tip.hidden = false;
    const box = host.getBoundingClientRect(), gb = g.getBoundingClientRect();
    const px = ev && ev.clientX ? ev.clientX - box.left : gb.left - box.left + 120;
    tip.style.left = Math.max(8, Math.min(px + 14, box.width - tip.offsetWidth - 8)) + "px";
    tip.style.top = gb.bottom - box.top + host.offsetTop + 6 + "px";
  };
  const hide = () => { tip.hidden = true; };
  host.addEventListener("mousemove", (ev) => { const g = ev.target.closest(".rbar"); g ? show(g, ev) : hide(); });
  host.addEventListener("mouseleave", hide);
  host.addEventListener("focusin", (ev) => { const g = ev.target.closest(".rbar"); if (g) show(g); });
  host.addEventListener("focusout", hide);
  const open = (g) => { if (g) location.href = encodeURIComponent(g.dataset.name) + ".html"; };
  host.addEventListener("click", (ev) => open(ev.target.closest(".rbar")));
  host.addEventListener("keydown", (ev) => { if (ev.key === "Enter") open(ev.target.closest(".rbar")); });

  const light = () => {
    host.querySelectorAll(".rbar").forEach((g) => g.classList.toggle("dim", !!active && g.dataset.exp !== active));
    document.querySelectorAll(".toc a").forEach((a) => a.classList.toggle("on", a.getAttribute("href") === `#exp-${active}`));
  };
  const seen = new Map();
  const io = new IntersectionObserver((entries) => {
    for (const en of entries) seen.set(en.target.dataset.exp, en.isIntersecting ? en.intersectionRatio : 0);
    let best = null, ratio = 0;
    for (const [id, r] of seen) if (r > ratio) { best = id; ratio = r; }
    if (best !== active) { active = best; light(); }
  }, { threshold: [0, 0.15, 0.35, 0.6] });
  document.querySelectorAll("section.exp[data-exp]").forEach((s) => io.observe(s));
  const ro = new ResizeObserver(draw);
  ro.observe(host);
})();
