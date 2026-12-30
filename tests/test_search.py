import numpy as np

from app.config import MIN_SCORE
from app.search import Result, Search, in_scope

ARTICLES = [
    {"id": "46", "title": "Hafta tatili", "text": "Kesintisiz yirmidört saat dinlenme verilir."},
    {"id": "68", "title": "Ara dinlenmesi", "text": "Onbeş dakika mola verilir."},
]


class FakeModel:
    """Gerçek modeli indirmeden denemek için: 'mola' geçen metinler aynı yöne bakar."""

    def encode(self, texts, normalize_embeddings, batch_size):
        return np.array([[1.0, 0.0] if "mola" in t.lower() else [0.0, 1.0] for t in texts])


def test_closest_article_comes_first_with_score():
    results = Search(ARTICLES, FakeModel()).find("Molalar kaç dakika?")
    assert [r.id for r in results] == ["68", "46"]
    assert (results[0].score, results[1].score) == (1.0, 0.0)


def test_top_k_limits_results():
    assert len(Search(ARTICLES, FakeModel()).find("Molalar kaç dakika?", top_k=1)) == 1


def test_in_scope_uses_threshold():
    assert in_scope([Result("68", "", "", MIN_SCORE)])
    assert not in_scope([Result("68", "", "", MIN_SCORE - 0.01)])
    assert not in_scope([])


def test_extra_queries_change_order_but_not_scores():
    search = Search(ARTICLES, FakeModel())
    results = search.find("Hafta tatili", extra=["mola", "mola süresi"])
    assert [r.id for r in results] == ["68", "46"]
    assert results[0].score == 0.0  # puan yine asıl sorunun puanı


def test_similar_ranks_other_articles():
    articles = [*ARTICLES, {"id": "69", "title": "Gece", "text": "Gece çalışmasında mola verilir."}]
    assert Search(articles, FakeModel()).similar("68") == ["69", "46"]  # kendisi listede yok
