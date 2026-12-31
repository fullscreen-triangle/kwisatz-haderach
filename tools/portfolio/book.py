"""Chapters: a story told as a book, one Markdown file per chapter.

A chapter is stories/<id>/chapters/NN-slug.md: TOML front matter between +++ lines, then a small,
fixed Markdown dialect. Everything in it is escaped; nothing in a chapter can inject markup.

    +++
    title = "Fifty cycles a second"
    dek = "The standfirst: one or two sentences under the title."
    part = "utc"                      # the story's [[experiment]] id this chapter belongs to
    repos = ["geodcat-ap-plus-consumer"]
    data = [{ name = "track.csv", repo = "sighthound", path = "data/track.csv" }]   # optional
    assets = [{ name = "pose.mp4", repo = "moriarty-sese-seko", path = "media/pose.mp4" }]  # optional
    +++

Blocks: paragraphs; ## and ### headings; > quotes; - and 1. lists; | pipe | tables |; ---;
$$ display math $$ (LaTeX, rendered in the browser to MathML); [^n]: footnotes. Inline: **bold**,
*italic*, `code`, $math$, [text](https://…), [^n]. Fenced blocks:

    ```chart      {"caption": "…", "spec": {spectacular spec; data.url names a data file}}
    ```video      {"src": "media/x.mp4" or an asset name, "caption": "…", "poster": "…"}
    ```image      {"src": "media/x.png" or an asset name, "alt": "…", "caption": "…"}
    ```aside Title    Markdown inside a box
    ```pull       a pull quote
    ```repo       repo-name another-repo   (cards linking to the repository dossiers)

Data files are stories/<id>/data/<name> or a chapter's `data` entry read from a public
repository at build time; they are served from story/<id>/data/.
"""
from __future__ import annotations

import csv
import fnmatch
import html
import io
import json
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

e = html.escape
WORDS_PER_MINUTE = 230
MINUTES_PER_FIGURE = 2
SLUG_RE = re.compile(r"^\d{2}-[a-z0-9-]+$")


@dataclass
class Ctx:
    """What a chapter's blocks may refer to, and what rendering them found."""
    data: dict[str, Path | bytes] = field(default_factory=dict)      # name -> file or contents
    media: dict[str, str] = field(default_factory=dict)              # name -> url relative to the chapter
    repos: dict[str, dict] = field(default_factory=dict)             # name -> reading (for cards)
    figure: int = 0
    problems: list[str] = field(default_factory=list)
    used_data: set[str] = field(default_factory=set)
    charts: int = 0
    videos: int = 0


@dataclass
class Doc:
    html: str
    headings: list[tuple[int, str, str]]
    words: int
    notes: str


def front_matter(text: str) -> tuple[dict, str]:
    if text.startswith("+++"):
        _, fm, body = text.split("+++", 2)
        return tomllib.loads(fm), body
    return {}, text


def slugify(s: str) -> str:
    s = re.sub(r"<[^>]+>|\$[^$]*\$", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "s"


def breadcrumb(items: list[tuple[str, str]]) -> str:
    """The trail above a page: (label, address) pairs, outermost first."""
    return ('<nav class="breadcrumb" aria-label="Breadcrumb">'
            + "<span>/</span>".join(f'<a href="{e(href)}">{e(label)}</a>' for label, href in items) + "</nav>")


# ── inline ──────────────────────────────────────────────────────────────────────

def inline(s: str) -> str:
    keep: list[str] = []

    def hold(h: str) -> str:
        keep.append(h)
        return f"\x00{len(keep) - 1}\x00"

    s = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{e(m[1])}</code>"), s)
    s = re.sub(r"(?<![\\$])\$([^$\n]+?)(?<!\\)\$", lambda m: hold(f'<span class="tex">{e(m[1])}</span>'), s)
    s = s.replace("\\$", "$")
    s = e(s, quote=False)

    def link(m: re.Match) -> str:
        url = html.unescape(m[2])
        if not re.match(r"^(https?://|mailto:|#|[\w./-]+$)", url) or url.lower().startswith("javascript"):
            return m[1]
        return f'<a href="{e(url)}">{m[1]}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\[\^([\w-]+)\]", lambda m: f'<sup class="fn"><a href="#fn-{m[1]}" id="fr-{m[1]}">{m[1]}</a></sup>', s)
    s = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])", r"<em>\1</em>", s)
    s = s.replace(" -- ", " – ").replace("---", "—")
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m[1])], s)


