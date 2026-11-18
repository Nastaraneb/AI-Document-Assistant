from pathlib import Path

from docassist.text_utils import normalize_whitespace


def load_paragraphs(folder: Path) -> list[dict]:
    """Read every .txt file in a folder and split it into paragraphs.

    Paragraphs are separated by a blank line. Each chunk keeps its source
    file name and paragraph number so we can cite it later.
    """
    chunks = []
    for path in sorted(folder.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        for number, paragraph in enumerate(text.split("\n\n")):
            clean = normalize_whitespace(paragraph)
            if clean:
                chunks.append({"source": path.name, "paragraph": number, "text": clean})
    return chunks