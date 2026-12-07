#!/usr/bin/env python3
"""Build the public portfolio: static HTML and an Atom feed from public data only.

Repositories come from GitHub's public API and from anonymous `git fetch` with every
git config file and credential helper switched off, so a private repository cannot reach
the site even if site.toml names it. The desk's backend is never asked for anything.

    python build.py --out DIR [--state DIR] [--config site.toml]

Writes DIR atomically (DIR.new, then swapped in). Exits 1 without touching DIR when no
public repository could be read, so a GitHub outage leaves the last good site up.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tomllib
import urllib.request
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEKS = 26
NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")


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
            "pushed": parse_time(r.get("pushed_at")),
            "archived": bool(r.get("archived")),
        }
    return out


def git_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ASKPASS="", SSH_ASKPASS="")
    return env


def git(*args: str, timeout: int = 300) -> str:
    # credential.helper= empties the helper list; no config file is read (git_env).
    cmd = ["git", "-c", "credential.helper=", "-c", "protocol.allow=never",
           "-c", "protocol.https.allow=always", *args]
    p = subprocess.run(cmd, env=git_env(), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip().splitlines()[-1] if p.stderr.strip() else f"git exit {p.returncode}")
    return p.stdout


def sync(owner: str, name: str, clones: Path) -> Path:
    """Anonymous treeless mirror of the repo's branches (commits only, no file contents)."""
    d = clones / f"{name}.git"
    url = f"https://github.com/{owner}/{name}.git"
    if not (d / "HEAD").exists():
        shutil.rmtree(d, ignore_errors=True)
        git("clone", "--bare", "--filter=blob:none", "--quiet", url, str(d))
    else:
        git("-C", str(d), "fetch", "--quiet", "--prune", "--filter=blob:none", url,
            "+refs/heads/*:refs/heads/*")
    return d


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


@dataclass
class Commit:
    when: dt.datetime
    subject: str


def commits(repo: Path, since: dt.datetime) -> tuple[list[Commit], dt.datetime | None]:
    out = git("-C", str(repo), "log", "HEAD", "--no-merges", f"--since={since.isoformat()}",
              "--format=%cI%x1f%s", timeout=120)
    cs = []
    for line in out.splitlines():
        when, _, subject = line.partition("\x1f")
        t = parse_time(when)
        if t:
            cs.append(Commit(t, subject.strip()))
    last = cs[0].when if cs else parse_time(
        git("-C", str(repo), "log", "-1", "--format=%cI", "HEAD", timeout=60).strip())
    return cs, last


def parse_time(s: str | None) -> dt.datetime | None:
    if not s:
        return None
    try:
        t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


# ── model ─────────────────────────────────────────────────────────────────────

@dataclass
class Project:
    name: str
    domain: str
    summary: str
    url: str
    sites: list[tuple[str, str]]
    last: dt.datetime | None
    subjects: bool = True
    commits: list[Commit] = field(default_factory=list)
    page: bool = True

    def weekly(self, now: dt.datetime) -> list[int]:
        w = [0] * WEEKS
        for c in self.commits:
            i = (now - c.when).days // 7
            if 0 <= i < WEEKS:
                w[WEEKS - 1 - i] += 1
        return w


@dataclass
class Update:
    day: dt.date
    when: dt.datetime
    project: Project
    subjects: list[str]


def updates(projects: list[Project]) -> list[Update]:
    by: dict[tuple[str, dt.date], list[Commit]] = defaultdict(list)
    index = {p.name: p for p in projects}
    for p in projects:
        for c in p.commits:
            by[(p.name, c.when.date())].append(c)
    ups = [Update(day, max(c.when for c in cs), index[name], [c.subject for c in sorted(cs, key=lambda c: c.when)])
           for (name, day), cs in by.items()]
    ups.sort(key=lambda u: u.when, reverse=True)
    return ups


# ── rendering ─────────────────────────────────────────────────────────────────

e = html.escape


def day(d: dt.date | dt.datetime | None) -> str:
    return f"{d.day} {d:%b %Y}" if d else ""


