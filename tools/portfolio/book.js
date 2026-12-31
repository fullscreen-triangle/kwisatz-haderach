// The book's reader: equations, interactive figures, and where the reader is.
// On a chapter: renders LaTeX to MathML (Temml), mounts each spectacular figure as it nears the
// screen, fills the reading bar, lights the chapter's contents, and remembers the place.
// On the contents page: marks the chapters read and offers to continue where the reader stopped.
// State lives only in this browser (localStorage); nothing is sent anywhere.
(() => {
  const meta = document.getElementById("book-data");
  if (!meta) return;
  const B = JSON.parse(meta.textContent);
  const KEY = `book:${B.book}`;
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  const save = (s) => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* private mode */ } };

  // ── equations ──
  const math = () => {
    if (!window.temml) return;
    document.querySelectorAll(".tex").forEach((el) => {
      if (el.dataset.done) return;
      const tex = el.textContent;
      try {
        temml.render(tex, el, { displayMode: el.classList.contains("d"), throwOnError: false });
        el.dataset.done = "1";
        el.setAttribute("title", tex);
      } catch { /* leaves the LaTeX source visible */ }
    });
  };
  math();

  // ── the contents page ──
  if (B.chapters) {
    const s = load();
    const read = s.read || {};
    let left = 0, done = 0;
    for (const c of B.chapters) {
      const a = document.querySelector(`.chl[data-slug="${c.slug}"]`);
      if (read[c.slug]) { done++; a && a.classList.add("read"); }
      else left += c.mins;
    }
    const at = s.at && B.chapters.find((c) => c.slug === s.at.slug);
    const resume = document.getElementById("resume");
    if (resume && (at || done)) {
      const next = at && !read[at.slug] ? at : B.chapters.find((c) => !read[c.slug]);
      const p = document.createElement("span");
      p.className = "rnote";
      p.textContent = `${done} of ${B.chapters.length} chapters read` + (left ? ` · about ${left >= 90 ? Math.round(left / 60) + " h" : left + " min"} left` : " · finished");
      resume.replaceChildren(p);
      if (next) {
        const a = document.createElement("a");
        a.className = "action begin cont";
        a.href = `${next.slug}.html`;
        a.textContent = `Continue: ${next.label}, ${next.title}`;
        resume.prepend(a);
        document.querySelector(".starts .begin:not(.cont)")?.classList.add("secondary");
      }
    }
    return;
  }

  // ── a chapter ──
  const bar = document.getElementById("rbar");
  const art = document.querySelector("article.prose");
  const state = load();
  state.read = state.read || {};
  let lastSave = 0;
  const onScroll = () => {
    if (!art) return;
    const r = art.getBoundingClientRect();
    const total = r.height - innerHeight * 0.6;
    const f = Math.max(0, Math.min(1, -r.top / (total > 0 ? total : 1)));
    if (bar) bar.style.width = (f * 100).toFixed(1) + "%";
    const now = Date.now();
    if (now - lastSave > 1500) {
      lastSave = now;
      state.at = { slug: B.slug, f: Math.round(f * 1000) / 1000, t: now };
      save(state);
    }
  };
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // reaching the end of the chapter marks it read
  const end = document.getElementById("chend");
  if (end) new IntersectionObserver((es) => {
    if (es.some((x) => x.isIntersecting) && !state.read[B.slug]) {
      state.read[B.slug] = Date.now();
      save(state);
    }
  }).observe(end);

  // the chapter's own contents follow the reader
  const links = [...document.querySelectorAll(".ctoc a")];
  const heads = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1)))).filter(Boolean);
  const spy = () => {
    let cur = null;
    for (const h of heads) if (h.getBoundingClientRect().top < innerHeight * 0.3) cur = h;
    links.forEach((a) => a.classList.toggle("on", !!cur && a.hash === "#" + cur.id));
  };
  addEventListener("scroll", spy, { passive: true });
  spy();

  // interactive figures mount as they approach, so a long chapter starts fast
  const figs = [...document.querySelectorAll(".sv[data-spec]")];
  if (figs.length) {
    const mount = (el) => {
      const lib = window.spectacularNotebook;
      if (!lib) return false;
      const spec = JSON.parse(document.getElementById(el.dataset.spec).textContent);
      // on a phone, views stack in one column: side by side they are too narrow to draw
      if (el.clientWidth < 640 && spec.layout) {
        spec.layout = { ...spec.layout, columns: 1 };
        for (const v of spec.views || []) delete v.span;
      }
      el.dataset.state = "loading";
      lib.show(el, { spec }).then((r) => {
        el.dataset.state = r && r.handle ? "ready" : "error";
        // the site has one light theme; the runtime would otherwise follow the reader's system
        el.querySelectorAll("[data-theme]").forEach((n) => { n.dataset.theme = "light"; });
      });
      return true;
    };
    const pending = new Set();
    const io = new IntersectionObserver((es) => {
      for (const x of es) if (x.isIntersecting) { io.unobserve(x.target); pending.add(x.target); }
      for (const el of [...pending]) if (mount(el)) pending.delete(el);
    }, { rootMargin: "800px 0px" });
    figs.forEach((f) => io.observe(f));
    // the runtime is a module and may arrive after this script
    let tries = 0;
    const wait = setInterval(() => {
      if (window.spectacularNotebook || ++tries > 100) {
        clearInterval(wait);
        for (const el of [...pending]) if (mount(el)) pending.delete(el);
      }
    }, 100);
  }

  // a returning reader lands where they stopped
  if (!location.hash && state.at && state.at.slug === B.slug && state.at.f > 0.03 && state.at.f < 0.97 && art) {
    const go = () => {
      const r = art.getBoundingClientRect();
      const y = scrollY + r.top + state.at.f * (r.height - innerHeight * 0.6);
      const note = document.createElement("button");
      note.className = "resume";
      note.type = "button";
      note.textContent = "Continue where you stopped ↓";
      note.addEventListener("click", () => { scrollTo({ top: y, behavior: "smooth" }); note.remove(); });
      document.body.appendChild(note);
      setTimeout(() => note.remove(), 12000);
    };
    if (document.readyState === "complete") go(); else addEventListener("load", go);
  }
})();
