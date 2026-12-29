import json

from app.chunks import split_text
from app.search import DATA, Search
from tests.test_search import FakeModel


def test_sentences_stay_whole():
    assert split_text("Bir iki üç. Dört beş altı. Yedi.", max_words=4) == ["Bir iki üç.", "Dört beş altı. Yedi."]


def test_nothing_is_lost_in_real_articles():
    for a in json.loads((DATA / "maddeler.json").read_text(encoding="utf-8")):
        assert " ".join(split_text(a["text"])) == " ".join(a["text"].split())


def test_article_is_found_through_one_of_its_parts():
    long_text = "Ücret ödenir. " * 60 + "Onbeş dakika mola verilir."
    articles = [{"id": "1", "title": "", "text": "Ücret."}, {"id": "2", "title": "", "text": long_text}]
    results = Search(articles, FakeModel(), split=True).find("mola")
    assert [r.id for r in results] == ["2", "1"]  # her madde listede yalnızca bir kez
    assert results[0].text == long_text  # modele parça değil, maddenin tamamı gider
