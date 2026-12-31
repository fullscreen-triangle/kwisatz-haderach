import json
import re
from pathlib import Path

import book
import story

HERE = Path(__file__).resolve().parent


def ctx(**kw):
    c = book.Ctx(data={"t.csv": b"a,b,k\n1,2,x\n"}, media={"m.mp4": "media/m.mp4"},
                 repos={"r": {"private": False, "commits": [1], "manuscripts": []}})
    for k, v in kw.items():
        setattr(c, k, v)
    return c


def test_markdown_is_escaped_and_math_survives_inline_markup():
    d = book.render("A <script>x</script> and *it* **b** `c<d` $a_1 * b_2 * c$ [l](javascript:alert(1)) [m](https://x.org).", ctx())
    assert "<script>" not in d.html and "&lt;script&gt;" in d.html
    assert "<em>it</em>" in d.html and "<strong>b</strong>" in d.html and "<code>c&lt;d</code>" in d.html
    assert '<span class="tex">a_1 * b_2 * c</span>' in d.html
    assert "javascript" not in d.html and '<a href="https://x.org">m</a>' in d.html


def test_blocks_headings_lists_tables_notes_and_display_math():
    src = ("## One\n\nText.[^n]\n\n- a\n- b\n\n1. x\n2. y\n\n| h | i |\n|---|---|\n| 1 | 2 |\n\n"
           "$$\nx = \frac{1}{2}\n$$\n\n> quoted\n\n---\n\n[^n]: A note.\n")
    d = book.render(src, ctx())
    assert d.headings == [(2, "one", "One")] and '<h2 id="one">' in d.html
    assert '<ul class="pl"><li>a</li><li>b</li></ul>' in d.html and '<ol class="pl">' in d.html
    assert "<th>h</th>" in d.html and "<td>2</td>" in d.html
    assert '<div class="tex d">x = \frac{1}{2}</div>' in d.html
    assert "<blockquote><p>quoted</p></blockquote>" in d.html and 'class="orn"' in d.html
    assert 'id="fn-n"' in d.notes and 'href="#fn-n"' in d.html


def test_chart_block_checks_columns_and_serves_json():
    good = '```chart\n{"caption": "c", "spec": {"version": "spectacular/v0", "data": {"url": "t.csv"}, "views": [{"type": "scatter", "x": "a", "y": "b"}]}}\n```'
    c = ctx()
    d = book.render(good, c)
    spec = json.loads(re.search(r'id="spec-1">(.*?)</script>', d.html).group(1))
    assert spec["data"]["url"] == "data/t.json" and c.problems == [] and c.charts == 1 and "t.csv" in c.used_data
    c2 = ctx()
    book.render(good.replace('"y": "b"', '"y": "zz"').replace("t.csv", "t.csv"), c2)
    assert any("zz" in p for p in c2.problems)
    c3 = ctx()
    book.render(good.replace("t.csv", "nope.csv"), c3)
    assert any("nope.csv" in p for p in c3.problems)
    assert json.loads(book.csv_to_json(b"a,b\n1,x\n2.5,\n")) == [{"a": 1, "b": "x"}, {"a": 2.5, "b": None}]


def test_video_aside_pull_and_repo_blocks():
    c = ctx()
    d = book.render('```video\n{"src": "m.mp4", "caption": "v"}\n```\n\n```aside Box\n**x**\n```\n\n```pull\nq\n```\n\n```repo\nr nobody\n```', c)
    assert '<video controls preload="metadata" playsinline src="media/m.mp4">' in d.html
    assert '<aside class="box"><h4>Box</h4><p><strong>x</strong></p></aside>' in d.html
    assert 'class="pull"' in d.html and 'href="r.html"' in d.html
    assert c.videos == 1 and any("nobody" in p for p in c.problems)


