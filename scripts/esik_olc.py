"""Cevabı olan ve olmayan soruların benzerlik puanlarını karşılaştırır.

Kullanım: python -m scripts.esik_olc
"""
import csv
from statistics import median

from app.search import DATA, Search, load_articles


def read(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def show(rows):
    for score, q, article in rows:
        print(f"  {score:.3f}  Madde {article:<10} {q['soru']}")


if __name__ == "__main__":
    search = Search(load_articles())
    groups = {"cevaplı": [], "alakasız": [], "tuzak": []}
    for q in read("cevapli.csv") + read("kidem.csv") + read("cevapsiz.csv"):
        top = search.find(q["soru"], top_k=1)[0]
        group = q["tip"] if q["tip"] in groups else "cevaplı"
        groups[group].append((top.score, q, top.id))

    print("\nEn yakın maddenin puanı")
    for name, rows in groups.items():
        scores = [r[0] for r in rows]
        print(f"  {name:9} {len(rows):3} soru   en düşük: {min(scores):.3f}   ortanca: {median(scores):.3f}   en yüksek: {max(scores):.3f}")

    print("\nCevabı olmayan sorular (puanı düşük olmalı)")
    show(sorted(groups["alakasız"] + groups["tuzak"], key=lambda r: -r[0]))
    print("\nCevabı olan ama en düşük puanlı 10 soru")
    show(sorted(groups["cevaplı"], key=lambda r: r[0])[:10])
