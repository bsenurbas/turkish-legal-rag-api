from app.llm import LLMError
from scripts import olc
from scripts.karsilastir import changes
from scripts.olc import ask, overlaps, summarize


def row(**values):
    base = {"tip": "A", "dogru_madde": "68", "bulunan_maddeler": "68|76", "cevapladi": "1", "kaynaklar": "68"}
    return {**base, **values}


def test_summary_counts():
    rows = [
        row(),
        row(kaynaklar="76"),  # cevap verdi ama yanlış kaynak
        row(cevapladi="0", kaynaklar=""),  # doğru madde vardı, yine de bulamadım dedi
        row(bulunan_maddeler="1|6", cevapladi="0", kaynaklar=""),  # arama kaçırdı; "6", "68" ile karışmamalı
        row(tip="tuzak", dogru_madde="", cevapladi="0", kaynaklar=""),
        row(tip="alakasız", dogru_madde="", cevapladi="1"),
    ]
    assert list(summarize(rows).values()) == [4, 3, 2, 1, 2, 1]


def test_ask_waits_longer_each_time(monkeypatch):
    waited, replies = [], [LLMError("yoğun"), LLMError("yoğun"), "cevap"]

    def fake_answer(question, search):
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(olc, "answer", fake_answer)
    monkeypatch.setattr(olc.time, "sleep", waited.append)
    assert ask("soru", None) == "cevap"
    assert waited == [15, 30]


def test_changes_between_versions():
    old = [{**row(cevapladi="0", kaynaklar=""), "id": "7"}, {**row(), "id": "8"}]
    new = [{**row(), "id": "7"}, {**row(), "id": "8"}]
    assert [(r["id"], x, y) for r, x, y in changes(old, new)] == [("7", "bulamadım", "doğru kaynak")]


def test_any_of_several_correct_articles_counts():
    assert overlaps("32|34", "34|5")
    assert not overlaps("32|34", "3|4")
    assert not overlaps("32", "")
