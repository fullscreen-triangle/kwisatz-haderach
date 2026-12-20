"""Stories: long-form lab reports on the portfolio, one per stories/<id>.toml.

The words of a story live in its toml and change only when someone edits them. Everything else
is read from the repositories it names at every build, so the story grows as they do: each
repository's span, its lab notebook (every commit), its aim as first written (README at the
first commit) and as it stands now, its manuscripts (title and abstract of every LaTeX document),
and its code by language and folder.

Only public GitHub repositories are read, anonymously, through blobless mirrors: commits and
trees are fetched, file contents only when a README or manuscript is read, and every file read is
cached by its hash, so a later build fetches only what changed. A repository marked private in
the toml is never fetched; it is described from the toml alone.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path

import book

e = html.escape
UTC = dt.timezone.utc
NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
EMPTY_BLOB = "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
NEW_BLOBS_PER_REPO = 25          # file contents fetched per repository per build; the rest wait
READ_VERSION = 3                 # bump when readme_paragraphs or tex_manuscript change: the cache holds their output
SKIP_DIRS = {"node_modules", "target", ".git", "dist", "build", ".next", "vendor", "__pycache__"}
SECTION_DIRS = {"sections", "section", "chapters", "chapter", "figures", "appendix", "appendices",
                "tables", "includes", "parts", "content"}
LANGS = {".rs": "Rust", ".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript",
         ".jsx": "JavaScript", ".mjs": "JavaScript", ".tex": "LaTeX", ".md": "Markdown", ".ipynb": "Notebooks",
         ".wgsl": "WGSL", ".glsl": "GLSL", ".go": "Go", ".c": "C", ".cpp": "C++", ".h": "C", ".java": "Java",
         ".jl": "Julia", ".r": "R", ".R": "R", ".sql": "SQL", ".sh": "Shell", ".html": "HTML", ".css": "CSS",
         ".toml": "Config", ".yaml": "Config", ".yml": "Config", ".json": "Data", ".csv": "Data", ".pdf": "PDF"}


def log(msg: str) -> None:
    print(f"portfolio/story: {msg}", file=sys.stderr)


# ── git, anonymous and config-free ──────────────────────────────────────────────

def git_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ASKPASS="", SSH_ASKPASS="")
    return env


def git(*args: str, timeout: int = 300) -> str:
    # No system or global config is read (git_env) and the credential helper list is emptied,
    # so only anonymous HTTPS can be used.
    cmd = ["git", "-c", "credential.helper=", "-c", "protocol.allow=never",
           "-c", "protocol.https.allow=always", *args]
    p = subprocess.run(cmd, env=git_env(), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip().splitlines()[-1] if p.stderr.strip() else f"git exit {p.returncode}")
    return p.stdout


def sync(owner: str, name: str, clones: Path) -> Path:
    """A blobless bare mirror of the repository: all commits and trees, contents on demand."""
    d = clones / f"{name}.git"
    url = f"https://github.com/{owner}/{name}.git"
    if not (d / "HEAD").exists():
        shutil.rmtree(d, ignore_errors=True)
        git("clone", "--bare", "--filter=blob:none", "--quiet", url, str(d), timeout=900)
    else:
        # A bare mirror's refs live in packed-refs, leaving refs/ as empty directories; a cleaner
        # that removes empty directories makes git stop recognising the mirror. Put them back.
        for sub in ("refs/heads", "refs/tags"):
            (d / sub).mkdir(parents=True, exist_ok=True)
        git("-C", str(d), "fetch", "--quiet", "--prune", "origin", "+refs/heads/*:refs/heads/*", timeout=600)
    return d


# ── reading text out of a repository ────────────────────────────────────────────

def strip_latex(s: str) -> str:
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = re.sub(r"\\(cite|citep|citet|ref|eqref|label|footnote|thanks|url)\*?(\[[^\]]*\])?\{[^}]*\}", "", s)
    for _ in range(3):
        s = re.sub(r"\\(emph|textbf|textit|mathrm|mathbf|text|textsc|texttt|underline)\{([^{}]*)\}", r"\2", s)
    s = re.sub(r"\\\\", " ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", "", s)
    s = s.replace("{", "").replace("}", "").replace("~", " ").replace("``", "\u201c").replace("''", "\u201d")
    s = re.sub(r"\$([^$]*)\$", r"\1", s)
    return re.sub(r"\s+([.,;:)])", r"\1", " ".join(s.split()))


def braced(s: str, start: int) -> str | None:
    """The text inside the braces opening at s[start] == '{'."""
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1:i]
    return None


def tex_manuscript(text: str) -> dict | None:
    """Title and abstract of a LaTeX document, or None if the file is not a whole document."""
    if "\\begin{document}" not in text:
        return None
    m = re.search(r"\\title(\[[^\]]*\])?\s*\{", text)
    title = strip_latex(braced(text, m.end() - 1) or "") if m else ""
    if not title:
        return None
    a = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    abstract = strip_latex(a.group(1)) if a else ""
    if len(abstract) > 900:
        abstract = abstract[:900].rsplit(" ", 1)[0] + " \u2026"
    return {"title": title[:300], "abstract": abstract}


def readme_paragraphs(md: str, n: int = 3, limit: int = 1400) -> list[str]:
    """The first prose paragraphs of a README: no headings, badges, tables, code or images."""
    md = re.sub(r"```.*?```", "", md, flags=re.S)
    md = re.sub(r"<[^>]+>", " ", md)
    md = html.unescape(md)
    md = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    out, total = [], 0
    for para in re.split(r"\n\s*\n", md):
        lines = [l.strip() for l in para.strip().splitlines()]
        if not lines or lines[0].startswith(("#", "|", "[!", "---", "===", "$$")):
            continue
        text = " ".join(l.lstrip(">").strip() for l in lines)
        text = re.sub(r"[*_`]{1,3}", "", text).strip()
        if len(text) < 60 or sum(c.isalpha() for c in text) < 0.6 * len(text):
            continue
        out.append(text)
        total += len(text)
        if len(out) >= n or total >= limit:
            break
    return out


class Blobs:
    """File contents by blob hash, read through the mirror and kept between builds."""

    def __init__(self, path: Path):
        self.path = path
        try:
            self.data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            self.data = {}
        self.fetched: Counter = Counter()
        self.allowed: set[str] = set()

    def prefetch(self, repo: Path, shas: list[str]) -> None:
        """Choose this build's share of unread files, in the order given, and fetch them in one request.

        A blobless mirror fetches a missing file lazily, one network round trip each; asking for
        them together turns 25 round trips into one."""
        want = []
        for sha in dict.fromkeys(shas):
            if sha in self.data:
                continue
            if self.fetched[repo] >= NEW_BLOBS_PER_REPO:
                break
            self.fetched[repo] += 1
            self.allowed.add(sha)
            want.append(sha)
        if want:
            try:
                git("-C", str(repo), "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no",
                    "--filter=blob:none", "origin", *want, timeout=600)
            except Exception as ex:  # each file is then fetched on its own when read
                log(f"{repo.name}: batch fetch of {len(want)} files failed: {ex}")

    def derive(self, repo: Path, sha: str, how) -> object:
        if sha in self.data:
            return self.data[sha]
        if sha not in self.allowed:
            return None  # read on a later build
        try:
            text = git("-C", str(repo), "cat-file", "-p", sha, timeout=120)[:400_000]
        except Exception as ex:
            log(f"{repo.name}: blob {sha[:8]}: {ex}")
            return None
        self.data[sha] = how(text)
        return self.data[sha]

    def save(self) -> None:
        self.path.write_text(json.dumps(self.data), encoding="utf-8")


def parse_time(s: str) -> dt.datetime | None:
    try:
        t = dt.datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def read_repo(owner: str, name: str, clones: Path, blobs: Blobs) -> dict:
    """Everything the story shows about one public repository."""
    d = sync(owner, name, clones)
    commits = []
    for line in git("-C", str(d), "log", "HEAD", "--no-merges", "--format=%H%x1f%cI%x1f%s", timeout=120).splitlines():
        sha, when, subject = (line.split("\x1f") + ["", ""])[:3]
        t = parse_time(when)
        if t:
            commits.append({"sha": sha, "t": t, "s": subject.strip()})
    root = git("-C", str(d), "rev-list", "--max-parents=0", "HEAD").split()[-1]
    root_t = parse_time(git("-C", str(d), "log", "-1", "--format=%cI", root))
    tree = []
    for line in git("-C", str(d), "ls-tree", "-r", "--full-tree", "HEAD", timeout=120).splitlines():
        meta, _, path = line.partition("\t")
        parts = meta.split()
        if len(parts) == 3 and parts[1] == "blob" and not (set(path.split("/")[:-1]) & SKIP_DIRS):
            tree.append((parts[2], path))
    added: dict[str, dt.datetime] = {}
    stamp = None
    for line in git("-C", str(d), "log", "HEAD", "--no-renames", "--diff-filter=A", "--name-only",
                    "--format=%x1e%cI", timeout=300).splitlines():
        if line.startswith("\x1e"):
            stamp = parse_time(line[1:])
        elif line.strip() and stamp:
            added[line.strip()] = stamp  # log runs newest first; the last write is the earliest add

    def readme_sha(rev: str) -> str | None:
        for cand in ("README.md", "readme.md", "Readme.md", "README"):
            try:
                return git("-C", str(d), "rev-parse", "--verify", "--quiet", f"{rev}:{cand}").strip() or None
            except Exception:
                continue
        return None

    # The aim as first written: the first README in the history that says anything (a repository
    # often starts with an empty one), with the date it was written.
    first_readme, then_t, stamp = None, None, None
    for line in git("-C", str(d), "log", "HEAD", "--reverse", "--no-renames", "--no-abbrev", "--raw",
                    "--format=%x1e%cI", "--", "README.md", "readme.md", "Readme.md", "README", timeout=120).splitlines():
        if line.startswith("\x1e"):
            stamp = parse_time(line[1:])
        elif line.startswith(":") and "\t" in line:
            new = line.split("\t")[0].split()[3]
            if new.strip("0") and new != EMPTY_BLOB:
                first_readme, then_t = new, stamp
                break
    readmes = [first_readme, readme_sha("HEAD")]
    texs = [(sha, p) for sha, p in tree if p.endswith(".tex")
            and not (set(x.lower() for x in p.split("/")[:-1]) & SECTION_DIRS)]
    rank = lambda sp: (0 if Path(sp[1]).stem.lower() in ("main", "paper", "manuscript", "article") else 1,
                       sp[1].count("/"), sp[1])
    texs = sorted(texs, key=rank)[:120]
    blobs.prefetch(d, [x for x in readmes if x] + [sha for sha, _ in texs])
    then, now = [blobs.derive(d, x, readme_paragraphs) or [] if x else [] for x in readmes]
    manuscripts = []
    for sha, p in texs:
        got = blobs.derive(d, sha, tex_manuscript)
        if got:
            manuscripts.append({**got, "path": p, "added": added.get(p)})
    manuscripts.sort(key=lambda m: (m["added"] or dt.datetime.max.replace(tzinfo=UTC), m["path"]))
    pdfs = sorted(({"path": p, "added": added.get(p)} for _, p in tree if p.lower().endswith(".pdf")),
                  key=lambda m: m["path"])
    langs = Counter(LANGS.get(Path(p).suffix, None) for _, p in tree)
    langs.pop(None, None)
    dirs = Counter(p.split("/")[0] for _, p in tree if "/" in p)
    return {"name": name, "private": False, "url": f"https://github.com/{owner}/{name}",
            "commits": commits, "first": root_t or (commits[-1]["t"] if commits else None),
            "last": commits[0]["t"] if commits else root_t, "then": then, "then_t": then_t, "now": now,
            "manuscripts": manuscripts, "pdfs": pdfs, "langs": langs.most_common(),
            "dirs": dirs.most_common(12), "files": len(tree)}


def private_repo(r: dict) -> dict:
    as_dt = lambda d: dt.datetime.combine(d, dt.time(12), UTC) if isinstance(d, dt.date) else None
    return {"name": r["name"], "private": True, "url": "", "commits": [], "first": as_dt(r.get("from")),
            "last": as_dt(r.get("to")), "about": r.get("about", ""), "notes": r.get("notes", []),
            "then": [], "now": [], "manuscripts": [], "pdfs": [], "langs": [], "dirs": [], "files": 0}


# ── rendering ───────────────────────────────────────────────────────────────────

def plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n:,} {one if n == 1 else (many or one + 's')}"


def day(t: dt.datetime | dt.date | None) -> str:
    return f"{t.day} {t:%b %Y}" if t else ""


def paras(s: str) -> str:
    return "".join(f"<p>{e(' '.join(p.split()))}</p>" for p in re.split(r"\n\s*\n", s or "") if p.strip())


def bar_svg(frac: float) -> str:
    w = max(1.0, min(100.0, 100 * frac))
    return (f'<svg class="hbar" viewBox="0 0 100 6" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="t" x="0" y="0" width="100" height="6"/><rect x="0" y="0" width="{w:.1f}" height="6"/></svg>')


def span(r: dict) -> str:
    if r["first"] and r["last"] and r["first"].date() != r["last"].date():
        return f"{day(r['first'])} \u2013 {day(r['last'])}"
    return day(r["first"])


def repo_card(r: dict, lane: str) -> str:
    stats = []
    if r["private"]:
        stats.append("private repository")
    else:
        stats.append(plural(len(r["commits"]), "notebook entry", "notebook entries"))
        if r["manuscripts"]:
            stats.append(plural(len(r["manuscripts"]), "manuscript"))
        stats += [l for l, _ in r["langs"] if l not in ("Markdown", "Config", "Data", "PDF")][:3]
    latest = ""
    if r["commits"]:
        c = r["commits"][0]
        latest = f'<p class="latest"><time>{day(c["t"])}</time> {e(c["s"])}</p>'
    elif r.get("notes"):
        latest = f'<p class="latest">{e(r["notes"][-1])}</p>'
    return (f'<a class="rcard lane-{e(lane)}" href="{e(r["name"])}.html"><span class="rname">{e(r["name"])}</span>'
            f'<span class="rspan">{span(r)}</span><span class="rstats">{e(" · ".join(stats))}</span>{latest}</a>')


ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def render_story(st: dict, recs: dict[str, dict], chapters: list[dict], shell, person: dict) -> str:
    """The book's cover and contents: the timeline, the chapters by part, and the appendix."""
    exps = st["experiment"]
    parts = {x["id"]: (i, x) for i, x in enumerate(exps, 1)}
    allc = [c for r in recs.values() for c in r["commits"]]
    newest = max((r for r in recs.values() if r["last"]), key=lambda r: r["last"], default=None)
    total_min = sum(c["mins"] for c in chapters)
    figs = "".join(f'<div><b>{e(f["value"])}</b><span>{e(f["label"])}</span></div>' for f in st.get("figure", []))
    figs += (f'<div><b>{len(chapters)}</b><span>chapters</span></div>'
             f'<div><b>{sum(c["figures"] for c in chapters)}</b><span>interactive figures</span></div>'
             f'<div><b>{total_min / 60:.0f} h</b><span>of reading</span></div>'
             f'<div><b>{len(recs)}</b><span>repositories</span></div><div><b>{len(allc):,}</b><span>lab notebook entries</span></div>')
    newline = (f'<p class="newest">Latest change to the material: {day(newest["last"])}, in <a href="{e(newest["name"])}.html">{e(newest["name"])}</a>'
               + (f': {e(newest["commits"][0]["s"])}' if newest["commits"] else "") + "</p>") if newest else ""
    start = f'<a class="begin" href="{e(chapters[0]["slug"])}.html">Begin reading →</a>' if chapters else ""
    body = [f'<header class="shero"><div class="wrap"><p class="crumb"><a href="../../index.html">{e(person["name"])}</a></p>'
            f'<h1>{e(st["title"])}</h1><p class="sub">{e(st.get("subtitle", ""))}</p>{paras(st.get("lede", ""))}'
            f'<div class="sfigs">{figs}</div>{newline}<p class="starts">{start}<span id="resume"></span></p></div></header>',
            '<section class="tlband"><div class="wrap"><h2>The programme at a glance</h2><div id="tl" class="tl" role="img" '
            'aria-label="Timeline of every repository in the story; each tick is a lab notebook entry"></div>'
            '<div id="tip" class="tip" hidden></div>'
            + ('<ol class="mlegend">' + "".join(f'<li><b>{i}</b> <time>{day(m["date"])}</time> {e(m["label"])}</li>'
                                              for i, m in enumerate(st.get("marker", []), 1)) + '</ol>' if st.get("marker") else "") +
            '<p class="tlnote">Each bar is a repository, from its first commit to its latest; each tick is one entry in its '
            'lab notebook. Every repository began by importing older work, so a bar’s left end is the latest its work can '
            'have started. Hover for detail; click a bar to open the repository’s dossier. While the contents scroll past, '
            'the bars of the part in view stay lit.</p></div></section>']
    toc = [f'<a href="#part-{e(x["id"])}">{ROMAN[i]}. {e(x["title"])}</a>' for i, x in enumerate(exps, 1)]
    toc += ['<a href="#appendix">Appendix</a>']
    body.append(f'<nav class="toc"><div class="wrap">{"".join(toc)}</div></nav>')
    groups: list[tuple[str, list[dict]]] = []
    for c in chapters:
        if not groups or groups[-1][0] != c["part"]:
            groups.append((c["part"], []))
        groups[-1][1].append(c)
    cont = []
    for pid, chs in groups:
        items = "".join(
            f'<li><a class="chl" href="{e(c["slug"])}.html" data-slug="{e(c["slug"])}"><span class="cn">{e(c["mark"])}</span>'
            f'<span class="ct">{e(c["title"])}</span><span class="cd">{e(c["dek"])}</span>'
            f'<span class="cm">{c["mins"]} min' + (f' · {c["figures"]} figures' if c["figures"] else "") + '<i class="tick"></i></span></a></li>'
            for c in chs)
        if pid in parts:
            i, x = parts[pid]
            rs = [recs[r["name"]] for r in x.get("repo", []) if r["name"] in recs]
            firsts = [r["first"] for r in rs if r["first"]]
            lasts = [r["last"] for r in rs if r["last"]]
            when = f"{min(firsts):%b %Y} – {max(lasts):%b %Y}" if firsts and lasts else ""
            cont.append(f'<section class="part lane-{e(x["lane"])}" id="part-{e(pid)}" data-exp="{e(pid)}"><div class="wrap">'
                        f'<div class="eside"><span class="enum">Part {ROMAN[i]}</span><span class="ewhen">{when}</span></div>'
                        f'<div class="emain"><h2>{e(x["title"])}</h2>{paras(x.get("text", ""))}<ol class="chs">{items}</ol></div></div></section>')
        else:
            cont.append(f'<section class="part"><div class="wrap"><div class="eside"></div><div class="emain"><ol class="chs">{items}</ol></div></div></section>')
    body.append('<div id="contents">' + "".join(cont) + "</div>")
    cls = {"passed": "ok", "waiting": "wait", "cannot": "no", "open": "open"}
    rows = "".join(f'<tr><td><b>{e(c["name"])}</b></td><td>{e(c["reads"])}</td>'
                   f'<td><span class="st {cls.get(c.get("status"), "open")}">{e(c["result"])}</span></td></tr>'
                   for c in st.get("check", []))
    cards = "".join(repo_card(recs[r["name"]], x["lane"]) for x in exps for r in x.get("repo", []) if r["name"] in recs)
    asks = "".join(f'<div class="ask"><h3>{e(a["title"])}</h3><p>{e(a["text"])}</p></div>' for a in st.get("ask", []))
    mail = person.get("email", "")
    body.append(f'<section id="appendix" class="part tinted"><div class="wrap"><div class="eside"><span class="enum">Appendix</span></div>'
                f'<div class="emain"><h2>Where placing the race stands</h2><div class="scroll"><table class="checks">'
                f'<thead><tr><th>Check</th><th>What it reads</th><th>Result so far</th></tr></thead><tbody>{rows}</tbody></table></div>'
                f'<h2 id="help">Open questions</h2><p>The account stops where the evidence does. Any of these would move it on; '
                f'so would a correction to anything in the book.</p><div class="asks">{asks}</div>'
                + (f'<p class="contact">Write to <a href="mailto:{e(mail)}">{e(mail)}</a>.</p>' if mail else "")
                + f'<h2 id="dossiers">Repository dossiers</h2><p>Each repository as its history records it: the aim as first written, '
                f'every manuscript, the code, and every lab notebook entry.</p><div class="rcards">{cards}</div></div></div></section>')
    data = {"lanes": st.get("lane", []),
            "exps": [{"id": x["id"], "title": x["title"], "lane": x["lane"], "n": ROMAN[i]} for i, x in enumerate(exps, 1)],
            "repos": [{"name": r["name"], "exp": x["id"], "lane": x["lane"], "private": recs[r["name"]]["private"],
                       "from": recs[r["name"]]["first"].date().isoformat() if recs[r["name"]]["first"] else None,
                       "to": recs[r["name"]]["last"].date().isoformat() if recs[r["name"]]["last"] else None,
                       "n": len(recs[r["name"]]["commits"]),
                       "ticks": sorted({c["t"].date().isoformat() for c in recs[r["name"]]["commits"]})}
                      for x in exps for r in x.get("repo", []) if r["name"] in recs],
            "markers": [{"date": m["date"].isoformat(), "label": m["label"]} for m in st.get("marker", [])]}
    book = {"book": st["id"], "chapters": [{"slug": c["slug"], "n": c["n"], "label": c["label"], "title": c["title"], "mins": c["mins"]} for c in chapters]}
    dump = lambda o: json.dumps(o, separators=(",", ":")).replace("<", "\\u003c")
    body.append(f'<script type="application/json" id="story-data">{dump(data)}</script>'
                f'<script type="application/json" id="book-data">{dump(book)}</script>'
                '<script src="../../story.js" defer></script><script src="../../book.js" defer></script>')
    return shell(f'{st["title"]} · {person["name"]}', "\n".join(body), depth=2)


