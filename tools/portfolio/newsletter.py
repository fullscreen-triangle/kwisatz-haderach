#!/usr/bin/env python3
"""The newsletter of groupbench.com: a story is written when the records fill a profile.

A profile (newsletter/profiles/<id>.toml) names the slots of one kind of story. The public records
of the site are written down as captures and readings, in the forms of hinde (contract K15: a text,
its key, its units and their handles) and conspirator (one Turtle file per capture, with the frames
it fills). conspirator is then asked, as a separate program, which fillings exist and on which
witnesses each rests. A story is ready when every required slot is filled with one value by enough
independent witnesses. Only then is it written, by an agent, from a sheet of the facts, and martial
holds the text against that sheet: a number the sheet does not have is refused.

    python newsletter.py gather            # records -> captures and readings (reads public addresses)
    python newsletter.py stories [--json]  # which stories are ready, which are open, and what they need
    python newsletter.py brief KEY         # the sheet of facts of one ready story, and where to write it
    python newsletter.py check ISSUE.md    # the issue against its sheet, by martial
    python newsletter.py pages             # each product page: what it describes, and what is offered now
    python newsletter.py brief page/ID     # the sheet for revising a page that is behind its build
    python newsletter.py check page/ID     # the page against its source, the sheet and the page before
    python newsletter.py vectors           # the handle rule against hinde's vectors

No model is called here. For the stories nothing private is read: every record is a public address of
the site or a file of this repository that the site already publishes. The checks of a page also read
the checkout of the repository the page names as its source, on this machine and nowhere else. Without conspirator the readings are still
written, and `stories` says that it is not connected.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
import unicodedata
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEWS = HERE / "newsletter"
RD = "urn:conspirator:reading:"
SITE = "https://groupbench.com"
NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")


def log(msg: str) -> None:
    print(f"newsletter: {msg}", file=sys.stderr)


# ── handles: hinde's rule (contract K15), held by its vectors in newsletter/fixtures ──────────

# The Unicode property White_Space, written out, as hinde writes it: languages disagree on `\s`.
WHITE_SPACE = "\t\n\x0b\x0c\r \x85\xa0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + "\u2028\u2029\u202f\u205f\u3000"
_RUN = re.compile(f"[{re.escape(WHITE_SPACE)}]+")


def normal(text: str) -> str:
    """The text a handle is computed from: NFC, every run of white space one space, none at the ends."""
    return _RUN.sub(" ", unicodedata.normalize("NFC", text)).strip(WHITE_SPACE)


def handle(text: str) -> str:
    return "urn:sha256:" + hashlib.sha256(normal(text).encode("utf-8")).hexdigest()


def key_of(text: str) -> str:
    """The key of a capture: the SHA-256 of its text, as UTF-8 with line feeds."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ── profiles ─────────────────────────────────────────────────────────────────────────────────

@dataclass
class Slot:
    id: str
    required: bool = False
    witnesses: int = 1
    kind: str = "text"      # text, date or item (an address that names a thing)
    label: str = ""         # how the sheet of facts names it; the id when empty


@dataclass
class Profile:
    id: str
    title: str
    iri: str
    key: list[str]
    slots: list[Slot]

    def slot(self, sid: str) -> Slot | None:
        return next((s for s in self.slots if s.id == sid), None)


def load_profiles(folder: Path = NEWS / "profiles") -> list[Profile]:
    out = []
    for f in sorted(folder.glob("*.toml")):
        d = tomllib.loads(f.read_text(encoding="utf-8"))
        slots = [Slot(s["id"], bool(s.get("required")), int(s.get("witnesses", 1)), s.get("kind", "text"), s.get("label", ""))
                 for s in d.get("slot", [])]
        p = Profile(d["id"], d.get("title", d["id"]), d["iri"], list(d.get("key", [])), slots)
        ids = [s.id for s in slots]
        if d.get("format") != "groupbench-profile/0" or not NAME_RE.match(p.id) or not p.iri.endswith(f"/{p.id}/"):
            raise ValueError(f"{f.name}: a profile needs the format groupbench-profile/0, an id, and an iri that ends in /<id>/")
        if len(set(ids)) != len(ids) or not all(NAME_RE.match(i) for i in ids) or not p.key or not set(p.key) <= set(ids):
            raise ValueError(f"{f.name}: slot ids are distinct lower-case names, and every key names a slot")
        if not all(p.slot(k).required for k in p.key):
            raise ValueError(f"{f.name}: a key slot is required")
        out.append(p)
    return out


# ── records, written down: captures and the frames they fill ─────────────────────────────────

@dataclass
class Frame:
    profile: str
    unit: str                      # the text of the unit the frame was filled from
    slots: dict[str, object]       # slot -> a text, ("item", address) or ("date", low, high)


@dataclass
class Capture:
    address: str
    text: str
    frames: list[Frame] = field(default_factory=list)

    @property
    def key(self) -> str:
        return key_of(self.text)

    def units(self) -> list[str]:
        """The whole text and each of its lines: what another capture can be seen to share."""
        lines = [l for l in self.text.split("\n") if normal(l)]
        return list(dict.fromkeys([self.text] + lines))


