import numpy as np

from app.answer import Answer
from app.cache import AnswerCache, normalize


def test_case_punctuation_and_spaces_do_not_matter():
    assert normalize("  İZNİM  kaç gün? ") == normalize("iznim kaç gün")
    assert normalize("IŞIK") == "ışık"


def test_different_questions_stay_different():
    assert normalize("İzin alabilir miyim?") != normalize("İzin alamaz mıyım?")


def test_not_found_is_not_stored():
    cache = AnswerCache(None, known=[])
    cache.put("Soru", Answer(False, "bulamadım"))
    assert cache.get("Soru") is None


def test_least_recently_used_answer_is_dropped():
    cache = AnswerCache(None, size=2, known=[])
    for q in ("bir", "iki"):
        cache.put(q, Answer(True, q))
    cache.get("bir")  # "bir" yeniden kullanıldı, artık en eski "iki"
    cache.put("üç", Answer(True, "üç"))
    assert (cache.get("bir").text, cache.get("iki"), cache.get("üç").text) == ("bir", None, "üç")


VECTORS = {"mola": [1.0, 0.0], "mola süresi": [0.8, 0.6], "gizli soru": [0.9, 0.43], "hava": [0.0, 1.0]}


def cache_with(*questions, known):
    cache = AnswerCache(lambda q: np.array(VECTORS[q]), known=known)
    for q in questions:
        cache.put(q, Answer(True, q))
    return cache


def test_only_similar_enough_questions_are_suggested():
    cache = cache_with("mola", known=["mola"])
    assert cache.suggest("mola süresi") == ["mola"]
    assert cache.suggest("hava") == []


def test_other_peoples_questions_are_never_suggested():
    assert cache_with("gizli soru", known=["mola"]).suggest("mola süresi") == []
