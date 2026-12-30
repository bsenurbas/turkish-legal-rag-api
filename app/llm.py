"""Gemini API ile konuşur. Anahtar koda yazılmaz, .env dosyasından okunur."""
import json
import os

import httpx
from dotenv import load_dotenv

from app.config import LLM_MODEL, LLM_THINKING, LLM_URL

load_dotenv()


class LLMError(Exception):
    """Dil modelinden cevap alınamadı."""


class DailyLimitError(LLMError):
    """Günlük kota doldu; beklemek işe yaramaz, yarını beklemek gerekir."""


def ask_llm(system, user, schema):
    """Modelden, verilen şemaya uyan bir JSON cevabı ister."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise LLMError("GEMINI_API_KEY bulunamadı. Proje klasöründe .env dosyası olmalı.")

    # structured output: cevap yalnızca bu şemaya uyan bir JSON olabilir
    config = {"responseMimeType": "application/json", "responseJsonSchema": schema}
    if LLM_THINKING:
        config["thinkingConfig"] = {"thinkingLevel": LLM_THINKING}

    try:
        response = httpx.post(
            LLM_URL,
            headers={"x-goog-api-key": key},
            json={
                "systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": user}]}],
                "generationConfig": config,
            },
            timeout=120,
        )
    except httpx.HTTPError as error:
        raise LLMError(f"Gemini'ye ulaşılamadı: {type(error).__name__}") from error

    if response.status_code == 429 and "PerDay" in response.text:
        raise DailyLimitError(f"Günlük ücretsiz kota doldu ({LLM_MODEL}). Pasifik saatiyle gece yarısı yenilenir.")
    if response.status_code == 429:
        raise LLMError(f"Kullanım sınırına takıldık ({LLM_MODEL}). Biraz bekle ya da modeli değiştir.")
    if response.status_code == 503:
        raise LLMError("Gemini şu an çok yoğun (503).")
    if response.status_code != 200:
        raise LLMError(f"Gemini hata verdi ({response.status_code}): {response.text[:500]}")
    return read_json(response.json())


def read_json(body):
    """Cevabın içindeki JSON metnini bulup çözer."""
    try:
        parts = body["candidates"][0]["content"]["parts"]
        return json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))
    except (KeyError, IndexError, json.JSONDecodeError) as error:
        raise LLMError("Gemini beklenen biçimde cevap vermedi.") from error
