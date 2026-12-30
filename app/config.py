"""Sistemin ayarları tek yerde."""
import os

MIN_SCORE = 0.45  # en yakın madde bunun altındaysa soru kapsam dışı sayılır (reports/01_esik.md)
TOP_K = 10  # dil modeline verilecek madde sayısı; 5 iken bazı doğru maddeler dışarıda kalıyordu
SPLIT_ARTICLES = True  # uzun maddeler aramada parçalara bölünür (reports/06_parcalama.md, reports/09_kidem.md)
REWRITE = True  # soru aramadan önce kanun diline çevrilsin mi? (reports/07_ceviri.md)

OUT_OF_SCOPE = (
    "Ben yalnızca 4857 sayılı İş Kanunu ve kıdem tazminatı hakkındaki soruları cevaplayabiliyorum. "
    "Bu sorunun cevabını kanunda bulamadım."
)

# Başka bir Gemini modeli denemek için: LLM_MODEL=gemini-3.5-flash python -m scripts.sor
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
LLM_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{LLM_MODEL}:generateContent"

# Model cevaptan önce ne kadar düşünsün: minimal, low, medium, high. Boşsa modelin kendi varsayılanı.
LLM_THINKING = os.getenv("LLM_THINKING", "")

# "Şunu mu demek istedin?" önerisi: soru en az bu kadar benziyorsa gösterilir, kararı kullanıcı verir.
MIN_SUGGESTION = 0.70
MAX_SUGGESTIONS = 2

RETRY_WAIT = 5  # dil modeli yoğunsa kullanıcıyı kaç saniye bekletip bir kez daha deneyelim
