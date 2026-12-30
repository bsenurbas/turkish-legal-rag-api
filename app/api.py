"""Sistemi dışarıya açan web servisi.

Çalıştırma: uvicorn app.api:app
Deneme sayfası: http://localhost:8000/docs
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.answer import answer
from app.llm import LLMError
from app.search import Search, load_articles

DISCLAIMER = "Bu cevap bilgi amaçlıdır, hukuki danışmanlık değildir. Kararınızdan önce bir uzmana danışın."


@asynccontextmanager
async def lifespan(app):
    app.state.search = Search(load_articles())  # yavaş; servis açılırken yalnızca bir kez yapılır
    yield


app = FastAPI(title="Turkish Legal RAG API", lifespan=lifespan)


class Question(BaseModel):
    """Gelen istek. Boş ya da çok uzun soruları FastAPI kendisi reddeder."""

    question: str = Field(min_length=3, max_length=500, examples=["Molalar kaç dakika?"])


class Source(BaseModel):
    article: str
    title: str
    text: str  # kullanıcı cevabı maddenin kendisiyle karşılaştırabilsin


class Reply(BaseModel):
    """Dönen cevap. Modelin gerekçesi (reason) bilerek yok, o yalnızca bizim için."""

    found: bool
    answer: str
    sources: list[Source]
    disclaimer: str = DISCLAIMER


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", responses={503: {"description": "Dil modeli şu anda cevap veremiyor"}})
def ask(body: Question, request: Request) -> Reply:
    try:
        result = answer(body.question, request.app.state.search)
    except LLMError as error:
        # Ayrıntı kullanıcıya gösterilmez, sunucu kaydına yazılır
        print("Dil modeli hatası:", error)
        raise HTTPException(503, "Şu anda cevap üretilemiyor, lütfen biraz sonra tekrar deneyin.")
    articles = {r.id: r for r in result.results}
    sources = [Source(article=s, title=articles[s].title, text=articles[s].text) for s in result.sources]
    return Reply(found=result.found, answer=result.text, sources=sources)
