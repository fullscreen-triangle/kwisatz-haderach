#!/usr/bin/env python3
"""Build the public portfolio: one static page from site.toml and GitHub's public API.

The page shows where the work came from (trajectory), where it is going (goals), what a
stranger can open and try, the papers, and every public project with the span of time it
was worked on. Nothing private is read: repositories come from GitHub's public API only,
so a private repository cannot reach the site even if site.toml names it.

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


def prose(s: str) -> str:
    return e(" ".join((s or "").split()))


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
            f'<rect class="bar" x="{x0:.2f}" y="2" width="{w:.2f}" height="4" rx="1"/></svg>')


def axis_svg(ax: Axis) -> str:
    # Proportional viewBox (150 x 14, about the 9rem column) so the year labels are not stretched.
    labels = []
    for y in ax.years():
        x = 1.5 * ax.x(dt.datetime(y, 1, 1, tzinfo=UTC))
        if x < 138:
            labels.append(f'<line x1="{x:.1f}" y1="6" x2="{x:.1f}" y2="18"/><text x="{x + 3:.1f}" y="13">{y}</text>')
    return f'<svg class="axis" viewBox="0 0 150 18" aria-hidden="true">{"".join(labels)}</svg>'


def page(title: str, body: str, cfg: dict, depth: int = 0, path: str = "", head: str = "") -> str:
    """One page of the site. depth is how many folders below the root the page sits."""
    person = cfg["person"]
    now = dt.datetime.now(UTC)
    up = "../" * depth
    home = f"{up}index.html" if depth else ""
    desc = f'{person["name"]}: {person.get("headline", "")}. {" ".join(person.get("intro", "").split())}'
    links = [("path", "Path"), ("story", "Story"), ("next", "Next"), ("try", "Try"), ("products", "Products"), ("papers", "Writing"), ("projects", "Projects")]
    if not cfg.get("_stories"):
        links = [l for l in links if l[0] != "story"]
    if not cfg.get("_products"):
        links = [l for l in links if l[0] != "products"]
    nav = "".join(f'<a href="{home}#{a}">{label}</a>' for a, label in links)
    base = cfg["base_url"].rstrip("/")
    canon = f'<link rel="canonical" href="{e(base)}/{e(path)}">\n' if depth == 0 or path else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc[:300])}">
{canon}<link rel="stylesheet" href="{up}style.css">{head}
</head><body>
<nav class="top"><div class="wrap">
<a class="me" href="{home}#top">{e(person['name'])}</a>
<span>{nav}</span>
</div></nav>
{body}
<footer><div class="wrap">Built {now.day} {now:%B %Y} from public repositories and published papers.</div></footer>
</body></html>
"""


def render_stories(summaries: list[dict]) -> str:
    if not summaries:
        return ""
    cards = []
    for s in summaries:
        newest = ""
        if s.get("newest"):
            name, t = s["newest"]
            newest = f'<p class="newest">Latest change to the material {t.day} {t:%b %Y}, in {e(name)}</p>'
        hours = s.get("hours", 0)
        nums = ((f'<b>{s.get("chapters", 0)}</b> chapters · ' if s.get("chapters") else "")
                + (f'about <b>{hours:.0f} hours</b> of reading · <b>{s.get("figures", 0)}</b> interactive figures · ' if hours >= 1 else "")
                + f'<b>{s["repos"]}</b> repositories · <b>{s["entries"]:,}</b> lab notebook entries')
        cards.append(f'<a class="storycard" href="story/{e(s["id"])}/">'
                     f'<h3>{e(s["title"])}</h3><p class="sub">{e(s["subtitle"])}</p>{prose(s["lede"])}'
                     f'<p class="nums">{nums}</p>{newest}<span class="go">Open the book →</span></a>')
    return ('<section id="story"><div class="wrap"><h2>Story</h2>'
            '<p class="lead">The same years, told at length through one question. Each book is rebuilt from the '
            'repositories every hour, so it grows as the work does.</p>'
            f'<div class="stories">{"".join(cards)}</div></div></section>')


