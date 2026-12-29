"""İki sürümün sonuçlarını karşılaştırır.

Kullanım: python -m scripts.karsilastir v1 v2
"""
import sys

from scripts.olc import OUT, overlaps, read, summarize


def outcome(row):
    if row["cevapladi"] == "0":
        return "bulamadım"
    if not row["dogru_madde"]:
        return "cevapladı"
    return "doğru kaynak" if overlaps(row["dogru_madde"], row["kaynaklar"]) else "yanlış kaynak"


def changes(old, new):
    """Sonucu değişen sorular."""
    before = {r["id"]: outcome(r) for r in old}
    return [(r, before[r["id"]], outcome(r)) for r in new if r["id"] in before and before[r["id"]] != outcome(r)]


if __name__ == "__main__":
    a, b = sys.argv[1:3]
    old, new = read(OUT / f"cevaplar_{a}.csv"), read(OUT / f"cevaplar_{b}.csv")
    print(f"{'':42} {a:>5} {b:>5}")
    for (label, x), y in zip(summarize(old).items(), summarize(new).values()):
        print(f"{label:42} {x:>5} {y:>5}")
    print("\nSonucu değişen sorular")
    for r, before, after in changes(old, new):
        print(f"  {r['id']:4} {before} -> {after}   {r['soru']}")
    print("\nYeni sürümde 'bulamadım' denen, cevabı olan sorular")
    for r in new:
        if r["dogru_madde"] and r["cevapladi"] == "0":
            print(f"  {r['id']:4} {r['soru']}\n       gerekçe: {r['gerekce']}")
