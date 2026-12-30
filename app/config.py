"""Sistemin ayarları tek yerde."""
import os

MIN_SCORE = 0.45  # en yakın madde bunun altındaysa soru kapsam dışı sayılır (reports/01_esik.md)
TOP_K = 10  # dil modeline verilecek madde sayısı; 5 iken bazı doğru maddeler dışarıda kalıyordu
SPLIT_ARTICLES = False  # maddeler aramada parçalara bölünsün mü? (reports/06_parcalama.md)
REWRITE = True  # soru aramadan önce kanun diline çevrilsin mi? (reports/07_ceviri.md)

OUT_OF_SCOPE = (
    "Ben yalnızca 4857 sayılı İş Kanunu hakkındaki soruları cevaplayabiliyorum. "
    "Bu sorunun cevabını kanunda bulamadım."
)

# Başka bir Gemini modeli denemek için: LLM_MODEL=gemini-3.5-flash python -m scripts.sor
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
LLM_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{LLM_MODEL}:generateContent"