def spark(counts: list[int]) -> str:
    top = max(counts) or 1
    bars = []
    for i, n in enumerate(counts):
        if n:
            h = max(2, round(16 * math.sqrt(n / top)))
            bars.append(f'<rect x="{i * 4}" y="{18 - h}" width="3" height="{h}"/>')
    title = f"{sum(counts)} commits in the last {WEEKS} weeks"
    return (f'<svg class="spark" viewBox="0 0 {WEEKS * 4} 18" width="{WEEKS * 4}" height="18" '
            f'role="img" aria-label="{title}"><title>{title}</title>'
            f'<line x1="0" y1="17.5" x2="{WEEKS * 4}" y2="17.5"/>{"".join(bars)}</svg>')


def page(title: str, body: str, cfg: dict, depth: int = 0) -> str:
    up = "../" * depth
    person = cfg["person"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(person['role'])}">
<link rel="stylesheet" href="{up}style.css">
<link rel="alternate" type="application/atom+xml" title="{e(person['name'])}: updates" href="{up}feed.xml">
</head><body>
<header><a class="me" href="{up}index.html">{e(person['name'])}</a>
<nav><a href="{up}index.html#work">Work</a><a href="{up}updates.html">Updates</a><a href="{up}index.html#papers">Papers</a><a href="{up}feed.xml">Feed</a></nav></header>
<main>
{body}
</main>
<footer>Built from public repositories on {day(dt.datetime.now(dt.timezone.utc))}. <a href="{up}feed.xml">Atom feed</a></footer>
</body></html>
"""


def update_line(u: Update, depth: int = 0, with_project: bool = True) -> str:
    p = u.project
    n = len(u.subjects)
    what = f"{n} commit{'s' if n != 1 else ''}"
    detail = ""
    if p.subjects:
        shown = u.subjects[-3:][::-1]
        more = f" <span class=\"more\">+{n - 3} more</span>" if n > 3 else ""
        detail = f"<span class=\"subj\">{'; '.join(e(s) for s in shown)}{more}</span>"
    proj = f'<a href="{"../" * depth}work/{e(p.name)}.html">{e(p.name)}</a> · ' if with_project else ""
    return f'<li><time datetime="{u.day.isoformat()}">{day(u.day)}</time><div>{proj}{what} {detail}</div></li>'


def project_row(p: Project, now: dt.datetime) -> str:
    sites = "".join(f' · <a href="{e(url)}">{e(label)}</a>' for label, url in p.sites)
    link = f'work/{e(p.name)}.html' if p.page else e(p.url)
    last = f'<time datetime="{p.last.date().isoformat()}">{day(p.last)}</time>' if p.last else ""
    return (f'<li class="proj"><div class="head"><a href="{link}">{e(p.name)}</a>{spark(p.weekly(now))}</div>'
            f'<p>{e(p.summary)}</p><div class="meta">{"last change " + last if last else ""}{sites}</div></li>')


def paper_item(pp: dict) -> str:
    title = e(pp["title"])
    if pp.get("doi"):
        title = f'<a href="https://doi.org/{e(pp["doi"])}">{title}</a>'
    year = f" ({pp['year']})" if pp.get("year") else ""
    return f'<li>{title}<div class="meta">{e(pp.get("venue", ""))}{year}</div></li>'


def render_index(cfg: dict, groups: list[tuple[dict, list[Project]]], earlier: list[Project],
                 ups: list[Update], now: dt.datetime) -> str:
    person = cfg["person"]
    links = " · ".join(f'<a href="{e(l["url"])}">{e(l["name"])}</a>' for l in person.get("links", []))
    if person.get("email"):
        links += f' · <a href="mailto:{e(person["email"])}">{e(person["email"])}</a>'
    parts = [f'<section class="intro"><h1>{e(person["name"])}</h1><p class="role">{e(person["role"])}</p>'
             f'<p>{e(" ".join(person.get("intro", "").split()))}</p><p class="links">{links}</p></section>']
    latest, seen = [], set()
    for u in ups:  # one row per project: its most recent day
        if u.project.name not in seen:
            seen.add(u.project.name)
            latest.append(u)
    if latest:
        parts.append('<section><h2>Latest</h2><ol class="updates">'
                     + "".join(update_line(u) for u in latest[:12])
                     + '</ol><p><a href="updates.html">All updates</a> · <a href="feed.xml">subscribe (Atom)</a></p></section>')
    parts.append('<section id="work"><h2>Work</h2>')
    for d, ps in groups:
        parts.append(f'<div class="domain" id="{e(d["id"])}"><h3>{e(d["title"])}</h3>'
                     f'<p class="blurb">{e(d.get("blurb", ""))}</p><ul class="projects">'
                     + "".join(project_row(p, now) for p in ps) + "</ul></div>")
    parts.append("</section>")
    papers = cfg.get("paper", [])
    if papers:
        parts.append('<section id="papers"><h2>Papers</h2><ul class="papers">'
                     + "".join(paper_item(pp) for pp in papers) + "</ul></section>")
    roles = cfg.get("roles", {})
    if roles:
        rows = []
        if roles.get("editorial"):
            rows.append(f'<li>Editorial board: {e(", ".join(roles["editorial"]))}</li>')
        if roles.get("reviewer"):
            rows.append(f'<li>Reviewer: {e(", ".join(roles["reviewer"]))}</li>')
        parts.append('<section><h2>Journals</h2><ul class="plain">' + "".join(rows) + "</ul></section>")
    if earlier:
        parts.append('<section id="earlier"><h2>Earlier work</h2><p class="earlier">'
                     + " · ".join(f'<a href="{e(p.url)}" title="{e(p.summary)}">{e(p.name)}</a>' for p in earlier)
                     + "</p></section>")
    return page(person["name"], "\n".join(parts), cfg)


def render_updates(cfg: dict, ups: list[Update]) -> str:
    body = [f'<h1>Updates</h1><p>Every change to a public repository in the last {cfg.get("window_days", 182)} days, '
            'newest first. <a href="feed.xml">Atom feed</a>.</p>']
    month = None
    for u in ups:
        m = f"{u.day:%B %Y}"
        if m != month:
            if month:
                body.append("</ol>")
            body.append(f'<h2>{m}</h2><ol class="updates">')
            month = m
        body.append(update_line(u))
    if month:
        body.append("</ol>")
    return page(f'Updates · {cfg["person"]["name"]}', "\n".join(body), cfg)


def render_project(cfg: dict, p: Project, domain: dict, ups: list[Update], now: dt.datetime) -> str:
    links = [f'<a href="{e(p.url)}">Repository</a>']
    links += [f'<a href="{e(url)}">{e(label)}</a>' for label, url in p.sites]
    mine = [u for u in ups if u.project is p]
    body = [f'<p class="crumb"><a href="../index.html#{e(domain["id"])}">{e(domain["title"])}</a></p>',
            f'<h1>{e(p.name)}</h1><p class="lede">{e(p.summary)}</p>',
            f'<p class="links">{" · ".join(links)}</p>',
            f'<div class="activity">{spark(p.weekly(now))}<span>{sum(len(u.subjects) for u in mine)} commits '
            f'in the last {cfg.get("window_days", 182)} days'
            + (f'; last change {day(p.last)}' if p.last else "") + "</span></div>"]
    if mine:
        body.append('<h2>Recent changes</h2><ol class="updates">'
                    + "".join(update_line(u, 1, with_project=False) for u in mine[:40]) + "</ol>")
    return page(f'{p.name} · {cfg["person"]["name"]}', "\n".join(body), cfg, depth=1)


def render_atom(cfg: dict, ups: list[Update], now: dt.datetime) -> str:
    base = cfg["base_url"].rstrip("/")
    host = re.sub(r"^https?://", "", base).split("/")[0]
    person = cfg["person"]
    entries = []
    for u in ups[:60]:
        p = u.project
        n = len(u.subjects)
        title = f"{p.name}: {n} commit{'s' if n != 1 else ''}"
        content = ("<ul>" + "".join(f"<li>{e(s)}</li>" for s in u.subjects[::-1]) + "</ul>") if p.subjects else ""
        entries.append(f"""<entry><id>tag:{host},{u.day.isoformat()}:{e(p.name)}</id>