def fetch(url: str) -> str | None:
    """A public address as text with line feeds, or None when it does not answer."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "groupbench-newsletter"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except Exception as ex:
        log(f"no answer from {url} ({ex})")
        return None


def products(here: Path = HERE) -> list[dict]:
    """The product pages of the site: id, name, what is said of each, and the files it offers."""
    import book
    out = []
    for ch in book.load_chapters(here / "stories" / "products"):
        dl = ch.fm.get("download") if isinstance(ch.fm.get("download"), dict) else {}
        out.append({"id": ch.slug.split("-", 1)[1], "name": ch.title, "tagline": ch.fm.get("tagline", ""),
                    "card": " ".join(ch.fm.get("card", "").split()), "glob": dl.get("glob", ""), "platform": dl.get("platform", "")})
    return out


def version_in(name: str, glob: str) -> str | None:
    """What stands for the `*` of a page's glob in a file name: the version."""
    import book
    return book.version_in(name, glob)


def gather_release(base: str, here: Path = HERE, get=fetch) -> list[Capture]:
    """The records of the releases, each written down once: the product pages, the files the site
    serves (with the size and hash it computed from their bytes), and each update channel."""
    base = base.rstrip("/")
    item = lambda p: ("item", f'{base}/product/{p["id"]}/')
    caps: list[Capture] = []
    prods = products(here)
    for p in (p for p in prods if p["glob"]):
        text = "\n".join(x for x in (p["name"], p["tagline"], p["card"], f'Offered for {p["platform"]}.' if p["platform"] else "") if x) + "\n"
        slots = {"product": item(p)} | ({"platform": p["platform"]} if p["platform"] else {})
        caps.append(Capture(f'{base}/product/{p["id"]}/', text, [Frame("release", text, slots)]))
    index = get(f"{base}/download/index.json")
    files = json.loads(index).get("files", []) if index else []
    for f in files:
        for p in prods:
            v = version_in(f["name"], p["glob"]) if p["glob"] else None
            if not v:
                continue
            text = f'{f["name"].rsplit("/", 1)[-1]}\nsize {f["size"]}\nsha256 {f["sha256"]}\n'
            caps.append(Capture(f'{base}/download/{f["name"]}', text, [Frame("release", text, {
                "product": item(p), "version": v, "file": f["name"].rsplit("/", 1)[-1], "sha256": f["sha256"], "size": str(f["size"])})]))
    for p in prods:
        if "/" not in p["glob"]:
            continue  # a file offered with no channel beside it
        url = f'{base}/download/{p["glob"].split("/", 1)[0]}/latest.json'
        text = get(url)
        if not text:
            continue
        try:
            d = json.loads(text)
        except ValueError:
            log(f"{url} is not JSON")
            continue
        # A channel names its file at the top, or lists several downloads: the one this page offers is taken.
        for one in d.get("downloads", []) if isinstance(d.get("downloads"), list) else []:
            if isinstance(one, dict) and fnmatch.fnmatchcase(str(one.get("url", "")).removeprefix(f"{base}/download/"), p["glob"]):
                d = {**d, **{k: one[k] for k in ("url", "sha256", "size") if k in one}}
        slots: dict[str, object] = {"product": item(p)}
        for slot, k in (("version", "version"), ("sha256", "sha256"), ("notes", "notes")):
            if isinstance(d.get(k), str) and d[k].strip():
                slots[slot] = " ".join(d[k].split()) if slot != "notes" else d[k].strip()
        if isinstance(d.get("size"), int):
            slots["size"] = str(d["size"])
        if isinstance(d.get("url"), str) and d["url"].startswith(f"{base}/download/"):
            slots["file"] = d["url"].rsplit("/", 1)[-1]
        if isinstance(d.get("released"), str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d["released"]):
            slots["released"] = ("date", d["released"], d["released"])
        caps.append(Capture(url, text if text.endswith("\n") else text + "\n", [Frame("release", text, slots)]))
    return caps


GATHERERS = {"release": gather_release}


# ── readings: conspirator's form, one Turtle file per capture ────────────────────────────────

def lit(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t") + '"'


def iri(s: str) -> str:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9+.-]*:[^\s<>\"{}|\\^`]*", s):
        raise ValueError(f"not an address: {s!r}")
    return f"<{s}>"


def reading(cap: Capture, profiles: dict[str, Profile]) -> str:
    """The capture as triples: what it is of, the units it holds, and the frames it fills."""
    used = sorted({f.profile for f in cap.frames})
    lines = [f"@prefix rd: <{RD}> .", "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> ."]
    lines += [f"@prefix {p}: <{profiles[p].iri}> ." for p in used]
    me = f"<urn:sha256:{cap.key}>"
    lines += ["", f"{me} a rd:Capture ; rd:of {iri(cap.address)} ;",
              "    rd:holds " + " ,\n        ".join(f"<{handle(u)}>" for u in cap.units()) + " ."]
    for f in cap.frames:
        parts = [f"a {f.profile}:Frame", f"rd:handle <{handle(f.unit)}>"]
        for slot, v in sorted(f.slots.items()):
            if profiles[f.profile].slot(slot) is None:
                raise ValueError(f"{f.profile} has no slot {slot}")
            if isinstance(v, tuple) and v[0] == "item":
                parts.append(f"{f.profile}:{slot} {iri(v[1])}")
            elif isinstance(v, tuple) and v[0] == "date":
                parts.append(f'{f.profile}:{slot} [ rd:low "{v[1]}"^^xsd:date ; rd:high "{v[2]}"^^xsd:date ; rd:basis "witnessed" ]')
            else:
                parts.append(f"{f.profile}:{slot} {lit(str(v))}")
        lines += ["", f"{me} rd:frame [ " + " ;\n    ".join(parts) + " ] ."]
    return "\n".join(lines) + "\n"


