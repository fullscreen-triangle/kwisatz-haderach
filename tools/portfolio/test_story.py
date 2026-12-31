import datetime as dt
import json
import re
from pathlib import Path

import build
import story

UTC = dt.timezone.utc
HERE = Path(__file__).resolve().parent
PERSON = {"name": "A <B>", "email": "a@example.org"}
CFG = {"owner": "o", "base_url": "https://example.org", "person": {**PERSON, "headline": "h", "intro": "i"},
       "_stories": [{"id": "s"}]}
shell = lambda title, body, depth=2, **kw: build.page(title, body, CFG, depth, **kw)


def t(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=UTC)


def rec(name, **kw):
    r = {"name": name, "private": False, "url": f"https://github.com/o/{name}", "first": t("2025-04-01"),
         "last": t("2025-09-01"), "then": ["The aim <then>."], "then_t": t("2025-04-02"), "now": ["Now."],
         "manuscripts": [{"title": "On <x>", "abstract": "Abs.", "path": "docs/a b.tex", "added": t("2025-05-01")}],
         "pdfs": [{"path": "docs/a.pdf", "added": None}], "langs": [("Rust", 10), ("LaTeX", 3)],
         "dirs": [("docs", 4)], "files": 13,
         "commits": [{"sha": "b" * 40, "t": t("2025-09-01"), "s": "second <entry>"},
                     {"sha": "a" * 40, "t": t("2025-04-01"), "s": "import"}]}
    r.update(kw)
    return r


ST = {"id": "s", "title": "From <a> to b", "subtitle": "sub", "lede": "One.\n\nTwo.",
      "figure": [{"value": "1 s", "label": "gap"}], "lane": [{"id": "body", "title": "Body"}],
      "marker": [{"date": dt.date(2025, 6, 1), "label": "Mark"}],
      "materials": {"text": "kit", "items": ["watch"]},
      "experiment": [{"id": "e1", "lane": "body", "title": "First", "aim": "aim", "method": "m", "text": "t",
                      "hindsight": "h", "repo": [{"name": "pub"}, {"name": "priv", "private": True}]}],
      "check": [{"name": "c", "reads": "r", "result": "x", "status": "passed"}],
      "ask": [{"title": "q", "text": "w"}]}
RECS = {"pub": rec("pub"),
        "priv": story.private_repo({"name": "priv", "from": dt.date(2026, 10, 1), "to": dt.date(2026, 12, 1),
                                    "about": "A <secret-free> summary", "notes": ["one note"]})}


def test_tex_manuscript_reads_title_and_abstract_of_whole_documents_only():
    doc = r"""\documentclass{article}\title{On \emph{closed} loops\thanks{x}}\begin{document}
\begin{abstract}We show $x$ holds~\cite{k}. % hidden
\end{abstract}\end{document}"""
    got = story.tex_manuscript(doc)
    assert got["title"].startswith("On closed loops")
    assert got["abstract"] == "We show x holds."
    assert story.tex_manuscript(r"\section{A part}") is None


def test_readme_paragraphs_skip_headings_badges_code_and_decode_entities():
    md = ("# Title\n\n[![b](x)](y)\n\n```\ncode that is long enough to count as a paragraph here\n```\n\n"
          "A real paragraph that explains what the tool does, long enough to be kept &middot; here.\n\n| a | b |")
    assert story.readme_paragraphs(md) == ["A real paragraph that explains what the tool does, long enough to be kept · here."]


CHS = [{"slug": "01-first", "n": 1, "label": "Chapter 1", "mark": "1", "title": "First <ch>", "dek": "dek", "part": "e1", "mins": 30, "figures": 4,
        "repos": ["pub"], "words": 6000}]


