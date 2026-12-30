import pytest

from app.llm import DailyLimitError, LLMError
from scripts import olc
from scripts.karsilastir import changes
from scripts.olc import overlaps, retry, summarize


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


@pytest.fixture(autouse=True)
def fresh_counter(monkeypatch):
    monkeypatch.setattr(olc, "failures", 0)


def test_retry_waits_longer_each_time(monkeypatch):
    waited, replies = [], [LLMError("yoğun"), LLMError("yoğun"), "cevap"]

    def action():
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(olc.time, "sleep", waited.append)
    assert retry(action) == "cevap"
    assert waited == [30, 60]


def test_changes_between_versions():
    old = [{**row(cevapladi="0", kaynaklar=""), "id": "7"}, {**row(), "id": "8"}]
    new = [{**row(), "id": "7"}, {**row(), "id": "8"}]
    assert [(r["id"], x, y) for r, x, y in changes(old, new)] == [("7", "bulamadım", "doğru kaynak")]


def test_any_of_several_correct_articles_counts():
    assert overlaps("32|34", "34|5")
    assert not overlaps("32|34", "3|4")
    assert not overlaps("32", "")


def test_daily_limit_is_not_retried(monkeypatch):
    def action():
        raise DailyLimitError("doldu")

    monkeypatch.setattr(olc.time, "sleep", lambda seconds: pytest.fail("beklememeliydi"))
    with pytest.raises(DailyLimitError):
        retry(action)


def test_too_many_failures_stop_the_run(monkeypatch):
    calls = []

    def busy():
        calls.append(1)
        raise LLMError("yoğun")

    monkeypatch.setattr(olc.time, "sleep", lambda seconds: None)
    with pytest.raises(LLMError):
        retry(busy, limit=6)  # 4 deneme
    with pytest.raises(olc.TooBusyError):
        retry(busy, limit=6)  # 2 denemeden sonra durur
    assert len(calls) == 6


def test_success_lowers_the_failure_count(monkeypatch):
    monkeypatch.setattr(olc, "failures", 3)
    retry(lambda: "cevap")
    assert olc.failures == 2


def test_run_does_not_start_when_service_is_busy(monkeypatch):
    def busy(*args):
        raise LLMError("yoğun")

    monkeypatch.setattr(olc, "ask_llm", busy)
    with pytest.raises(SystemExit):
        olc.check_ready()