def render_products_index(st: dict, chs: list[dict], shell, person: dict) -> str:
    """The products book's contents: each system as a card, grouped by family."""
    fams = [(f["id"], f) for f in st.get("family", [])]
    known = {fid for fid, _ in fams}
    groups = [(f, [c for c in chs if c["family"] == fid]) for fid, f in fams]
    rest = [c for c in chs if c["family"] not in known]
    if rest:
        groups.append(({"title": "Other systems", "text": ""}, rest))
    secs = []
    for f, items in groups:
        if not items:
            continue
        cards = "".join(
            f'<a class="pcard" href="{e(c["slug"])}.html"><p class="field">{e(c["field"])}</p><h3>{e(c["title"])}</h3>'
            f'<p>{e(c["card"] or c["dek"])}</p><p class="cm">{c["mins"]} min'
            + (f' · {c["figures"]} interactive figure{"s" if c["figures"] != 1 else ""}' if c["figures"] else "")
            + '<i class="tick"></i></p></a>'
            for c in items)
        secs.append(f'<section class="pfam"><div class="wrap"><h2>{e(f["title"])}</h2>'
                    + (f'<p class="lead">{e(f["text"])}</p>' if f.get("text") else "")
                    + f'<div class="pcards">{cards}</div></div></section>')
    mins = sum(c["mins"] for c in chs)
    figs = sum(c["figures"] for c in chs)
    book_data = json.dumps({"book": st["id"], "chapters": [{"slug": c["slug"], "n": c["n"], "label": c["label"], "title": c["title"],
                                                            "mins": c["mins"]} for c in chs]}).replace("<", "\\u003c")
    body = (f'<header class="shero"><div class="wrap"><p class="crumb"><a href="../../index.html">{e(person["name"])}</a></p>'
            f'<h1>{e(st["title"])}</h1><p class="sub">{e(st.get("subtitle", ""))}</p>{paras(st.get("lede", ""))}'
            f'<p class="sfigs"><span><b>{len(chs)}</b> systems</span><span><b>{figs}</b> interactive figures</span>'
            f'<span><b>{mins / 60:.0f} h</b> of reading</span></p><p class="starts" id="resume"></p></div></header>'
            + "".join(secs)
            + f'<script type="application/json" id="book-data">{book_data}</script><script src="../../book.js" defer></script>')
    return shell(f'{st["title"]} · {person["name"]}', body, depth=2)


