import datetime as dt
import json

import build
import newsletter as n

BASE = "https://groupbench.com"
INDEX = {"files": [{"name": "closure/closure-0.2.0-windows-x64-setup.exe", "size": 20997242, "sha256": "5c" * 32, "modified": "2026-12-13"},
                   {"name": "closure/latest.json", "size": 446, "sha256": "aa" * 32, "modified": "2026-12-13"},
                   {"name": "BuheraOS-0.1.0-windows-setup.exe", "size": 5, "sha256": "bb" * 32, "modified": "2026-12-10"}]}
CHANNEL = {"product": "Closure", "version": "0.2.0", "released": "2026-12-14", "notes": "A \"note\".\nTwo lines.",
           "url": f"{BASE}/download/closure/closure-0.2.0-windows-x64-setup.exe", "sha256": "5c" * 32, "size": 20997242}


def get(url):
    if url.endswith("/download/index.json"):
        return json.dumps(INDEX)
    if url.endswith("/closure/latest.json"):
        return json.dumps(CHANNEL)
    return None


def test_the_handle_rule_agrees_with_hinde():
    v = json.loads((n.NEWS / "fixtures" / "hinde-handle-vectors.json").read_text(encoding="utf-8"))
    assert len(v["handles"]) >= 10
    for x in v["handles"]:
        assert n.normal(x["text"]) == x["normal"] and n.handle(x["text"]) == x["handle"], x["id"]


def test_profiles_load_and_a_key_slot_is_required():
    release = next(p for p in n.load_profiles() if p.id == "release")
    assert release.key == ["product", "version"] and release.slot("sha256").witnesses == 2
    assert release.slot("notes").required and not release.slot("platform").required


def test_a_version_is_what_stands_for_the_star_of_a_glob():
    assert n.version_in("closure/closure-0.2.0-windows-x64-setup.exe", "closure/closure-*-windows-x64-setup.exe") == "0.2.0"
    assert n.version_in("closure/latest.json", "closure/closure-*-windows-x64-setup.exe") is None
    assert n.version_in("x-.exe", "x-*.exe") is None


def test_gathering_writes_each_record_once_with_the_slots_it_fills():
    caps = n.gather_release(BASE, get=get)
    by = {c.address: c for c in caps}
    page = by[f"{BASE}/product/closure/"].frames[0].slots
    assert page["product"] == ("item", f"{BASE}/product/closure/") and "version" not in page
    served = by[f"{BASE}/download/closure/closure-0.2.0-windows-x64-setup.exe"].frames[0].slots
    assert served["version"] == "0.2.0" and served["size"] == "20997242" and "released" not in served
    channel = by[f"{BASE}/download/closure/latest.json"].frames[0].slots
    assert channel["released"] == ("date", "2026-12-14", "2026-12-14") and channel["file"] == "closure-0.2.0-windows-x64-setup.exe"
    buhera = by[f"{BASE}/download/BuheraOS-0.1.0-windows-setup.exe"].frames[0].slots
    assert buhera["product"] == ("item", f"{BASE}/product/buhera/") and buhera["version"] == "0.1.0"
    assert not any(a.endswith("/folly/latest.json") for a in by)  # a channel that does not answer fills nothing


def test_a_reading_is_turtle_in_conspirators_form():
    profiles = {p.id: p for p in n.load_profiles()}
    cap = next(c for c in n.gather_release(BASE, get=get) if c.address.endswith("latest.json"))
    ttl = n.reading(cap, profiles)
    assert f"<urn:sha256:{cap.key}> a rd:Capture ; rd:of <{BASE}/download/closure/latest.json> ;" in ttl
    assert f"<{n.handle(cap.text)}>" in ttl and "rd:frame [ a release:Frame" in ttl
    assert 'release:released [ rd:low "2026-12-14"^^xsd:date ; rd:high "2026-12-14"^^xsd:date ; rd:basis "witnessed" ]' in ttl
    assert 'release:notes "A \\"note\\".\\nTwo lines."' in ttl and f"release:product <{BASE}/product/closure/>" in ttl
    assert "release:Frame a rd:Profile ; rd:slot release:product , release:version" in n.declaration(profiles["release"])


