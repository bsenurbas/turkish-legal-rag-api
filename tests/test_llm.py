import httpx
import pytest

from app import llm
from app.llm import BusyError, DailyLimitError, LLMError, ask_llm, read_json


def fake_post(status, body):
    return lambda *args, **kwargs: httpx.Response(status, json=body)


def test_reads_json_and_skips_thoughts():
    parts = [{"text": "düşünüyorum", "thought": True}, {"text": '{"bulundu": true}'}]
    assert read_json({"candidates": [{"content": {"parts": parts}}]}) == {"bulundu": True}


def test_empty_reply_is_an_error():
    with pytest.raises(LLMError):
        read_json({"candidates": []})


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(LLMError, match="GEMINI_API_KEY"):
        ask_llm("", "", {})


def test_rate_limit_message(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "sahte")
    monkeypatch.setattr(llm.httpx, "post", fake_post(429, {}))
    with pytest.raises(LLMError, match="sınırına"):
        ask_llm("", "", {})


def test_schema_is_sent_and_reply_is_read(monkeypatch):
    sent = {}

    def post(url, headers, json, timeout):
        sent.update(json["generationConfig"])
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": '{"cevap": "ok"}'}]}}]})

    monkeypatch.setenv("GEMINI_API_KEY", "sahte")
    monkeypatch.setattr(llm.httpx, "post", post)
    assert ask_llm("", "", {"type": "object"}) == {"cevap": "ok"}
    assert sent == {"responseMimeType": "application/json", "responseJsonSchema": {"type": "object"}}


def test_daily_limit_is_a_separate_error(monkeypatch):
    body = {"error": {"details": [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]}]}}
    monkeypatch.setenv("GEMINI_API_KEY", "sahte")
    monkeypatch.setattr(llm.httpx, "post", fake_post(429, body))
    with pytest.raises(DailyLimitError, match="Günlük"):
        ask_llm("", "", {})


def test_thinking_level_is_sent_only_when_set(monkeypatch):
    sent = []

    def fake_post(url, headers, json, timeout):
        sent.append(json["generationConfig"])
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "{}"}]}}]})

    monkeypatch.setenv("GEMINI_API_KEY", "sahte")
    monkeypatch.setattr(llm.httpx, "post", fake_post)
    for level in ("", "medium"):
        monkeypatch.setattr(llm, "LLM_THINKING", level)
        llm.ask_llm("s", "u", {})
    assert "thinkingConfig" not in sent[0]
    assert sent[1]["thinkingConfig"] == {"thinkingLevel": "medium"}


def busy_then(*replies):
    left = list(replies)

    def fake(*args):
        reply = left.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    return fake


def test_busy_service_is_tried_once_more(monkeypatch):
    waited = []
    monkeypatch.setattr(llm.time, "sleep", waited.append)
    call = llm.with_one_retry(busy_then(BusyError("yoğun"), "cevap"), wait=5)
    assert call("s", "u", {}) == "cevap"
    assert waited == [5]


def test_one_question_waits_only_once(monkeypatch):
    waited = []
    monkeypatch.setattr(llm.time, "sleep", waited.append)
    call = llm.with_one_retry(busy_then(BusyError("1"), "çeviri", BusyError("2")), wait=5)
    assert call() == "çeviri"
    with pytest.raises(BusyError):
        call()
    assert waited == [5]


def test_other_errors_are_not_retried(monkeypatch):
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: pytest.fail("beklememeliydi"))
    with pytest.raises(DailyLimitError):
        llm.with_one_retry(busy_then(DailyLimitError("doldu")))()