def render_repo(st: dict, r: dict, chs: list[dict], prev: dict | None, nxt: dict | None, shell, person: dict) -> str:
    where = " · ".join(f'<a href="{e(c["slug"])}.html">{e(c["label"])}: {e(c["title"])}</a>' for c in chs)
    head = (f'<header class="rhero"><div class="wrap"><p class="crumb"><a href="index.html">{e(st["title"])}</a> › '
            f'<a href="index.html#dossiers">Repository dossiers</a></p><h1>{e(r["name"])}</h1>'
            f'<p class="sub">{span(r)}' + (f' · {plural(len(r["commits"]), "lab notebook entry", "lab notebook entries")} · {plural(r["files"], "file")}' if not r["private"] else " · private repository")
            + "</p>" + (f'<p class="links"><a href="{e(r["url"])}">The code on GitHub</a></p>' if r["url"] else "")
            + (f'<p class="inch">Told in {where}</p>' if where else "") + "</div></header>")

    secs = []
    if r["private"]:
        notes = "".join(f"<li>{e(n)}</li>" for n in r["notes"])
        secs.append(f'<section><h2>What it is</h2><p>{e(r["about"])}</p><p class="mute">This repository is private for now; '
                    f'the code will be linked here when it is public.</p></section>')
        if notes:
            secs.append(f'<section><h2>From the lab notebook</h2><ul class="notes">{notes}</ul></section>')
    else:
        if r["then"]:
            secs.append(f'<section><h2>The aim, as first written</h2><p class="mute">From the README as it read on '
                        f'{day(r.get("then_t") or r["first"])}.</p>' + "".join(f"<blockquote>{e(p)}</blockquote>" for p in r["then"]) + "</section>")
        if r["now"] and r["now"] != r["then"]:
            secs.append(f'<section><h2>What it is now</h2>' + "".join(f"<p>{e(p)}</p>" for p in r["now"]) + "</section>")
        if r["manuscripts"]:
            items = "".join(
                f'<li><a href="{e(r["url"])}/blob/HEAD/{e(urllib.parse.quote(m["path"]))}">{e(m["title"])}</a>'
                f'<div class="mmeta">{e(m["path"])}' + (f' · added {day(m["added"])}' if m["added"] else "") + "</div>"
                + (f'<p>{e(m["abstract"])}</p>' if m["abstract"] else "") + "</li>" for m in r["manuscripts"])
            secs.append(f'<section><h2>Manuscripts <span class="count">{len(r["manuscripts"])}</span></h2><ol class="mss">{items}</ol></section>')
        if r["pdfs"]:
            items = "".join(f'<li><a href="{e(r["url"])}/blob/HEAD/{e(urllib.parse.quote(p["path"]))}">{e(p["path"])}</a></li>' for p in r["pdfs"][:40])
            more = f'<p class="mute">and {len(r["pdfs"]) - 40} more.</p>' if len(r["pdfs"]) > 40 else ""
            secs.append(f'<section><h2>Compiled documents <span class="count">{len(r["pdfs"])}</span></h2><ul class="pdfs">{items}</ul>{more}</section>')
        if r["langs"]:
            top = r["langs"][0][1] or 1
            rows = "".join(f'<li><span>{e(l)}</span>{bar_svg(n / top)}<span class="n">{n:,}</span></li>' for l, n in r["langs"][:10])
            dirs = " · ".join(f'{e(dname)} <span class="mute">{n}</span>' for dname, n in r["dirs"])
            secs.append(f'<section><h2>The code</h2><p class="mute">Files by kind, in the current tree.</p><ul class="langs">{rows}</ul>'
                        + (f'<p class="dirs">{dirs}</p>' if dirs else "") + "</section>")
        if r["commits"]:
            months = defaultdict(list)
            for c in r["commits"]:
                months[f'{c["t"]:%B %Y}'].append(c)
            book = "".join(f'<h3>{e(m)}</h3><ol class="book">' + "".join(
                f'<li><time>{c["t"].day} {c["t"]:%b}</time><a href="{e(r["url"])}/commit/{e(c["sha"])}">{e(c["s"] or "(no message)")}</a></li>'
                for c in cs) + "</ol>" for m, cs in months.items())
            secs.append(f'<section><h2>Lab notebook <span class="count">{len(r["commits"])}</span></h2>'
                        f'<p class="mute">Every commit, newest first. The first one imported the work that came before the repository.</p>{book}</section>')
    nav = '<nav class="pn">' + (f'<a href="{e(prev["name"])}.html">\u2190 {e(prev["name"])}</a>' if prev else "<span></span>") + \
          (f'<a href="{e(nxt["name"])}.html">{e(nxt["name"])} \u2192</a>' if nxt else "<span></span>") + "</nav>"
    return shell(f'{r["name"]} · {st["title"]}', head + f'<main class="rbody"><div class="wrap">{"".join(secs)}{nav}</div></main>', depth=2)


