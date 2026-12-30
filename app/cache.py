"""Verilen cevapları bellekte saklar; aynı soru yeniden gelince dil modeline gidilmez.

Diske yazılmaz: sorular kişisel bilgi içerebilir. Servis yeniden başlayınca önbellek boşalır, böylece
talimat, model ya da kanun metni değişince eski cevaplar da kalmaz.

Anlamca benzeyen soruya kendiliğinden cevap verilmez, yalnızca öneri yapılır (reports/10_onbellek.md).
"""
import csv
import re
from collections import OrderedDict
from threading import Lock

from app.config import MAX_SUGGESTIONS, MIN_SUGGESTION
from app.search import DATA


def normalize(question):
    """Büyük-küçük harf, noktalama ve boşluk farkı soruyu değiştirmez."""
    text = question.replace("I", "ı").replace("İ", "i").lower()  # Python'un lower() işlevi Türkçe I'yı bilmez
    return " ".join(re.findall(r"\w+", text))


def known_questions():
    """Öneri olarak gösterilebilecek sorular: bizim yazdıklarımız. Kullanıcıların soruları başkasına gösterilmez."""
    files = [DATA / "cevapli.csv", DATA / "kidem.csv"]
    return {normalize(row["soru"]) for path in files for row in csv.DictReader(path.open(encoding="utf-8"))}


class AnswerCache:
    def __init__(self, encode, size=500, known=None):
        self.encode = encode  # metni vektöre çevirir; benzer soruları bulmak için
        self.size = size
        self.known = known_questions() if known is None else {normalize(q) for q in known}
        self.answers = OrderedDict()  # en son kullanılan sonda durur
        self.vectors = {}  # önerilebilecek sorular: anahtar -> (soru, vektör)
        self.lock = Lock()  # aynı anda birden fazla istek gelebilir

    def get(self, question):
        key = normalize(question)
        with self.lock:
            if key in self.answers:
                self.answers.move_to_end(key)
            return self.answers.get(key)

    def put(self, question, answer):
        """Bulunamayan cevap saklanmaz: aynı soru bir dahaki sefere cevaplanabilir."""
        if not answer.found:
            return
        key = normalize(question)
        vector = self.encode(question) if key in self.known else None
        with self.lock:
            self.answers[key] = answer
            self.answers.move_to_end(key)
            if vector is not None:
                self.vectors[key] = (question, vector)
            if len(self.answers) > self.size:
                oldest, _ = self.answers.popitem(last=False)  # en uzun süredir sorulmayan soru çıkar
                self.vectors.pop(oldest, None)

    def suggest(self, question):
        """Cevabı hazır olan benzer sorular, en benzerden başlayarak. Aynı soru zaten kayıtlıysa öneri gerekmez."""
        with self.lock:
            candidates = [] if normalize(question) in self.answers else list(self.vectors.values())
        if not candidates:
            return []
        own = self.encode(question)
        scored = sorted(((float(own @ vector), text) for text, vector in candidates), reverse=True)
        return [text for score, text in scored if score >= MIN_SUGGESTION][:MAX_SUGGESTIONS]
