"""Bütün soruları kanun diline çevirip kaydeder. Yarıda kaldıysa kaldığı yerden devam eder.

Kullanım: python -m scripts.cevir
"""
import json
import time

from app.llm import LLMError
from app.rewrite import rewrite
from app.search import DATA
from scripts.olc import TRANSLATIONS, WAIT, load_translations, read, retry


if __name__ == "__main__":
    done = load_translations()
    questions = [q["soru"] for name in ("yeni", "cevapli", "cevapsiz", "zorlama", "kidem") for q in read(DATA / f"{name}.csv")]
    left = [q for q in questions if q not in done]
    print(f"{len(questions)} sorunun {len(left)} tanesi çevrilecek.")
    for n, question in enumerate(left, start=1):
        try:
            done[question] = retry(lambda: rewrite(question))
        except LLMError as error:
            print(f"\nDurdu: {error}\nAynı komut kaldığı yerden devam eder.")
            break
        TRANSLATIONS.write_text(json.dumps(done, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{n}/{len(left)}  {question}\n         -> {' | '.join(done[question]) or '(boş)'}")
        time.sleep(WAIT)
