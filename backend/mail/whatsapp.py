"""
WhatsApp chat exports sent by mail: read as messages, newest first.

WhatsApp has no API for a personal account, so a chat reaches the desk by hand:
chat -> More -> Export chat -> Without media -> mail it to the work address, which the
desk polls. Android sends ``WhatsApp Chat with X.txt`` (German: ``WhatsApp-Chat mit X.txt``);
iPhone sends ``WhatsApp Chat - X.zip`` holding ``_chat.txt``.

The export is oldest first, but the extractor reads only the start of an attachment, so
the text stored for it is the last ``DAYS`` days, newest first, one line per message.

Line shapes handled (a line without one continues the previous message):
  Android   ``01.12.26, 21:04 - Name: text``    ``12/1/26, 9:04 PM - Name: text``
  iPhone    ``[01.12.26, 21:04:33] Name: text``
"""

from __future__ import annotations

import io
import re
import zipfile
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

DAYS = 30

_LINE = re.compile(
    r"^\[?(?P<d>\d{1,4})[./-](?P<m>\d{1,2})[./-](?P<y>\d{2,4}),?\s+"
    r"(?P<t>\d{1,2}:\d{2}(?::\d{2})?)(?:\s*(?P<ampm>[AaPp]\.?\s?[Mm]\.?))?\]?"
    r"\s*(?:-\s*)?(?P<rest>.*)$"
)
_MARKS = dict.fromkeys(map(ord, "‎‏‪‬ ﻿"), None)


def is_export(name: str, data: bytes) -> bool:
    low = name.lower()
    if "whatsapp" in low and low.endswith((".txt", ".zip")):
        return True
    if low.endswith(".zip"):
        try:
            return "_chat.txt" in zipfile.ZipFile(io.BytesIO(data)).namelist()
        except zipfile.BadZipFile:
            return False
    return False


def _chat_bytes(data: bytes, name: str) -> bytes:
    if not name.lower().endswith(".zip"):
        return data
    z = zipfile.ZipFile(io.BytesIO(data))
    txt = [n for n in z.namelist() if n.lower().endswith(".txt")]
    pick = "_chat.txt" if "_chat.txt" in txt else (txt[0] if txt else None)
    return z.read(pick) if pick else b""


def _day_first(rows: List[Tuple[str, str, str]]) -> bool:
    """Whether a/b in a/b/y is day/month: decided by any field above 12, else by the separator."""
    if any(int(a) > 12 for a, _, _ in rows):
        return True
    if any(int(b) > 12 for _, b, _ in rows):
        return False
    return rows[0][2] != "/" if rows else True


def parse(text: str) -> List[Tuple[datetime, str, str]]:
    """(when, sender, text) per message, in file order. System lines have sender ''."""
    raw = []                                   # (a, b, y, t, ampm, rest, sep)
    for line in text.translate(_MARKS).splitlines():
        m = _LINE.match(line)
        if m and len(m.group("d")) <= 2:
            sep = line[len(m.group("d")) + (1 if line.startswith("[") else 0)]
            raw.append([m.group("d"), m.group("m"), m.group("y"), m.group("t"),
                        m.group("ampm"), m.group("rest"), sep])
        elif raw and line.strip():
            raw[-1][5] += "\n" + line
    dayfirst = _day_first([(r[0], r[1], r[6]) for r in raw])
    out = []
    for a, b, y, t, ampm, rest, _ in raw:
        day, month = (a, b) if dayfirst else (b, a)
        year = int(y) + (2000 if len(y) == 2 else 0)
        hh, mm = (int(x) for x in t.split(":")[:2])
        if ampm:
            pm = ampm.strip().lower().startswith("p")
            hh = hh % 12 + (12 if pm else 0)
        try:
            when = datetime(year, int(month), int(day), hh, mm)
        except ValueError:
            continue
        sender, sep, body = rest.partition(": ")
        out.append((when, sender.strip(), body.strip()) if sep else (when, "", rest.strip()))
    return out


def chat_text(data: bytes, name: str, now: Optional[datetime] = None) -> str:
    """The text stored for a chat export: a header, then the last DAYS days newest first."""
    try:
        text = _chat_bytes(data, name).decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError):
        return "(could not read the WhatsApp export)"
    msgs = parse(text)
    if not msgs:
        return text
    title = re.sub(r"(?i)^whatsapp[- ]chat\s*(with|mit|-)?\s*|\.(txt|zip)$", "", name).strip() or "chat"
    newest = max(w for w, _, _ in msgs)
    since = (now or newest) - timedelta(days=DAYS)
    recent = [m for m in msgs if m[0] >= since]
    lines = [f"WhatsApp chat: {title}. {len(recent)} messages from the last {DAYS} days "
             f"(of {len(msgs)}), newest first. Today is {(now or datetime.now()):%Y-%m-%d}."]
    for when, who, body in sorted(recent, key=lambda m: m[0], reverse=True):
        lines.append(f"{when:%Y-%m-%d %H:%M} {who + ': ' if who else ''}{body}")
    return "\n".join(lines)
