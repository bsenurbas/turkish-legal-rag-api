from app.answer import answer, build_schema, lacks_turkish_letters
from app.config import OUT_OF_SCOPE
from app.llm import LLMError
from app.search import Result


class FakeSearch:
    def __init__(self, score):
        self.results = [Result("68", "Ara dinlenmesi", "Onbeş dakika.", score)]

    def find(self, question, extra=()):
        self.extra = extra
        return self.results


def fake_llm(found, sources):
    return lambda system, user, schema: {
        "gerekce": "g", "bulundu": found, "kisa_cevap": "Evet.", "cevap": "15 dakika.", "kaynaklar": sources}


def test_answer_with_source():
    result = answer("Molalar kaç dakika?", FakeSearch(0.6), fake_llm(True, ["68"]))
    assert (result.found, result.short, result.text, result.sources) == (True, "Evet.", "15 dakika.", ["68"])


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


def replies(*texts):
    """Her çağrıda sıradaki cevabı veren sahte model."""
    left = list(texts)
    return lambda *args: {"gerekce": "g", "bulundu": True, "kisa_cevap": "", "cevap": left.pop(0), "kaynaklar": ["68"]}


def test_wrong_number_gets_one_more_chance():
    assert answer("Soru", FakeSearch(0.6), replies("4357 sayılı", "15 dakika.")).text == "15 dakika."


def test_wrong_number_twice_is_rejected():
    result = answer("Soru", FakeSearch(0.6), replies("4357 sayılı", "4357 sayılı"))
    assert not result.found and "4357" in result.reason


def test_rewritten_queries_are_searched():
    search = FakeSearch(0.6)
    answer("Molalar?", search, fake_llm(True, ["68"]), rewriter=lambda q: ["Ara dinlenmesi"])
    assert search.extra == ["Ara dinlenmesi"]


def test_failed_rewrite_does_not_stop_the_answer():
    def broken(question):
        raise LLMError("yoğun")

    assert answer("Molalar?", FakeSearch(0.6), fake_llm(True, ["68"]), rewriter=broken).found


BROKEN = "Isveren isyerinde ucret hesabini gosterir bir pusula vermek zorundadir."
FIXED = "İşveren işyerinde ücret hesabını gösterir bir pusula vermek zorundadır."


def test_missing_turkish_letters_are_detected():
    assert lacks_turkish_letters(BROKEN)
    assert not lacks_turkish_letters(FIXED)


def test_broken_letters_get_one_more_chance_but_are_not_rejected():
    assert answer("Soru", FakeSearch(0.6), replies(BROKEN, FIXED)).text == FIXED
    assert answer("Soru", FakeSearch(0.6), replies(BROKEN, BROKEN)).found


def test_score_is_the_original_questions_score():
    class Reordered(FakeSearch):
        def find(self, question, extra=()):
            return [Result("68", "", "", 0.42)] if extra else self.results

    result = answer("Soru", Reordered(0.6), fake_llm(True, ["68"]), rewriter=lambda q: ["çeviri"])
    assert result.score == 0.6


def test_wrong_number_in_short_answer_is_caught():
    wrong = {"gerekce": "g", "bulundu": True, "kisa_cevap": "Dörtyüz saate kadar onbeş dakika.", "cevap": "Mola.", "kaynaklar": ["68"]}
    assert not answer("Soru", FakeSearch(0.6), lambda *args: wrong).found
