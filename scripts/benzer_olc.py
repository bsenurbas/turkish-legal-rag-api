"""Cevabı aynı ve farklı olan soru çiftlerini benzerlikle ayırabilir miyiz? Dil modelini çağırmaz.

Kullanım: python -m scripts.benzer_olc
"""
from app.search import DATA, load_model
from scripts.olc import read


def separates(same, different):
    """Bir eşik iki grubu ayırıyor mu: bütün 'aynı' puanları bütün 'farklı' puanlarından yüksek mi?"""
    return min(same) > max(different)


if __name__ == "__main__":
    pairs = read(DATA / "benzer.csv")
    model = load_model()
    first, second = (model.encode([p[k] for p in pairs], normalize_embeddings=True) for k in ("soru1", "soru2"))
    scores = [float(a @ b) for a, b in zip(first, second)]

    print("\nBenzerliğe göre, en yüksekten başlayarak")
    for score, p in sorted(zip(scores, pairs), key=lambda x: -x[0]):
        print(f"  {score:.3f}  cevap {p['cevap']:6}  {p['soru1']}  |  {p['soru2']}")

    groups = {kind: [s for s, p in zip(scores, pairs) if p["cevap"] == kind] for kind in ("aynı", "farklı")}
    print()
    for kind, values in groups.items():
        print(f"  cevabı {kind:6} {len(values)} çift   en düşük {min(values):.3f}   ortalama {sum(values) / len(values):.3f}   en yüksek {max(values):.3f}")
    print("\nİki grubu ayıran bir eşik " + ("var." if separates(groups["aynı"], groups["farklı"]) else "yok."))
