from fastapi.testclient import TestClient

from docassist import api

client = TestClient(api.app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_without_question_returns_422():
    response = client.post("/ask", json={})
    assert response.status_code == 422


def test_ask_returns_the_pipeline_result(monkeypatch):
    fake_result = {
        "answer": "Cats purr when content. [cat_behavior.txt #5]",
        "sources": ["cat_behavior.txt #5"],
        "layer": "LLM",
    }
    monkeypatch.setattr(api, "get_index", lambda: ([], None))
    monkeypatch.setattr(api, "answer", lambda question, chunks, vectors: fake_result)

    response = client.post("/ask", json={"question": "Why do cats purr?"})

    assert response.status_code == 200
    assert response.json() == fake_result