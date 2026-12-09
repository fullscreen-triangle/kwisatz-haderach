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


def repo_card(st: dict, r: dict, exp: dict) -> str:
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
    return (f'<a class="rcard lane-{e(exp["lane"])}" href="{e(r["name"])}.html"><span class="rname">{e(r["name"])}</span>'
            f'<span class="rspan">{span(r)}</span><span class="rstats">{e(" · ".join(stats))}</span>{latest}</a>')


def render_story(st: dict, recs: dict[str, dict], shell, person: dict) -> str:
    exps = st["experiment"]
    allc = [c for r in recs.values() for c in r["commits"]]
    newest = max((r for r in recs.values() if r["last"]), key=lambda r: r["last"], default=None)
    figs = "".join(f'<div><b>{e(f["value"])}</b><span>{e(f["label"])}</span></div>' for f in st.get("figure", []))
    figs += f'<div><b>{len(recs)}</b><span>repositories</span></div><div><b>{len(allc):,}</b><span>lab notebook entries</span></div>'
    newline = (f'<p class="newest">Newest entry: {day(newest["last"])}, in <a href="{e(newest["name"])}.html">{e(newest["name"])}</a>'
               + (f': {e(newest["commits"][0]["s"])}' if newest["commits"] else "") + "</p>") if newest else ""
    toc = ['<a href="#materials">Materials</a>'] + [f'<a href="#exp-{e(x["id"])}">{i}. {e(x["title"])}</a>'
                                                     for i, x in enumerate(exps, 1)] + ['<a href="#results">Results</a>', '<a href="#help">Help finish it</a>']
    body = [f'<header class="shero"><div class="wrap"><p class="crumb"><a href="../../index.html">{e(person["name"])}</a></p>'
            f'<h1>{e(st["title"])}</h1><p class="sub">{e(st.get("subtitle", ""))}</p>{paras(st.get("lede", ""))}'
            f'<div class="sfigs">{figs}</div>{newline}</div></header>',
            '<section class="tlband"><div class="wrap"><div id="tl" class="tl" role="img" '
            'aria-label="Timeline of every repository in the story; each tick is a lab notebook entry"></div>'
            '<div id="tip" class="tip" hidden></div>'
            + ('<ol class="mlegend">' + "".join(f'<li><b>{i}</b> <time>{day(m["date"])}</time> {e(m["label"])}</li>'
                                              for i, m in enumerate(st.get("marker", []), 1)) + '</ol>' if st.get("marker") else "") +
            '<p class="tlnote">Each bar is a repository, from its first commit to its latest; each tick is one entry in its '
            'lab notebook. Every repository began by importing older work, so a bar\u2019s left end is the latest its work can '
            'have started. Hover for detail; click a bar to open that repository’s manuscripts, code and notebook. '
            'While you read, the bars of the experiment in view stay lit.</p></div></section>',
            f'<nav class="toc"><div class="wrap">{"".join(toc)}</div></nav>']
    mat = st.get("materials", {})
    if mat:
        items = "".join(f"<li>{e(i)}</li>" for i in mat.get("items", []))
        body.append(f'<section id="materials" class="exp"><div class="wrap"><div class="eside"><span class="enum">Materials</span></div>'
                    f'<div class="emain"><h2>The test subject</h2>{paras(mat.get("text", ""))}<ul class="kit">{items}</ul></div></div></section>')
    for i, x in enumerate(exps, 1):
        rs = [recs[r["name"]] for r in x.get("repo", []) if r["name"] in recs]
        firsts = [r["first"] for r in rs if r["first"]]
        lasts = [r["last"] for r in rs if r["last"]]
        when = f"{min(firsts):%b %Y} \u2013 {max(lasts):%b %Y}" if firsts and lasts else ""
        hind = f'<aside class="hind"><b>In hindsight.</b> {e(" ".join(x["hindsight"].split()))}</aside>' if x.get("hindsight") else ""
        body.append(f'<section class="exp" id="exp-{e(x["id"])}" data-exp="{e(x["id"])}"><div class="wrap">'
                    f'<div class="eside"><span class="enum">Experiment {i}</span><span class="ewhen lane-{e(x["lane"])}">{when}</span></div>'
                    f'<div class="emain"><h2>{e(x["title"])}</h2><dl class="arm"><dt>Aim</dt><dd>{e(x.get("aim", ""))}</dd>'
                    f'<dt>Method</dt><dd>{e(x.get("method", ""))}</dd></dl>{paras(x.get("text", ""))}{hind}'
                    f'<div class="rcards">{"".join(repo_card(st, r, x) for r in rs)}</div></div></div></section>')
    cls = {"passed": "ok", "waiting": "wait", "cannot": "no", "open": "open"}
    rows = "".join(f'<tr><td><b>{e(c["name"])}</b></td><td>{e(c["reads"])}</td>'
                   f'<td><span class="st {cls.get(c.get("status"), "open")}">{e(c["result"])}</span></td></tr>'
                   for c in st.get("check", []))
    body.append(f'<section id="results" class="exp tinted"><div class="wrap"><div class="eside"><span class="enum">Results</span></div>'
                f'<div class="emain"><h2>Where placing the race stands</h2><div class="scroll"><table class="checks">'
                f'<thead><tr><th>Check</th><th>What it reads</th><th>Result so far</th></tr></thead><tbody>{rows}</tbody></table></div></div></div></section>')
    asks = "".join(f'<div class="ask"><h3>{e(a["title"])}</h3><p>{e(a["text"])}</p></div>' for a in st.get("ask", []))
    mail = person.get("email", "")
    body.append(f'<section id="help" class="exp"><div class="wrap"><div class="eside"><span class="enum">Open</span></div>'
                f'<div class="emain"><h2>Help finish it</h2><p>The report stops where the evidence does. Any of these would move it on; '
                f'so would a correction to anything above.</p><div class="asks">{asks}</div>'
                + (f'<p class="contact">Write to <a href="mailto:{e(mail)}">{e(mail)}</a>.</p>' if mail else "")
                + "</div></div></section>")
    data = {"lanes": st.get("lane", []),
            "exps": [{"id": x["id"], "title": x["title"], "lane": x["lane"], "n": i} for i, x in enumerate(exps, 1)],
            "repos": [{"name": r["name"], "exp": x["id"], "lane": x["lane"], "private": recs[r["name"]]["private"],
                       "from": recs[r["name"]]["first"].date().isoformat() if recs[r["name"]]["first"] else None,
                       "to": recs[r["name"]]["last"].date().isoformat() if recs[r["name"]]["last"] else None,
                       "n": len(recs[r["name"]]["commits"]),
                       "ticks": sorted({c["t"].date().isoformat() for c in recs[r["name"]]["commits"]})}
                      for x in exps for r in x.get("repo", []) if r["name"] in recs],
            "markers": [{"date": m["date"].isoformat(), "label": m["label"]} for m in st.get("marker", [])]}
    blob = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    body.append(f'<script type="application/json" id="story-data">{blob}</script><script src="../../story.js" defer></script>')
    return shell(f'{st["title"]} · {person["name"]}', "\n".join(body), depth=2)


