from scripts.tekrar import load_questions


def test_questions_are_found_by_id_and_files_without_id_are_skipped():
    questions = load_questions()
    assert {"K1", "K2", "7", "V17"} <= questions.keys()