<title>{e(title)}</title><updated>{u.when.isoformat()}</updated>
<link href="{base}/work/{e(p.name)}.html"/>
<summary>{e(p.summary)}</summary>{f'<content type="html">{e(content)}</content>' if content else ''}</entry>""")
    for pp in cfg.get("paper", []):
        if isinstance(pp.get("date"), dt.date):
            t = dt.datetime.combine(pp["date"], dt.time(12), dt.timezone.utc)
            link = f'https://doi.org/{pp["doi"]}' if pp.get("doi") else f"{base}/index.html#papers"
            entries.append(f"""<entry><id>tag:{host},{pp['date'].isoformat()}:paper</id>
<title>Paper: {e(pp['title'])}</title><updated>{t.isoformat()}</updated>
<link href="{e(link)}"/><summary>{e(pp.get('venue', ''))}</summary></entry>""")
    updated = ups[0].when.isoformat() if ups else now.isoformat()
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<title>{e(person['name'])}: updates</title>
<id>{base}/</id><updated>{updated}</updated>
<link href="{base}/"/><link rel="self" href="{base}/feed.xml"/>
<author><name>{e(person['name'])}</name></author>
{chr(10).join(entries)}
</feed>
"""


# ── assembly ──────────────────────────────────────────────────────────────────