def test_contents_page_carries_timeline_and_chapters_and_no_inline_styles():
    html = story.render_story(ST, RECS, CHS, shell, PERSON)
    assert "style=" not in html and "<script>" not in html
    assert 'src="../../story.js"' in html and 'src="../../book.js"' in html and 'href="../../style.css"' in html
    assert "From &lt;a&gt; to b" in html and "First &lt;ch&gt;" in html and 'href="01-first.html"' in html
    data = json.loads(re.search(r'id="story-data">(.*?)</script>', html).group(1))
    assert [r["name"] for r in data["repos"]] == ["pub", "priv"]
    assert data["repos"][0]["ticks"] == ["2025-04-01", "2025-09-01"] and data["repos"][1]["private"]
    assert 'id="part-e1" data-exp="e1"' in html
    bk = json.loads(re.search(r'id="book-data">(.*?)</script>', html).group(1))
    assert bk["chapters"][0]["slug"] == "01-first"
    assert "mailto:a@example.org" in html and "1 manuscript" in html and "1 manuscripts" not in html
    assert "From &lt;a&gt; to b — Groupbench</title>" in html and 'href="../../research/" class="active"' in html
    assert 'class="breadcrumb"' in html and 'class="action begin" href="01-first.html"' in html


def test_repo_pages_show_aim_manuscripts_code_notebook_and_chapters():
    pub = story.render_repo(ST, RECS["pub"], CHS, None, RECS["priv"], shell, PERSON)
    assert "The aim &lt;then&gt;." in pub and "2 Apr 2025" in pub
    assert "On &lt;x&gt;" in pub and "/blob/HEAD/docs/a%20b.tex" in pub
    assert "/commit/" + "b" * 40 in pub and "priv.html" in pub and 'href="01-first.html"' in pub
    priv = story.render_repo(ST, RECS["priv"], [], RECS["pub"], None, shell, PERSON)
    assert "private repository" in priv and "github.com" not in priv
    assert "one note" in priv and "style=" not in priv


def test_saved_readings_come_back_with_times():
    cache = HERE / ".state-test-story.json"
    try:
        cache.write_text(json.dumps(RECS["pub"], default=str), encoding="utf-8")
        r = story.revive(cache)
        assert r["first"] == RECS["pub"]["first"] and r["commits"][0]["t"] == t("2025-09-01")
        assert r["langs"] == [("Rust", 10), ("LaTeX", 3)] and r["then_t"] == t("2025-04-02")
    finally:
        cache.unlink(missing_ok=True)


def test_shipped_stories_parse_and_name_known_lanes():
    stories = story.load_stories(HERE)
    assert stories, "no stories"
    for st in stories:
        lanes = {l["id"] for l in st.get("lane", [])}
        if st.get("kind") == "products":
            fams = {f["id"] for f in st.get("family", [])}
            chs = __import__("book").load_chapters(st["_dir"])
            assert all(c.fm.get("family") in fams and c.fm.get("card") and c.fm.get("field") for c in chs), st["id"]
            divs = {d["id"] for d in st.get("division", [])}
            assert all(c.fm.get("division") in divs and c.fm.get("tagline") for c in chs), st["id"]
            assert all(len(c.fm["tagline"]) <= 80 for c in chs), "a tagline is one short line"
            continue
        for x in st["experiment"]:
            assert x["lane"] in lanes, x["id"]
            assert all(story.NAME_RE.match(r["name"]) for r in x.get("repo", []))
        css = (HERE / "style.css").read_text(encoding="utf-8")
        assert all(f".lane-{l}" in css for l in lanes)


def test_martial_view_blanks_front_matter_in_place_and_points_links_at_sources():
    text = '+++\ntitle = "A"\nlabel = "Prologue"\n+++\n\nSee [two](02-two.html#f1) and [b](../book/03-x.html), [web](https://e.org/a.html).'
    view = story.martial_view(text, {})
    lines = view.split("\n")
    assert len(lines) == len(text.split("\n")) and lines[:4] == ["", "", "", ""]
    assert "[two](02-two.md#f1)" in view
    assert "[b](../../book/chapters/03-x.md)" in view
    assert "[web](https://e.org/a.html)" in view
    assert story.martial_view("Fast.[^a] Then slow.", {}) == "Fast[^a]. Then slow."
    assert story.martial_view('He said "go."[^b] Then', {}) == 'He said "go[^b]." Then'
    assert story.martial_view("A $gMh/RT$ b.\n$$\nP = FP\n$$\nc", {}) == "A xxxxxxxx b.\n  \n      \n  \nc"