# ── assembly ────────────────────────────────────────────────────────────────────

MAX_REPO_FILE = 60 * 1024 * 1024   # a data or media file read from a repository


def load_stories(here: Path) -> list[dict]:
    """stories/<id>/story.toml (with chapters/, data/, media/ beside it) or stories/<id>.toml."""
    out = []
    for f in sorted((here / "stories").glob("*/story.toml")) + sorted((here / "stories").glob("*.toml")):
        st = tomllib.loads(f.read_text(encoding="utf-8"))
        if NAME_RE.match(st.get("id", "")):
            st["_dir"] = f.parent if f.name == "story.toml" else None
            out.append(st)
    return out


def repo_files(owner: str, name: str, clones: Path, cache: Path, paths: list[str]) -> dict[str, bytes]:
    """Files at HEAD of a public repository's mirror, kept by hash so each is fetched once."""
    d = sync(owner, name, clones)
    shas = {}
    for p in paths:
        try:
            shas[p] = git("-C", str(d), "rev-parse", "--verify", "--quiet", f"HEAD:{p}").strip()
        except Exception:
            log(f"{name}: no {p} at HEAD")
    cache.mkdir(parents=True, exist_ok=True)
    want = [s for s in shas.values() if not (cache / s).exists()]
    if want:
        try:
            git("-C", str(d), "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no",
                "--filter=blob:none", "origin", *want, timeout=900)
        except Exception as ex:
            log(f"{name}: batch fetch failed ({ex}); fetching one by one")
    out = {}
    for p, sha in shas.items():
        f = cache / sha
        if not f.exists():
            proc = subprocess.run(["git", "-c", "credential.helper=", "-c", "protocol.allow=never", "-c",
                                   "protocol.https.allow=always", "-C", str(d), "cat-file", "blob", sha],
                                  env=git_env(), capture_output=True, timeout=900)
            if proc.returncode != 0 or len(proc.stdout) > MAX_REPO_FILE:
                log(f"{name}: {p} not read ({'too large' if proc.returncode == 0 else 'git error'})")
                continue
            f.write_bytes(proc.stdout)
        out[p] = f.read_bytes()
    return out


