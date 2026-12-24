"""Products page 15 figure: intertropical, from the list of pages its web application declares.

Input: the file `web/src/pages.ts` of an intertropical checkout. It declares every page of the
application once, with the space of the menu it stands in and its state (`built`, `partly` or
`planned`), and the spaces with the area each belongs to. A test of that repository holds the
list to the table of pages in its blueprint.

Output:

    15-pages.csv   one row per page: its name, the area and the space it stands in, its state

Standard library only.  python 15-intertropical.py <intertropical>/web/src/pages.ts
"""

import csv
import re
import sys
from pathlib import Path

STATE = {"built": "built", "partly": "partly built", "planned": "planned"}


def main() -> None:
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    areas = {
        space: area or "start"
        for space, area in re.findall(r'\{ space: "(\w+)",(?: area: "(\w+)",)? title: ', text)
    }
    pages = re.findall(r'title: "([^"]+)",\s+question: "[^"]*",\s+modules: \[[^\]]*\],\s+space: "(\w+)",\s+state: "(\w+)"', text)
    if not pages or any(space not in areas for _, space, _ in pages):
        sys.exit("pages.ts is not in the form this script reads")
    out = Path(__file__).resolve().parent.parent / "data" / "15-pages.csv"
    order = list(STATE)
    with out.open("w", newline="", encoding="utf-8") as handle:
        rows = csv.writer(handle)
        rows.writerow(["page", "area", "space", "state"])
        for title, space, state in sorted(pages, key=lambda page: order.index(page[2])):
            rows.writerow([title, areas[space], space, STATE[state]])
    print(f"{len(pages)} pages written to {out.name}")


if __name__ == "__main__":
    main()
