import re
from collections.abc import Set

# Characters with a special meaning in Typst markup, shown as-is once escaped.
SPECIAL_CHARS = set("\\#@<>_`[]~*/$=+-")
MATH = re.compile(r"(\$[^$]+\$)")
BOLD = re.compile(r"\*\*(.+?)\*\*")


def escape(text: str) -> str:
    """Escape Typst special characters so they are displayed literally."""
    return "".join("\\" + char if char in SPECIAL_CHARS else char for char in text)


def to_markup(text: str) -> str:
    """Convert light text to Typst markup: keep $math$, turn **bold** into Typst bold, escape the rest."""
    parts = []
    for chunk in MATH.split(text):
        if MATH.fullmatch(chunk):
            parts.append(chunk.replace("#", "\\#")) 
        else:
            pieces = BOLD.split(chunk)  # odd indexes are the bold parts
            parts.append("".join(
                f"*{escape(piece)}*" if index % 2 else escape(piece)
                for index, piece in enumerate(pieces)
            ))
    return "".join(parts).replace("\n", " \\\n")


def convert_texts(value, skip: Set[str] = frozenset()):
    """Apply to_markup to every string in a nested dict/list, except keys in skip."""
    if isinstance(value, dict):
        return {key: item if key in skip else convert_texts(item, skip) for key, item in value.items()}
    if isinstance(value, list):
        return [convert_texts(item, skip) for item in value]
    if isinstance(value, str):
        return to_markup(value)
    return value