def read_story_repos(st: dict, chapters: list, owner: str, public: dict, state: Path, clones: Path, blobs: Blobs,
                     offline: bool) -> dict[str, dict]:
    recs: dict[str, dict] = {}
    declared = [r for x in st.get("experiment", []) for r in x.get("repo", [])]
    names = [r["name"] for r in declared] + [n for c in chapters for n in c.fm.get("repos", [])]
    by_name = {r["name"]: r for r in declared}
    for name in dict.fromkeys(names):
        if not NAME_RE.match(name):
            continue
        r = by_name.get(name, {"name": name})
        if r.get("private") or name not in public:
            recs[name] = private_repo(r)
            continue
        cache = state / f"story-{name}.json"
        try:
            if offline:
                raise RuntimeError("offline")
            recs[name] = read_repo(owner, name, clones, blobs)
            cache.write_text(json.dumps(recs[name], default=str), encoding="utf-8")
        except Exception as ex:
            log(f"{name}: {ex}; using the last good reading")
            recs[name] = revive(cache) or private_repo({"name": name})
    return recs


def gather_files(st: dict, chapters: list, owner: str, public: dict, state: Path, clones: Path,
                 offline: bool) -> tuple[dict[str, Path | bytes], dict[str, Path | bytes]]:
    """Data and media by name: the story's own files, then files chapters read from public repositories."""
    data: dict[str, Path | bytes] = {}
    media: dict[str, Path | bytes] = {}
    sd = st.get("_dir")
    if sd:
        for f in sorted((sd / "data").glob("*")) if (sd / "data").is_dir() else []:
            if f.is_file() and NAME_RE.match(f.name):
                data[f.name] = f
        for f in sorted((sd / "media").glob("*")) if (sd / "media").is_dir() else []:
            if f.is_file() and NAME_RE.match(f.name):
                media[f.name] = f
    wants: dict[str, list[tuple[str, str, dict]]] = defaultdict(list)
    for c in chapters:
        for kind, store in (("data", data), ("assets", media)):
            for item in c.fm.get(kind, []):
                if NAME_RE.match(item.get("name", "")) and item.get("repo") in public and item["name"] not in store:
                    wants[item["repo"]].append((item["path"], item["name"], data if kind == "data" else media))
    for repo, items in wants.items():
        try:
            if offline:
                raise RuntimeError("offline")
            got = repo_files(owner, repo, clones, state / "story-files", [p for p, _, _ in items])
        except Exception as ex:
            log(f"{repo}: files not read ({ex})")
            got = {}
        for p, name, store in items:
            if p in got:
                store[name] = got[p]
    return data, media


