from pathlib import Path

from docassist.embedder import embed
from docassist.loaders import load_paragraphs
from docassist.rag import answer

chunks = load_paragraphs(Path("data/raw"))
vectors = embed([c["text"] for c in chunks])

while True:
    question = input("\nQuestion (empty to quit): ").strip()
    if not question:
        break
    result = answer(question, chunks, vectors)
    print("\n" + result["answer"])
    print("Retrieved:", ", ".join(result["sources"]))
    print("Answered by:", result["layer"])