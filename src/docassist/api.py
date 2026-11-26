from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from docassist.embedder import embed
from docassist.loaders import load_paragraphs
from docassist.rag import answer

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"

app = FastAPI(title="Document Assistant")


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    layer: str


@lru_cache
def get_index():
    chunks = load_paragraphs(DATA_DIR)
    vectors = embed([c["text"] for c in chunks])
    return chunks, vectors


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    chunks, vectors = get_index()
    return answer(request.question, chunks, vectors)