def write_file(dst: Path, src: Path | bytes) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(src, Path):
        shutil.copyfile(src, dst)
    else:
        dst.write_bytes(src)


def render_chapters(st: dict, chapters: list, recs: dict, data: dict, media: dict, shell) -> tuple[list[dict], list[str], set, dict[str, str]]:
    """(chapter summaries, problems, data names used, page html by slug)."""
    parts = {x["id"]: (i, x) for i, x in enumerate(st.get("experiment", []), 1)}
    murls = {n: f"media/{n}" for n in media}
    summaries, problems, used, pages = [], [], set(), {}
    rendered = []
    for ch in chapters:
        ctx = book.Ctx(data=data, media=murls, repos=recs)
        doc = book.render(ch.body, ctx)
        rendered.append((ch, doc, ctx))
        problems += [f"{ch.slug}: {p}" for p in ctx.problems]
        used |= ctx.used_data
        summaries.append({"slug": ch.slug, "n": ch.n, "label": ch.label, "mark": ch.mark, "title": ch.title, "dek": ch.fm.get("dek", ""),
                          "part": ch.fm.get("part", ""), "mins": book.minutes(doc, ctx),
                          "figures": ctx.charts + ctx.videos, "repos": ch.fm.get("repos", []), "words": doc.words,
                          "field": ch.fm.get("field", ""), "card": ch.fm.get("card", ""), "family": ch.fm.get("family", ""),
                          "download": book.resolve_download(ch.fm, st.get("_downloads")), "site": ch.fm.get("site", "")})
        if ch.fm.get("download") and st.get("_downloads") is not None and not summaries[-1]["download"]:
            problems.append(f"{ch.slug}: download: no file matches {ch.fm['download'].get('glob')!r} in the state's downloads/")
    for k, (ch, doc, ctx) in enumerate(rendered):
        prev = chapters[k - 1] if k else None
        nxt = chapters[k + 1] if k + 1 < len(chapters) else None
        pages[ch.slug] = book.chapter_page(st, ch, doc, ctx, summaries[k]["mins"], prev, nxt, parts, shell)
    return summaries, problems, used, pages