def declaration(p: Profile) -> str:
    return (f"@prefix rd: <{RD}> .\n@prefix {p.id}: <{p.iri}> .\n\n"
            f"{p.id}:Frame a rd:Profile ; rd:slot " + " , ".join(f"{p.id}:{s.id}" for s in p.slots) + " .\n")


def write_stage(caps: list[Capture], profiles: list[Profile], state: Path) -> Path:
    """Writes the captures (a folder each: capture.json and text.txt), the readings and the profile
    declarations under state, replacing what was there. Returns the folder."""
    by = {p.id: p for p in profiles}
    stage = state / "stage"
    shutil.rmtree(stage, ignore_errors=True)
    (stage / "readings").mkdir(parents=True)
    (stage / "profiles").mkdir()
    for p in profiles:
        (stage / "profiles" / f"{p.id}.ttl").write_text(declaration(p), encoding="utf-8", newline="\n")
    for c in caps:
        d = stage / "captures" / c.key
        d.mkdir(parents=True, exist_ok=True)
        (d / "text.txt").write_text(c.text, encoding="utf-8", newline="\n")
        (d / "capture.json").write_text(json.dumps({"format": "hinde-capture/0", "page": {"address": c.address},
                                                    "text": {"file": "text.txt", "key": c.key},
                                                    "units": [{"handle": handle(u)} for u in c.units()]}, indent=1) + "\n",
                                        encoding="utf-8", newline="\n")
        (stage / "readings" / f"{c.key}.ttl").write_text(reading(c, by), encoding="utf-8", newline="\n")
    (stage / "captures.json").write_text(json.dumps({c.key: c.address for c in caps}, indent=1) + "\n", encoding="utf-8", newline="\n")
    return stage


# ── conspirator, as a separate program ───────────────────────────────────────────────────────

def conspirator_dir() -> Path | None:
    """The folder of conspirator's package: $CONSPIRATOR_DIR, else the repository tracker calls conspirator."""
    def is_it(d: Path) -> bool:
        f = d / "pyproject.toml"
        return f.is_file() and re.search(r'^name\s*=\s*"conspirator"', f.read_text(encoding="utf-8", errors="replace"), re.M) is not None
    named = os.environ.get("CONSPIRATOR_DIR")
    if named:
        return Path(named) if is_it(Path(named)) else None
    try:
        fed = json.loads((Path.home() / ".tracker" / "federation.json").read_text(encoding="utf-8"))
    except Exception:
        return None
    repos = fed.get("repos", fed) if isinstance(fed, dict) else fed
    for r in (repos.values() if isinstance(repos, dict) else repos):
        if isinstance(r, dict) and r.get("name") == "conspirator" and isinstance(r.get("path"), str):
            for d in (Path(r["path"]), Path(r["path"]) / "conspirator"):
                if is_it(d):
                    return d
    return None


