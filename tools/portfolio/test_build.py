import datetime as dt

import build

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 8, tzinfo=UTC)


def meta(created="2025-03-01T00:00:00Z", pushed="2026-11-01T00:00:00Z", desc="d", homepage=""):
    return {"description": desc, "homepage": homepage,
            "created": build.parse_time(created), "pushed": build.parse_time(pushed)}


CFG = {"owner": "o", "base_url": "https://example.org",
       "company": {"partners": ["P <one>", "Q"], "source": "https://github.com/o"},
       "people": [{"name": "A <B>", "role": "Developer", "text": "Studied <t> at U."}, {"name": "J"}],
       "domain": [{"id": "x", "title": "X", "repos": ["placed"]}],
       "repo": {"placed": {"summary": "s <b>"}, "gone": {"hide": True}}}


def test_projects_grouped_by_domain_unplaced_old_ones_are_earlier():
    public = {"placed": meta(), "recent": meta(pushed="2026-10-01T00:00:00Z"),
              "stale": meta(pushed="2025-04-01T00:00:00Z"), "gone": meta()}
    groups, earlier, every = build.collect(CFG, public, NOW)
    assert [(d["id"], [p.name for p in ps]) for d, ps in groups] == [("x", ["placed"]), ("other", ["recent"])]
    assert [p.name for p in earlier] == ["stale"]
    assert "gone" not in {p.name for p in every}


def test_span_bar_runs_from_first_to_latest_change():
    groups, _, every = build.collect(CFG, {"placed": meta()}, NOW)
    ax = build.axis_for(every, NOW)
    assert ax.start == dt.datetime(2025, 1, 1, tzinfo=UTC)
    svg = build.span_svg(every[0], ax)
    assert 'class="bar"' in svg and "Mar 2025 to Nov 2026" in svg
    assert 'style=' not in svg  # the CSP forbids inline styles


def test_text_is_escaped_and_no_feed_or_commit_messages():
    groups, earlier, every = build.collect(CFG, {"placed": meta()}, NOW)
    out = build.render_company(CFG) + build.render_repositories(CFG, groups, earlier, build.axis_for(every, NOW))
    assert "A &lt;B&gt;" in out and "s &lt;b&gt;" in out and "&lt;t&gt;" in out
    assert "<b>" not in out and "<t>" not in out
    assert "feed.xml" not in out and "commit" not in out.lower()
    assert "style=" not in out  # the CSP forbids inline styles


def test_company_page_is_about_the_organisation_its_people_and_partners():
    out = build.render_company(CFG)
    assert '<strong>A &lt;B&gt;</strong><p class="sub">Developer</p><p class="more">Studied &lt;t&gt; at U.</p>' in out
    assert "<strong>J</strong></div>" in out  # a person may be a name alone
    assert "Groupbench works in strong partnership with P &lt;one&gt; and Q." in out
    assert 'href="https://github.com/o">github.com/o</a>' in out
    for gone in ("Founder", "Path", "Direction", "ORCID", 'id="publications"'):
        assert gone not in out
    bare = build.render_company({**CFG, "company": {}, "people": []})
    assert 'id="people"' not in bare and 'id="partners"' not in bare


BOOK = {"id": "products", "divisions": [{"id": "r", "name": "Research <systems>", "description": "About r."}, {"id": "c", "name": "Creative"}],
        "pages": [{"slug": "01-x-y", "title": "X <y>", "label": "l", "field": "f", "card": "c", "dek": "d", "tagline": "t <u>",
                   "division": "r", "mins": 30, "figures": 4, "sections": [("one", "One *two*")], "site": "https://x.example/",
                   "download": {"name": "x/X-1-setup.exe", "size": 3_000_000, "sha256": "b" * 64, "platform": "Windows"}},
                  {"slug": "02-z", "title": "Z", "label": "", "field": "g", "card": "", "dek": "dz", "division": "nowhere",
                   "mins": 1, "figures": 0, "sections": []}]}


