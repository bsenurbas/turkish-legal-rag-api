"""Bütün soruları sisteme sorar, cevapları kaydeder ve özetler.

Kullanım:
    python -m scripts.olc v2             (cevaplar_v2.csv; yarıda kaldıysa kaldığı yerden devam eder)
    python -m scripts.olc yeni_v3 yeni   (yalnızca data/yeni.csv içindeki sorular)

Kod, talimat ya da model değişince yeni bir ad ver ki eski ve yeni sonuçlar karışmasın.
"""
import csv
import json
import sys
import time

from app.answer import answer
from app.config import MIN_SCORE, REWRITE
from app.llm import DailyLimitError, LLMError, ask_llm
from app.rewrite import rewrite
from app.search import DATA, Search, load_articles

OUT = DATA.parent / "reports/sonuclar"
TRANSLATIONS = OUT / "ceviriler.json"  # scripts/cevir.py yazar
FIELDS = ["id", "tip", "soru", "dogru_madde", "bulunan_maddeler", "puan", "esigi_gecti", "cevapladi", "kaynaklar", "kisa_cevap", "cevap", "gerekce"]
WAIT = 5  # ücretsiz katmanın dakikalık sınırına takılmamak için istekler arası saniye
MAX_FAILURES = 6  # hatalar başarılardan bu kadar fazla birikirse ölçüm durur


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_translations():
    return json.loads(TRANSLATIONS.read_text(encoding="utf-8")) if TRANSLATIONS.exists() else {}


def to_row(q, result):
    return {
        "id": q["id"], "tip": q["tip"], "soru": q["soru"], "dogru_madde": q.get("dogru_madde", ""),
        "bulunan_maddeler": "|".join(r.id for r in result.results), "puan": f"{result.score:.3f}",
        "esigi_gecti": int(result.score >= MIN_SCORE), "cevapladi": int(result.found),
        "kaynaklar": "|".join(result.sources), "kisa_cevap": result.short, "cevap": result.text, "gerekce": result.reason,
    }


class TooBusyError(LLMError):
    """Bu çalıştırmada çok fazla hata geldi; ısrar etmek servisi yorar ve kotayı harcar."""


failures = 0  # her başarısız istek 1 artırır, her başarılı istek 1 azaltır


def retry(action, waits=(30, 60, 120), limit=MAX_FAILURES):
    """Geçici hatalarda her seferinde daha uzun bekleyip yeniden dener (exponential backoff).

    Hatalar başarılardan fazla birikip sınıra ulaşırsa ölçüm durur (circuit breaker).
    """
    global failures
    for wait in (*waits, None):
        try:
            result = action()
            failures = max(0, failures - 1)
            return result
        except (DailyLimitError, TooBusyError):
            raise
        except LLMError as error:
            failures += 1
            if failures >= limit:
                raise TooBusyError(f"{error} Hatalar çok birikti. Yarım saat sonra yeniden dene.")
            if wait is None:
                raise
            print(f"  {error} {wait} saniye sonra yeniden denenecek. (hata {failures}/{limit})")
            time.sleep(wait)


def check_ready():
    """Uzun ölçüme başlamadan tek ve küçük bir istekle servisi yoklar."""
    schema = {"type": "object", "properties": {"cevap": {"type": "string"}}, "required": ["cevap"]}
    try:
        ask_llm("Tek kelimeyle cevap ver.", "Hazır mısın?", schema)
    except LLMError as error:
        sys.exit(f"Ölçüm başlamadı: {error}\nYalnızca 1 istek harcandı. Biraz sonra aynı komutu yeniden dene.")
    print("Gemini cevap veriyor, ölçüm başlıyor.")


def overlaps(expected, actual):
    """Doğru maddelerden en az biri listede var mı? Birden fazla doğru madde "32|34" gibi yazılır."""
    return bool(set(expected.split("|")) & set(actual.split("|")))


def summarize(rows):
    """Sayılabilen sonuçlar. CSV'den okunduğu için bütün değerler metindir."""
    answerable = [r for r in rows if r["dogru_madde"]]
    retrieved = [r for r in answerable if overlaps(r["dogru_madde"], r["bulunan_maddeler"])]
    answered = [r for r in answerable if r["cevapladi"] == "1"]
    correct = [r for r in answered if overlaps(r["dogru_madde"], r["kaynaklar"])]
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
    if len(sys.argv) < 2:
        sys.exit("Sürüm adı gerekli, örneğin: python -m scripts.olc v2")
    out = OUT / f"cevaplar_{sys.argv[1]}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in read(out)} if out.exists() else set()
    files = sys.argv[2:] or ["zorlama", "cevapsiz", "cevapli"]
    questions = [q for name in files for q in read(DATA / f"{name}.csv")]
    left = [q for q in questions if q["id"] not in done]
    print(f"{len(questions)} sorunun {len(left)} tanesi sorulacak.")

    if left:
        check_ready()
        search = Search(load_articles())
        translations = load_translations()

        def saved_rewrite(question):
            """Kayıtlı çeviri varsa onu kullanır, yoksa ister ve geçici hatada bekler."""
            return translations[question] if question in translations else retry(lambda: rewrite(question))

        rewriter = saved_rewrite if REWRITE else None
        with open(out, "a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, FIELDS)
            if not done:
                writer.writeheader()
            for n, q in enumerate(left, start=1):
                try:
                    row = to_row(q, retry(lambda: answer(q["soru"], search, rewriter=rewriter)))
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
    print("\nKENDİN OKU VE KARAR VER")
    for r in rows:
        if r["tip"] == "zorlama" or sys.argv[2:]:
            print(f"\n{r['id']} (puan {r['puan']}): {r['soru']}\n  -> {r.get('kisa_cevap', '')}\n     {r['cevap']}\n  kaynak: {r['kaynaklar'] or '-'}")


if __name__ == "__main__":
    main()
