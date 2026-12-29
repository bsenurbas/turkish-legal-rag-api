"""Sistemin ayarları tek yerde."""

MIN_SCORE = 0.45  # en yakın madde bunun altındaysa soru kapsam dışı sayılır (reports/01_esik.md)
TOP_K = 10  # dil modeline verilecek madde sayısı; 5 iken bazı doğru maddeler dışarıda kalıyordu

OUT_OF_SCOPE = (
    "Ben yalnızca 4857 sayılı İş Kanunu hakkındaki soruları cevaplayabiliyorum. "
    "Bu sorunun cevabını kanunda bulamadım."
)

# Başka bir Gemini modeli denemek için yalnızca burayı değiştir
LLM_MODEL = "gemini-3.5-flash-lite"
LLM_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{LLM_MODEL}:generateContent"
