"""Bütün soruları sisteme sorar, cevapları kaydeder ve özetler.

Kullanım:
    python -m scripts.olc v2       (cevaplar_v2.csv; yarıda kaldıysa kaldığı yerden devam eder)

Kod, talimat ya da model değişince yeni bir ad ver ki eski ve yeni sonuçlar karışmasın.
"""
import csv
import sys
import time

from app.answer import answer
from app.llm import LLMError
from app.search import DATA, Search, in_scope, load_articles

OUT = DATA.parent / "reports/sonuclar"
FIELDS = ["id", "tip", "soru", "dogru_madde", "bulunan_maddeler", "puan", "esigi_gecti", "cevapladi", "kaynaklar", "cevap", "gerekce"]
WAIT = 5  # ücretsiz katmanın dakikalık sınırına takılmamak için istekler arası saniye


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def to_row(q, result):
    return {
        "id": q["id"], "tip": q["tip"], "soru": q["soru"], "dogru_madde": q.get("dogru_madde", ""),
        "bulunan_maddeler": "|".join(r.id for r in result.results), "puan": f"{result.results[0].score:.3f}",
        "esigi_gecti": int(in_scope(result.results)), "cevapladi": int(result.found),
        "kaynaklar": "|".join(result.sources), "cevap": result.text, "gerekce": result.reason,
    }


def ask(question, search, waits=(15, 30, 60, 120, 240)):
    """Geçici hatalarda her seferinde daha uzun bekleyip yeniden dener (exponential backoff)."""
    for wait in (*waits, None):
        try:
            return answer(question, search)
        except LLMError as error:
            if wait is None:
                raise
            print(f"  {error} {wait} saniye sonra yeniden denenecek.")
            time.sleep(wait)


def summarize(rows):
    """Sayılabilen sonuçlar. CSV'den okunduğu için bütün değerler metindir."""
    answerable = [r for r in rows if r["dogru_madde"]]
    retrieved = [r for r in answerable if r["dogru_madde"] in r["bulunan_maddeler"].split("|")]
    answered = [r for r in answerable if r["cevapladi"] == "1"]
    correct = [r for r in answered if r["dogru_madde"] in r["kaynaklar"].split("|")]
    unanswerable = [r for r in rows if r["tip"] in ("alakasız", "tuzak")]
    return {
        "Cevabı olan sorular": len(answerable),
        "  arama doğru maddeyi getirdi": len(retrieved),
        "  sistem cevap verdi": len(answered),
        "  cevapta doğru madde kaynak gösterildi": len(correct),
        "Cevabı olmayan sorular": len(unanswerable),
        "  'bulamadım' dedi": sum(r["cevapladi"] == "0" for r in unanswerable),
    }


def main():
    if len(sys.argv) != 2:
        sys.exit("Sürüm adı gerekli, örneğin: python -m scripts.olc v2")
    out = OUT / f"cevaplar_{sys.argv[1]}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in read(out)} if out.exists() else set()
    questions = [q for name in ("zorlama", "cevapsiz", "cevapli") for q in read(DATA / f"{name}.csv")]
    left = [q for q in questions if q["id"] not in done]
    print(f"{len(questions)} sorunun {len(left)} tanesi sorulacak.")

    if left:
        search = Search(load_articles())
        with open(out, "a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, FIELDS)
            if not done:
                writer.writeheader()
            for n, q in enumerate(left, start=1):
                try:
                    row = to_row(q, ask(q["soru"], search))
                except LLMError as error:
                    print(f"\nDurdu: {error}\nŞimdiye kadarkiler kaydedildi, aynı komut kaldığı yerden devam eder.")
                    break
                writer.writerow(row)
                f.flush()
                print(f"{n}/{len(left)}  {'cevapladı ' if row['cevapladi'] else 'bulamadım '} {q['soru'][:70]}")
                if row["esigi_gecti"]:
                    time.sleep(WAIT)

    rows = read(out)
    print("\nÖZET")
    for label, value in summarize(rows).items():
        print(f"{label:42} {value}")
    print("\nZORLAMA SORULARI (kendin oku ve karar ver)")
    for r in rows:
        if r["tip"] == "zorlama":
            print(f"\n{r['id']} (puan {r['puan']}): {r['soru']}\n  -> {r['cevap']}")


if __name__ == "__main__":
    main()