def test_shipped_chapters_render_without_problems():
    for st in story.load_stories(HERE):
        if not st.get("_dir"):
            continue
        chapters = book.load_chapters(st["_dir"])
        names = [r["name"] for x in st.get("experiment", []) for r in x.get("repo", [])] + \
                [n for c in chapters for n in c.fm.get("repos", [])]
        recs = {n: story.private_repo({"name": n}) for n in names}
        data, media = story.gather_files(st, [], "", {}, HERE, HERE, True)
        for c in chapters:
            for item in c.fm.get("data", []):
                data.setdefault(item["name"], b"")
            for item in c.fm.get("assets", []):
                media.setdefault(item["name"], b"")
        chs, problems, _, pages = story.render_chapters(st, chapters, recs, data, media,
                                                       lambda t, b, **kw: b)
        assert problems == []
        for slug, html in pages.items():
            assert "<script>" not in html, slug


def test_labelled_chapters_take_no_number(tmp_path):
    d = tmp_path / "chapters"; d.mkdir()
    for name, fm in (("00-pro", 'label = "Prologue"\ntitle = "P"'), ("01-a", 'title = "A"'), ("02-b", 'title = "B"'),
                     ("03-epi", 'label = "Epilogue"\ntitle = "E"')):
        (d / f"{name}.md").write_text(f"+++\n{fm}\n+++\n\nText.\n", encoding="utf-8")
    cs = book.load_chapters(tmp_path)
    assert [(c.n, c.label) for c in cs] == [(0, "Prologue"), (1, "Chapter 1"), (2, "Chapter 2"), (0, "Epilogue")]
    assert cs[1].mark == "1" and cs[0].mark != "0"


def test_a_page_download_resolves_to_the_newest_matching_file():
    fm = {"download": {"glob": "App-*-setup.exe", "platform": "Windows"}}
    files = {"App-0.1.0-setup.exe": {"size": 2_000_000, "sha256": "a" * 64, "mtime": 1},
             "App-0.2.0-setup.exe": {"size": 3_000_000, "sha256": "b" * 64, "mtime": 2},
             "Other.exe": {"size": 1, "sha256": "c" * 64, "mtime": 3}}
    dl = book.resolve_download(fm, files)
    assert dl["name"] == "App-0.2.0-setup.exe" and dl["sha256"] == "b" * 64
    assert book.resolve_download(fm, {}) is None and book.resolve_download({}, files) is None
    box = book.download_box(dl, "../../")
    assert 'href="../../download/App-0.2.0-setup.exe" download' in box and "3.0 MB" in box and "b" * 64 in box


def test_a_page_says_what_it_describes_and_is_held_against_the_file_offered():
    fm = {"download": {"glob": "x/x-*-setup.exe", "platform": "Windows"}, "describes": {"version": "0.1.0", "build": "AAAA"}}
    files = {"x/x-0.1.0-setup.exe": {"size": 1, "sha256": "aaaa" + "0" * 60, "mtime": 1.0, "released": "2026-12-30"}}
    dl = book.resolve_download(fm, files)
    assert dl["version"] == "0.1.0" and dl["released"] == "2026-12-30"
    assert book.edition(fm, dl)["state"] == "current"
    assert book.edition_line(book.edition(fm, dl)) == "This page describes version 0.1.0."
    rebuilt = {**dl, "sha256": "bbbb" + "0" * 60}
    assert book.edition(fm, rebuilt)["state"] == "behind" and "earlier build of version 0.1.0" in book.edition_line(book.edition(fm, rebuilt))
    newer = book.resolve_download(fm, {**files, "x/x-0.2.0-setup.exe": {"size": 1, "sha256": "c" * 64, "mtime": 2.0}})
    line = book.edition_line(book.edition(fm, newer))
    assert newer["version"] == "0.2.0" and "describes version 0.1.0" in line and "offered is version 0.2.0" in line
    assert line in book.download_box(newer, "../../", book.edition(fm, newer))
    silent = {"download": fm["download"]}
    assert book.edition(silent, dl)["state"] == "undeclared" and book.edition_line(book.edition(silent, dl)) == ""
    assert "edition" not in book.download_box(dl, "../../", book.edition(silent, dl))
    assert book.edition({}, None) is None and book.edition({"describes": {"version": "3"}}, None)["state"] == "no build"
