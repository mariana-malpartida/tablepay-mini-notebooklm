"""
source_loader.py
Load, inspect and clean the single source document for the TablePay mini NotebookLM app.

Decision: the app supports one markdown or text file only (.md / .txt).
The brief asks for one key source, so supporting PDFs or URLs would add
complexity without improving the one-day MVP.
"""

import re
from pathlib import Path

# Allowed source formats for this MVP
ALLOWED_EXTENSIONS = {".md", ".txt"}

# Below this many characters, we consider the source to have no usable text.
# Assumption: a real onboarding guide is at least a few paragraphs long.
MIN_USABLE_CHARS = 200


class SourceError(Exception):
    """Raised when the source file is missing, unsupported or has no usable text."""


def load_source(path: str) -> str:
    """Read the source file and return its raw text.

    Raises SourceError with a clear message if:
    - the file does not exist
    - the file type is not supported
    - the file is empty or has too little text to be useful
    """
    file_path = Path(path)

    # Error case 1: the source file is missing
    if not file_path.exists():
        raise SourceError(
            f"Source file not found: '{path}'. "
            "Check that the file is inside the data/ folder and the name is correct."
        )

    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise SourceError(
            f"Unsupported file type '{file_path.suffix}'. Use a .md or .txt file."
        )

    text = file_path.read_text(encoding="utf-8")

    # Error case 2: the source contains no usable text
    if len(text.strip()) < MIN_USABLE_CHARS:
        raise SourceError(
            f"The source '{file_path.name}' has no usable text "
            f"(fewer than {MIN_USABLE_CHARS} characters). Add content to the file and try again."
        )

    return text


def clean_source(text: str) -> str:
    """Clean the raw text before sending it to the LLM.

    Light cleaning only: the guide is already well structured markdown,
    and headings/tables help the LLM find the right section, so we keep them.
    - normalize line endings
    - remove trailing spaces on each line
    - collapse 3+ blank lines into a single blank line
    """
    text = text.replace("\r\n", "\n")
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def inspect_source(text: str) -> dict:
    """Return basic stats about the source: length, structure and size in tokens.

    These numbers justify the context method: if the whole source fits easily
    in one prompt, direct injection is simpler and cheaper than retrieval.
    """
    lines = text.split("\n")
    sections = [line.lstrip("# ").strip() for line in lines if line.startswith("## ")]
    return {
        "characters": len(text),
        "words": len(text.split()),
        "lines": len(lines),
        "sections": sections,
        # Rough rule of thumb: ~4 characters per token in English
        "estimated_tokens": len(text) // 4,
    }


# Quick test: run `python source_loader.py` from the project root
if __name__ == "__main__":
    SOURCE_PATH = "data/tablepay_onboarding_guide.md"
    try:
        raw = load_source(SOURCE_PATH)
        cleaned = clean_source(raw)
        stats = inspect_source(cleaned)
        print(f"Source loaded: {SOURCE_PATH}")
        print(f"Characters: {stats['characters']}")
        print(f"Words: {stats['words']}")
        print(f"Lines: {stats['lines']}")
        print(f"Estimated tokens: {stats['estimated_tokens']}")
        print(f"Sections ({len(stats['sections'])}):")
        for section in stats["sections"]:
            print(f"  - {section}")
    except SourceError as error:
        print(f"Error: {error}")