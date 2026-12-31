// The search palette and a product's access dialog. Every page loads this file and
// search-index.js (the list the palette searches: pages, divisions, products, books).
// The site's content security policy allows scripts from this site only, with no inline
// script, so the list arrives as a file and markup is built through the DOM.
(() => {
  const root = (document.currentScript && document.currentScript.dataset.root) || "";
  const index = window.GROUPBENCH_INDEX || [];
  const palette = document.getElementById("palette");
  const query = document.getElementById("query");
  const results = document.getElementById("results");
  const access = document.getElementById("accessDialog");
  const mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
  const key = document.getElementById("searchKey");
  if (key && mac) key.textContent = "⌘ K";

  // a click on the dimmed page behind a dialog closes it
  const backdrop = (d) => d.addEventListener("click", (ev) => { if (ev.target === d) d.close(); });

  // ── a product's access details ──
  if (access && access.showModal) {
    backdrop(access);
    document.getElementById("closeAccess")?.addEventListener("click", () => access.close());
    document.querySelectorAll("#main [data-access]").forEach((b) => b.addEventListener("click", (ev) => {
      ev.preventDefault();  // without this script the button is a plain link to the installer
      access.showModal();
    }));
  }

  // ── search ──
  if (!palette || !palette.showModal || !query || !results) return;
  let shown = [], selected = 0;
  const draw = () => {
    const q = query.value.trim().toLowerCase();
    shown = index.filter((x) => !q || `${x.n} ${x.l}`.toLowerCase().includes(q));
    selected = Math.min(selected, Math.max(0, shown.length - 1));
    results.replaceChildren();
    if (!shown.length) {
      const p = document.createElement("p");
      p.className = "no-results";
      p.textContent = "No matching products or pages.";
      results.appendChild(p);
      return;
    }
    shown.forEach((x, i) => {
      const a = document.createElement("a");
      a.className = "result" + (i === selected ? " selected" : "");
      a.href = root + x.h;
      a.setAttribute("role", "option");
      a.setAttribute("aria-selected", i === selected ? "true" : "false");
      const name = document.createElement("strong");
      name.textContent = x.n;
      const label = document.createElement("small");
      label.textContent = x.l;
      a.append(name, label);
      results.appendChild(a);
    });
  };
  const move = (by) => {
    if (!shown.length) return;
    selected = (selected + by + shown.length) % shown.length;
    draw();
    results.children[selected]?.scrollIntoView({ block: "nearest" });
  };
  const open = () => {
    if (access && access.open) access.close();
    query.value = "";
    selected = 0;
    draw();
    palette.showModal();
    query.focus();
  };
  backdrop(palette);
  document.getElementById("searchButton")?.addEventListener("click", open);
  document.getElementById("closePalette")?.addEventListener("click", () => palette.close());
  query.addEventListener("input", () => { selected = 0; draw(); });
  query.addEventListener("keydown", (ev) => {
    if (ev.key === "ArrowDown") { ev.preventDefault(); move(1); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); move(-1); }
    else if (ev.key === "Enter" && shown[selected]) { ev.preventDefault(); location.href = root + shown[selected].h; }
  });
  addEventListener("keydown", (ev) => {
    if ((ev.ctrlKey || ev.metaKey) && !ev.altKey && ev.key.toLowerCase() === "k") {
      ev.preventDefault();
      palette.open ? palette.close() : open();
    }
  });
})();
