import datetime as dt

import build

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 8, tzinfo=UTC)


def meta(created="2025-03-01T00:00:00Z", pushed="2026-11-01T00:00:00Z", desc="d", homepage=""):
    return {"description": desc, "homepage": homepage,
            "created": build.parse_time(created), "pushed": build.parse_time(pushed)}


CFG = {"owner": "o", "base_url": "https://example.org",
       "person": {"name": "A <B>", "headline": "h", "role": "r", "intro": "i"},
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
    out = build.render_index({**CFG, "stage": [{"years": "1", "title": "<t>", "text": "x"}]},
                             groups, earlier, build.axis_for(every, NOW))
    assert "A &lt;B&gt;" in out and "s &lt;b&gt;" in out and "&lt;t&gt;" in out
    assert "<b>" not in out.split("<body>")[1]
    assert "feed.xml" not in out and "commit" not in out.lower()


def test_declared_sites_prefer_toml_and_need_https():
    o = {"sites": [{"name": "Demo", "url": "https://a.example"}, {"name": "Bad", "url": "http://b.example"}]}
    assert build.declared_sites(o, {"homepage": "https://gh.example"}) == [("Demo", "https://a.example")]
    assert build.declared_sites({}, {"homepage": "https://gh.example"}) == [("Live", "https://gh.example")]
    assert build.declared_sites({}, {"homepage": ""}) == []
    assert build.declared_sites({"sites": []}, {"homepage": "https://gh.example"}) == []


def test_site_config_parses_and_every_try_has_https():
    import tomllib
    cfg = tomllib.loads((build.HERE / "site.toml").read_text(encoding="utf-8"))
    assert sum(1 for s in cfg["stage"] if s.get("now")) == 1
    assert all(t["url"].startswith("https://") for t in cfg["try"])
    assert {"International Journal of Topology 3(4), 28", "International Journal of Topology 3(3), 21"} <= {
        p["venue"] for p in cfg["paper"]}


def test_products_link_to_their_pages_and_book_has_a_buy_link():
    book = {"id": "products", "pages": [{"slug": "01-x", "title": "X <y>", "field": "f", "card": "c", "dek": "d",
                                         "mins": 30, "figures": 4}]}
    html = build.render_products(book)
    assert 'id="products"' in html and "X &lt;y&gt;" in html and 'href="story/products/01-x.html"' in html
    assert "How it works" in html and "claude.ai" not in html
    assert build.render_products(None) == "" and build.render_products({"id": "p", "pages": []}) == ""
    item = build.book_item({"title": "B", "url": "https://r", "buy": "https://www.amazon.com/dp/1", "buy_label": "Amazon"})
    assert 'href="https://r"' in item and '<a href="https://www.amazon.com/dp/1">Amazon</a>' in item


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
