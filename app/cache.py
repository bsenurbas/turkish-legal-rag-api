"""Verilen cevapları bellekte saklar; aynı soru yeniden gelince dil modeline gidilmez.

Diske yazılmaz: sorular kişisel bilgi içerebilir. Servis yeniden başlayınca önbellek boşalır, böylece
talimat, model ya da kanun metni değişince eski cevaplar da kalmaz.
"""
import re
from collections import OrderedDict
from threading import Lock


def normalize(question):
    """Büyük-küçük harf, noktalama ve boşluk farkı soruyu değiştirmez."""
    text = question.replace("I", "ı").replace("İ", "i").lower()  # Python'un lower() işlevi Türkçe I'yı bilmez
    return " ".join(re.findall(r"\w+", text))


class AnswerCache:
    def __init__(self, size=500):
        self.size = size
        self.answers = OrderedDict()  # en son kullanılan sonda durur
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
        with self.lock:
            self.answers[normalize(question)] = answer
            self.answers.move_to_end(normalize(question))
            if len(self.answers) > self.size:
                self.answers.popitem(last=False)  # en uzun süredir sorulmayan soru çıkar
