import io
import zipfile
from datetime import datetime

from backend.mail import whatsapp

ANDROID_DE = """01.11.26, 09:00 - Nachrichten und Anrufe sind Ende-zu-Ende-verschlüsselt.
01.11.26, 09:01 - Tendai: Die Taschen gehen heute aus Nürnberg los
28.11.26, 18:30 - Tendai: DHL sagt Zustellung Dienstag
zweite Zeile derselben Nachricht
01.12.26, 21:04 - Kundai: Danke!
"""

IOS_EN = """[12/1/26, 9:04:33 PM] Tendai: Bags arrive Tuesday
[12/2/26, 8:15:00 AM] Kundai: ‎Ok
"""


def test_android_german_newest_first_and_window():
    out = whatsapp.chat_text(ANDROID_DE.encode(), "WhatsApp-Chat mit Tendai.txt",
                             now=datetime(2026, 12, 2, 2, 0))
    lines = out.splitlines()
    assert lines[0].startswith("WhatsApp chat: Tendai. 2 messages from the last 30 days (of 4)")
    assert lines[1] == "2026-12-01 21:04 Kundai: Danke!"
    assert lines[2] == "2026-11-28 18:30 Tendai: DHL sagt Zustellung Dienstag"
    assert lines[3] == "zweite Zeile derselben Nachricht"
    assert "Nürnberg" not in out                       # older than 30 days


def test_ios_zip_us_dates_and_pm():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("_chat.txt", IOS_EN)
    data = buf.getvalue()
    assert whatsapp.is_export("WhatsApp Chat - Tendai.zip", data)
    assert whatsapp.is_export("export.zip", data)                     # found by _chat.txt
    msgs = whatsapp.parse(IOS_EN)
    assert msgs[0] == (datetime(2026, 12, 1, 21, 4), "Tendai", "Bags arrive Tuesday")
    assert msgs[1] == (datetime(2026, 12, 2, 8, 15), "Kundai", "Ok")
    out = whatsapp.chat_text(data, "WhatsApp Chat - Tendai.zip", now=datetime(2026, 12, 2, 9, 0))
    assert out.splitlines()[1] == "2026-12-02 08:15 Kundai: Ok"


def test_not_an_export():
    assert not whatsapp.is_export("Paketschein.pdf", b"%PDF")
    assert not whatsapp.is_export("notes.zip", b"not a zip")