def test_catalogue_groups_products_by_division_and_counts_them():
    cat = build.catalogue_of(BOOK)
    assert [p["id"] for p in cat.products] == ["x-y", "z"] and [d["id"] for d in cat.divisions] == ["r", "c", "other"]
    home = build.render_home(CFG, cat)
    assert "<title>Groupbench — Research and technology</title>" in home and 'class="home-title">Groupbench.</h1>' in home
    assert 'href="products/r/"><strong>Research &lt;systems&gt;</strong><small>1 product</small>' in home
    assert "<small>0 products</small>" in home and "style=" not in home
    all_ = build.render_catalogue(CFG, cat)
    assert 'href="../products/" class="active" aria-current="page">All products <small>2</small>' in all_
    assert 'href="../product/x-y/"><strong>X &lt;y&gt;</strong><span class="tagline">t &lt;u&gt;</span><span class="kind">f</span>' in all_
    one = build.render_catalogue(CFG, cat, cat.divisions[0])
    assert "About r." in one and 'href="../../product/x-y/"' in one and 'product/z/' not in one
    assert 'href="../../products/r/" class="active"' in one and "<title>Products — Groupbench</title>" in one
    assert build.render_home(CFG, build.catalogue_of(None)).count("division-tile") == 0


def test_product_page_offers_installer_application_and_documentation():
    cat = build.catalogue_of(BOOK)
    x = build.render_product(CFG, cat, cat.products[0])
    assert "<title>X &lt;y&gt; — Groupbench</title>" in x and "<h1>X &lt;y&gt;.</h1>" in x and '<p class="eyebrow">f</p>' in x
    assert '<a class="action" href="../../download/x/X-1-setup.exe" data-access download>Download</a>' in x
    assert '<a class="action secondary" href="https://x.example/">Open application</a>' in x
    assert 'href="../../story/products/01-x-y.html">Product documentation</a>' in x
    assert 'href="../../story/products/01-x-y.html#one"><span>One <em>two</em></span>' in x
    assert 'id="accessDialog"' in x and "X-1-setup.exe</dd>" in x and "3.0 MB" in x and "b" * 64 in x
    assert "30 min read · 4 interactive figures" in x and "style=" not in x and "claude.ai" not in x
    assert "<dt>Version</dt>" not in x and "<dt>News</dt>" not in x and 'class="edition"' not in x
    z = build.render_product(CFG, cat, cat.products[1])
    assert 'id="accessDialog"' not in z and 'href="../../contact/">Contact Groupbench</a>' in z
    assert '<a class="action" href="../../story/products/02-z.html">Product documentation</a>' in z


def test_product_page_says_the_version_offered_what_the_page_describes_and_its_news():
    import datetime as dt
    page = {**BOOK["pages"][0], "download": {**BOOK["pages"][0]["download"], "version": "0.2.0", "released": "2026-12-14"},
            "edition": {"state": "behind", "describes": "0.1.0", "offered": "0.2.0", "source": ""}}
    cat = build.catalogue_of({**BOOK, "pages": [page]})
    issues = [{"slug": "x-y-0.2.0", "title": "X <0.2.0>", "date": dt.date(2026, 12, 14), "story": "release/x-y/0.2.0"},
              {"slug": "other", "title": "Other", "date": dt.date(2026, 12, 1), "story": "release/x-y-z/1"}]
    x = build.render_product({**CFG, "_issues": issues}, cat, cat.products[0])
    assert "<dt>Version</dt><dd>0.2.0<small>Released 14 December 2026</small></dd>" in x
    assert '<small class="edition">This page describes version 0.1.0. The installer offered is version 0.2.0' in x
    assert '<dt>News</dt><dd><a href="../../newsletter/x-y-0.2.0/">X &lt;0.2.0&gt;</a><small>14 December 2026</small></dd>' in x
    assert "Other" not in x and "style=" not in x


