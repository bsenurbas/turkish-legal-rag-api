from app.rewrite import rewrite


def test_empty_and_extra_queries_are_dropped():
    fake = lambda system, user, schema: {"aramalar": [" Ara dinlenmesi ", "", "b", "c", "d"]}
    assert rewrite("Molalar kaç dakika?", fake) == ["Ara dinlenmesi", "b", "c"]
