import pytest

from app.search import load_articles
from scripts.kidem_ekle import add_notes, extract


def test_extract_drops_html_and_footnotes():
    page = "<p>Madde 14 – Kıdem&nbsp;tazminatı[2]<br> ödenir.</p>\n<p>Madde 15-110- (Mülga)</p>"
    assert extract(page) == "Kıdem tazminatı ödenir."


def test_missing_phrase_stops_instead_of_skipping_the_note():
    with pytest.raises(ValueError):
        add_notes("Kanun metni değişmiş", {})


def test_article_has_todays_numbers():
    text = {a["id"]: a["text"] for a in load_articles()}["1475/14"]
    assert "17 nci maddesinin II numaralı bendinde [Not: bugün 4857 sayılı Kanunun 25 inci maddesi, İşverenin haklı nedenle" in text
    assert "Fon tesisi ile ilgili hususlar kanunla düzenlenir." in text  # maddenin son cümlesi