def render_repo(st: dict, x: dict, i: int, r: dict, prev: dict | None, nxt: dict | None, shell, person: dict) -> str:
    head = (f'<header class="rhero"><div class="wrap"><p class="crumb"><a href="index.html">{e(st["title"])}</a> \u203a '
            f'<a href="index.html#exp-{e(x["id"])}">Experiment {i}: {e(x["title"])}</a></p><h1>{e(r["name"])}</h1>'
            f'<p class="sub">{span(r)}' + (f' · {plural(len(r["commits"]), "lab notebook entry", "lab notebook entries")} · {plural(r["files"], "file")}' if not r["private"] else " · private repository")
            + "</p>" + (f'<p class="links"><a href="{e(r["url"])}">The code on GitHub</a></p>' if r["url"] else "") + "</div></header>")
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

def load_stories(here: Path) -> list[dict]:
    out = []
    for f in sorted((here / "stories").glob("*.toml")):
        st = tomllib.loads(f.read_text(encoding="utf-8"))
        if NAME_RE.match(st.get("id", "")):
            out.append(st)
    return out


def build_stories(stories: list[dict], owner: str, public: dict, state: Path, out: Path, shell, person: dict,
                  offline: bool = False) -> list[dict]:
    """Writes out/story/<id>/ for each story; returns one summary per story for the home page."""
    clones = state / "clones"
    clones.mkdir(parents=True, exist_ok=True)
    blobs = Blobs(state / f"story-blobs-v{READ_VERSION}.json")
    summaries = []
    for st in stories:
        recs: dict[str, dict] = {}
        for x in st.get("experiment", []):
            for r in x.get("repo", []):
                name = r["name"]
                if name in recs or not NAME_RE.match(name):
                    continue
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
        d = out / "story" / st["id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(render_story(st, recs, shell, person), encoding="utf-8", newline="\n")
        order = [(i, x, recs[r["name"]]) for i, x in enumerate(st.get("experiment", []), 1)
                 for r in x.get("repo", []) if r["name"] in recs]
        for k, (i, x, r) in enumerate(order):
            prev = order[k - 1][2] if k else None
            nxt = order[k + 1][2] if k + 1 < len(order) else None
            (d / f'{r["name"]}.html').write_text(render_repo(st, x, i, r, prev, nxt, shell, person), encoding="utf-8", newline="\n")
        newest = max((r for r in recs.values() if r["last"]), key=lambda r: r["last"], default=None)
        summaries.append({"id": st["id"], "title": st["title"], "subtitle": st.get("subtitle", ""), "lede": st.get("lede", ""),
                          "repos": len(recs), "entries": sum(len(r["commits"]) for r in recs.values()),
                          "experiments": len(st.get("experiment", [])),
                          "newest": (newest["name"], newest["last"]) if newest else None})
        log(f'{st["id"]}: {len(recs)} repositories, {summaries[-1]["entries"]} notebook entries')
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
