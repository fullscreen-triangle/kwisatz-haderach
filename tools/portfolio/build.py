#!/usr/bin/env python3
"""Build groupbench.com: a static site from site.toml, the books in stories/ and GitHub's public API.

The site has a home page, a product catalogue by division with a page per product, a research
page (books, technical publications, demonstrations, every public repository with the span of
time it was worked on) and a company page (about, people, partners). Nothing private is read:
repositories come from GitHub's public API only, so a private repository cannot reach the site
even if site.toml names it.

    python build.py --out DIR [--state DIR] [--config site.toml]

Writes DIR atomically (DIR.new, then swapped in). Exits 1 without touching DIR when no
public repository could be read, so a GitHub outage leaves the last good site up.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tomllib
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import book
import newsletter
import story

HERE = Path(__file__).resolve().parent
NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
UTC = dt.timezone.utc


def log(msg: str) -> None:
    print(f"portfolio: {msg}", file=sys.stderr)


# ── public sources ────────────────────────────────────────────────────────────

def public_repos(owner: str, state: Path, offline: bool = False) -> dict[str, dict]:
    """Owner's public, non-fork repos from GitHub's API; the last good answer on failure."""
    cache = state / "github-repos.json"
    repos: list[dict] = []
    try:
        if offline:
            raise RuntimeError("offline")
        for page in range(1, 6):
            req = urllib.request.Request(
                f"https://api.github.com/users/{owner}/repos?per_page=100&type=owner&page={page}",
                headers={"Accept": "application/vnd.github+json", "User-Agent": "portfolio-builder"})
            with urllib.request.urlopen(req, timeout=30) as r:
                batch = json.load(r)
            repos += batch
            if len(batch) < 100:
                break
        cache.write_text(json.dumps(repos), encoding="utf-8")
    except Exception as e:  # network, rate limit, bad JSON
        log(f"GitHub API unavailable ({e}); using the cached list")
        repos = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else []
    out = {}
    for r in repos:
        if r.get("private") or r.get("fork") or r.get("visibility", "public") != "public":
            continue
        if not NAME_RE.match(r.get("name", "")):
            continue
        out[r["name"]] = {
            "description": " ".join((r.get("description") or "").split()),
            "homepage": r.get("homepage") or "",
            "created": parse_time(r.get("created_at")),
            "pushed": parse_time(r.get("pushed_at")),
        }
    return out


def declared_sites(o: dict, meta: dict) -> list[tuple[str, str]]:
    """Live sites for a repo: site.toml's `sites`, else GitHub's homepage field."""
    sites = [(s["name"], s["url"]) for s in o.get("sites", [])]
    if "sites" not in o and meta.get("homepage"):  # `sites = []` means none
        sites = [("Live", meta["homepage"])]
    return [(n, u) for n, u in sites if u.startswith("https://")]


def site_answers(url: str) -> bool:
    """True if the site loads publicly: 2xx after redirects, not landing on a login page."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "portfolio-builder"})
        with urllib.request.urlopen(req, timeout=20) as r:
            final = r.geturl().lower()
            ok = 200 <= r.status < 300 and not any(w in final for w in ("login", "signin", "sso", "vercel.com/"))
    except Exception:
        ok = False
    if not ok:
        log(f"site not shown (not publicly reachable): {url}")
    return ok


def parse_time(s: str | None) -> dt.datetime | None:
    if not s:
        return None
    try:
        t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=UTC)


# ── model ─────────────────────────────────────────────────────────────────────

@dataclass
class Project:
    name: str
    domain: str
    summary: str
    url: str
    sites: list[tuple[str, str]]
    created: dt.datetime | None
    last: dt.datetime | None


@dataclass
class Axis:
    """A shared time axis for the project span bars, 0–100 across."""
    start: dt.datetime
    end: dt.datetime

    def x(self, t: dt.datetime | None) -> float:
        if t is None:
            return 0.0
        whole = (self.end - self.start).total_seconds() or 1
        return min(100.0, max(0.0, 100 * (t - self.start).total_seconds() / whole))

    def years(self) -> list[int]:
        return list(range(self.start.year, self.end.year + 1))


def axis_for(projects: list[Project], now: dt.datetime) -> Axis:
    first = min((p.created for p in projects if p.created), default=now - dt.timedelta(days=365))
    return Axis(dt.datetime(first.year, 1, 1, tzinfo=UTC), now)


# ── rendering ─────────────────────────────────────────────────────────────────

e = html.escape
crumbs = book.breadcrumb
SEARCH_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
               '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>')
NAV = [("products", "Products"), ("research", "Research"), ("company", "Company")]


def prose(s: str) -> str:
    return e(" ".join((s or "").split()))


def plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n} {one if n == 1 else (many or one + 's')}"


def company(cfg: dict) -> dict:
    """The organisation the site speaks for; site.toml's [company], with plain defaults."""
    c = {"name": "Groupbench", "title": "Research and technology", "intro": ["Independent research", "and technology."],
         "lede": "", "about": "", "scope": "", "research": "", "contact": "", "email": "", "source": "", "partners": []}
    c.update(cfg.get("company", {}))
    return c


def span_svg(p: Project, ax: Axis) -> str:
    """The time the project was worked on, from its first to its latest push, on the shared axis."""
    x0 = ax.x(p.created)
    x1 = max(ax.x(p.last), x0)
    w = max(x1 - x0, 1.2)
    ticks = "".join(f'<line x1="{ax.x(dt.datetime(y, 1, 1, tzinfo=UTC)):.2f}" y1="0" '
                    f'x2="{ax.x(dt.datetime(y, 1, 1, tzinfo=UTC)):.2f}" y2="8"/>' for y in ax.years()[1:])
    label = (f"{p.created:%b %Y} to {p.last:%b %Y}" if p.created and p.last else "")
    return (f'<svg class="span" viewBox="0 0 100 8" preserveAspectRatio="none" role="img" aria-label="{e(label)}">'
            f'<title>{e(label)}</title><rect class="track" x="0" y="3.5" width="100" height="1"/>{ticks}'
            f'<rect class="bar" x="{x0:.2f}" y="2" width="{w:.2f}" height="4"/></svg>')


def axis_svg(ax: Axis) -> str:
    # Proportional viewBox (130 x 18, the width of the span column) so the year labels are not stretched.
    labels = []
    for y in ax.years():
        x = 1.3 * ax.x(dt.datetime(y, 1, 1, tzinfo=UTC))
        if x < 112:
            labels.append(f'<line x1="{x:.1f}" y1="6" x2="{x:.1f}" y2="18"/><text x="{x + 3:.1f}" y="13">{y}</text>')
    return f'<svg class="axis" viewBox="0 0 130 18" aria-hidden="true">{"".join(labels)}</svg>'


