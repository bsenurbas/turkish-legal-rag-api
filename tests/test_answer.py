from app.answer import answer, build_schema
from app.config import OUT_OF_SCOPE
from app.search import Result


class FakeSearch:
    def __init__(self, score):
        self.results = [Result("68", "Ara dinlenmesi", "Onbeş dakika.", score)]

    def find(self, question):
        return self.results


def fake_llm(found, sources):
    return lambda system, user, schema: {"bulundu": found, "cevap": "15 dakika.", "kaynaklar": sources}


def test_answer_with_source():
    result = answer("Molalar kaç dakika?", FakeSearch(0.6), fake_llm(True, ["68"]))
    assert (result.found, result.text, result.sources) == (True, "15 dakika.", ["68"])


def test_low_score_never_reaches_llm():
    def forbidden(*args):
        raise AssertionError("dil modeli çağrılmamalıydı")

    assert answer("Mercimek çorbası?", FakeSearch(0.3), forbidden).text == OUT_OF_SCOPE


def test_llm_can_say_not_found():
    result = answer("Memurların izni?", FakeSearch(0.6), fake_llm(False, []))
    assert (result.found, result.text) == (False, OUT_OF_SCOPE)


def test_answer_without_valid_source_is_rejected():
    assert not answer("Soru", FakeSearch(0.6), fake_llm(True, ["999"])).found


def test_schema_only_allows_found_articles():
    schema = build_schema(FakeSearch(0.6).results)
    assert schema["properties"]["kaynaklar"]["items"]["enum"] == ["68"]
