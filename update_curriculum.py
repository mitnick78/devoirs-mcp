"""Download the official French curriculum PDFs and rebuild curriculum.json.

Run it once a year, or when new programmes are published:
    uv run update_curriculum.py
"""

import json
from pathlib import Path

import httpx
import pdfplumber

from curriculum import DATA_FILE, LEVELS

BASE_URL = "https://www.education.gouv.fr/sites/default/files/document/"
SOURCES = [
    {
        "subject": "math",
        "url": BASE_URL + "Annexe%204%20%E2%80%93%20Programme%20de%20math%C3%A9matiques%20du%20cycle%202-403821.pdf",
    },
    {
        "subject": "french",
        "url": BASE_URL + "Annexe%203%20%E2%80%93%20Programme%20de%20fran%C3%A7ais%20du%20cycle%202-403818.pdf",
    },
]
DOWNLOAD_DIR = Path(__file__).parent / "downloads"

YEAR_HEADINGS = {
    "Cours préparatoire": "CP",
    "Cours élémentaire première année": "CE1",
    "Cours élémentaire deuxième année": "CE2",
    "Cours moyen première année": "CM1",
    "Cours moyen deuxième année": "CM2",
}
YEAR_FONT_SIZE = 11  # the table of contents repeats the year names in a smaller font
TOPIC_FONT_SIZE = 8.5
IGNORED_HEADINGS = ("Objectifs d", "Points de vigilance", "Sommaire", "Principes")


def download(url: str) -> Path:
    """Download a PDF once and keep it in the downloads folder."""
    DOWNLOAD_DIR.mkdir(exist_ok=True)
    path = DOWNLOAD_DIR / url.rsplit("-", 1)[-1]  # '403821.pdf'
    if not path.exists():
        print(f"Downloading {url}")
        response = httpx.get(url, follow_redirects=True, timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)
    return path


def is_inside(line: dict, boxes: list[tuple]) -> bool:
    """True if a text line sits inside one of the table bounding boxes."""
    return any(x0 <= line["x0"] and top <= line["top"] <= bottom for x0, top, _, bottom in boxes)


def split_objectives(cell: str) -> list[str]:
    """Turn a table cell into a list of objectives (lines starting with '- ')."""
    objectives = []
    current = None
    for line in cell.splitlines():
        line = line.strip()
        if line.startswith("- "):
            current = line[2:]
            objectives.append(current)
        elif current is not None and not current.endswith("."):
            joiner = "" if current.endswith("-") else " "
            current = current + joiner + line
            objectives[-1] = current
    return objectives


def parse_pdf(path: Path) -> dict[str, list[str]]:
    """Read a programme PDF and return {level: [notions]}."""
    # First-column cells grouped by (level, topic). A cell can continue on the next page,
    # so cells are joined before being split into objectives.
    cells: dict[tuple[str, str | None], list[str]] = {}
    level = None
    topic = None

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            tables = page.find_tables()
            boxes = [table.bbox for table in tables]
            events = []

            for line in page.extract_text_lines(return_chars=True):
                text = line["text"].strip()
                char = line["chars"][0]
                if text in YEAR_HEADINGS and round(char["size"]) == YEAR_FONT_SIZE:
                    events.append((line["top"], "level", YEAR_HEADINGS[text]))
                elif (
                    "Bold" in char["fontname"]
                    and round(char["size"], 1) == TOPIC_FONT_SIZE
                    and not is_inside(line, boxes)
                    and not text.startswith(IGNORED_HEADINGS)
                ):
                    events.append((line["top"], "topic", text))

            for table in tables:
                events.append((table.bbox[1], "table", table))

            for _, kind, value in sorted(events, key=lambda event: event[0]):
                if kind == "level":
                    level, topic = value, None
                elif kind == "topic":
                    topic = value
                elif kind == "table" and level:
                    for row in value.extract():
                        cells.setdefault((level, topic), []).append(row[0] or "")

    notions: dict[str, list[str]] = {}
    for (level, topic), texts in cells.items():
        for objective in split_objectives("\n".join(texts)):
            notions.setdefault(level, []).append(f"{topic} : {objective}" if topic else objective)
    return notions


def main() -> None:
    curriculum = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    for source in SOURCES:
        notions = parse_pdf(download(source["url"]))
        subject = curriculum.setdefault(source["subject"], {})
        for level, items in notions.items():
            subject[level] = items
            print(f"{source['subject']} {level}: {len(items)} notions")
        curriculum[source["subject"]] = dict(sorted(subject.items(), key=lambda item: LEVELS.index(item[0])))
    DATA_FILE.write_text(json.dumps(curriculum, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {DATA_FILE}")


if __name__ == "__main__":
    main()