#!/usr/bin/env python3
"""Offer a build for download on groupbench.com: check its two files against each other, then send them.

A build is a folder that holds an installer and its manifest, `latest.json`, as a project's release
script writes them. The manifest is the publisher's word on the build; the site computes the size
and the SHA-256 of the file itself. A story of the newsletter, and the revision of the product's
page, wait until both say the same and the manifest gives the day and the notes of the release.
This command says, before anything is sent, whether they will.

    python offer.py FOLDER            # check only: exit 0 whole, 1 refused, 3 offered but the story stays open
    python offer.py FOLDER --send     # check, put the two files on the server, rebuild the site, and look

Nothing is sent when the check refuses the build. `--send` needs the ssh name of the server
(`PORTFOLIO_SSH`, default `olduvai`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import book
import newsletter

SITE = newsletter.SITE
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
STATE = "/var/lib/portfolio/downloads"


def sha256_of(f: Path) -> str:
    h = hashlib.sha256()
    with f.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def examine(folder: Path, prods: list[dict], base: str = SITE, today: dt.date | None = None) -> dict:
    """The build in a folder, with what refuses it (`problems`) and what leaves its story open (`open`)."""
    out = {"problems": [], "open": [], "folder": "", "file": None, "manifest": folder / "latest.json", "product": None, "version": ""}
    try:
        said = json.loads(out["manifest"].read_text(encoding="utf-8-sig"))
        assert isinstance(said, dict)
    except Exception as ex:
        out["problems"].append(f"latest.json cannot be read as a JSON object ({type(ex).__name__})")
        return out
    url = said.get("url") if isinstance(said.get("url"), str) else ""
    m = re.fullmatch(re.escape(base.rstrip("/")) + r"/download/([^/]+)/([^/]+)", url)
    if not m or not NAME.fullmatch(m.group(1)) or not NAME.fullmatch(m.group(2)):
        out["problems"].append(f"url: the manifest must name {base}/download/<folder>/<file>, in letters, digits, dots, hyphens and underscores; it says {url!r}")
        return out
    out["folder"], name = m.group(1), m.group(2)
    f = folder / name
    if not f.is_file():
        out["problems"].append(f"the file the manifest names is not in the folder: {name}")
        return out
    out["file"] = f
    if said.get("sha256") != (real := sha256_of(f)):
        out["problems"].append(f"sha256: the manifest says {said.get('sha256')}, and the file is {real}")
    if said.get("size") != f.stat().st_size:
        out["problems"].append(f"size: the manifest says {said.get('size')}, and the file has {f.stat().st_size} bytes")
    rel = f"{out['folder']}/{name}"
    page = next((p for p in prods if p["glob"] and book.version_in(rel, p["glob"])), None)
    if page is None:
        out["problems"].append(f"no product page offers {rel}: a page's front matter needs `download = {{ glob = \"{out['folder']}/…-*-….exe\" }}`")
    else:
        out["product"], out["version"] = page, book.version_in(rel, page["glob"])
        if said.get("version") != out["version"]:
            out["problems"].append(f"version: the manifest says {said.get('version')!r}, and the file's name says {out['version']!r}")
    day = said.get("released")
    if not (isinstance(day, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", day)):
        out["open"].append("released: the manifest gives no day (YYYY-MM-DD)")
    elif dt.date.fromisoformat(day) > (today or dt.date.today()):
        out["problems"].append(f"released: {day} is a day that has not come")
    if not (isinstance(said.get("notes"), str) and said["notes"].strip()):
        out["open"].append("notes: the manifest does not say what the build adds")
    return out


def run(*cmd: str) -> None:
    print("  $", " ".join(cmd))
    subprocess.run(cmd, check=True)


def send(found: dict, host: str) -> None:
    """Puts the installer and its manifest where the site's builder reads them, as the builder's user,
    and starts a build. The folder's name was checked against NAME, so it is safe in a command."""
    there = f"{STATE}/{found['folder']}"
    run("ssh", host, f"install -d -m 755 -o portfolio -g portfolio {there}")
    run("scp", "-q", str(found["file"]), str(found["manifest"]), f"{host}:{there}/")
    run("ssh", host, f"chown -R portfolio:portfolio {there} && chmod -R a+rX,go-w {there} && systemctl start portfolio-build.service")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    found = examine(a.folder, newsletter.products())
    for x in found["problems"]:
        print("REFUSED", x)
    for x in found["open"]:
        print("OPEN   ", x)
    if found["problems"]:
        print("nothing is sent")
        return 1
    rel = f'{found["folder"]}/{found["file"].name}'
    print(f'{found["product"]["name"]} {found["version"]}: {rel}, {found["file"].stat().st_size} bytes'
          + ("; its story stays open until the manifest says the rest" if found["open"] else "; the record is whole"))
    if a.send:
        send(found, os.environ.get("PORTFOLIO_SSH", "olduvai"))
        index = newsletter.fetch(f"{SITE}/download/index.json")
        served = next((f for f in json.loads(index).get("files", []) if f["name"] == rel), None) if index else None
        if not served or served["sha256"] != sha256_of(found["file"]):
            print(f"sent, but {SITE}/download/index.json does not list the file with its hash yet", file=sys.stderr)
            return 2
        print(f"offered: {SITE}/download/{rel}")
        print("next: python newsletter.py gather && python newsletter.py stories && python newsletter.py pages")
    return 3 if found["open"] else 0


if __name__ == "__main__":
    sys.exit(main())
