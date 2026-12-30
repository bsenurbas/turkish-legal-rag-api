"""Günlük dildeki soruyu, aramada kullanılacak kanun diline çevirir (query rewriting)."""
from app.llm import ask_llm

SYSTEM = """Kullanıcının sorusunu, 4857 sayılı İş Kanunu'nda arama yapmak için kanun diline çeviriyorsun.

Kurallar:
1. Günlük kelimeleri kanundaki karşılığıyla değiştir.
2. "Ben", "bana", "ne yapmalıyım" gibi kişisel kısımları at.
3. Soru sorma, madde başlığı gibi kısa ifadeler yaz.
4. En fazla üç ifade yaz. Sorunun farklı yönleri varsa her ifade bir yönü anlatsın.
5. Soruda olmayan bir konu ekleme ve soruyu cevaplama.

Örnekler:
"Şirket bir günde 50 kişiyi kapıya koydu" -> "Toplu işçi çıkarma", "Toplu işçi çıkarmada bildirim"
"17 yaşındaki kardeşim fabrikada gece çalışabilir mi" -> "Genç işçilerin gece çalıştırılması yasağı\""""

SCHEMA = {
    "type": "object",
    "properties": {"aramalar": {"type": "array", "items": {"type": "string"}, "maxItems": 3}},
    "required": ["aramalar"],
}


def rewrite(question, llm=ask_llm):
    return [s.strip() for s in llm(SYSTEM, question, SCHEMA)["aramalar"] if s.strip()][:3]
