import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import api
from app.answer import Answer
from app.cache import AnswerCache
from app.llm import DailyLimitError, LLMError
from app.search import Result

RESULT = Result("68", "Ara dinlenmesi", "Onbeş dakika.", 0.6)


@pytest.fixture
def client(monkeypatch):
    api.app.state.cache = AnswerCache(lambda text: np.array([1.0]), known=["Molalar kaç dakika?"])
    api.app.state.search = None  # gerçek model yüklenmez, answer fonksiyonu da sahte
    monkeypatch.setattr(api, "answer", lambda q, s, *args: Answer(True, "15 dakika.", ["68"], [RESULT], "gizli gerekçe", 0.6, "Evet."))
    return TestClient(api.app)


def test_answer_with_article_text(client):
    reply = client.post("/ask", json={"question": "Molalar kaç dakika?"})
    assert reply.status_code == 200
    body = reply.json()
    assert (body["found"], body["short_answer"], body["answer"]) == (True, "Evet.", "15 dakika.")
    assert body["sources"] == [{"article": "68", "title": "Ara dinlenmesi", "text": "Onbeş dakika."}]
    assert "hukuki danışmanlık değildir" in body["disclaimer"]


def test_reason_is_not_exposed(client):
    assert "gizli gerekçe" not in client.post("/ask", json={"question": "Molalar kaç dakika?"}).text


@pytest.mark.parametrize("body", [{}, {"question": ""}, {"question": "a" * 501}])
def test_bad_questions_are_rejected(client, body):
    assert client.post("/ask", json=body).status_code == 422


def test_llm_error_becomes_503_without_details(client, monkeypatch):
    def broken(question, search, *args):
        raise LLMError("gizli ayrıntı")

    monkeypatch.setattr(api, "answer", broken)
    reply = client.post("/ask", json={"question": "Molalar kaç dakika?"})
    assert reply.status_code == 503
    assert "gizli" not in reply.text


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_503_is_documented(client):
    assert "503" in client.get("/openapi.json").json()["paths"]["/ask"]["post"]["responses"]


def test_page_and_its_files_are_served(client):
    assert "İş Kanunu'na sor" in client.get("/").text
    for path in ("/static/style.css", "/static/app.js"):
        assert client.get(path).status_code == 200


def test_all_articles_are_listed(client):
    articles = client.get("/articles").json()
    assert len(articles) == 120
    assert {"article", "title", "text", "our_title"} == set(articles[0])
    assert all(a["title"] or a["our_title"] for a in articles)  # arayüzde başlıksız madde kalmaz


def test_similar_articles(client):
    class FakeSearch:
        def similar(self, article_id):
            return ["67", "63"]

    api.app.state.search = FakeSearch()
    assert client.get("/articles/68/similar").json() == ["67", "63"]
    assert client.get("/articles/1475%2F14/similar").status_code == 200  # numarada eğik çizgi var
    assert client.get("/articles/999/similar").status_code == 404


def test_same_question_is_answered_from_cache_even_if_llm_is_down(client, monkeypatch):
    first = client.post("/ask", json={"question": "Molalar kaç dakika?"}).json()

    def broken(question, search, *args):
        raise LLMError("yoğun")

    monkeypatch.setattr(api, "answer", broken)
    second = client.post("/ask", json={"question": "molalar kaç dakika"}).json()
    assert (first["cached"], second["cached"]) == (False, True)
    assert second["answer"] == first["answer"]


def test_similar_question_is_only_suggested(client):
    ask = {"question": "Molalar kaç dakika?"}
    other = {"question": "Mola süresi ne kadar?"}
    assert client.post("/suggest", json=other).json() == []  # henüz hazır cevap yok
    client.post("/ask", json=ask)
    assert client.post("/suggest", json=other).json() == ["Molalar kaç dakika?"]
    assert client.post("/suggest", json=ask).json() == []  # aynı soru, öneriye gerek yok
    assert client.post("/ask", json=other).json()["cached"] is False  # kendiliğinden hazır cevap verilmez


def test_daily_limit_has_its_own_message(client, monkeypatch):
    def full(*args):
        raise DailyLimitError("doldu")

    monkeypatch.setattr(api, "answer", full)
    reply = client.post("/ask", json={"question": "Molalar kaç dakika?"})
    assert reply.status_code == 503
    assert "yarın" in reply.json()["detail"]
