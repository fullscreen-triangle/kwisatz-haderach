"""Offline tests for the portfolio builder (no network, no git)."""
import datetime as dt

import build

UTC = dt.timezone.utc


def proj(name, *days, subjects=True):
    p = build.Project(name=name, domain="x", summary="s <b>", url="https://github.com/o/" + name,
                      sites=[], last=None, subjects=subjects)
    p.commits = [build.Commit(dt.datetime(2026, 12, d, h, tzinfo=UTC), f"{name} {d}/{h}") for d, h in days]
    return p


def test_updates_group_by_project_and_day_newest_first():
    a, b = proj("a", (1, 9), (1, 10), (3, 8)), proj("b", (2, 12))
    ups = build.updates([a, b])
    assert [(u.project.name, u.day.day, len(u.subjects)) for u in ups] == [("a", 3, 1), ("b", 2, 1), ("a", 1, 2)]
    assert ups[2].subjects == ["a 1/9", "a 1/10"]


def test_hidden_subjects_show_only_counts():
    u = build.updates([proj("desk", (1, 9), subjects=False)])[0]
    line = build.update_line(u)
    assert "1 commit" in line and "desk 1/9" not in line


def test_text_is_escaped():
    p = proj("a", (1, 9))
    p.commits[0].subject = "<script>x</script>"
    line = build.update_line(build.updates([p])[0])
    assert "<script>" not in line and "&lt;script&gt;" in line


def test_git_reads_no_config_and_never_prompts():
    env = build.git_env()
    assert env["GIT_TERMINAL_PROMPT"] == "0" and env["GIT_CONFIG_NOSYSTEM"] == "1"
    assert env["GIT_CONFIG_GLOBAL"] == build.os.devnull


def test_spark_has_one_bar_per_active_week():
    svg = build.spark([0] * 24 + [3, 1])
    assert svg.count("<rect") == 2 and "4 commits" in svg


def test_declared_sites_prefer_toml_and_need_https():
    o = {"sites": [{"name": "Demo", "url": "https://a.example"}, {"name": "Bad", "url": "http://b.example"}]}
    assert build.declared_sites(o, {"homepage": "https://gh.example"}) == [("Demo", "https://a.example")]
    assert build.declared_sites({}, {"homepage": "https://gh.example"}) == [("Live", "https://gh.example")]
    assert build.declared_sites({}, {"homepage": ""}) == []
    assert build.declared_sites({"sites": []}, {"homepage": "https://gh.example"}) == []
