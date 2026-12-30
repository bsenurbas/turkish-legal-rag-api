"""Doğru madde aramada kaçıncı sırada geliyor? Kayıtlı çevirileri kullanır, dil modelini çağırmaz.

Kullanım: python -m scripts.arama_olc      (önce: python -m scripts.cevir)
"""
import sys

from app.search import DATA, Search, load_articles, load_model
from scripts.olc import load_translations, read


def ranks_of(question, search, extra):
    """Doğru maddelerin her birinin sırası: {"32": 26, "34": 1}"""
    ids = [r.id for r in search.find(question["soru"], top_k=len(search.articles), extra=extra)]
    return {m: ids.index(m) + 1 if m in ids else 999 for m in question["dogru_madde"].split("|")}  # 999: veride yok


if __name__ == "__main__":
    translations = load_translations()
    groups = {
        "Çalıştığımız sorular": read(DATA / "cevapli.csv"),
        "Yeni sorular": [q for q in read(DATA / "yeni.csv") if q["dogru_madde"]],
        "Kıdem soruları": read(DATA / "kidem.csv"),
    }
    missing = [q["soru"] for questions in groups.values() for q in questions if q["soru"] not in translations]
    if missing:
        sys.exit(f"{len(missing)} sorunun çevirisi yok. Önce: python -m scripts.cevir")

    articles, model = load_articles(), load_model()
    before = Search([a for a in articles if a["id"] != "1475/14"], model, split=False)
    after, parts = Search(articles, model, split=False), Search(articles, model, split=True)
    modes = {
        "tek kanun": lambda q: ranks_of(q, before, translations[q["soru"]]),
        "iki kanun": lambda q: ranks_of(q, after, translations[q["soru"]]),
        "iki+parça": lambda q: ranks_of(q, parts, translations[q["soru"]]),
    }
    for title, questions in groups.items():
        ranks = {name: [mode(q) for q in questions] for name, mode in modes.items()}
        print(f"\n{title} ({len(questions)} soru): en az bir doğru madde ilk k içinde")
        print(" " * 9 + "".join(f"{name:>14}" for name in ranks))
        for k in (1, 3, 5, 10, 15):
            print(f"  ilk {k:2} " + "".join(f"{sum(min(r.values()) <= k for r in rs):>14}" for rs in ranks.values()))

        print("\n  Maddelerin sırası (yeni sorular ve 5'ten sonra kalanlar)")
        for n, q in enumerate(questions):
            row = {name: rs[n] for name, rs in ranks.items()}
            if len(questions) < 10 or max(min(r.values()) for r in row.values()) > 5:
                print(f"  {q['id']:4}{q['soru']}\n       çeviri: {' | '.join(translations[q['soru']])}")
                for name, r in row.items():
                    print(f"       {name:13} " + "  ".join(f"Madde {m}: {place}" for m, place in r.items()))