def build(cfg: dict, state: Path, out: Path, offline: bool = False) -> int:
    owner = cfg["owner"]
    now = dt.datetime.now(dt.timezone.utc)
    since = now - dt.timedelta(days=int(cfg.get("window_days", 182)))
    clones = state / "clones"
    clones.mkdir(parents=True, exist_ok=True)

    public = public_repos(owner, state, offline)
    if not public:
        log("no public repositories could be read; keeping the existing site")
        return 1

    overrides = cfg.get("repo", {})
    placed: dict[str, str] = {}
    for d in cfg.get("domain", []):
        for name in d.get("repos", []):
            placed.setdefault(name, d["id"])

    projects: list[Project] = []
    earlier: list[Project] = []
    year_ago = now - dt.timedelta(days=365)
    for name, meta in sorted(public.items()):
        o = overrides.get(name, {})
        if o.get("hide"):
            continue
        p = Project(name=name, domain=placed.get(name, ""), summary=o.get("summary") or meta["description"],
                    url=f"https://github.com/{owner}/{name}", sites=declared_sites(o, meta),
                    last=meta["pushed"], subjects=o.get("subjects", True))
        if not p.domain and (not p.last or p.last < year_ago):
            p.page = False
            earlier.append(p)
            continue
        p.domain = p.domain or "other"
        if not offline:
            try:
                p.commits, last = commits(sync(owner, name, clones), since)
                p.last = last or p.last
            except Exception as ex:
                log(f"{name}: {ex}")
        projects.append(p)

    if not offline:
        for p in projects:
            p.sites = [(label, url) for label, url in p.sites if site_answers(url)]

    domains = list(cfg.get("domain", [])) + [{"id": "other", "title": "Other work", "blurb": "Recent public repositories not yet sorted into a domain."}]
    groups = []
    for d in domains:
        ps = [p for p in projects if p.domain == d["id"]]
        ps.sort(key=lambda p: p.last or dt.datetime.min.replace(tzinfo=dt.timezone.utc), reverse=True)
        if ps:
            groups.append((d, ps))
    domain_of = {d["id"]: d for d in domains}
    earlier.sort(key=lambda p: p.last or dt.datetime.min.replace(tzinfo=dt.timezone.utc), reverse=True)
    ups = updates(projects)

    tmp = out.with_name(out.name + ".new")
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "work").mkdir(parents=True)
    write = lambda rel, text: (tmp / rel).write_text(text, encoding="utf-8", newline="\n")
    write("index.html", render_index(cfg, groups, earlier, ups, now))
    write("updates.html", render_updates(cfg, ups))
    write("feed.xml", render_atom(cfg, ups, now))
    shutil.copyfile(HERE / "style.css", tmp / "style.css")
    for p in projects:
        write(f"work/{p.name}.html", render_project(cfg, p, domain_of[p.domain], ups, now))

    old = out.with_name(out.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if out.exists():
        out.rename(old)
    tmp.rename(out)
    shutil.rmtree(old, ignore_errors=True)
    log(f"{len(projects)} projects, {len(earlier)} earlier, {len(ups)} updates -> {out}")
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