def render_hero(cfg: dict) -> str:
    person = cfg["person"]
    links = [f'<a href="{e(l["url"])}">{e(l["name"])}</a>' for l in person.get("links", [])]
    if person.get("email"):
        links.append(f'<a href="mailto:{e(person["email"])}">{e(person["email"])}</a>')
    aside = []
    now = next((s for s in cfg.get("stage", []) if s.get("now")), None)
    if now:
        aside.append(f'<div><p class="k">Now</p><p class="v">{e(now["title"])}</p><p class="s">{e(now.get("place", ""))}</p></div>')
    paper = (cfg.get("paper") or [None])[0]
    if paper:
        t = e(paper["title"])
        if paper.get("doi"):
            t = f'<a href="https://doi.org/{e(paper["doi"])}">{t}</a>'
        aside.append(f'<div><p class="k">Latest paper</p><p class="v">{t}</p><p class="s">{e(paper.get("venue", ""))}</p></div>')
    side = f'<aside class="glance">{"".join(aside)}</aside>' if aside else ""
    return (f'<header class="hero" id="top"><div class="wrap"><div class="who">'
            f'<h1>{e(person["name"])}</h1>'
            f'<p class="headline">{e(person.get("headline", ""))}</p>'
            f'<p class="role">{e(person.get("role", ""))}</p>'
            f'<p class="intro">{prose(person.get("intro", ""))}</p>'
            f'<p class="links">{"".join(links)}</p></div>{side}</div></header>')


def render_path(stages: list[dict]) -> str:
    items = []
    for s in stages:
        cls = ' class="now"' if s.get("now") else ""
        items.append(f'<li{cls}><div class="years">{e(s["years"])}</div><div class="stage">'
                     f'<h3>{e(s["title"])}</h3><p class="place">{e(s.get("place", ""))}</p>'
                     f'<p>{prose(s.get("text", ""))}</p></div></li>')
    return ('<section id="path"><div class="wrap"><h2>Path</h2>'
            '<p class="lead">From the bench to the data infrastructure, oldest first.</p>'
            f'<ol class="timeline">{"".join(items)}</ol></div></section>')


def render_goals(goals: list[dict]) -> str:
    cards = []
    for g in goals:
        title = e(g["title"])
        if g.get("url"):
            title = f'<a href="{e(g["url"])}">{title}</a>'
        ask = f'<p class="ask"><span>I want to hear from</span> {prose(g["ask"])}</p>' if g.get("ask") else ""
        cards.append(f'<article class="goal"><h3>{title}</h3><p>{prose(g.get("text", ""))}</p>{ask}</article>')
    return ('<section id="next" class="tinted"><div class="wrap"><h2>Where it is going</h2>'
            f'<div class="goals">{"".join(cards)}</div></div></section>')


def render_try(items: list[dict]) -> str:
    cards = []
    for t in items:
        code = f'<a class="code" href="{e(t["code"])}">Code</a>' if t.get("code") else ""
        cards.append(f'<article class="try"><p class="field">{e(t.get("field", ""))}</p>'
                     f'<h3><a href="{e(t["url"])}">{e(t["title"])}</a></h3><p>{prose(t.get("text", ""))}</p>'
                     f'<p class="go"><a class="open" href="{e(t["url"])}">Open</a>{code}</p></article>')
    return ('<section id="try"><div class="wrap"><h2>Things to try</h2>'
            '<p class="lead">Each of these runs in a browser. Open one and try to break it.</p>'
            f'<div class="tries">{"".join(cards)}</div></div></section>')


def render_products(book: dict | None) -> str:
    """Cards for the systems in the products book; each opens its page."""
    if not book or not book.get("pages"):
        return ""
    base = f'story/{e(book["id"])}/'
    cards = []
    for c in book["pages"]:
        href = f'{base}{e(c["slug"])}.html'
        figs = f' · {c["figures"]} interactive figures' if c["figures"] else ""
        dl = c.get("download")
        dlink = (f'<a class="code" href="download/{e(dl["name"])}" download>Download ({dl["size"] / 1e6:.0f} MB)</a>' if dl else "")
        site = c.get("site") or ""  # where the system runs, for those with an account
        slink = (f'<a class="code" href="{e(site)}">{e(site.split("://", 1)[-1].rstrip("/"))}</a>'
                 if site.startswith("https://") else "")
        cards.append(f'<article class="try"><p class="field">{e(c["field"])}</p>'
                     f'<h3><a href="{href}">{e(c["title"])}</a></h3><p>{prose(c["card"] or c["dek"])}</p>'
                     f'<p class="go"><a class="open" href="{href}">How it works</a>{slink}{dlink}<span class="pmeta">{c["mins"]} min{figs}</span></p></article>')
    return ('<section id="products" class="tinted"><div class="wrap"><h2>Products</h2>'
            '<p class="lead">Systems given, for now, to selected people. Each page explains how one works: '
            f'the theory, the machinery and its current state. <a href="{base}">All {len(book["pages"])} systems →</a></p>'
            f'<div class="tries">{"".join(cards)}</div></div></section>')


def paper_item(pp: dict) -> str:
    title = e(pp["title"])
    if pp.get("doi"):
        title = f'<a href="https://doi.org/{e(pp["doi"])}">{title}</a>'
    return (f'<li><span class="year">{e(str(pp.get("year", "")))}</span><div>{title}'
            f'<div class="venue">{e(pp.get("venue", ""))}</div></div></li>')