def conspirator(stage: Path, state: Path, *args: str) -> object:
    """One question to conspirator over the stage. It reads the readings, writes nothing to its record
    here (--no-deposit) and asks no model (--no-llm). Raises LookupError when it is not found."""
    home = conspirator_dir()
    if home is None:
        raise LookupError("conspirator is not found: set CONSPIRATOR_DIR to the folder of its package")
    py = home / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    program = [str(py)] if py.exists() else ["uv", "run", "--no-sync", "--quiet", "--project", str(home), "python"]
    cmd = program + ["-m", "conspirator", "--no-llm", "--no-deposit", "--json", "--state", str(state / "conspirator")]
    for f in sorted((stage / "profiles").glob("*.ttl")):
        cmd += ["--catalog", str(f)]
    cmd += ["--readings", str(stage / "readings"), *args]
    p = subprocess.run(cmd, cwd=home, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
                       env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
    if p.returncode != 0:
        raise RuntimeError(f"conspirator {' '.join(args)}: exit {p.returncode}: {(p.stderr.strip().splitlines() or ['?'])[-1]}")
    return json.loads(p.stdout)


# ── stories: a profile, filled or not ────────────────────────────────────────────────────────

def said(v: str) -> str:
    """A value as conspirator prints it in an account, as plain text."""
    if v.startswith("<") and v.endswith(">"):
        return v[1:-1]
    if v.startswith('"'):
        try:
            return json.loads(v[:v.rindex('"') + 1])
        except ValueError:
            return v.strip('"')
    return v


def story_key(profile: Profile, key: tuple[str, ...]) -> str:
    """`release/closure/0.2.0`: the profile, then each key value (an address by its last part)."""
    return "/".join([profile.id] + [k.rstrip("/").rsplit("/", 1)[-1] if "://" in k else k for k in key])


def need(slot: Slot, verdict: str, values: list[str], counted: int) -> str | None:
    """What a required slot still needs before the story can be written, or None."""
    if len(values) > 1 or verdict == "contested":
        return f"{slot.id}: the records give several values ({'; '.join(values)}), and one of them is wrong"
    if verdict in ("not recorded", "unanswered") or not values:
        return f"{slot.id}: no record gives it"
    if verdict != "answered":
        return f"{slot.id}: conspirator says {verdict}"
    if counted < slot.witnesses:
        return f"{slot.id}: rests on {counted} witness, and {slot.witnesses} are asked for"
    return None


def stories(stage: Path, state: Path, profiles: list[Profile], ask=conspirator) -> list[dict]:
    """Every story the records name, with each slot's value, verdict and witnesses, and what it needs."""
    names = json.loads((stage / "captures.json").read_text(encoding="utf-8"))
    out = []
    for p in profiles:
        accounts = [({k: said(v) for k, v in a["filling"].items()}, a["captures"]) for a in ask(stage, state, "profile", p.id)["accounts"]]
        cluster = ask(stage, state, "clusters", "--profile", p.id).get("clusters", {})
        keys = sorted({tuple(f[k] for k in p.key) for f, _ in accounts if all(k in f for k in p.key)})
        others = [sl for sl in p.slots if sl.id not in p.key]
        for key in keys:
            mine = [(f, c) for f, c in accounts if all(f.get(k) == v for k, v in zip(p.key, key))]
            # an account that names the first key and not the rest speaks of every story under it
            about = [(f, c) for f, c in accounts if f.get(p.key[0]) == key[0] and any(k not in f for k in p.key[1:])]
            given = [x for k, v in zip(p.key, key) for x in ("--given", f"{k}={v}")]
            asked = [x for sl in others for x in ("--asked", sl.id)]
            got = ask(stage, state, "ask", "--profile", p.id, *given, *asked, "--witnesses", str(max(sl.witnesses for sl in p.slots)))
            got = got if isinstance(got, list) else [got]
            slots, needs = {}, []
            for sl in p.slots:
                if sl.id in p.key:
                    caps = sorted({c for f, cs in mine for c in cs})
                    values, verdict = [key[p.key.index(sl.id)]], "answered"
                    witnesses = sorted({cluster.get(c, c) for c in caps})
                    groups = [[c for c in caps if cluster.get(c, c) == w] for w in witnesses]
                else:
                    d = got[others.index(sl)]
                    values = sorted({f[sl.id] for f, _ in mine if sl.id in f})
                    verdict, groups = d["verdict"], d.get("witnesses", [])
                    if not values and (ctx := sorted({f[sl.id] for f, _ in about if sl.id in f})):
                        # said of what the story is about, not of the story: one value, from those records
                        values, verdict = ctx, "answered" if len(ctx) == 1 else "contested"
                        groups = [[c] for f, cs in about if sl.id in f for c in cs]
                slots[sl.id] = {"values": values, "verdict": verdict, "witnesses": [[names.get(c, c) for c in g] for g in groups]}
                if sl.required and (why := need(sl, verdict, values, len(groups))):
                    needs.append(why)
            out.append({"key": story_key(p, key), "profile": p.id, "ready": not needs, "needs": needs, "slots": slots,
                        "corpus": got[0].get("corpus", "") if got else ""})
    return out


# ── the sheet of facts a story is written from, and the issues ───────────────────────────────

MONTHS = "January February March April May June July August September October November December".split()


def day_in_words(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def facts(story: dict, profile: Profile, prods: list[dict]) -> str:
    """Everything the story may say, as sentences: one for each filled slot, with the records it rests on.
    martial holds the written story against this sheet, so a fact that is not here cannot be written."""
    lines = [f'# Facts: {story["key"]}', "",
             f'This sheet was computed from the records of groupbench.com. The story is written from it and from nothing else.', ""]
    product = None
    for sl in profile.slots:
        d = story["slots"][sl.id]
        name = sl.label or sl.id
        if not d["values"]:
            lines.append(f"No record gives the {name}.")
            continue
        v = d["values"][0]
        n = len(d["witnesses"])
        rests = f'{n} independent record{"s" if n != 1 else ""}: ' + "; ".join(" and ".join(g) for g in d["witnesses"])
        if "://" in v and (product := next((p for p in prods if v.rstrip("/").endswith(f'/product/{p["id"]}')), product)):
            lines.append(f'The {name} is {product["name"]}, whose page is {v} .')
        elif sl.kind == "date":
            lines.append(f"The {name} is {day_in_words(v[:10])}, written {v} in the record.")
        elif sl.id == "size" and v.isdigit():
            lines.append(f"The size is {v} bytes, which is {int(v) / 1e6:.1f} MB.")
        elif sl.id == "notes":
            lines += ["The record says of this release, in its own words:", "", *(f"> {l}" if l.strip() else ">" for l in v.split("\n")), ""]
        else:
            lines.append(f"The {name} is {v} .")
        lines.append(f"It rests on {rests} .")
        lines.append("")
    if product:
        lines += [f'The site says of {product["name"]}: {product["tagline"]}', "", product["card"], ""]
    return "\n".join(lines).rstrip() + "\n"


def front_matter(text: str) -> tuple[dict, str]:
    if text.startswith("+++"):
        _, fm, body = text.split("+++", 2)
        return tomllib.loads(fm), body
    return {}, text


def load_issues(folder: Path = NEWS / "issues") -> list[dict]:
    """The written issues, newest first: issues/<slug>.md, TOML front matter and a body in the books' dialect."""
    out = []
    for f in sorted(folder.glob("*.md")):
        if f.name.endswith(".facts.md") or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", f.stem):
            continue
        fm, body = front_matter(f.read_text(encoding="utf-8"))
        if not fm.get("title") or not isinstance(fm.get("date"), dt.date):
            log(f"{f.name}: an issue needs a title and a date")
            continue
        out.append({**fm, "slug": f.stem, "body": body, "file": f})
    return sorted(out, key=lambda i: (i["date"], i["slug"]), reverse=True)


NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def check(issue: Path) -> int:
    """Holds an issue against its sheet of facts. Every number of the issue must stand in the sheet, and
    martial reads the issue as an edit of the sheet. A fact of the sheet that the issue leaves out is
    no problem: a story selects. Exit 0 clean, 1 problems, 2 cannot check."""
    sheet = issue.with_name(issue.stem + ".facts.md")
    if not issue.is_file() or not sheet.is_file():
        print(f"{issue.name}: the issue or its sheet {sheet.name} is missing", file=sys.stderr)
        return 2
    fm, body = front_matter(issue.read_text(encoding="utf-8"))
    known = set(NUMBER.findall(sheet.read_text(encoding="utf-8")))
    problems = [f"number not in the sheet: {n}" for n in dict.fromkeys(NUMBER.findall(f'{fm.get("title", "")}\n{fm.get("dek", "")}\n{body}'))
                if n not in known]
    for k in ("title", "date", "dek", "profile", "story"):
        if not fm.get(k):
            problems.append(f"front matter: no {k}")
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        # martial reads the title, the standfirst and the body as one text; the front matter is not prose
        view = Path(tmp) / issue.name
        # a link to a page of the site is read as its public address, since no such file stands beside the issue
        text = re.sub(r"\]\((?:\.\./)+", f"]({SITE}/", body)
        view.write_text(f'# {fm.get("title", "")}\n\n{fm.get("dek", "")}\n{text}', encoding="utf-8", newline="\n")
        try:
            p = subprocess.run(["martial", "check", str(view), "--profile", "general", "--against", str(sheet), "--json"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
            report = json.loads(p.stdout)
        except Exception as ex:
            print(f"martial could not be run: {ex}", file=sys.stderr)
            return 2
    left_out = 0
    for x in report.get("problems", []):
        if x["code"] == "number_removed":
            left_out += 1
        else:
            problems.append(f'martial {x["code"]} [{x["by"]}] line {x["line"]}: {x["message"]}')
    if report.get("not_checked"):
        problems += [f"martial did not run: {c}" for c in report["not_checked"] if isinstance(c, str)]
    for x in problems:
        print("PROBLEM", x)
    print(f'{issue.name}: {"clean" if not problems else f"{len(problems)} problems"}; {left_out} numbers of the sheet are not in the story')
    return 1 if problems else 0


# ── pages: what each product page describes, held against what is offered ────────────────────

# The files of a repository in which a number a page states can stand.
TEXT_FILES = ["*.md", "*.txt", "*.toml", "*.rs", "*.py", "*.ts", "*.js", "*.mjs", "*.ps1", "*.iss", "*.cmd", "*.tex", "*.yml", "*.yaml"]


def checkout(name: str) -> Path | None:
    """A checkout of a repository on this machine, by name: the one tracker knows, else a folder of
    that name up to three levels under ~/Documents that is a git repository."""
    if not NAME_RE.match(name.lower()):
        return None
    try:
        fed = json.loads((Path.home() / ".tracker" / "federation.json").read_text(encoding="utf-8"))
        repos = fed.get("repos", fed) if isinstance(fed, dict) else fed
        for r in (repos.values() if isinstance(repos, dict) else repos):
            if isinstance(r, dict) and r.get("name") == name and (Path(str(r.get("path"))) / ".git").exists():
                return Path(r["path"])
    except Exception:
        pass
    docs = Path(os.environ.get("NEWSLETTER_CHECKOUTS") or Path.home() / "Documents")
    for pattern in (name, f"*/{name}", f"*/*/{name}"):
        for d in sorted(docs.glob(pattern)):
            if (d / ".git").exists():
                return d
    return None


def git_out(repo: Path, *args: str) -> str | None:
    try:
        p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except Exception:
        return None
    return p.stdout if p.returncode == 0 else None


def source_of(describes: dict) -> tuple[str, str]:
    """`repo@commit` of a page's `describes.source`, as its two parts."""
    repo, _, commit = str(describes.get("source", "")).partition("@")
    return repo.strip(), commit.strip()


def offered(files: list[dict], glob: str) -> dict | None:
    """The file a page offers now: the newest the site serves under the page's glob."""
    hits = [f for f in files if glob and fnmatch.fnmatchcase(f["name"], glob)]
    if not hits:
        return None
    f = max(hits, key=lambda f: (f.get("modified", ""), f["name"]))
    return {**f, "version": version_in(f["name"], glob) or ""}


def page_states(files: list[dict], found: list[dict] | None = None, here: Path = HERE, look=checkout) -> list[dict]:
    """Each product page: the build it says it describes, the build the site offers, whether the
    record of that build is whole (its release story), and how far its source has moved since."""
    import book
    out = []
    for ch in book.load_chapters(here / "stories" / "products"):
        pid = ch.slug.split("-", 1)[1]
        want = ch.fm.get("download") if isinstance(ch.fm.get("download"), dict) else {}
        d = ch.fm.get("describes") if isinstance(ch.fm.get("describes"), dict) else {}
        f = offered(files, want.get("glob", ""))
        ed = book.edition(ch.fm, f)
        s = {"id": pid, "slug": ch.slug, "name": ch.title, "state": ed["state"] if ed else "not followed",
             "describes": str(d.get("version", "")), "build": str(d.get("build", "")), "source": str(d.get("source", "")),
             "offered": f["version"] if f else "", "sha256": f["sha256"] if f else "", "story": "", "ready": None, "needs": [],
             "ahead": None, "changes": []}
        if f:
            s["story"] = f"release/{pid}/{f['version']}"
            story = next((x for x in found or [] if x["key"] == s["story"]), None)
            if story:
                s["ready"], s["needs"] = story["ready"], story["needs"]
        repo, commit = source_of(d)
        where = look(repo) if repo and commit else None
        if where:
            log_ = git_out(where, "log", "--format=%h %s", f"{commit}..HEAD")
            if log_ is not None:
                s["changes"] = [l for l in log_.splitlines() if l.strip()]
                s["ahead"] = len(s["changes"])
        out.append(s)
    return out


def say_page(s: dict) -> list[str]:
    """A page's state in words, and what to do about it."""
    lines = []
    if s["state"] == "current":
        lines.append(f'describes version {s["describes"]}, the one offered')
    elif s["state"] == "behind":
        what = f'version {s["offered"]}' if s["offered"] != s["describes"] else f'another build of version {s["offered"]} ({s["sha256"][:12]})'
        lines.append(f'describes version {s["describes"]}; {what} is offered')
        if s["ready"]:
            lines.append(f'the record of that build is whole: `newsletter.py brief page/{s["id"]}`, then revise the page')
        elif s["ready"] is False:
            lines += ["the record of that build is not whole, so the page is not revised from it yet:"] + [f"  needs {n}" for n in s["needs"]]
        else:
            lines.append("the records are not gathered: `newsletter.py gather`")
    elif s["state"] == "undeclared":
        lines.append(f'does not say what it describes; version {s["offered"]} ({s["sha256"][:12]}) is offered')
    elif s["state"] == "no build":
        lines.append(f'describes version {s["describes"]}; no file is offered')
    else:
        lines.append("no file is offered, and the page names no version")
    if s["ahead"]:
        lines.append(f'its source {s["source"]} has {s["ahead"]} later commit{"s" if s["ahead"] != 1 else ""} on this machine')
    return lines


def numbers_in_source(repo: Path, commit: str) -> set[str] | None:
    """Every number that stands in the text files of a repository at a commit."""
    out = git_out(repo, "grep", "-h", "-I", "-o", "-E", r"[0-9]+([.,][0-9]+)*", commit, "--", *TEXT_FILES)
    return set(out.split()) if out is not None else None


def plain(n: str) -> str:
    """A number as it is compared: 4,974 and 4974 are one number, and a full stop that ends a sentence is not part of it."""
    n = n.rstrip(".,")
    return n.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", n) else n


def page_text(body: str) -> str:
    """A chapter's body as the text whose numbers are held: without the names of notes, the targets
    of links and the fences of code blocks' languages."""
    body = re.sub(r"\[\^[^\]\s]+\]:?", " ", body)
    return re.sub(r"\]\([^)\s]*\)", "]", body)


def revision_dir(state: Path, pid: str) -> Path:
    return state / "revisions" / pid


def brief_page(pid: str, states: list[dict], found: list[dict], profiles: list[Profile], state: Path, here: Path = HERE) -> int:
    """For a page behind its build, when the record of the build is whole: the sheet of facts, a copy
    of the page as it is, and what to do. Nothing is written into the repository."""
    s = next((x for x in states if x["id"] == pid), None)
    if s is None:
        print(f"no product page {pid}; `newsletter.py pages` lists them", file=sys.stderr)
        return 2
    if s["state"] == "current" and not s["ahead"]:
        print(f'{pid} describes version {s["describes"]}, the one offered: there is nothing to revise from the records')
        return 0
    story = next((x for x in found if x["key"] == s["story"]), None)
    if s["state"] in ("behind", "undeclared") and not (story and story["ready"]):
        why = story["needs"] if story else ["no record of the build was gathered"]
        print(f'{pid}: the record of version {s["offered"]} is not whole, and a page is not revised from half a record:\n  '
              + "\n  ".join(why), file=sys.stderr)
        return 1
    d = revision_dir(state, pid)
    d.mkdir(parents=True, exist_ok=True)
    chapter = here / "stories" / "products" / "chapters" / f'{s["slug"]}.md'
    shutil.copyfile(chapter, d / "before.md")
    sheet = facts(story, next(p for p in profiles if p.id == story["profile"]), products(here)) if story else f"# Facts: page/{pid}\n"
    if s["changes"]:
        sheet += ("\n## What the source records since the page was written\n\n"
                  f'The commits of {s["source"].partition("@")[0]} after {s["source"].partition("@")[2]}, newest first, in their own words:\n\n'
                  + "\n".join(f"- {c}" for c in s["changes"]) + "\n")
    (d / "facts.md").write_text(sheet, encoding="utf-8", newline="\n")
    repo, _ = source_of({"source": s["source"]})
    where = checkout(repo) if repo else None
    head = (git_out(where, "rev-parse", "--short", "HEAD") or "").strip() if where else ""
    line = f'describes = {{ version = "{s["offered"] or s["describes"]}"' + (f', build = "{s["sha256"][:12]}"' if s["sha256"] else "") \
           + (f', source = "{repo}@{head}"' if head else "") + " }"
    print(f"""The sheet of facts is {d / 'facts.md'}.
The page as it is now was copied to {d / 'before.md'}.
Revise {chapter}
from the sheet and from the source{f' ({where})' if where else ''}: say what the build does now, where the page says otherwise.
A number the page gains must stand in the sheet or in the source, and its note names the file.
When the page is true of the build, set in its front matter:

    {line}

Then: python newsletter.py check page/{pid}
      python story.py check products
""")
    return 0


def check_page(pid: str, state: Path, found: list[dict] | None, profiles: list[Profile], here: Path = HERE, look=checkout, review=None) -> int:
    """Holds a product page against what it may rest on. Every number of the page must stand in the
    page as it was before the revision, in the sheet of the build, in the page's own front matter or
    in the text files of its source at the commit it names. Then martial reads the page, as an edit
    of the page before when there is one. Exit 0 clean, 1 problems, 2 cannot check."""
    import book
    ch = next((c for c in book.load_chapters(here / "stories" / "products") if c.slug.split("-", 1)[1] == pid), None)
    if ch is None:
        print(f"no product page {pid}", file=sys.stderr)
        return 2
    d = ch.fm.get("describes") if isinstance(ch.fm.get("describes"), dict) else {}
    repo, commit = source_of(d)
    where = look(repo) if repo and commit else None
    known = numbers_in_source(where, commit) if where else None
    if known is None:
        print(f"{ch.slug}: its source cannot be read here (describes.source = {d.get('source', '')!r}), so its numbers are not held", file=sys.stderr)
        return 2
    raw = (here / "stories" / "products" / "chapters" / f"{ch.slug}.md").read_text(encoding="utf-8")
    known |= set(NUMBER.findall(raw.split("+++", 2)[1] if raw.startswith("+++") else ""))
    before = revision_dir(state, pid) / "before.md"
    sheet = revision_dir(state, pid) / "facts.md"
    for f in (before, sheet):
        if f.is_file():
            known |= set(NUMBER.findall(f.read_text(encoding="utf-8")))
    story = next((x for x in found or [] if x["key"].startswith(f"release/{pid}/") and x["key"].endswith("/" + str(d.get("version", "")))), None)
    if story and story["ready"]:
        known |= set(NUMBER.findall(facts(story, next(p for p in profiles if p.id == story["profile"]), products(here))))
    problems = []
    known = {plain(n) for n in known}
    for k, line in enumerate(page_text(ch.body).split("\n"), 1 + raw[:raw.find(ch.body)].count("\n") if ch.body in raw else 1):
        for n in NUMBER.findall(line):
            if plain(n) not in known:
                problems.append(f"line {k}: the number {n} stands neither in {repo} at {commit} nor in the sheet nor in the page before")
    for x in problems:
        print("PROBLEM", x)
    print(f'{ch.slug}: numbers: {"clean" if not problems else f"{len(problems)} problems"} (held against {repo}@{commit}'
          + (", the sheet" if sheet.is_file() or story else "") + (", the page before" if before.is_file() else "") + ")")
    if review is None:
        import story as story_module
        review = story_module.martial_review
    prose_result = review("products", [ch.slug], before if before.is_file() else None)
    return max(1 if problems else 0, 1 if prose_result else 0)


# ── command line ─────────────────────────────────────────────────────────────────────────────

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", type=Path, default=HERE / ".state" / "newsletter")
    ap.add_argument("--base-url", default=SITE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("gather")
    st = sub.add_parser("stories"); st.add_argument("--json", action="store_true")
    br = sub.add_parser("brief"); br.add_argument("key", nargs="+")
    ck = sub.add_parser("check"); ck.add_argument("issue", nargs="+", help="issue files, or page/<product id>")
    pg = sub.add_parser("pages"); pg.add_argument("--json", action="store_true")
    sub.add_parser("vectors")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if a.cmd == "vectors":
        v = json.loads((NEWS / "fixtures" / "hinde-handle-vectors.json").read_text(encoding="utf-8"))
        bad = [x["id"] for x in v["handles"] if normal(x["text"]) != x["normal"] or handle(x["text"]) != x["handle"]]
        print(f'{len(v["handles"])} handle vectors of hinde: ' + ("all agree" if not bad else f"differ: {bad}"))
        return 1 if bad else 0
    profiles = load_profiles()
    stage = a.state / "stage"
    gathered = (stage / "captures.json").is_file()

    def found_or_none() -> list[dict] | None:
        """The stories, when records were gathered and conspirator answers; else None."""
        if not gathered:
            return None
        try:
            return stories(stage, a.state, profiles)
        except LookupError as ex:
            log(f"not connected: {ex}")
            return None

    if a.cmd == "check":
        of_pages = [i.split("/", 1)[1] for i in a.issue if i.startswith("page/")]
        found = found_or_none() if of_pages else None
        return max([check(Path(i)) for i in a.issue if not i.startswith("page/")]
                   + [check_page(pid, a.state, found, profiles) for pid in of_pages])
    if a.cmd == "pages" or (a.cmd == "brief" and any(k.startswith("page/") for k in a.key)):
        index = fetch(f"{a.base_url.rstrip('/')}/download/index.json")
        if index is None:
            print("the site's index of files does not answer", file=sys.stderr)
            return 2
        found = found_or_none()
        states = page_states(json.loads(index).get("files", []), found)
        if a.cmd == "brief":
            if any(not k.startswith("page/") for k in a.key):
                print("brief takes stories or pages, not both at once", file=sys.stderr)
                return 2
            return max(brief_page(k.split("/", 1)[1], states, found or [], profiles, a.state) for k in a.key)
        if a.json:
            print(json.dumps(states, indent=1))
            return 0
        for st_ in states:
            said = say_page(st_)
            print(f'{st_["id"]:<28} {st_["state"]:<12} {said[0]}')
            for more in said[1:]:
                print(f'{"":<41} {more}')
        if found is None:
            print("\n(the stories were not asked for: gather first, and connect conspirator, to see whether a build's record is whole)")
        return 0
    if a.cmd == "gather":
        caps = [c for p in profiles for c in GATHERERS[p.id](a.base_url)]
        stage = write_stage(caps, profiles, a.state)
        print(f"{len(caps)} captures, {sum(len(c.frames) for c in caps)} frames -> {stage}")
        return 0
    if not gathered:
        print("nothing gathered yet: run `newsletter.py gather`", file=sys.stderr)
        return 2
    try:
        found = stories(stage, a.state, profiles)
    except LookupError as ex:
        print(f"not connected: {ex}. The readings are in {stage / 'readings'}.", file=sys.stderr)
        return 3
    written = {i.get("story"): i["slug"] for i in load_issues()}
    if a.cmd == "stories":
        if a.json:
            print(json.dumps([{**s, "issue": written.get(s["key"])} for s in found], indent=1))
            return 0
        for s in found:
            state = f'written: issues/{written[s["key"]]}.md' if s["key"] in written else ("ready" if s["ready"] else "open")
            print(f'{s["key"]:<44} {state}')
            for why in s["needs"]:
                print(f"    needs {why}")
        return 0
    worst = 0
    for key in a.key:
        worst = max(worst, brief(key, found, profiles))
    return worst


def brief(key: str, found: list[dict], profiles: list[Profile]) -> int:
    """Writes the sheet of facts of a ready story and says where its issue goes."""
    story = next((s for s in found if s["key"] == key), None)
    if story is None:
        print(f"no story {key}; `newsletter.py stories` lists them", file=sys.stderr)
        return 2
    if not story["ready"]:
        print(f"{key} is open and is not written yet:\n  " + "\n  ".join(story["needs"]), file=sys.stderr)
        return 1
    profile = next(p for p in profiles if p.id == story["profile"])
    slug = "-".join(key.split("/")[1:])
    sheet = NEWS / "issues" / f"{slug}.facts.md"
    sheet.write_text(facts(story, profile, products()), encoding="utf-8", newline="\n")
    date = next((story["slots"][sl.id]["values"][0][:10] for sl in profile.slots if sl.kind == "date" and story["slots"][sl.id]["values"]),
                dt.date.today().isoformat())
    print(f"""The sheet of facts is {sheet}.
Write the story as {sheet.with_name(slug + '.md')}, from the sheet and from nothing else:

+++
title = "…"                  # what happened, in a few words
date = {date}
dek = "…"                    # one sentence under the title
profile = "{story['profile']}"
story = "{story['key']}"
corpus = "{story['corpus']}"
+++

Then: python newsletter.py check {sheet.with_name(slug + '.md')}
The rules are in newsletter/README.md.
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
