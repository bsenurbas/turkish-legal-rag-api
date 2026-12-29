"""Doğru madde aramada kaçıncı sırada geliyor? Dil modelini hiç çağırmaz, ücretsizdir.

Maddeleri bütün hâlde ve parçalara bölerek aramayı yan yana karşılaştırır.

Kullanım: python -m scripts.arama_olc
"""
from app.search import DATA, Search, load_articles, load_model
from scripts.olc import read

MODES = {"bütün": False, "parça": True}


def rank_of(question, search):
    """Doğru maddelerden en üstte olanın sırası."""
    ids = [r.id for r in search.find(question["soru"], top_k=len(search.articles))]
    return min(ids.index(m) + 1 for m in question["dogru_madde"].split("|"))


def rank_of_each(question, search):
    """Doğru maddelerin her birinin sırası, örneğin "32: 14, 34: 1"."""
    ids = [r.id for r in search.find(question["soru"], top_k=len(search.articles))]
    return ", ".join(f"{m}: {ids.index(m) + 1}" for m in question["dogru_madde"].split("|"))


def table(title, questions, searches):
    ranks = {name: [rank_of(q, s) for q in questions] for name, s in searches.items()}
    print(f"\n{title} ({len(questions)} soru)")
    print(" " * 10 + "".join(f"{name:>8}" for name in ranks))
    for k in (1, 3, 5, 10, 15, 20):
        print(f"  ilk {k:2}  " + "".join(f"{sum(r <= k for r in rs):>8}" for rs in ranks.values()))
    return ranks


if __name__ == "__main__":
    articles, model = load_articles(), load_model()
    searches = {name: Search(articles, model, split) for name, split in MODES.items()}
    old = read(DATA / "cevapli.csv")
    new = [q for q in read(DATA / "yeni.csv") if q["dogru_madde"]]

    for title, questions in (("Çalıştığımız sorular", old), ("Yeni sorular", new)):
        ranks = table(title, questions, searches)
        print("  Sırası 5'ten büyük olanlar ve yeni sorular:")
        for q, whole, part in zip(questions, ranks["bütün"], ranks["parça"]):
            if questions is new or max(whole, part) > 5:
                print(f"    {q['id']:4} bütün: {whole:3}  parça: {part:3}   {q['soru']}")

    print("\nYeni sorularda her doğru maddenin sırası")
    for q in new:
        print(f"  {q['id']}  " + "   ".join(f"{name} -> {rank_of_each(q, s)}" for name, s in searches.items()))

    print("\nEn yakın maddenin puanı (eşik ayarı için)")
    groups = {"cevaplı": old + new, "cevapsız": [q for f in ("cevapsiz", "yeni") for q in read(DATA / f"{f}.csv") if not q.get("dogru_madde")]}
    for name, questions in groups.items():
        for mode, search in searches.items():
            scores = sorted(search.find(q["soru"], top_k=1)[0].score for q in questions)
            print(f"  {name:9} {mode:6} en düşük: {scores[0]:.3f}  ortanca: {scores[len(scores) // 2]:.3f}  en yüksek: {scores[-1]:.3f}")
