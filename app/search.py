"""Soruya anlamca en yakın kanun maddelerini bulur."""
import json
from dataclasses import dataclass
from pathlib import Path

from app.config import MIN_SCORE, TOP_K

DATA = Path(__file__).parents[1] / "data"
MODEL_NAME = "BAAI/bge-m3"  # turkish-legal-search-benchmark projesinde toplamda en iyi sonucu veren model


@dataclass
class Result:
    id: str
    title: str
    text: str
    score: float  # soruyla benzerlik; 1'e yaklaştıkça daha yakın


def load_articles():
    return json.loads((DATA / "maddeler.json").read_text(encoding="utf-8"))


def load_model():
    # Yükleme yavaş olduğu için yalnızca gerektiğinde içe aktarılıyor
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME, device="cpu")


class Search:
    def __init__(self, articles, model=None):
        self.articles = articles
        self.model = model or load_model()
        self.vectors = self.encode([f"{a['title']} {a['text']}" for a in articles])

    def encode(self, texts):
        return self.model.encode(texts, normalize_embeddings=True, batch_size=4)

    def find(self, question, top_k=TOP_K):
        """En yakın top_k maddeyi puanlarıyla birlikte döndürür."""
        scores = self.vectors @ self.encode([question])[0]
        best = sorted(range(len(scores)), key=lambda i: -scores[i])[:top_k]
        return [
            Result(self.articles[i]["id"], self.articles[i]["title"], self.articles[i]["text"], float(scores[i]))
            for i in best
        ]


def in_scope(results):
    """En yakın madde soruya yeterince benziyor mu?"""
    return bool(results) and results[0].score >= MIN_SCORE
