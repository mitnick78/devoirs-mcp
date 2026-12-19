import json
import os
import re
from datetime import datetime
from pathlib import Path

import typst

from curriculum import normalize
from markup import convert_texts
from models import Document

TEMPLATES_DIR = Path(__file__).parent / "templates"
DEFAULT_OUTPUT_DIR = Path.home() / "Documents" / "devoirs-mcp"
# Fields that are not displayed as rich text (numbers, labels, flags).
RAW_FIELDS = {"level", "subject", "title_plain", "points", "answer_lines", "total_points", "duration", "answer_key"}


class RenderError(Exception):
    """The PDF could not be compiled (usually a badly written formula)."""


def output_dir() -> Path:
    """Folder where PDFs are written (override with DEVOIRS_OUTPUT_DIR)."""
    folder = Path(os.environ.get("DEVOIRS_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def file_name(document: Document, suffix: str) -> str:
    """'Les fractions' -> 'cm1-les-fractions-corrige-20261214-091500.pdf'."""
    slug = re.sub(r"[^a-z0-9]+", "-", normalize(f"{document.level} {document.title}")).strip("-")
    return f"{slug}{suffix}-{datetime.now():%Y%m%d-%H%M%S}.pdf"


def render_pdf(template: str, document: Document, extra: dict | None = None, suffix: str = "") -> Path:
    """Render a document with a Typst template and return the PDF path."""
    data = document.model_dump() | {"title_plain": document.title} | (extra or {})
    data = convert_texts(data, skip=RAW_FIELDS)
    try:
        pdf_bytes = typst.compile(
            str(TEMPLATES_DIR / template),
            sys_inputs={"data": json.dumps(data, ensure_ascii=False)},
        )
    except typst.TypstError as error:
        message = f"Typst could not compile the document: {error}."
        if "panicked with" not in str(error):  # a panic is a rule from the template (e.g. one page max)
            message += " Check the formulas between $...$ (Typst syntax: 1/2, x^2, sqrt(x), 3 times 4)."
        raise RenderError(message) from error
    path = output_dir() / file_name(document, suffix)
    path.write_bytes(pdf_bytes)
    return path