def book_item(bk: dict) -> str:
    title = f'<a href="{e(bk["url"])}"><cite>{e(bk["title"])}</cite></a>' if bk.get("url") else f'<cite>{e(bk["title"])}</cite>'
    venue = e(" · ".join(x for x in (bk.get("publisher", ""), "book") if x))
    if bk.get("buy"):
        venue += f' · <a href="{e(bk["buy"])}">{e(bk.get("buy_label", "Buy"))}</a>'
    return (f'<li><span class="year">{e(str(bk.get("year", "")))}</span><div>{title}'
            f'<div class="venue">{venue}</div></div></li>')


def render_papers(cfg: dict) -> str:
    papers, books = cfg.get("paper", []), cfg.get("book", [])
    if not papers and not books:
        return ""
    roles = cfg.get("roles", {})
    rev = (f'<p class="note">Reviewer for {e(", ".join(roles["reviewer"]))}.</p>' if roles.get("reviewer") else "")
    head = "Book and papers" if books else "Papers"
    book = f'<h3 class="sub">Book</h3><ol class="papers">{"".join(book_item(b) for b in books)}</ol><h3 class="sub">Papers</h3>' if books else ""
    return (f'<section id="papers"><div class="wrap"><h2>{head}</h2>{book}'
            f'<ol class="papers">{"".join(paper_item(pp) for pp in papers)}</ol>{rev}</div></section>')


def project_row(p: Project, ax: Axis) -> str:
    sites = "".join(f'<a class="site" href="{e(url)}">{e(label)}</a>' for label, url in p.sites)
    return (f'<li><a class="name" href="{e(p.url)}">{e(p.name)}</a>{span_svg(p, ax)}'
            f'<div class="what">{e(p.summary)}{(" " + sites) if sites else ""}</div></li>')


def render_projects(groups: list[tuple[dict, list[Project]]], earlier: list[Project], ax: Axis) -> str:
    parts = ['<section id="projects" class="tinted"><div class="wrap"><h2>Projects</h2>'
             '<p class="lead">Every public repository, by field. The bar runs from the first to the latest '
             'change; the name opens the code.</p>'
             f'<div class="axisrow"><span></span>{axis_svg(ax)}<span></span></div>']
    for d, ps in groups:
        parts.append(f'<div class="domain" id="{e(d["id"])}"><h3>{e(d["title"])}</h3>'
                     f'<p class="blurb">{e(d.get("blurb", ""))}</p><ul class="rows">'
                     + "".join(project_row(p, ax) for p in ps) + "</ul></div>")
    if earlier:
        parts.append(f'<details class="earlier"><summary>{len(earlier)} earlier experiments</summary><ul class="rows">'
                     + "".join(project_row(p, ax) for p in earlier) + "</ul></details>")
    parts.append("</div></section>")
    return "".join(parts)


def render_index(cfg: dict, groups: list[tuple[dict, list[Project]]], earlier: list[Project], ax: Axis) -> str:
    person = cfg["person"]
    body = [render_hero(cfg), render_path(cfg.get("stage", [])), render_stories(cfg.get("_stories", [])),
            render_goals(cfg.get("goal", [])),
            render_try(cfg.get("try", [])), render_products(cfg.get("_products")), render_papers(cfg), render_projects(groups, earlier, ax)]
    return page(f'{person["name"]} · {person.get("headline", "")}', "\n".join(b for b in body if b), cfg)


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
    """Files in <state>/downloads/ (installers, uploaded by hand, never in git) are served from /download/.
    Returns name -> size, sha256 and mtime, for the pages that offer them."""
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
    if stories:
        cfg = {**cfg, "_stories": stories, "_products": next((s for s in stories if s.get("kind") == "products"), None)}
        shell = lambda title, body, depth=2, head="": page(title, body, cfg, depth, head=head)
        try:
            built = story.build_stories(stories, cfg["owner"], public, state, tmp, shell, cfg["person"], offline=offline,
                                       downloads=downloads)
            cfg["_products"] = next((s for s in built if s.get("kind") == "products"), None)
            cfg["_stories"] = [s for s in built if s.get("kind") != "products"]
        except Exception as ex:  # a story must never take the home page down with it
            log(f"stories failed ({ex}); building without them")
            shutil.rmtree(tmp / "story", ignore_errors=True)
            cfg["_stories"] = []
            cfg["_products"] = None
        for js in ("story.js", "book.js"):
            shutil.copyfile(HERE / js, tmp / js)
        shutil.copytree(HERE / "vendor", tmp / "lib", ignore=shutil.ignore_patterns("README.md"))
    (tmp / "index.html").write_text(render_index(cfg, groups, earlier, ax), encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "style.css", tmp / "style.css")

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
