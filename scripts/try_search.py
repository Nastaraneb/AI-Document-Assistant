from pathlib import Path

from docassist.embedder import embed
from docassist.loaders import load_paragraphs
from docassist.search import search

chunks = load_paragraphs(Path("data/raw"))
vectors = embed([c["text"] for c in chunks])
print(f"{len(chunks)} chunks, vectors shape: {vectors.shape}")

while True:
    query = input("\nQuestion (empty to quit): ").strip()
    if not query:
        break
    for score, chunk in search(query, chunks, vectors):
        print(f"{score:.3f}  {chunk['source']} #{chunk['paragraph']}")
        print("   ", chunk["text"][:150], "...")