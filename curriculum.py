import json
import re
import unicodedata
from pathlib import Path

DATA_FILE = Path(__file__).parent / "curriculum.json"
MIN_WORD_LENGTH = 4
LEVELS = ["CP", "CE1", "CE2", "CM1", "CM2", "6e", "5e", "4e", "3e", "2nde", "1re", "Terminale", "Supérieur"]


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn").lower() 


def keywords (text: str) -> set[str]:
     """Extract meaningful words: 'Les fractions simples' -> {'fraction', 'simple'}."""
     words = re.findall(r"[a-z0-9]+", normalize(text))
     return { word.removesuffix("s") for word in words if len(word) >= MIN_WORD_LENGTH}

def load_curriculum() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))

def search_level(topic: str, limit: int = 5) -> list[dict]:
    """Return the school levels where a topic is taught, best match first (one entry per level)."""
    topic_words = keywords(topic)
    best: dict[tuple[str, str], dict] = {}

    for subject, levels in load_curriculum().items():
        for level, notions in levels.items():
            for notion in notions:
                score = len(topic_words & keywords(notion))
                key = (subject, level)
                if score and score > best.get(key, {}).get("score", 0):
                    best[key] = {"level": level, "subject": subject, "notion": notion, "score": score}

    # Best score first; on a tie, the youngest level first (where the notion is introduced).
    results = sorted(best.values(), key=lambda result: (-result["score"], LEVELS.index(result["level"])))
    return results[:limit]

def get_notions(subject: str, level: str) -> list[str]:
    """Notions of the curriculum for one subject and one level (empty list if unknown)."""
    return load_curriculum().get(subject, {}).get(level, [])


def list_available() -> dict[str, list[str]]:
    """Subjects and the levels available for each one."""
    return {subject: list(levels) for subject, levels in load_curriculum().items()}