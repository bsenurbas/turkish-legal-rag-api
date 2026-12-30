"""1475 sayılı Kanunun yürürlükteki tek maddesini (14, kıdem tazminatı) maddeler.json'a ekler.

Kullanım: python -m scripts.kidem_ekle
Kaynak:   data/kanun_1475.htm  (https://www.mevzuat.gov.tr/MevzuatMetin/1.5.1475.htm, 30.12.2026)
"""
import html
import json
import re

from app.search import DATA, load_articles

ID = "1475/14"  # 4857'nin de bir 14. maddesi var, karışmasın
# Madde, artık yürürlükte olmayan 16, 17 ve 26. maddelere gönderme yapıyor. Bugünkü karşılıkları 4857'nin
# Geçici 1. maddesinde yazıyor. Not, bugünkü maddenin numarasını ve başlığını
# söyler; kanun metniyle karışmasın diye köşeli parantez içinde.
NOTES = {
    "bu Kanunun 17 nci maddesinin II numaralı bendinde": ("25", "25 inci maddesi"),
    "bu Kanunun 16 ncı maddesi uyarınca": ("24", "24 üncü maddesi"),
    "26 ncı maddenin birinci fıkrasında": ("32", "32 nci maddesi"),
}


def extract(page):
    text = re.sub(r"(?is)<(style|script|head)\b.*?</\1>|<!--.*?-->|<[^>]+>", "", page)
    text = re.sub(r"\s+", " ", html.unescape(text))
    text = re.search(r"Madde 14 – (.+?) Madde 15-110", text).group(1)
    return re.sub(r"\s*\[\d+\]", "", text)  # dipnot numaraları


def add_notes(text, titles):
    for phrase, (number, today) in NOTES.items():
        if text.count(phrase) != 1:
            raise ValueError(f"Beklenen ifade tam bir kez geçmiyor: {phrase}")
        text = text.replace(phrase, f"{phrase} [Not: bugün 4857 sayılı Kanunun {today}, {titles[number]}]")
    return text


if __name__ == "__main__":
    page = (DATA / "kanun_1475.htm").read_text(encoding="windows-1254")
    others = [a for a in load_articles() if a["id"] != ID]
    text = add_notes(extract(page), {a["id"]: a["title"] for a in others})
    article = {"id": ID, "title": "Kıdem tazminatı", "text": text, "mulga": False}
    articles = [*others, article]
    (DATA / "maddeler.json").write_text(json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(articles)} madde var. {ID}: {len(article['text'].split())} kelime")
