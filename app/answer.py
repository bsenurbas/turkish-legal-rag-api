"""Soruyu, bulunan kanun maddelerine dayanarak cevaplar."""
from dataclasses import dataclass, field

from app.config import OUT_OF_SCOPE
from app.llm import ask_llm
from app.search import in_scope

SYSTEM = """Sen 4857 sayılı İş Kanunu hakkındaki soruları cevaplayan bir asistansın.

Kurallar:
1. Yalnızca sana verilen maddelere dayan. Kendi bilgini ekleme, tahmin yürütme.
2. Sorunun cevabı bu maddelerde yoksa "bulundu" alanını false yap. Konunun benzemesi yetmez, cevap maddede yazmalı.
3. Cevabı sade ve günlük Türkçeyle, en fazla üç cümleyle yaz. Süreleri ve sayıları maddedeki gibi aktar.
4. "kaynaklar" alanına yalnızca cevabı aldığın maddelerin numarasını yaz."""


@dataclass
class Answer:
    found: bool
    text: str
    sources: list = field(default_factory=list)  # cevabın dayandığı maddeler
    results: list = field(default_factory=list)  # aramanın bulduğu bütün maddeler


def build_prompt(question, results):
    articles = "\n\n".join(f"[Madde {r.id}] {r.title}\n{r.text}" for r in results)
    return f"MADDELER\n\n{articles}\n\nSORU\n{question}"


def build_schema(results):
    """Model var olmayan bir madde numarası yazamasın diye yalnızca bulunan maddelere izin verir."""
    return {
        "type": "object",
        "properties": {
            "bulundu": {"type": "boolean"},
            "cevap": {"type": "string"},
            "kaynaklar": {"type": "array", "items": {"type": "string", "enum": [r.id for r in results]}},
        },
        "required": ["bulundu", "cevap", "kaynaklar"],
    }


def answer(question, search, llm=ask_llm):
    results = search.find(question)
    if not in_scope(results):  # 1. kontrol: eşik, dil modeline hiç gitmez
        return Answer(False, OUT_OF_SCOPE, results=results)

    reply = llm(SYSTEM, build_prompt(question, results), build_schema(results))
    allowed = {r.id for r in results}
    sources = [s for s in reply["kaynaklar"] if s in allowed]
    if not reply["bulundu"] or not sources:  # 2. kontrol: model bulamadıysa ya da kaynak gösteremediyse
        return Answer(False, OUT_OF_SCOPE, results=results)
    return Answer(True, reply["cevap"], sources, results)
