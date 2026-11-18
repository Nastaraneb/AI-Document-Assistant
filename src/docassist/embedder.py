from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    """Load the model once, on first use, then reuse it."""
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed(texts: list[str]) -> np.ndarray:
    """Return one unit-length vector (384 numbers) per text."""
    return get_model().encode(texts, normalize_embeddings=True)