"""Sistemi dışarıya açan web servisi.

Çalıştırma: uvicorn app.api:app
Arayüz: http://localhost:8000  |  Deneme sayfası: http://localhost:8000/docs
"""
import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.answer import answer
from app.cache import AnswerCache
from app.config import REWRITE
from app.llm import DailyLimitError, LLMError, with_one_retry
from app.rewrite import rewrite
from app.search import DATA, Search, load_articles

STATIC = Path(__file__).parent / "static"
DISCLAIMER = "Bu cevap bilgi amaçlıdır, hukuki danışmanlık değildir. Kararınızdan önce bir uzmana danışın."


@asynccontextmanager
async def lifespan(app):
    search = Search(load_articles())  # yavaş; servis açılırken yalnızca bir kez yapılır
    app.state.search = search
    app.state.cache = AnswerCache(lambda text: search.encode([text])[0])
    yield


app = FastAPI(title="Turkish Legal RAG API", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class Question(BaseModel):
    """Gelen istek. Boş ya da çok uzun soruları FastAPI kendisi reddeder."""

    question: str = Field(min_length=3, max_length=500, examples=["Molalar kaç dakika?"])


class Source(BaseModel):
    article: str
    title: str
    text: str  # kullanıcı cevabı maddenin kendisiyle karşılaştırabilsin


class Article(Source):
    our_title: str = ""  # kanunda başlık yoksa bizim verdiğimiz; aramada kullanılmaz


class Reply(BaseModel):
    """Dönen cevap. Modelin gerekçesi (reason) bilerek yok, o yalnızca bizim için."""

    found: bool
    short_answer: str  # tek cümle; cevap bulunamadıysa boş
    answer: str
    sources: list[Source]
    cached: bool = False  # cevap önbellekten mi geldi?
    disclaimer: str = DISCLAIMER


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(STATIC / "index.html")


@app.get("/articles")
def articles() -> list[Article]:
    """Arayüzdeki fihrist için bütün maddeler."""
    ours = json.loads((DATA / "basliklar.json").read_text(encoding="utf-8"))
    return [Article(article=a["id"], title=a["title"], text=a["text"], our_title=ours.get(a["id"], "")) for a in load_articles()]


@app.get("/articles/{article_id:path}/similar")
def similar(article_id: str, request: Request) -> list[str]:
    """Bir maddeye anlamca en yakın maddelerin numaraları."""
    if article_id not in {a["id"] for a in load_articles()}:
        raise HTTPException(404, "Böyle bir madde yok.")
    return request.app.state.search.similar(article_id)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/suggest")
def suggest(body: Question, request: Request) -> list[str]:
    """Cevabı hazır olan benzer sorular. Dil modelini çağırmaz."""
    return request.app.state.cache.suggest(body.question)


@app.post("/ask", responses={503: {"description": "Dil modeli şu anda cevap veremiyor"}})
def ask(body: Question, request: Request) -> Reply:
    cache = request.app.state.cache
    result = cache.get(body.question)
    cached = result is not None
    if not cached:
        try:
            llm = with_one_retry()
            rewriter = (lambda question: rewrite(question, llm)) if REWRITE else None
            result = answer(body.question, request.app.state.search, llm, rewriter)
        except DailyLimitError as error:
            print("Dil modeli hatası:", error)
            raise HTTPException(503, "Bugünkü soru sınırı doldu, yarın yeniden deneyin. Maddeleri fihristten okuyabilirsiniz.")
        except LLMError as error:
            # Ayrıntı kullanıcıya gösterilmez, sunucu kaydına yazılır
            print("Dil modeli hatası:", error)
            raise HTTPException(503, "Şu anda cevap üretilemiyor, lütfen biraz sonra tekrar deneyin.")
        cache.put(body.question, result)
    articles = {r.id: r for r in result.results}
    sources = [Source(article=s, title=articles[s].title, text=articles[s].text) for s in result.sources]
    return Reply(found=result.found, short_answer=result.short, answer=result.text, sources=sources, cached=cached)
