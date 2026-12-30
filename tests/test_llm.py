import httpx
import pytest

from app import llm
from app.llm import DailyLimitError, LLMError, ask_llm, read_json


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
