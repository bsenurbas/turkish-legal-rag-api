"""Soruyu, bulunan kanun maddelerine dayanarak cevaplar."""
import re
from dataclasses import dataclass, field

from app.config import OUT_OF_SCOPE, REWRITE
from app.llm import LLMError, ask_llm
from app.rewrite import rewrite
from app.search import in_scope

SYSTEM = """Sen 4857 sayılı İş Kanunu ve kıdem tazminatı hakkındaki soruları cevaplayan bir asistansın.

Kurallar:
1. Yalnızca sana verilen maddelere dayan. Kendi bilgini ekleme, tahmin yürütme.
2. Kullanıcının günlük sözlerini kanundaki karşılığıyla düşün. Örneğin istifa, iş sözleşmesini işçinin feshetmesidir;
   kovulmak, işverenin feshetmesidir. Maddedeki "taraf" hem işçiyi hem işvereni kapsar.
3. "gerekce" alanına önce kullanıcının tam olarak neyi sorduğunu, sonra hangi maddedeki hangi cümlenin bunu
   cevapladığını yaz. Böyle bir cümle yoksa bunu yaz.
4. Kullanıcının tam sorusunu cevaplayan bir cümle yoksa "bulundu" alanını false yap. Aynı konuda ama başka bir şeyi
   anlatan madde cevap sayılmaz. Emin değilsen false yap: "bulamadım" demek, yanıltıcı cevap vermekten iyidir.
   Ama "hayır" da bir cevaptır: Bir madde sorulan şeyi yasaklıyorsa ya da bir şarta bağlıyorsa ve kullanıcı o şartı
   taşımadığını söylüyorsa "bulundu" true olur. Örneğin 17 yaşındaki işçinin sanayide gece çalışıp çalışamayacağı
   sorusunun cevabı "hayır"dır. Maddeler konuyu hiç düzenlemiyorsa buradan "hayır" çıkarma, false yap.
5. "kisa_cevap" alanına sorunun doğrudan cevabını tek cümleyle yaz. Evet ya da hayır sorusuysa "Evet" ya da "Hayır"
   diye başla; cevap duruma göre değişiyorsa hangi şarta bağlı olduğunu aynı cümlede söyle. Yasaklar için "Hayır" de. Genel konuş ("ödenmez"); kullanıcının durumunu bütünüyle bildiğini varsayma.
   "cevap" alanına açıklamayı yaz, kısa cevabı tekrarlama. Süreleri, miktarları ve hakkın temel şartını mutlaka söyle.
   Hak birden fazla durumda doğuyorsa hepsini say; bir durum başka bir maddeye gönderme yapıyorsa onu da say.
   Bir şart yalnızca belli bir durum için geçerliyse hangi durum için olduğunu açıkça söyle.
6. Sade ve günlük Türkçe kullan. Süreleri, sayıları ve kanun numaralarını maddedeki gibi aktar.
7. "kaynaklar" alanına yalnızca cevabı aldığın maddelerin numarasını yaz.
8. Madde 1475/14, eski 1475 sayılı Kanunun hâlâ yürürlükte olan maddesidir. İçindeki "bu Kanun" 1475'tir. Gönderme
   yaptığı eski maddelerin bugünkü karşılığı köşeli parantezli notlarda yazar; cevapta bugünkü numarayı kullan."""


@dataclass
class Answer:
    found: bool
    text: str
    sources: list = field(default_factory=list)  # cevabın dayandığı maddeler
    results: list = field(default_factory=list)  # aramanın bulduğu bütün maddeler
    reason: str = ""  # modelin gerekçesi; kullanıcıya gösterilmez, hata ararken okunur
    score: float = 0.0  # asıl sorunun en yakın maddeye benzerliği; eşik buna bakar
    short: str = ""  # sorunun tek cümlelik cevabı


def build_prompt(question, results):
    articles = "\n\n".join(f"[Madde {r.id}] {r.title}\n{r.text}" for r in results)
    return f"MADDELER\n\n{articles}\n\nSORU\n{question}"


def build_schema(results):
    """Model var olmayan bir madde numarası yazamasın diye yalnızca bulunan maddelere izin verir."""
    return {
        "type": "object",
        "properties": {
            "gerekce": {"type": "string"},  # önce düşünsün, sonra karar versin
            "bulundu": {"type": "boolean"},
            "kisa_cevap": {"type": "string"},
            "cevap": {"type": "string"},
            "kaynaklar": {"type": "array", "items": {"type": "string", "enum": [r.id for r in results]}},
        },
        "required": ["gerekce", "bulundu", "kisa_cevap", "cevap", "kaynaklar"],
    }


def unknown_numbers(text, prompt):
    """Cevapta geçen ama maddelerde ve soruda olmayan sayılar, örneğin 4735 yerine yazılan 4357."""
    return set(re.findall(r"\d{3,}", text)) - set(re.findall(r"\d{3,}", prompt))


def lacks_turkish_letters(text):
    """Model bazen "ücret" yerine "ucret" yazıyor. Uzun bir Türkçe metinde bu harfler mutlaka sık geçer."""
    return len(text) > 40 and len(re.findall("[çğıöşüÇĞİÖŞÜ]", text)) / len(text) < 0.03


def more_queries(question, rewriter):
    """Çeviri alınamazsa sistem durmaz, asıl soruyla devam eder."""
    try:
        return rewriter(question)
    except LLMError:
        return []


def answer(question, search, llm=ask_llm, rewriter=rewrite if REWRITE else None):
    results = search.find(question)
    score = results[0].score if results else 0.0
    if not in_scope(results):  # 1. kontrol: eşik, dil modeline hiç gitmez
        return Answer(False, OUT_OF_SCOPE, results=results, reason="eşiğin altında", score=score)
    if rewriter:  # kapsam kontrolü asıl soruyla yapıldı, çeviri yalnızca aramayı zenginleştirir
        results = search.find(question, extra=more_queries(question, rewriter))

    prompt, schema = build_prompt(question, results), build_schema(results)
    allowed = {r.id for r in results}
    for attempt in (1, 2):  # uydurma sayı ya da bozuk harf varsa bir kez daha denenir
        reply = llm(SYSTEM, prompt, schema)
        sources = [s for s in reply["kaynaklar"] if s in allowed]
        if not reply["bulundu"] or not sources:  # 2. kontrol: model bulamadı ya da kaynak gösteremedi
            return Answer(False, OUT_OF_SCOPE, results=results, reason=reply["gerekce"], score=score)
        full = f"{reply['kisa_cevap']} {reply['cevap']}"
        wrong = unknown_numbers(full, prompt)
        if wrong:  # 3. kontrol: cevaptaki sayılar gerçekten maddelerde var mı
            continue
        if attempt == 1 and lacks_turkish_letters(full):
            continue  # yalnızca yazım sorunu; ikinci denemede de olursa cevap yine verilir
        return Answer(True, reply["cevap"], sources, results, reply["gerekce"], score, reply["kisa_cevap"])
    return Answer(
        False, OUT_OF_SCOPE, results=results, reason=f"maddelerde olmayan sayı: {sorted(wrong)}", score=score
    )