def build_stories(stories: list[dict], owner: str, public: dict, state: Path, out: Path, shell, person: dict,
                  offline: bool = False, downloads: dict | None = None) -> list[dict]:
    """Writes out/story/<id>/ for each story; returns one summary per story for the home page."""
    clones = state / "clones"
    clones.mkdir(parents=True, exist_ok=True)
    blobs = Blobs(state / f"story-blobs-v{READ_VERSION}.json")
    summaries = []
    for st in stories:
        st["_downloads"] = downloads
        chapters = book.load_chapters(st["_dir"]) if st.get("_dir") else []
        recs = read_story_repos(st, chapters, owner, public, state, clones, blobs, offline)
        data, media = gather_files(st, chapters, owner, public, state, clones, offline)
        chs, problems, used, pages = render_chapters(st, chapters, recs, data, media, shell)
        for p in problems:
            log(f'{st["id"]}: {p}')
        d = out / "story" / st["id"]
        d.mkdir(parents=True, exist_ok=True)
        for name in used:
            if name.endswith(".csv"):
                write_file(d / "data" / (name[:-4] + ".json"), book.csv_to_json(data[name]))
            else:
                write_file(d / "data" / name, data[name])
        for name, src in media.items():
            write_file(d / "media" / name, src)
        for slug, page_html in pages.items():
            (d / f"{slug}.html").write_text(page_html, encoding="utf-8", newline="\n")
        if st.get("kind") == "products":
            (d / "index.html").write_text(render_products_index(st, chs, shell, person), encoding="utf-8", newline="\n")
            summaries.append({"id": st["id"], "kind": "products", "title": st["title"], "pages": chs,
                              "figures": sum(c["figures"] for c in chs), "hours": sum(c["mins"] for c in chs) / 60})
            log(f'{st["id"]}: {len(chs)} pages, {len(problems)} problems')
            continue
        (d / "index.html").write_text(render_story(st, recs, chs, shell, person), encoding="utf-8", newline="\n")
        order = [recs[r["name"]] for x in st.get("experiment", []) for r in x.get("repo", []) if r["name"] in recs]
        order += [r for r in recs.values() if r not in order]
        for k, r in enumerate(order):
            told = [c for c in chs if r["name"] in c["repos"]]
            prev = order[k - 1] if k else None
            nxt = order[k + 1] if k + 1 < len(order) else None
            (d / f'{r["name"]}.html').write_text(render_repo(st, r, told, prev, nxt, shell, person), encoding="utf-8", newline="\n")
        newest = max((r for r in recs.values() if r["last"]), key=lambda r: r["last"], default=None)
        summaries.append({"id": st["id"], "title": st["title"], "subtitle": st.get("subtitle", ""), "lede": st.get("lede", ""),
                          "repos": len(recs), "entries": sum(len(r["commits"]) for r in recs.values()),
                          "experiments": len(st.get("experiment", [])), "chapters": len(chs),
                          "hours": sum(c["mins"] for c in chs) / 60, "figures": sum(c["figures"] for c in chs),
                          "newest": (newest["name"], newest["last"]) if newest else None})
        log(f'{st["id"]}: {len(chs)} chapters, {len(recs)} repositories, {summaries[-1]["entries"]} notebook entries, '
            f'{len(problems)} problems')
    blobs.save()
    return summaries


def revive(cache: Path) -> dict | None:
    """A repository reading saved by an earlier build, with its times restored."""
    try:
        r = json.loads(cache.read_text(encoding="utf-8"))
    except Exception:
        return None
    t = lambda s: parse_time(s) if s else None
    r["first"], r["last"], r["then_t"] = t(r.get("first")), t(r.get("last")), t(r.get("then_t"))
    for c in r["commits"]:
        c["t"] = t(c["t"])
    for m in r["manuscripts"] + r["pdfs"]:
        m["added"] = t(m.get("added"))
    r["langs"] = [tuple(x) for x in r["langs"]]
    r["dirs"] = [tuple(x) for x in r["dirs"]]
    return r


# ── checking a story while writing it ───────────────────────────────────────────

SPECTACULAR_CLI = Path.home() / "Documents" / "vision" / "spectacular" / "cli" / "spectacular.mjs"