def page(title: str | None, body: str, cfg: dict, depth: int = 0, path: str = "", head: str = "", nav: str = "",
         desc: str = "") -> str:
    """One page of the site: header, main, footer and the search palette. depth is how many folders
    below the root the page sits; nav names the header link to mark; title None is the home page."""
    co = company(cfg)
    up = "../" * depth
    full = f'{title} — {co["name"]}' if title else f'{co["name"]} — {co["title"]}'
    desc = " ".join((desc or co["lede"] or f'{co["name"]}: {co["title"]}').split())
    links = "".join(f'<a href="{up}{k}/"' + (' class="active" aria-current="page"' if k == nav else "") + f'>{label}</a>'
                    for k, label in NAV)
    base = cfg["base_url"].rstrip("/")
    canon = f'<link rel="canonical" href="{e(base)}/{e(path)}">\n' if depth == 0 or path else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc[:300])}">
{canon}<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}style.css">{head}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="header">
<a class="brand" href="{up or './'}" aria-label="{e(co['name'])}, home">{e(co['name'])}<span>.</span></a>
<nav aria-label="Primary">{links}</nav>
<button class="search-trigger" id="searchButton" type="button" aria-haspopup="dialog">{SEARCH_ICON}<span>Search</span><kbd id="searchKey">Ctrl K</kbd></button>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer><span>© {dt.datetime.now(UTC).year} {e(co['name'])}</span><div><a href="{up}company/">About</a><a href="{up}contact/">Contact</a></div></footer>
</div>
<dialog id="palette" aria-label="Search">
<div class="palette-search">{SEARCH_ICON}<input id="query" type="text" placeholder="Search products and pages" autocomplete="off" spellcheck="false" aria-label="Search products and pages" aria-controls="results"><button class="subtle" id="closePalette" type="button">Esc</button></div>
<div class="results" id="results" role="listbox"></div>
<div class="palette-footer">Use ↑ ↓ to navigate · Enter to open</div>
</dialog>
<script src="{up}search-index.js" defer></script><script src="{up}site.js" data-root="{up}" defer></script>
</body></html>
"""


# ── products ──

def product_id(slug: str) -> str:
    return slug.split("-", 1)[1] if re.match(r"^\d{2}-", slug) else slug


@dataclass
class Catalogue:
    """The products book as the site shows it: divisions in their order, each with its products."""
    book: str
    divisions: list[dict]
    products: list[dict]

    def of(self, division: str) -> list[dict]:
        return [p for p in self.products if p["division"] == division]

    def division(self, did: str) -> dict | None:
        return next((d for d in self.divisions if d["id"] == did), None)


def catalogue_of(book_summary: dict | None) -> Catalogue:
    if not book_summary:
        return Catalogue("products", [], [])
    divisions = [d for d in book_summary.get("divisions", []) if NAME_RE.match(d.get("id", ""))]
    known = {d["id"] for d in divisions}
    products = []
    for c in book_summary.get("pages", []):
        division = c.get("division") if c.get("division") in known else "other"
        products.append({**c, "id": product_id(c["slug"]), "name": c["title"], "kind": c.get("field") or c.get("label", ""),
                         "tagline": c.get("tagline") or c.get("card") or c.get("dek", ""), "division": division})
    if any(p["division"] == "other" for p in products):
        divisions = divisions + [{"id": "other", "name": "Other systems", "description": ""}]
    return Catalogue(book_summary["id"], divisions, products)


def product_row(p: dict, up: str) -> str:
    return (f'<a class="product-row" href="{up}product/{e(p["id"])}/"><strong>{e(p["name"])}</strong>'
            f'<span class="tagline">{prose(p["tagline"])}</span><span class="kind">{e(p["kind"])}</span></a>')


def render_home(cfg: dict, cat: Catalogue) -> str:
    co = company(cfg)
    intro = "<br>".join(e(line) for line in co["intro"])
    tiles = "".join(f'<a class="division-tile" href="products/{e(d["id"])}/"><strong>{e(d["name"])}</strong>'
                    f'<small>{plural(len(cat.of(d["id"])), "product")}</small></a>' for d in cat.divisions)
    grid = f'<div class="division-grid" aria-label="Product divisions">{tiles}</div>' if tiles else ""
    body = (f'<section class="home"><h1 class="home-title">{e(co["name"])}.</h1>'
            f'<div class="home-intro"><p>{intro}</p><a class="action" href="products/">Explore products</a></div>{grid}</section>')
    return page(None, body, cfg)


def render_catalogue(cfg: dict, cat: Catalogue, chosen: dict | None = None) -> str:
    depth = 2 if chosen else 1
    up = "../" * depth
    lede = (chosen or {}).get("description") or company(cfg).get("products") or ""
    here = lambda on: ' class="active" aria-current="page"' if on else ""
    filters = (f'<a href="{up}products/"{here(not chosen)}>All products <small>{len(cat.products)}</small></a>'
               + "".join(f'<a href="{up}products/{e(d["id"])}/"{here(chosen is d)}>{e(d["name"])} '
                         f'<small>{len(cat.of(d["id"]))}</small></a>' for d in cat.divisions))
    groups = "".join(f'<section class="list-group"><h2>{e(d["name"])}</h2>'
                     + "".join(product_row(p, up) for p in cat.of(d["id"])) + "</section>"
                     for d in ([chosen] if chosen else cat.divisions))
    body = (f'<section class="page"><div class="page-heading"><h1>Products.</h1><p class="lede">{prose(lede)}</p></div>'
            f'<div class="catalogue"><nav class="filters" aria-label="Product categories">{filters}</nav><div>{groups}</div></div></section>')
    path = f'products/{chosen["id"]}/' if chosen else "products/"
    return page("Products", body, cfg, depth, path=path, nav="products", desc=lede)


def render_product(cfg: dict, cat: Catalogue, p: dict) -> str:
    up = "../../"
    d = cat.division(p["division"]) or {"id": p["division"], "name": "Products"}
    docs = f'{up}story/{e(cat.book)}/{e(p["slug"])}.html'
    dl, site = p.get("download"), p.get("site") or ""
    site = site if site.startswith("https://") else ""
    host = site.split("://", 1)[-1].rstrip("/")
    acts = []
    if dl:
        acts.append(f'<a class="action" href="{up}download/{e(dl["name"])}" data-access download>Download</a>')
        if site:
            acts.append(f'<a class="action secondary" href="{e(site)}">Open application</a>')
    elif site:
        acts.append(f'<a class="action" href="{e(site)}">Open application</a>')
    acts.append(f'<a class="action{" secondary" if acts else ""}" href="{docs}">Product documentation</a>')

    more = prose(p.get("dek", "")) if p.get("dek") and p.get("dek") != p["tagline"] else ""
    summary = prose(p.get("card") or p.get("dek", ""))
    if summary == prose(p["tagline"]):
        summary, more = more or summary, ""
    sections = "".join(f'<li><a href="{docs}#{e(hid)}"><span>{book.inline(text)}</span></a></li>' for hid, text in p.get("sections", []))
    left = (f'<h2>Overview</h2><p class="summary">{summary}</p>' + (f'<p class="more">{more}</p>' if more else "")
            + (f'<h2 class="next">In the documentation</h2><ul class="highlights">{sections}</ul>' if sections else ""))

    rows = [("Division", f'<a href="{up}products/{e(d["id"])}/">{e(d["name"])}</a>')]
    if dl:
        rows.append(("Delivery", e(dl["platform"] or "Installer")))
        rows.append(("Access", '<button class="linklike" type="button" data-access>Installer details</button>'
                     + (f'<small><a href="{e(site)}">{e(host)}</a></small>' if site else "")))
    elif site:
        rows.append(("Delivery", "Online application"))
        rows.append(("Access", f'<a href="{e(site)}">{e(host)}</a>'))
    else:
        if p.get("delivery"):
            rows.append(("Delivery", e(p["delivery"])))
        rows.append(("Access", f'<a href="{up}contact/">Contact {e(company(cfg)["name"])}</a>'))
    if dl and dl.get("version"):
        since = f'<small>Released {day(dt.date.fromisoformat(dl["released"]))}</small>' if dl.get("released") else ""
        rows.insert(1, ("Version", e(dl["version"]) + since))
    figs = f' · {plural(p["figures"], "interactive figure")}' if p.get("figures") else ""
    said = book.edition_line(p.get("edition"))
    rows.append(("Technical documentation", f'<a href="{docs}">Full documentation</a><small>{p["mins"]} min read{figs}</small>'
                 + (f'<small class="edition">{e(said)}</small>' if said else "")))
    news = [i for i in cfg.get("_issues", []) if str(i.get("story", "")).startswith(f'release/{p["id"]}/')][:3]
    if news:
        rows.append(("News", "".join(f'<a href="{up}newsletter/{e(i["slug"])}/">{e(i["title"])}</a><small>{day(i["date"])}</small>'
                                     for i in news)))
    meta = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)

    dialog = ""
    if dl:
        name = dl["name"].rsplit("/", 1)[-1]
        dialog = (f'<dialog id="accessDialog" aria-labelledby="accessTitle"><div class="dialog-top"><h2 id="accessTitle">{e(p["name"])} — access</h2>'
                  f'<button class="subtle" id="closeAccess" type="button">Close</button></div><div id="accessContent">'
                  f'<p>Installer for {e(dl["platform"] or "this system")}.</p><dl class="meta-list">'
                  f'<div><dt>File</dt><dd class="anywhere">{e(name)}</dd></div><div><dt>Size</dt><dd>{dl["size"] / 1e6:.1f} MB</dd></div>'
                  f'<div><dt>SHA-256</dt><dd class="hash">{e(dl["sha256"])}</dd></div></dl>'
                  f'<a class="action" href="{up}download/{e(dl["name"])}" download>Download installer</a></div></dialog>')
    long = " class=\"long\"" if len(p["name"]) > 14 else ""
    trail = crumbs([(company(cfg)["name"], up), ("Products", f"{up}products/"), (d["name"], f'{up}products/{d["id"]}/')])
    body = (f'<section class="page">{trail}<div class="product-hero"><p class="eyebrow">{e(p["kind"])}</p>'
            f'<h1{long}>{e(p["name"])}.</h1><p class="lede">{prose(p["tagline"])}</p><div class="actions">{"".join(acts)}</div></div>'
            f'<div class="product-content"><div>{left}</div><div><h2>Product information</h2><dl class="meta-list">{meta}</dl></div></div>'
            f'</section>{dialog}')
    return page(p["name"], body, cfg, 2, path=f'product/{p["id"]}/', nav="products", desc=p.get("card") or p["tagline"])


# ── research ──

def book_card(bk: dict) -> str:
    """A printed book, as a card that opens where it is sold or read."""
    inner = (f'<span class="eyebrow">Book</span><h2><cite>{e(bk["title"])}</cite></h2>'
             + (f'<p>{e(bk["subtitle"])}</p>' if bk.get("subtitle") else ""))
    if not bk.get("url", "").startswith("https://"):
        return f'<div class="reading-link wide">{inner}</div>'
    return (f'<a class="reading-link wide" href="{e(bk["url"])}">{inner}'
            f'<span class="action secondary">{e(bk.get("link_label", "Open"))}</span></a>')


def story_card(s: dict, up: str) -> str:
    hours = s.get("hours", 0)
    nums = [plural(s["chapters"], "chapter")] if s.get("chapters") else []
    if hours >= 1:
        nums += [f"about {hours:.0f} hours of reading", plural(s.get("figures", 0), "interactive figure")]
    nums.append(plural(s["repos"], "repository", "repositories"))
    return (f'<a class="reading-link wide" href="{up}story/{e(s["id"])}/"><span class="eyebrow">Book</span>'
            f'<h2>{e(s["title"])}</h2><p>{e(s["subtitle"])}</p><p class="nums">{e(" · ".join(nums))}</p>'
            f'<span class="action secondary">Open the book</span></a>')


def render_research(cfg: dict, cat: Catalogue) -> str:
    co, up = company(cfg), "../"
    cards = [story_card(s, up) for s in cfg.get("_stories", [])] + [book_card(b) for b in cfg.get("book", [])]
    featured = cfg.get("research", {}).get("featured", [])
    for p in (p for pid in featured for p in cat.products if p["id"] == pid):
        cards.append(f'<a class="reading-link" href="{up}story/{e(cat.book)}/{e(p["slug"])}.html"><span class="eyebrow">Technical publication</span>'
                     f'<h2>{e(p["name"])}</h2><p>{prose(p["tagline"])}</p><span class="action secondary">Read overview</span></a>')
    tries = "".join(f'<a class="product-row" href="{e(t["url"])}"><strong>{e(t["title"])}</strong>'
                    f'<span class="tagline">{prose(t.get("text", ""))}</span></a>' for t in cfg.get("try", []))
    demos = (f'<section class="section" id="demonstrations"><h2>Demonstrations<small>Each runs in a browser.</small></h2>'
             f'<div>{tries}</div></section>') if tries else ""
    rows = [("repositories/", "Source repositories", "Every public repository, by field, with the time it was worked on")]
    if co["source"]:
        rows.append((co["source"], "GitHub", "Open-source research and software"))
    resources = "".join(f'<a class="product-row" href="{e(u)}"><strong>{e(n)}</strong><span class="tagline">{e(t)}</span></a>'
                        for u, n, t in rows)
    body = (f'<section class="page"><div class="page-heading"><h1>Research.</h1><p class="lede">{prose(co["research"])}</p></div>'
            + (f'<div class="reading-links">{"".join(cards)}</div>' if cards else "")
            + render_news_section(cfg.get("_issues", []), up) + demos
            + f'<section class="section" id="resources"><h2>Research resources</h2><div>{resources}</div></section></section>')
    return page("Research", body, cfg, 1, path="research/", nav="research", desc=co["research"])


def project_row(p: Project, ax: Axis) -> str:
    sites = "".join(f'<a class="site" href="{e(url)}">{e(label)}</a>' for label, url in p.sites)
    return (f'<li class="repo-row"><a class="name" href="{e(p.url)}">{e(p.name)}</a>{span_svg(p, ax)}'
            f'<div class="what">{e(p.summary)}{sites}</div></li>')


def render_repositories(cfg: dict, groups: list[tuple[dict, list[Project]]], earlier: list[Project], ax: Axis) -> str:
    up = "../../"
    lede = "Every public repository, by field. The bar runs from the first to the latest change; the name opens the code."
    filters = "".join(f'<a href="#{e(d["id"])}">{e(d["title"])} <small>{len(ps)}</small></a>' for d, ps in groups)
    parts = [f'<div class="axisrow"><span></span>{axis_svg(ax)}<span></span></div>']
    for d, ps in groups:
        parts.append(f'<section class="list-group" id="{e(d["id"])}"><h2>{e(d["title"])}</h2>'
                     + (f'<p class="blurb">{e(d["blurb"])}</p>' if d.get("blurb") else "")
                     + '<ul>' + "".join(project_row(p, ax) for p in ps) + "</ul></section>")
    if earlier:
        parts.append(f'<details class="earlier"><summary>{plural(len(earlier), "earlier experiment")}</summary><ul>'
                     + "".join(project_row(p, ax) for p in earlier) + "</ul></details>")
    trail = crumbs([(company(cfg)["name"], up), ("Research", f"{up}research/")])
    body = (f'<section class="page">{trail}<div class="page-heading"><h1>Repositories.</h1><p class="lede">{lede}</p></div>'
            f'<div class="catalogue"><nav class="filters" aria-label="Fields">{filters}</nav><div>{"".join(parts)}</div></div></section>')
    return page("Repositories", body, cfg, 2, path="research/repositories/", nav="research", desc=lede)


# ── newsletter: stories written when the records filled a profile (newsletter.py) ──

def day(d: dt.date) -> str:
    return f"{d.day} {d:%B %Y}"


def issue_row(i: dict, up: str) -> str:
    return (f'<a class="product-row" href="{up}newsletter/{e(i["slug"])}/"><strong>{e(i["title"])}</strong>'
            f'<span class="tagline">{prose(i.get("dek", ""))}</span><span class="kind">{day(i["date"])}</span></a>')


def render_news_section(issues: list[dict], up: str, most: int = 5) -> str:
    if not issues:
        return ""
    rows = "".join(issue_row(i, up) for i in issues[:most])
    more = (f'<p class="note"><a href="{up}newsletter/">All {len(issues)} issues</a></p>' if len(issues) > most else "")
    return (f'<section class="section" id="newsletter"><h2><a href="{up}newsletter/">Newsletter</a>'
            f'<small>Written when the public record carries the whole story.</small></h2><div>{rows}{more}</div></section>')


def render_newsletter(cfg: dict, issues: list[dict]) -> str:
    co, up = company(cfg), "../"
    lede = co.get("newsletter", "")
    trail = crumbs([(co["name"], up), ("Research", f"{up}research/")])
    body = (f'<section class="page">{trail}<div class="page-heading"><h1>Newsletter.</h1><p class="lede">{prose(lede)}</p></div>'
            f'<div class="body-content wide">{"".join(issue_row(i, up) for i in issues)}</div></section>')
    return page("Newsletter", body, cfg, 1, path="newsletter/", nav="research", desc=lede)


def render_issue(cfg: dict, i: dict) -> str:
    co, up = company(cfg), "../../"
    doc = book.render(i["body"], book.Ctx())
    toc = "".join(f'<a href="#{hid}">{book.inline(t)}</a>' for lv, hid, t in doc.headings if lv == 2)
    trail = crumbs([(co["name"], up), ("Research", f"{up}research/"), ("Newsletter", f"{up}newsletter/")])
    long = ' class="long"' if len(i["title"]) > 24 else ""
    body = (f'<section class="page">{trail}<div class="reader book"><aside><strong>On this page</strong>{toc}</aside>'
            f'<article class="prose"><header class="chead"><p class="eyebrow">{day(i["date"])}</p><h1{long}>{e(i["title"])}</h1>'
            f'<p class="lede">{prose(i.get("dek", ""))}</p></header>{doc.html}{doc.notes}'
            f'<nav class="pn"><a href="{up}newsletter/">← All issues</a><span></span></nav></article></div></section>')
    return page(i["title"], body, cfg, 2, path=f'newsletter/{i["slug"]}/', nav="research", desc=i.get("dek", ""))


# ── company and contact ──

def render_people(people: list[dict]) -> str:
    """Who the organisation is: a name, a role and at most one short paragraph each."""
    items = "".join(f'<li class="entry"><div><strong>{e(x["name"])}</strong>'
                    + (f'<p class="sub">{e(x["role"])}</p>' if x.get("role") else "")
                    + (f'<p class="more">{prose(x["text"])}</p>' if x.get("text") else "") + "</div></li>"
                    for x in people if x.get("name"))
    return f'<section class="section" id="people"><h2>People</h2><ol class="entries flat">{items}</ol></section>' if items else ""


def render_partners(co: dict) -> str:
    names = [e(n) for n in co["partners"]]
    if not names:
        return ""
    listed = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    return (f'<section class="section" id="partners"><h2>Partners</h2><div><p class="summary">{e(co["name"])} works in strong '
            f'partnership with {listed}.</p></div></section>')


def render_company(cfg: dict) -> str:
    co, up = company(cfg), "../"
    rows = [("General and product enquiries", f'<a href="{up}contact/">Contact {e(co["name"])}</a>')]
    if co["source"]:
        rows.append(("Source repositories", f'<a href="{e(co["source"])}">{e(co["source"].split("://", 1)[-1])}</a>'))
    meta = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
    body = (f'<section class="page"><div class="page-heading"><h1>Company.</h1><p class="lede">{prose(co["lede"])}</p></div>'
            f'<div class="product-content ruled"><div><h2>About</h2><p class="summary">{prose(co["about"])}</p>'
            f'<p class="more">{prose(co["scope"])}</p><div class="actions"><a class="action secondary" href="{up}products/">Products</a>'
            f'<a class="action secondary" href="{up}research/">Research</a></div></div>'
            f'<div><h2>Contact</h2><dl class="meta-list">{meta}</dl></div></div>'
            + render_people(cfg.get("people", [])) + render_partners(co) + "</section>")
    return page("Company", body, cfg, 1, path="company/", nav="company", desc=co["lede"])


def render_contact(cfg: dict) -> str:
    co = company(cfg)
    mail = co["email"]
    source = (f'<div><h2>Source repositories</h2><dl class="meta-list"><div><dt>GitHub</dt><dd><a href="{e(co["source"])}">'
              f'{e(co["source"].split("://", 1)[-1])}</a></dd></div></dl></div>' if co["source"] else "<div></div>")
    body = (f'<section class="page"><div class="page-heading"><h1>Contact.</h1><p class="lede">{prose(co["contact"])}</p></div>'
            f'<div class="product-content ruled"><div><h2>{e(co["name"])}</h2>'
            + (f'<p class="summary">Write to <a href="mailto:{e(mail)}">{e(mail)}</a>.</p>'
               f'<div class="actions"><a class="action" href="mailto:{e(mail)}">Write an email</a></div>' if mail else "")
            + f"</div>{source}</div></section>")
    return page("Contact", body, cfg, 1, path="contact/", nav="company", desc=co["contact"])


def search_index(cfg: dict, cat: Catalogue) -> str:
    """What the search palette lists, as a script the pages load: name, label, address from the root."""
    co = company(cfg)
    items = [("Products", "Product directory", "products/"), ("Research", "Publications and research", "research/"),
             ("Company", f'About {co["name"]}', "company/"), ("Contact", "Enquiries", "contact/")]
    items += [(d["name"], "Product division", f'products/{d["id"]}/') for d in cat.divisions]
    items += [(p["name"], p["tagline"], f'product/{p["id"]}/') for p in cat.products]
    items += [(s["title"], "Book", f'story/{s["id"]}/') for s in cfg.get("_stories", [])]
    if cfg.get("_issues"):
        items.append(("Newsletter", "News of the systems", "newsletter/"))
        items += [(i["title"], f'News, {day(i["date"])}', f'newsletter/{i["slug"]}/') for i in cfg["_issues"]]
    items.append(("Repositories", "Source repositories", "research/repositories/"))
    rows = [{"n": n, "l": " ".join(l.split()), "h": h} for n, l, h in items]
    return "window.GROUPBENCH_INDEX=" + json.dumps(rows, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c") + ";\n"


# ── assembly ──────────────────────────────────────────────────────────────────

def collect(cfg: dict, public: dict[str, dict], now: dt.datetime) -> tuple[list[tuple[dict, list[Project]]], list[Project], list[Project]]:
    """Projects grouped by domain, plus unplaced repos not pushed for a year ("earlier")."""
    owner = cfg["owner"]
    overrides = cfg.get("repo", {})
    placed: dict[str, str] = {}
    for d in cfg.get("domain", []):
        for name in d.get("repos", []):
            placed.setdefault(name, d["id"])
    projects, earlier = [], []
    year_ago = now - dt.timedelta(days=365)
    for name, meta in sorted(public.items()):
        o = overrides.get(name, {})
        if o.get("hide"):
            continue
        p = Project(name=name, domain=placed.get(name, ""), summary=o.get("summary") or meta["description"],
                    url=f"https://github.com/{owner}/{name}", sites=declared_sites(o, meta),
                    created=meta.get("created"), last=meta.get("pushed"))
        if not p.domain and (not p.last or p.last < year_ago):
            earlier.append(p)
            continue
        p.domain = p.domain or "other"
        projects.append(p)
    domains = list(cfg.get("domain", [])) + [{"id": "other", "title": "Other work",
                                               "blurb": "Recent public repositories not yet sorted into a field."}]
    key = lambda p: p.created or now
    groups = []
    for d in domains:
        ps = sorted((p for p in projects if p.domain == d["id"]), key=key)
        if ps:
            groups.append((d, ps))
    earlier.sort(key=key)
    return groups, earlier, projects + earlier


def publish_downloads(state: Path, out: Path) -> dict:
    """Files in <state>/downloads/ (installers, uploaded by hand, never in git) are served from /download/,
    with an index of them at /download/index.json. Returns name -> size, sha256 and mtime, for the pages
    that offer them."""
    src = state / "downloads"
    found = {}
    files = (sorted(src.glob("*")) + sorted(src.glob("*/*"))) if src.is_dir() else []
    for f in files:
        rel = f.relative_to(src).as_posix()
        if not f.is_file() or not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", part) for part in rel.split("/")):
            continue
        (out / "download" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out / "download" / rel)
        h = hashlib.sha256()
        with f.open("rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        found[rel] = {"size": f.stat().st_size, "sha256": h.hexdigest(), "mtime": f.stat().st_mtime}
    for rel, d in found.items():
        # A channel file beside an offered file (<folder>/latest.json) says when it was released. It is
        # believed only for the file whose SHA-256 it names.
        channel = found.get(rel.rsplit("/", 1)[0] + "/latest.json") if "/" in rel and not rel.endswith(".json") else None
        if channel:
            try:
                text = (src / rel).with_name("latest.json").read_text(encoding="utf-8-sig")
                said = json.loads(text)
            except (OSError, ValueError):
                continue
            day_said = said.get("released") if isinstance(said, dict) else None
            if d["sha256"] in text and isinstance(day_said, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_said):
                d["released"] = day_said
    if found:
        # What is offered, as a record anyone can read: each file with the size and the SHA-256 computed
        # here from its bytes. The newsletter reads it as a witness that does not rest on a publisher's word.
        index = [{"name": n, "size": d["size"], "sha256": d["sha256"],
                  "modified": dt.datetime.fromtimestamp(d["mtime"], UTC).date().isoformat()} for n, d in sorted(found.items())]
        (out / "download" / "index.json").write_text(json.dumps({"format": "groupbench-downloads/0", "files": index}, indent=1) + "\n",
                                                     encoding="utf-8", newline="\n")
    return found


def build(cfg: dict, state: Path, out: Path, offline: bool = False) -> int:
    now = dt.datetime.now(UTC)
    public = public_repos(cfg["owner"], state, offline)
    if not public:
        log("no public repositories could be read; keeping the existing site")
        return 1
    groups, earlier, every = collect(cfg, public, now)
    if not offline:
        for p in every:
            p.sites = [(label, url) for label, url in p.sites if site_answers(url)]
        cfg = {**cfg, "try": [t for t in cfg.get("try", []) if site_answers(t["url"])]}
    ax = axis_for(every, now)

    tmp = out.with_name(out.name + ".new")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    downloads = publish_downloads(state, tmp)
    stories = story.load_stories(HERE)
    cfg = {**cfg, "_stories": [], "_products": None}
    if stories:
        shell = lambda title, body, depth=2, head="", nav="research", desc="": page(title, body, cfg, depth, head=head, nav=nav, desc=desc)
        try:
            built = story.build_stories(stories, cfg["owner"], public, state, tmp, shell, company(cfg), offline=offline,
                                       downloads=downloads)
            cfg["_products"] = next((s for s in built if s.get("kind") == "products"), None)
            cfg["_stories"] = [s for s in built if s.get("kind") != "products"]
        except Exception as ex:  # a story must never take the rest of the site down with it
            log(f"stories failed ({ex}); building without them")
            shutil.rmtree(tmp / "story", ignore_errors=True)
        for js in ("story.js", "book.js"):
            shutil.copyfile(HERE / js, tmp / js)
        shutil.copytree(HERE / "vendor", tmp / "lib", ignore=shutil.ignore_patterns("README.md"))
    cat = catalogue_of(cfg["_products"])
    cfg["_issues"] = newsletter.load_issues(HERE / "newsletter" / "issues")

    def write(rel: str, text: str) -> None:
        f = tmp / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8", newline="\n")

    write("index.html", render_home(cfg, cat))
    write("products/index.html", render_catalogue(cfg, cat))
    for d in cat.divisions:
        write(f'products/{d["id"]}/index.html', render_catalogue(cfg, cat, d))
    for p in cat.products:
        write(f'product/{p["id"]}/index.html', render_product(cfg, cat, p))
    write("research/index.html", render_research(cfg, cat))
    write("research/repositories/index.html", render_repositories(cfg, groups, earlier, ax))
    write("company/index.html", render_company(cfg))
    write("contact/index.html", render_contact(cfg))
    if cfg["_issues"]:
        write("newsletter/index.html", render_newsletter(cfg, cfg["_issues"]))
        for i in cfg["_issues"]:
            write(f'newsletter/{i["slug"]}/index.html', render_issue(cfg, i))
    write("search-index.js", search_index(cfg, cat))
    for f in ("style.css", "site.js", "favicon.svg"):
        shutil.copyfile(HERE / f, tmp / f)

    old = out.with_name(out.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if out.exists():
        out.rename(old)
    tmp.rename(out)
    shutil.rmtree(old, ignore_errors=True)
    log(f"{sum(len(ps) for _, ps in groups)} projects, {len(earlier)} earlier -> {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, default=HERE / "site.toml")
    ap.add_argument("--state", type=Path, default=Path(os.environ.get("PORTFOLIO_STATE", HERE / ".state")))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--offline", action="store_true", help="use the cached repo list, fetch nothing")
    ap.add_argument("--base-url", default=os.environ.get("PORTFOLIO_BASE_URL"),
                    help="public address of the site (overrides base_url in the config)")
    a = ap.parse_args()
    cfg = tomllib.loads(a.config.read_text(encoding="utf-8"))
    if a.base_url:
        cfg["base_url"] = a.base_url
    a.state.mkdir(parents=True, exist_ok=True)
    return build(cfg, a.state, a.out.resolve(), offline=a.offline)


if __name__ == "__main__":
    sys.exit(main())