def plain_words(s: str) -> int:
    s = re.sub(r"\$\$.*?\$\$|\$[^$]*\$|```.*?```", " ", s, flags=re.S)
    return len(re.findall(r"[A-Za-zÀ-ɏ0-9]+", s))


# ── blocks ──────────────────────────────────────────────────────────────────────

def render(body: str, ctx: Ctx, base_heading: int = 2) -> Doc:
    lines = body.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    heads: list[tuple[int, str, str]] = []
    seen: set[str] = set()
    notes: dict[str, str] = {}
    para: list[str] = []
    i = 0

    def flush() -> None:
        if para:
            out.append(f"<p>{inline(' '.join(x.strip() for x in para))}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush(); i += 1; continue
        if s.startswith("```"):
            flush()
            kind, _, arg = s[3:].strip().partition(" ")
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                buf.append(lines[j]); j += 1
            out.append(directive(kind, arg.strip(), "\n".join(buf), ctx))
            i = j + 1; continue
        if s.startswith("$$"):
            flush()
            if len(s) > 4 and s.endswith("$$"):           # $$ … $$ on one line
                tex, j = s[2:-2], i
            else:
                buf, j = [s[2:]], i + 1
                while j < len(lines) and not lines[j].rstrip().endswith("$$"):
                    buf.append(lines[j]); j += 1
                if j < len(lines):
                    buf.append(lines[j].rstrip()[:-2])
                tex = "\n".join(buf)
            out.append(f'<div class="tex d">{e(tex.strip())}</div>')
            i = j + 1; continue
        m = re.match(r"^(#{2,4})\s+(.*)$", s)
        if m:
            flush()
            level = len(m[1])
            text = m[2].strip()
            hid = slugify(text)
            while hid in seen:
                hid += "-x"
            seen.add(hid)
            heads.append((level, hid, text))
            out.append(f'<h{level} id="{hid}">{inline(text)}</h{level}>')
            i += 1; continue
        if s in ("---", "***", "* * *"):
            flush(); out.append('<hr class="orn">'); i += 1; continue
        m = re.match(r"^\[\^([\w-]+)\]:\s*(.*)$", s)
        if m:
            flush()
            buf = [m[2]]
            j = i + 1
            while j < len(lines) and lines[j].startswith("    "):
                buf.append(lines[j].strip()); j += 1
            notes[m[1]] = " ".join(buf)
            i = j; continue
        if s.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip()); i += 1
            out.append(f"<blockquote>{render(chr(10).join(buf), ctx).html}</blockquote>")
            continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            out.append(table(rows))
            continue
        lm = re.match(r"^([-*]|\d+\.)\s+(.*)$", s)
        if lm and not para:
            ordered = lm[1][0].isdigit()
            items: list[str] = []
            while i < len(lines):
                t = lines[i]
                mm = re.match(r"^\s*([-*]|\d+\.)\s+(.*)$", t)
                if mm and (mm[1][0].isdigit()) == ordered and not t.startswith("    "):
                    items.append(mm[2]); i += 1
                elif t.startswith("  ") and t.strip() and items:
                    items[-1] += " " + t.strip(); i += 1
                else:
                    break
            tag = "ol" if ordered else "ul"
            out.append(f'<{tag} class="pl">' + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para.append(line)
        i += 1
    flush()
    note_html = ""
    if notes:
        note_html = ('<section class="notes" id="notes"><h2>Notes</h2><ol>' + "".join(
            f'<li id="fn-{e(k)}"><span class="nk">{e(k)}</span> {inline(v)} <a class="back" href="#fr-{e(k)}">↩</a></li>'
            for k, v in notes.items()) + "</ol></section>")
    return Doc("\n".join(out), heads, plain_words(body), note_html)


def table(rows: list[list[str]]) -> str:
    if len(rows) >= 2 and all(re.fullmatch(r":?-{2,}:?", c) for c in rows[1]):
        head, body = rows[0], rows[2:]
    else:
        head, body = [], rows
    th = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>" if head else ""
    tb = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="tscroll"><table class="dt">{th}<tbody>{tb}</tbody></table></div>'


# ── directives ──────────────────────────────────────────────────────────────────

def directive(kind: str, arg: str, body: str, ctx: Ctx) -> str:
    try:
        if kind == "chart":
            return chart(json.loads(body), ctx)
        if kind in ("video", "image"):
            return media(kind, json.loads(body), ctx)
        if kind == "aside":
            inner = render(body, ctx)
            title = f"<h4>{inline(arg)}</h4>" if arg else ""
            return f'<aside class="box">{title}{inner.html}</aside>'
        if kind == "pull":
            return f'<blockquote class="pull"><p>{inline(" ".join(body.split()))}</p></blockquote>'
        if kind == "repo":
            names = (arg + " " + body).split()
            cards = []
            for n in names:
                r = ctx.repos.get(n)
                if not r:
                    ctx.problems.append(f"repo card: {n} is not in the story")
                    continue
                stat = "private repository" if r["private"] else f'{len(r["commits"])} notebook entries · {len(r["manuscripts"])} manuscripts'
                cards.append(f'<a class="rchip" href="{e(n)}.html"><b>{e(n)}</b><span>{e(stat)}</span></a>')
            return f'<div class="rchips">{"".join(cards)}</div>'
        if kind in ("", "text", "code"):
            return f"<pre class=\"code\"><code>{e(body)}</code></pre>"
    except (ValueError, KeyError, TypeError) as ex:
        ctx.problems.append(f"{kind} block: {ex}")
        return ""
    ctx.problems.append(f"unknown block ```{kind}")
    return ""


def csv_columns(src: Path | bytes) -> list[str]:
    raw = src.read_bytes() if isinstance(src, Path) else src
    first = raw[:65536].decode("utf-8", "replace").splitlines()[:1]
    return next(csv.reader(io.StringIO(first[0])), []) if first else []


def spec_fields(spec: dict) -> set[str]:
    names = set()
    for v in spec.get("views", []):
        for k in ("x", "y", "z", "field", "color", "size", "source", "target", "low", "high", "category", "value", "label"):
            if isinstance(v.get(k), str):
                names.add(v[k])
    return names


def chart(block: dict, ctx: Ctx) -> str:
    spec = dict(block["spec"])
    url = spec.get("data", {}).get("url")
    if url:
        name = Path(url).name
        if name not in ctx.data:
            ctx.problems.append(f"chart: no data file {name}")
            return ""
        cols = set(csv_columns(ctx.data[name])) if name.endswith(".csv") else None
        if cols is not None:
            missing = spec_fields(spec) - cols
            if missing:
                ctx.problems.append(f"chart on {name}: no column(s) {', '.join(sorted(missing))}")
        ctx.used_data.add(name)
        # Served as JSON rows: spectacular's CSV reader compiles code at run time, which the
        # page's content security policy forbids, and its JSON reader does not.
        served = name[:-4] + ".json" if name.endswith(".csv") else name
        spec["data"] = {k: v for k, v in spec["data"].items() if k != "format"} | {"url": f"data/{served}"}
    spec.setdefault("theme", "light")  # the site has one theme; "auto" would follow the reader's system
    ctx.figure += 1
    ctx.charts += 1
    n = ctx.figure
    blob = json.dumps(spec, separators=(",", ":")).replace("<", "\\u003c")
    cap = block.get("caption", "")
    return (f'<figure class="fig chart" id="fig-{n}"><div class="sv" data-spec="spec-{n}">'
            f'<p class="svload">Interactive figure: brush or click any panel to filter the others.</p></div>'
            f'<script type="application/json" id="spec-{n}">{blob}</script>'
            f'<figcaption><b>Figure {n}.</b> {inline(cap)}</figcaption></figure>')


def media(kind: str, block: dict, ctx: Ctx) -> str:
    src = block["src"]
    url = ctx.media.get(src) or ctx.media.get(Path(src).name)
    if not url:
        ctx.problems.append(f"{kind}: no media file {src}")
        return ""
    ctx.figure += 1
    n = ctx.figure
    cap = f'<figcaption><b>Figure {n}.</b> {inline(block.get("caption", ""))}</figcaption>'
    if kind == "video":
        ctx.videos += 1
        poster = ctx.media.get(block.get("poster", ""), "")
        pa = f' poster="{e(poster)}"' if poster else ""
        return (f'<figure class="fig vid" id="fig-{n}"><video controls preload="metadata" playsinline{pa} '
                f'src="{e(url)}"></video>{cap}</figure>')
    return (f'<figure class="fig img" id="fig-{n}"><img loading="lazy" src="{e(url)}" alt="{e(block.get("alt", ""))}">'
            f"{cap}</figure>")


# ── pages ───────────────────────────────────────────────────────────────────────

@dataclass
class Chapter:
    slug: str
    n: int
    fm: dict
    body: str

    @property
    def title(self) -> str:
        return self.fm.get("title", self.slug)

    @property
    def label(self) -> str:
        """"Chapter 3", or the front matter's own label ("Prologue", "Epilogue"), which takes no number."""
        return self.fm.get("label") or f"Chapter {self.n}"

    @property
    def mark(self) -> str:
        return str(self.n) if self.n else "§"


def load_chapters(d: Path) -> list[Chapter]:
    out = []
    for f in sorted((d / "chapters").glob("*.md")):
        if not SLUG_RE.match(f.stem):
            continue
        fm, body = front_matter(f.read_text(encoding="utf-8"))
        n = 0 if fm.get("label") else sum(1 for c in out if c.n) + 1
        out.append(Chapter(f.stem, n, fm, body))
    return out


def minutes(doc: Doc, ctx: Ctx) -> int:
    return max(1, round(doc.words / WORDS_PER_MINUTE + MINUTES_PER_FIGURE * (ctx.charts + ctx.videos)))


def version_in(name: str, glob: str) -> str | None:
    """What stands for the `*` of a page's glob in a file name: the version."""
    if glob.count("*") != 1 or not fnmatch.fnmatchcase(name, glob):
        return None
    head, tail = glob.split("*")
    return name[len(head):len(name) - len(tail)] or None


def resolve_download(fm: dict, downloads: dict | None) -> dict | None:
    """The newest file matching a page's `download.glob`, with its size and checksum, the version its
    name gives and the day its channel says it was released, or None."""
    want = fm.get("download")
    if not isinstance(want, dict) or not downloads:
        return None
    hits = sorted((n for n in downloads if fnmatch.fnmatchcase(n, want.get("glob", ""))),
                  key=lambda n: downloads[n]["mtime"])
    if not hits:
        return None
    d = downloads[hits[-1]]
    return {"name": hits[-1], "size": d["size"], "sha256": d["sha256"], "platform": want.get("platform", ""),
            "version": version_in(hits[-1], want.get("glob", "")) or "", "released": d.get("released", "")}


def edition(fm: dict, dl: dict | None) -> dict | None:
    """What a page says it describes (`describes = { version, build, source }` in its front matter),
    held against the file it offers. `build` is the start of that file's SHA-256. States: current,
    behind (another version or another build is offered), undeclared (the page does not say)."""
    d = fm.get("describes") if isinstance(fm.get("describes"), dict) else {}
    said, build = str(d.get("version", "")).strip(), str(d.get("build", "")).strip().lower()
    if not dl:
        return {"state": "no build", "describes": said, "offered": "", "source": str(d.get("source", ""))} if said else None
    if not said:
        state = "undeclared"
    elif said == dl.get("version") and dl["sha256"].startswith(build):
        state = "current"
    else:
        state = "behind"
    return {"state": state, "describes": said, "offered": dl.get("version", ""), "source": str(d.get("source", ""))}


def edition_line(ed: dict | None) -> str:
    """One sentence for a reader on what the page describes, or nothing when the page does not say."""
    if not ed or not ed["describes"] or ed["state"] == "undeclared":
        return ""
    if ed["state"] == "behind" and ed["offered"] and ed["offered"] != ed["describes"]:
        return (f'This page describes version {ed["describes"]}. The installer offered is version {ed["offered"]}, '
                f'and what changed is not on this page yet.')
    if ed["state"] == "behind":
        return f'This page describes an earlier build of version {ed["describes"]} than the one offered.'
    return f'This page describes version {ed["describes"]}.'


def download_box(dl: dict, up: str, ed: dict | None = None) -> str:
    mb = dl["size"] / 1e6
    line = edition_line(ed)
    return (f'<div class="dlbox"><a class="action" href="{up}download/{e(dl["name"])}" download>Download the installer</a>'
            f'<p class="dlmeta">{e(dl["platform"])} · {e(dl["name"].rsplit("/", 1)[-1])} · {mb:.1f} MB</p>'
            f'<p class="dlsum">SHA-256 <code>{e(dl["sha256"])}</code></p>'
            + (f'<p class="dlmeta edition">{e(line)}</p>' if line else "") + '</div>')


def chapter_page(st: dict, ch: Chapter, doc: Doc, ctx: Ctx, mins: int, prev: Chapter | None, nxt: Chapter | None,
                 parts: dict[str, tuple[int, dict]], shell) -> str:
    """A chapter as a reading page: the trail, the page's own contents beside it, then the text."""
    site = st.get("_site", "Groupbench")
    up = "../../"
    part = parts.get(ch.fm.get("part", ""))
    lane = part[1]["lane"] if part else ""
    title = inline(ch.title)
    if st.get("kind") == "products":
        nav = "products"
        trail = [(site, up), ("Products", f"{up}products/")]
        div = next((d for d in st.get("division", []) if d.get("id") == ch.fm.get("division")), None)
        if div:
            trail.append((div["name"], f'{up}products/{div["id"]}/'))
        trail.append((ch.title, f'{up}product/{ch.slug.split("-", 1)[1]}/'))
        title += "."
    else:
        nav = "research"
        trail = [(site, up), ("Research", f"{up}research/"), (st["title"], "index.html")]
        if part:
            trail.append((f'Part {part[0]}: {part[1]["title"]}', f'index.html#part-{part[1]["id"]}'))
    chips = "".join(f'<a href="{e(r)}.html">{e(r)}</a>' for r in ch.fm.get("repos", []) if r in ctx.repos)
    meta = [f"{mins} min read"]
    if ctx.charts:
        meta.append(f'{ctx.charts} interactive figure{"s" if ctx.charts != 1 else ""}')
    if ctx.videos:
        meta.append(f'{ctx.videos} video{"s" if ctx.videos != 1 else ""}')
    toc = "".join(f'<a class="l{lv}" href="#{hid}">{inline(t)}</a>' for lv, hid, t in doc.headings if lv <= 3)
    if doc.notes:
        toc += '<a class="l2" href="#notes">Notes</a>'
    label = st.get("toc_label", "In this chapter")
    pn = '<nav class="pn">' + (f'<a href="{e(prev.slug)}.html">← {e(prev.title)}</a>' if prev else '<a href="index.html">← Contents</a>') + \
         (f'<a href="{e(nxt.slug)}.html">{e(nxt.title)} →</a>' if nxt else f'<a href="{e(st.get("end_href", "index.html#appendix"))}">{e(st.get("end_label", "Appendix"))} →</a>') + "</nav>"
    data = json.dumps({"book": st["id"], "slug": ch.slug, "n": ch.n}).replace("<", "\\u003c")
    long = ' class="long"' if len(ch.title) > 24 else ""
    body = (f'<div class="rprog" aria-hidden="true"><span id="rbar"></span></div>'
            f'<section class="page">{breadcrumb(trail)}<div class="reader book">'
            f'<aside class="ctoc" aria-label="{e(label)}"><strong>{e(label)}</strong>{toc}</aside>'
            f'<article class="prose"><header class="chead lane-{e(lane)}"><p class="eyebrow">{e(ch.label)}</p><h1{long}>{title}</h1>'
            f'<p class="lede">{inline(ch.fm.get("dek", ""))}</p><p class="cmeta">{" · ".join(meta)}</p>'
            + (f'<p class="cchips">{chips}</p>' if chips else "")
            + (download_box(dl, up, edition(ch.fm, dl)) if (dl := resolve_download(ch.fm, st.get("_downloads")))
               else (f'<p class="cmeta edition">{e(line)}</p>' if (line := edition_line(edition(ch.fm, None))) else "")) + "</header>"
            f'{doc.html}{doc.notes}<div id="chend"></div>{pn}</article></div></section>'
            f'<script type="application/json" id="book-data">{data}</script>')
    scripts = ['<script src="../../lib/temml.min.js" defer></script>']
    if ctx.charts:
        scripts.insert(0, '<script type="module" src="../../lib/spectacular.js"></script>')
    scripts.append('<script src="../../book.js" defer></script>')
    return shell(ch.title, body + "".join(scripts), depth=2, head='<link rel="stylesheet" href="../../lib/temml.css">',
                 nav=nav, desc=ch.fm.get("dek", ""))


NUMBER_RE = re.compile(r"^-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")


def csv_to_json(src: Path | bytes) -> bytes:
    """A CSV table as a JSON array of row objects, numbers as numbers and empty cells as null."""
    raw = src.read_bytes() if isinstance(src, Path) else src
    rows = []
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        row = {}
        for k, v in r.items():
            v = (v or "").strip()
            row[k] = None if v == "" else (float(v) if NUMBER_RE.match(v) and ("." in v or "e" in v.lower()) else
                                            int(v) if NUMBER_RE.match(v) else v)
        rows.append(row)
    return json.dumps(rows, separators=(",", ":"), allow_nan=False).encode("utf-8")
