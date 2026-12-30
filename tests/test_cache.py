from app.answer import Answer
from app.cache import AnswerCache, normalize


def test_case_punctuation_and_spaces_do_not_matter():
    assert normalize("  İZNİM  kaç gün? ") == normalize("iznim kaç gün")
    assert normalize("IŞIK") == "ışık"


def test_different_questions_stay_different():
    assert normalize("İzin alabilir miyim?") != normalize("İzin alamaz mıyım?")


def test_not_found_is_not_stored():
    cache = AnswerCache()
    cache.put("Soru", Answer(False, "bulamadım"))
    assert cache.get("Soru") is None


def test_least_recently_used_answer_is_dropped():
    cache = AnswerCache(size=2)
    for q in ("bir", "iki"):
        cache.put(q, Answer(True, q))
    cache.get("bir")  # "bir" yeniden kullanıldı, artık en eski "iki"
    cache.put("üç", Answer(True, "üç"))
    assert (cache.get("bir").text, cache.get("iki"), cache.get("üç").text) == ("bir", None, "üç")
