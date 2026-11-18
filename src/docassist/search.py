import numpy as np

from docassist.embedder import embed


def search(query: str, chunks: list[dict], vectors: np.ndarray, k: int = 3) -> list[tuple[float, dict]]:
    """Return the k chunks whose meaning is closest to the query."""
    query_vector = embed([query])[0]
    scores = vectors @ query_vector
    best = np.argsort(scores)[::-1][:k]
    return [(float(scores[i]), chunks[i]) for i in best]