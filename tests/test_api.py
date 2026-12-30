import pytest
from fastapi.testclient import TestClient

from app import api
from app.answer import Answer
from app.llm import LLMError
from app.search import Result

RESULT = Result("68", "Ara dinlenmesi", "Onbeş dakika.", 0.6)


@pytest.fixture
def client(monkeypatch):
    api.app.state.search = None  # gerçek model yüklenmez, answer fonksiyonu da sahte
    monkeypatch.setattr(api, "answer", lambda q, s: Answer(True, "15 dakika.", ["68"], [RESULT], "gizli gerekçe"))
    return TestClient(api.app)


def test_answer_with_article_text(client):
    reply = client.post("/ask", json={"question": "Molalar kaç dakika?"})
    assert reply.status_code == 200
    body = reply.json()
    assert (body["found"], body["answer"]) == (True, "15 dakika.")
    assert body["sources"] == [{"article": "68", "title": "Ara dinlenmesi", "text": "Onbeş dakika."}]
    assert "hukuki danışmanlık değildir" in body["disclaimer"]


def test_reason_is_not_exposed(client):
    assert "gizli gerekçe" not in client.post("/ask", json={"question": "Molalar kaç dakika?"}).text


@pytest.mark.parametrize("body", [{}, {"question": ""}, {"question": "a" * 501}])
def test_bad_questions_are_rejected(client, body):
    assert client.post("/ask", json=body).status_code == 422


def test_llm_error_becomes_503_without_details(client, monkeypatch):
    def broken(question, search):
        raise LLMError("gizli ayrıntı")

    monkeypatch.setattr(api, "answer", broken)
    reply = client.post("/ask", json={"question": "Molalar kaç dakika?"})
    assert reply.status_code == 503
    assert "gizli" not in reply.text


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_503_is_documented(client):
    assert "503" in client.get("/openapi.json").json()["paths"]["/ask"]["post"]["responses"]
