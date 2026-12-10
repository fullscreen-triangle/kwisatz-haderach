"""Chapter 12 figure: what the model writes, and what the kernel checks before any of it counts.

Heihachi Studio hands every request in words to an OpenAI or DeepSeek model, and the model answers
in the studio's own languages. Each language has a checker in the kernel. This script reads the
checkers' sources in a heihachi checkout and writes one row per check:

1. `daemon/src/lang/sangoma.rs`, `lang/mishima.rs`, `lang/mix.rs` and `daw/plan.rs`: every rule
   literal (`"rule:…"`, `"plan:…"`, and `"syntax"` where the parser has one) outside the test
   modules, with the severity the code gives it (`Diagnostic::error` / `Diagnostic::warning`,
   `cx.err` / `cx.warn`). Two sangoma rules pick their severity at run time and are read by hand:
   `target-required` (a warning for a construct made from a track, an error otherwise) and
   `species-declared` (an error).
2. `daemon/src/app.rs`, `apply_patch`: the checks a mix patch passes. They carry no rule names in
   the code; the names in this table are the book's.
3. `daemon/src/integrations/ollama.rs`, `parse_term_map` and `normalise`: the filter a render's
   distinctions pass. Names again the book's; the count of judgement words is read from `JUDGEMENTS`.
4. `daemon/src/assist.rs`, `tools()`, and `web/src/studio/tools.ts`, `CHANGES`: the chat's tools,
   counted and printed (the chapter quotes the counts).

The grouping into families is the book's; the rule names and severities are the code's.
Reads a heihachi checkout (env HEIHACHI, or the default path below); standard library only;
writes stories/products/data/12-checks.csv.
"""
import csv
import os
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HEIHACHI = Path(os.environ.get("HEIHACHI", Path.home() / "Documents" / "audio" / "heihachi"))
SRC = HEIHACHI / "micro-kernel" / "daemon" / "src"
WEB = HEIHACHI / "micro-kernel" / "web" / "src" / "studio"

LANGS = {
    "sangoma .sgn": ("lang/sangoma.rs", "the chat"),
    "mishima .mma": ("lang/mishima.rs", "the chat"),
    "plan .plan": ("daw/plan.rs", "the chat"),
    "machtig .mix": ("lang/mix.rs", "the set's prompt"),
}

ON_REFUSAL = {
    "sangoma .sgn": "verdict on the Approve card; printing refuses it",
    "mishima .mma": "verdict on the Approve card; running refuses it",
    "plan .plan": "playing the plan refuses it",
    "machtig .mix": "Accept disabled; one retry; rendering refuses it",
    "mix patch": "the whole patch is refused",
    "distinctions": "the word is dropped",
}

# The book's families. Keys are rule names without their prefix.
FAMILY = {
    "sangoma .sgn": {
        "resolution": "floor-positivity floor-on-target floor-declared floor-negotiation over-claim param-resolution",
        "reachability": "target-required reachability",
        "physics and ranges": "headroom latency param-range signal-kind",
        "vocabulary": "stage-ref param-known operator-known species-declared operator-unrendered pad-construct pad-axis",
        "time and position": "set-bar construct-bars",
        "form": "syntax stage-duplicate param-duplicate pad-duplicate pad-empty pad-exp pad-still",
    },
    "mishima .mma": {
        "resolution": "floor-positivity floor-declared floor-negotiation",
        "reachability": "coherence saturation undiscriminated",
        "form": "syntax mandatory-not",
    },
    "machtig .mix": {
        "vocabulary": "deck deck-track deck-analysed own-marker marker control pad-program sangoma",
        "physics and ranges": "sync-range drift control-range pad-position",
        "time and position": "tempo time sync stop hold-length hold-playing release swap-ended hold-open marker-reached control-silent",
        "form": "syntax deck-unique hold pad-length ramp swap",
    },
    "plan .plan": {
        "vocabulary": "unknown-bus unknown-track no-tags phrase-not-a-part phrase-contested phrase-unknown unknown-param unknown-change",
        "time and position": "range no-range past-the-end window window-outside solo-window silent-target play",
        "form": "time empty-change number param-value effect extra-words outside-pass keep-first unknown empty",
    },
}

SEVERITY_BY_HAND = {("sangoma .sgn", "target-required"): "error or warning", ("sangoma .sgn", "species-declared"): "error"}


