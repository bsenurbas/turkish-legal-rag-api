import pytest

from app.numbers import invented, numbers


@pytest.mark.parametrize("text, value", [
    ("onbeş", 15), ("on beş", 15), ("15", 15), ("yedibuçuk", 7.5), ("yedi buçuk", 7.5),
    ("dörtyüz", 400), ("yüz elli", 150), ("bin dokuz yüz seksen", 1980), ("altmış altı", 66),
])
def test_same_value_however_it_is_written(text, value):
    assert numbers(f"En az {text} saat.") == {value}


def test_neighbouring_numbers_are_not_merged():
    assert numbers("iki üç gün, on, beş") == {2, 3, 10, 5}


def test_invented_numbers():
    law = "Dört saat veya daha kısa süreli işlerde onbeş dakika, 4735 sayılı Kanun"
    assert invented("Dörtyüz saat veya daha kısa işlerde 15 dakika", law) == {400}
    assert invented("4357 sayılı Kanun", law) == {4357}
    assert invented("Dört saate kadar on beş dakika", law) == set()


def test_small_numbers_are_ignored():
    assert invented("Bir işçi altı gün çalışır", "Onbeş dakika") == set()