def fake_ask(open_slots=(), short=()):
    """Stands for conspirator: one account of Closure 0.2.0 from two captures, and one of its page."""
    def ask(stage, state, *args):
        if args[0] == "profile":
            filling = {"product": f"<{BASE}/product/closure/>", "version": '"0.2.0"', "released": "2026-12-14", "file": '"c.exe"',
                       "sha256": '"5c5c"', "size": '"20997242"', "notes": '"A \\"note\\"."'}
            return {"accounts": [{"filling": {k: v for k, v in filling.items() if k not in open_slots}, "captures": ["k1", "k2"]},
                                 {"filling": {"product": f"<{BASE}/product/closure/>", "platform": '"Windows"'}, "captures": ["k3"]}]}
        if args[0] == "clusters":
            return {"clusters": {"k1": "c1", "k2": "c2", "k3": "c3"}}
        asked = [args[i + 1] for i, a in enumerate(args) if a == "--asked"]
        return [{"verdict": "not recorded" if s in open_slots else "answered", "corpus": "abc",
                 "witnesses": [] if s in open_slots or s == "platform" else ([["k1"]] if s in short else [["k1"], ["k2"]])} for s in asked]
    return ask


def stage_of(tmp_path):
    (tmp_path / "captures.json").write_text(json.dumps({"k1": "A1", "k2": "A2", "k3": "A3"}), encoding="utf-8")
    return tmp_path


def test_a_story_is_ready_when_every_required_slot_is_filled_and_witnessed(tmp_path):
    profiles = n.load_profiles()
    (story,) = n.stories(stage_of(tmp_path), tmp_path, profiles, ask=fake_ask())
    assert story["key"] == "release/closure/0.2.0" and story["ready"] and story["needs"] == [] and story["corpus"] == "abc"
    assert story["slots"]["notes"]["values"] == ['A "note".'] and story["slots"]["version"]["witnesses"] == [["A1"], ["A2"]]
    assert story["slots"]["platform"] == {"values": ["Windows"], "verdict": "answered", "witnesses": [["A3"]]}  # said of the product


def test_an_open_story_names_what_it_needs(tmp_path):
    (story,) = n.stories(stage_of(tmp_path), tmp_path, n.load_profiles(), ask=fake_ask(open_slots=("notes", "released"), short=("sha256",)))
    assert not story["ready"]
    assert story["needs"] == ["released: no record gives it", "sha256: rests on 1 witness, and 2 are asked for", "notes: no record gives it"]


def test_the_sheet_states_every_fact_as_a_sentence(tmp_path):
    profiles = n.load_profiles()
    (story,) = n.stories(stage_of(tmp_path), tmp_path, profiles, ask=fake_ask())
    sheet = n.facts(story, profiles[0], n.products())
    assert "The product is Closure, whose page is https://groupbench.com/product/closure/ ." in sheet
    assert "The date of release is 14 December 2026, written 2026-12-14 in the record." in sheet
    assert "The size is 20997242 bytes, which is 21.0 MB." in sheet and '> A "note".' in sheet
    assert "It rests on 2 independent records: A1; A2 ." in sheet and "The SHA-256 of the file is 5c5c ." in sheet


def test_every_number_of_a_shipped_issue_stands_in_its_sheet():
    issues = n.load_issues()
    assert issues == sorted(issues, key=lambda i: (i["date"], i["slug"]), reverse=True)
    for i in issues:
        sheet = i["file"].with_name(i["slug"] + ".facts.md")
        assert sheet.is_file(), f'{i["slug"]} has no sheet'
        known = set(n.NUMBER.findall(sheet.read_text(encoding="utf-8")))
        text = f'{i["title"]}\n{i.get("dek", "")}\n{i["body"]}'
        assert [x for x in n.NUMBER.findall(text) if x not in known] == [], i["slug"]
        assert i.get("profile") and i.get("story") and isinstance(i["date"], dt.date)


def test_issues_are_pages_of_the_site_and_listed_on_research():
    cfg = {"owner": "o", "base_url": "https://example.org", "company": {"newsletter": "News <of> it."},
           "_issues": [{"slug": "x-1.0", "title": "X <1.0>", "date": dt.date(2026, 12, 14), "dek": "A <dek>.",
                        "body": "\nOne.\n\n## The file\n\n- a\n- b\n"}]}
    page = build.render_issue(cfg, cfg["_issues"][0])
    assert "<title>X &lt;1.0&gt; — Groupbench</title>" in page and '<p class="eyebrow">14 December 2026</p>' in page
    assert '<h2 id="the-file">' in page and '<a href="#the-file">The file</a>' in page and "style=" not in page
    index = build.render_newsletter(cfg, cfg["_issues"])
    assert 'href="../newsletter/x-1.0/"><strong>X &lt;1.0&gt;</strong>' in index and "News &lt;of&gt; it." in index
    research = build.render_research(cfg, build.catalogue_of(None))
    assert 'id="newsletter"' in research and 'href="../newsletter/x-1.0/"' in research
    assert 'id="newsletter"' not in build.render_research({**cfg, "_issues": []}, build.catalogue_of(None))
    assert '"h":"newsletter/x-1.0/"' in build.search_index(cfg, build.catalogue_of(None))
