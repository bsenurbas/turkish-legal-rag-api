"""Soruya anlamca en yakın kanun maddelerini bulur."""
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from app.chunks import split_text
from app.config import MIN_SCORE, SPLIT_ARTICLES, TOP_K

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
    def __init__(self, articles, model=None, split=SPLIT_ARTICLES):
        self.articles = articles
        self.model = model or load_model()
        texts, self.owners = [], []  # owners[n]: n numaralı metin hangi maddeye ait
        for i, a in enumerate(articles):
            parts = split_text(a["text"]) if split else [a["text"]]
            texts += [f"{a['title']} {part}" for part in parts]  # başlık her parçaya bağlam verir
            self.owners += [i] * len(parts)
        self.vectors = self.encode(texts)

    def encode(self, texts):
        return self.model.encode(texts, normalize_embeddings=True, batch_size=4)

    def article_scores(self, query):
        """Her maddenin soruya benzerliği; bölünmüş maddede en yakın parçanınki."""
        best = {}
        for owner, score in zip(self.owners, self.vectors @ self.encode([query])[0]):
            best[owner] = max(float(score), best.get(owner, -1.0))
        return best

    def find(self, question, top_k=TOP_K, extra=()):
        """En yakın top_k maddeyi döndürür. extra: sorunun kanun dilindeki çevirileri.

        Çeviri varsa her aramanın sıralaması birleştirilir (Reciprocal Rank Fusion).
        Sonuçtaki score her zaman asıl sorunun benzerlik puanıdır.
        """
        own = self.article_scores(question)
        points = defaultdict(float)
        for scores in [own, *(self.article_scores(q) for q in extra)]:
            for place, i in enumerate(sorted(scores, key=lambda i: -scores[i]), start=1):
                points[i] += 1 / (60 + place)
        ranked = sorted(points, key=lambda i: (-points[i], -own[i]))[:top_k]
        return [
            Result(self.articles[i]["id"], self.articles[i]["title"], self.articles[i]["text"], own[i]) for i in ranked
        ]

    def similar(self, article_id, count=6):
        """Bir maddeye anlamca en yakın diğer maddelerin numaraları. Vektörler hazır, model yeniden çalışmaz."""
        own = next(i for i, a in enumerate(self.articles) if a["id"] == article_id)
        best = {}
        for n in (n for n, owner in enumerate(self.owners) if owner == own):
            for owner, score in zip(self.owners, self.vectors @ self.vectors[n]):
                best[owner] = max(float(score), best.get(owner, -1.0))
        del best[own]
        return [self.articles[i]["id"] for i in sorted(best, key=lambda i: -best[i])[:count]]


def in_scope(results):
    """En yakın madde soruya yeterince benziyor mu?"""
    return bool(results) and results[0].score >= MIN_SCORE