def rules_of(path):
    text = (SRC / path).read_text(encoding="utf-8")
    cut = text.find("#[cfg(test)]")
    body = text[:cut] if cut > 0 else text
    names = set(re.findall(r'"((?:rule|plan):[a-z0-9-]+)"', body))
    if '"syntax"' in body:
        names.add("syntax")
    sev = {}
    pat = (r'(Diagnostic::error|Diagnostic::warning|\.err|\.warn|\berror|\bwarning)\s*\(\s*'
           r'(?:[*&]?[a-z_.0-9]+\s*,\s*)?"((?:rule|plan):[a-z0-9-]+|syntax)"')
    for m in re.finditer(pat, body, re.S):
        sev.setdefault(m.group(2), set()).add("warning" if "warn" in m.group(1) else "error")
    out = {}
    for n in sorted(names):
        short = n.split(":", 1)[-1]
        s = sev.get(n)
        out[short] = None if s is None else ("error or warning" if len(s) == 2 else s.pop())
    return out


def family_of(lang, rule):
    for fam, names in FAMILY[lang].items():
        if rule in names.split():
            return fam
    raise SystemExit(f"{lang}: rule {rule!r} has no family; add it to FAMILY")


rows = []
for lang, (path, route) in LANGS.items():
    found = rules_of(path)
    listed = {r for names in FAMILY[lang].values() for r in names.split()}
    if listed - set(found):
        raise SystemExit(f"{lang}: the code no longer has {sorted(listed - set(found))}")
    for rule, sev in found.items():
        sev = SEVERITY_BY_HAND.get((lang, rule), sev)
        if sev is None:
            raise SystemExit(f"{lang}: no severity read for {rule}")
        rows.append({"language": lang, "route": route, "check": rule, "family": family_of(lang, rule),
                     "severity": sev, "named_by": "the checker", "on_refusal": ON_REFUSAL[lang]})

# mix patches (app.rs, apply_patch): refusals without rule names, and two clamps
app = (SRC / "app.rs").read_text(encoding="utf-8")
ap = app[app.index("pub fn apply_patch"):app.index("struct PatchRequest")]
assert "clamp(-96.0, 24.0)" in ap and "clamp(-1.0, 1.0)" in ap and "has no insert" in ap
assert "write master, track:<id> or bus:<id>" in app and "one of gain_db, pan, mute, solo" in ap
for check, fam, sev in [
    ("target is master, a track or a bus that exists", "vocabulary", "error"),
    ("field is gain_db, pan, mute or solo", "vocabulary", "error"),
    ("value has the field's type", "form", "error"),
    ("an insert is a known effect with known parameters", "form", "error"),
    ("an insert index exists", "vocabulary", "error"),
    ("gain held to -96..24 dB", "physics and ranges", "clamped"),
    ("pan held to -1..1", "physics and ranges", "clamped"),
]:
    rows.append({"language": "mix patch", "route": "the chat", "check": check, "family": fam, "severity": sev,
                 "named_by": "the book", "on_refusal": ON_REFUSAL["mix patch"]})

# distinctions (ollama.rs): what reaches the record from a model's description of a render
ol = (SRC / "integrations" / "ollama.rs").read_text(encoding="utf-8")
judgements = re.search(r"const JUDGEMENTS: &\[&str\] = &\[(.*?)\];", ol, re.S).group(1)
n_judgements = len(re.findall(r'"[a-z]+"', judgements))
assert "truncate(8)" in ol and "len() > 48" in ol
for check, fam, sev in [
    ("the reply holds a JSON object of distinctions", "form", "dropped"),
    (f"no judgement word ({n_judgements} listed)", "no verdicts", "dropped"),
    ("at most 48 characters", "form", "dropped"),
    ("at most 8 distinctions", "form", "truncated"),
]:
    rows.append({"language": "distinctions", "route": "every render", "check": check, "family": fam,
                 "severity": sev, "named_by": "the book", "on_refusal": ON_REFUSAL["distinctions"]})

with open(DATA / "12-checks.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"12-checks.csv: {len(rows)} rows")
for lang in list(LANGS) + ["mix patch", "distinctions"]:
    sub = [r for r in rows if r["language"] == lang]
    sev = {}
    for r in sub:
        sev[r["severity"]] = sev.get(r["severity"], 0) + 1
    print(f"  {lang:<14} {len(sub):>3} checks  {sev}")

# the chat's tools (assist.rs) and which of them change the project (tools.ts)
tools = re.findall(r'tool\("([a-z_]+)"', (SRC / "assist.rs").read_text(encoding="utf-8"))
changes = re.search(r"CHANGES = new Set\(\[(.*?)\]\)", (WEB / "tools.ts").read_text(encoding="utf-8")).group(1)
changes = re.findall(r"'([a-z_]+)'", changes)
print(f"chat tools: {len(tools)}, of which change the project: {len(changes)} ({', '.join(changes)})")
print(f"judgement words filtered: {n_judgements}")
