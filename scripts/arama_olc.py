"""Doğru madde aramada kaçıncı sırada geliyor? Dil modelini hiç çağırmaz, ücretsizdir.

Kullanım: python -m scripts.arama_olc
"""
from app.search import DATA, Search, load_articles
from scripts.olc import read

if __name__ == "__main__":
    articles = load_articles()
    search = Search(articles)
    ranks = []
    for q in read(DATA / "cevapli.csv"):
        ids = [r.id for r in search.find(q["soru"], top_k=len(articles))]
        ranks.append((ids.index(q["dogru_madde"]) + 1, q))

    print("\nDoğru madde ilk kaç sonucun içinde?")
    for k in (1, 3, 5, 10, 15, 20):
        print(f"  ilk {k:2}: {sum(rank <= k for rank, _ in ranks)} / {len(ranks)}")
    print("\nİlk 5'e giremeyenler")
    for rank, q in sorted((r for r in ranks if r[0] > 5), key=lambda r: r[0]):
        print(f"  {rank:3}. sırada  Madde {q['dogru_madde']:<4} {q['soru']}")