def test_research_lists_books_technical_publications_and_resources():
    cfg = {**CFG, "_stories": [{"id": "s", "title": "S <t>", "subtitle": "sub", "chapters": 2, "hours": 3.2, "figures": 5, "repos": 1}],
           "research": {"featured": ["x-y"]}, "book": [{"title": "B <k>", "subtitle": "Sub", "url": "https://r", "link_label": "On Amazon"}],
           "try": [{"title": "T", "url": "https://t.example", "text": "tt"}]}
    out = build.render_research(cfg, build.catalogue_of(BOOK))
    assert 'href="../story/s/"' in out and "S &lt;t&gt;" in out and "2 chapters · about 3 hours of reading · 5 interactive figures · 1 repository" in out
    assert 'href="../story/products/01-x-y.html"><span class="eyebrow">Technical publication</span>' in out
    assert '<a class="reading-link wide" href="https://r"><span class="eyebrow">Book</span><h2><cite>B &lt;k&gt;</cite></h2><p>Sub</p>' in out
    assert "On Amazon</span>" in out and 'href="https://t.example"' in out
    assert 'href="repositories/"' in out and 'href="https://github.com/o"' in out and "style=" not in out
    assert 'id="publications"' not in out and "Reviewer for" not in out and "doi.org" not in out
    index = build.search_index(cfg, build.catalogue_of(BOOK))
    assert index.startswith("window.GROUPBENCH_INDEX=[") and '"h":"product/x-y/"' in index and "<" not in index


def test_contact_uses_the_company_address():
    out = build.render_contact({**CFG, "company": {"email": "c@example.org"}})
    assert "mailto:c@example.org" in out
    assert "mailto:" not in build.render_contact(CFG)


def test_declared_sites_prefer_toml_and_need_https():
    o = {"sites": [{"name": "Demo", "url": "https://a.example"}, {"name": "Bad", "url": "http://b.example"}]}
    assert build.declared_sites(o, {"homepage": "https://gh.example"}) == [("Demo", "https://a.example")]
    assert build.declared_sites({}, {"homepage": "https://gh.example"}) == [("Live", "https://gh.example")]
    assert build.declared_sites({}, {"homepage": ""}) == []
    assert build.declared_sites({"sites": []}, {"homepage": "https://gh.example"}) == []


def test_site_config_parses_and_every_try_has_https():
    import tomllib
    cfg = tomllib.loads((build.HERE / "site.toml").read_text(encoding="utf-8"))
    assert all(t["url"].startswith("https://") for t in cfg["try"])
    assert cfg["company"]["name"] == "Groupbench" and len(cfg["company"]["intro"]) == 2
    # the site is the organisation's: no curriculum vitae, goals or list of publications
    assert not {"person", "stage", "goal", "paper", "roles"} & set(cfg)
    assert [b["title"] for b in cfg["book"]] == ["De Onere Electrico in Systematibus Biologicis"]
    assert all(x.get("name") for x in cfg["people"]) and len(cfg["company"]["partners"]) == 2


def test_downloads_publish_one_level_of_folders(tmp_path):
    src = tmp_path / "state" / "downloads"
    (src / "folly").mkdir(parents=True)
    (src / "App-1-setup.exe").write_bytes(b"a")
    (src / "folly" / "latest.json").write_text("{}")
    (src / "folly" / "bad name.exe").write_bytes(b"x")
    out = tmp_path / "out"
    found = build.publish_downloads(tmp_path / "state", out)
    assert set(found) == {"App-1-setup.exe", "folly/latest.json"}
    assert (out / "download" / "folly" / "latest.json").exists() and not (out / "download" / "folly" / "bad name.exe").exists()


def test_a_channel_dates_only_the_file_whose_hash_it_names(tmp_path):
    import hashlib
    src = tmp_path / "state" / "downloads" / "x"
    src.mkdir(parents=True)
    (src / "x-0.2.0-setup.exe").write_bytes(b"new")
    (src / "x-0.1.0-setup.exe").write_bytes(b"old")
    (src / "latest.json").write_text('{"version": "0.2.0", "released": "2026-12-14", "sha256": "%s"}' % hashlib.sha256(b"new").hexdigest())
    found = build.publish_downloads(tmp_path / "state", tmp_path / "out")
    assert found["x/x-0.2.0-setup.exe"]["released"] == "2026-12-14" and "released" not in found["x/x-0.1.0-setup.exe"]
    (src / "latest.json").write_text("not json")
    assert "released" not in build.publish_downloads(tmp_path / "state", tmp_path / "out2")["x/x-0.2.0-setup.exe"]