def check(story_id: str, state: Path | None = None) -> int:
    """Renders every chapter of a story offline and reports what would break: unknown blocks,
    missing data files or columns, repositories not in the story, and (when spectacular's CLI
    is installed) every chart spec as spectacular itself validates it. Exit 1 on any problem."""
    import tempfile
    stories = [s for s in load_stories(Path(__file__).resolve().parent) if s["id"] == story_id]
    if not stories or not stories[0].get("_dir"):
        print(f"no story directory stories/{story_id}/", file=sys.stderr)
        return 2
    st = stories[0]
    chapters = book.load_chapters(st["_dir"])
    names = [r["name"] for x in st.get("experiment", []) for r in x.get("repo", [])] + \
            [n for c in chapters for n in c.fm.get("repos", [])]
    recs = {}
    for n in dict.fromkeys(names):
        cached = revive(state / f"story-{n}.json") if state else None
        recs[n] = cached or private_repo({"name": n})
    data, media = gather_files(st, [], "", {}, Path(tempfile.gettempdir()), Path(tempfile.gettempdir()), True)
    for c in chapters:  # files read from repositories at build time: present by name here
        for item in c.fm.get("data", []):
            data.setdefault(item["name"], b"")
        for item in c.fm.get("assets", []):
            media.setdefault(item["name"], b"")
    chs, problems, used, _ = render_chapters(st, chapters, recs, data, media, lambda t, b, depth=2, head="": "")
    total_w = total_m = total_f = 0
    for c in chs:
        print(f'{c["slug"]:<48} {c["words"]:>6} words {c["mins"]:>4} min {c["figures"]:>3} figures')
        total_w += c["words"]; total_m += c["mins"]; total_f += c["figures"]
    print(f'{"total":<48} {total_w:>6} words {total_m:>4} min {total_f:>3} figures ({total_m / 60:.1f} h)')
    node = shutil.which("node")
    if node and SPECTACULAR_CLI.exists():
        with tempfile.TemporaryDirectory() as tmp:
            k = 0
            for ch in chapters:
                for m in re.finditer(r"```chart[^\n]*\n(.*?)\n```", ch.body, re.S):
                    k += 1
                    try:
                        spec = json.loads(m.group(1))["spec"]
                    except Exception as ex:
                        problems.append(f"{ch.slug}: chart {k}: {ex}")
                        continue
                    name = Path(spec.get("data", {}).get("url", "")).name
                    src = data.get(name)
                    if isinstance(src, Path):
                        shutil.copyfile(src, Path(tmp) / name)
                    elif not src:
                        continue  # read from a repository at build time, or already reported
                    else:
                        (Path(tmp) / name).write_bytes(src)
                    sp = Path(tmp) / f"chart-{k}.spec.json"
                    sp.write_text(json.dumps({**spec, "data": {**spec["data"], "url": name}}), encoding="utf-8")
                    p = subprocess.run([node, str(SPECTACULAR_CLI), "validate", str(sp), "--json"],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace")
                    if p.returncode != 0:
                        problems.append(f"{ch.slug}: chart on {name}: spectacular says {(p.stdout or p.stderr).strip()[:600]}")
    else:
        print("spectacular CLI not found; chart specs were not validated by it", file=sys.stderr)
    for p in problems:
        print("PROBLEM", p)
    print("clean" if not problems else f"{len(problems)} problems")
    return 1 if problems else 0


def martial_view(text: str, slug_of: dict[str, str]) -> str:
    """A chapter as martial should read it: the front matter blanked line for line (so positions
    stay the same) and links to built pages pointed at the source files they are built from."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "+++":
        for i in range(1, len(lines)):
            done = lines[i].strip() == "+++"
            lines[i] = ""
            if done:
                break
        lines[0] = ""

    def link(m: re.Match) -> str:
        target = m.group(2)
        hit = re.fullmatch(r"(?:\.\./([a-z0-9-]+)/)?([0-9]{2}-[a-z0-9-]+)\.html(#[^)]*)?", target)
        if not hit:
            return m.group(0)
        book, slug, frag = hit.group(1), hit.group(2), hit.group(3) or ""
        if book:
            return f"{m.group(1)}(../../{book}/chapters/{slug}.md{frag})"
        return f"{m.group(1)}({slug}.md{frag})"
    text = re.sub(r"(\[[^\]]*\])\(([^)\s]+)\)", link, "\n".join(lines))
    # Math is not prose: martial would read RT or FP in a formula as acronyms, a bracket as a
    # link, and two equations with the same symbols as a repetition. Display math becomes
    # blank lines, inline math one placeholder word, each the same length as before.
    text = re.sub(r"\$\$.*?\$\$", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)
    text = re.sub(r"(?<![\\$])\$(?=\S)([^$\n]+?)(?<=\S)\$(?!\d)",
                  lambda m: "x" * len(m.group(0)), text)
    # The books put a footnote marker after the full stop ("age.[^x] The"); martial ends a
    # sentence only at the stop itself, so it would read the two as one. Swapping the two
    # (same length, so columns stay right) lets it see the boundary.
    return re.sub(r"([.!?][\"”’)]?)(\[\^[A-Za-z0-9_-]+\])", r"\2\1", text)


def martial_review(story_id: str, slugs: list[str], against: Path | None = None) -> int:
    """Runs martial (the author's prose reviewer, profile general) over a story's chapters as
    martial_view presents them. Prints its report with the real paths. Exit 0 only when every
    chapter is clean."""
    import tempfile
    here = Path(__file__).resolve().parent
    stories = [s for s in load_stories(here) if s.get("_dir")]
    if story_id not in {s["id"] for s in stories}:
        print(f"no story directory stories/{story_id}/", file=sys.stderr)
        return 2
    worst = 0
    with tempfile.TemporaryDirectory() as tmp:
        for st in stories:  # every book is mirrored, so links between books resolve
            for f in sorted((st["_dir"] / "chapters").glob("*.md")):
                dst = Path(tmp) / st["id"] / "chapters" / f.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(martial_view(f.read_text(encoding="utf-8"), {}), encoding="utf-8")
        chapters = sorted((Path(tmp) / story_id / "chapters").glob("*.md"))
        for f in chapters:
            if slugs and f.stem not in slugs:
                continue
            real = here / "stories" / story_id / "chapters" / f.name
            cmd = ["martial", "check", str(f), "--profile", "general"]
            if against:
                prev = Path(tmp) / "_against" / f.name
                prev.parent.mkdir(parents=True, exist_ok=True)
                src = against / f.name if against.is_dir() else against
                prev.write_text(martial_view(src.read_text(encoding="utf-8"), {}), encoding="utf-8")
                cmd += ["--against", str(prev)]
            p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            out = (p.stdout + p.stderr).replace(str(f), str(real)).replace(f.as_posix(), str(real))
            print(out.rstrip())
            worst = max(worst, p.returncode)
    return worst


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Check a story's chapters while writing them.")
    ap.add_argument("cmd", choices=["check", "martial"])
    ap.add_argument("story")
    ap.add_argument("slugs", nargs="*", help="martial: only these chapters (file stems)")
    ap.add_argument("--state", type=Path, default=None, help="a build's state dir, for real repository readings")
    ap.add_argument("--against", type=Path, default=None, help="martial: a saved copy (file or chapters dir) to catch drift")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):  # chapters hold "−", "→"; a cp1252 console cannot print them
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if a.cmd == "martial":
        sys.exit(martial_review(a.story, a.slugs, a.against))
    sys.exit(check(a.story, a.state))
