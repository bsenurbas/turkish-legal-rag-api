"""Aynı soruyu birkaç kez sorar: sistem her seferinde aynı kararı veriyor mu?

Yarıda kalırsa aynı komut kaldığı yerden devam eder.

Kullanım: python -m scripts.tekrar <ad> <kaç kez> <soru numaraları>
Örnek:    python -m scripts.tekrar v7 5 K1 K2
"""
import csv
import sys
import time
from collections import Counter

from app.answer import answer
from app.llm import LLMError
from app.search import DATA, Search, load_articles
from scripts.olc import FIELDS, OUT, WAIT, check_ready, load_translations, read, retry, to_row


def load_questions():
    """data klasöründeki numaralı bütün sorular. benzer.csv gibi numarasız dosyalar atlanır."""
    rows = [q for path in sorted(DATA.glob("*.csv")) for q in read(path)]
    return {q["id"]: q for q in rows if "id" in q}


if __name__ == "__main__":
    name, times, wanted = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    questions = load_questions()
    out = OUT / f"tekrar_{name}.csv"
    done = Counter(r["id"] for r in read(out)) if out.exists() else Counter()
    if any(done[i] < times for i in wanted):
        check_ready()
    search, translations = Search(load_articles()), load_translations()
    with open(out, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, FIELDS)
        if not done:
            writer.writeheader()
        for q in (questions[i] for i in wanted):
            print(f"\n{q['id']}: {q['soru']}" + (f"  ({done[q['id']]} tanesi önceden kayıtlı)" if done[q["id"]] else ""))
            for n in range(done[q["id"]] + 1, times + 1):
                try:
                    result = retry(lambda: answer(q["soru"], search, rewriter=translations.__getitem__))
                except LLMError as error:
                    sys.exit(f"\nDurdu: {error}\nŞimdiye kadarkiler kaydedildi, aynı komut kaldığı yerden devam eder.")
                writer.writerow(to_row(q, result))
                f.flush()
                print(f"  {n}. {result.short or 'bulamadım'}")
                time.sleep(WAIT)

    print("\nÖZET: kaç denemede cevap verdi?")
    rows = read(out)
    for i in wanted:
        answers = [r["cevapladi"] == "1" for r in rows if r["id"] == i]
        print(f"  {i:4} {sum(answers)} / {len(answers)}")
