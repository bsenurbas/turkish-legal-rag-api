"""Metindeki sayıları bulur: hem rakamla (15) hem yazıyla (onbeş, on beş) yazılanları aynı değere çevirir."""
import re

UNITS = dict(bir=1, iki=2, üç=3, dört=4, beş=5, altı=6, yedi=7, sekiz=8, dokuz=9)
TENS = dict(on=10, yirmi=20, otuz=30, kırk=40, elli=50, altmış=60, yetmiş=70, seksen=80, doksan=90)
PIECES = [*TENS, *UNITS, "yüz", "bin", "buçuk"]
PIECE = "|".join(sorted(PIECES, key=len, reverse=True))  # "altmış", "altı"dan önce denenir


def value_of(pieces):
    """["dört", "yüz"] -> 400. Geçerli bir sayı oluşturmuyorsa None: ["iki", "üç"]"""
    total, group, last = 0, 0, 10_000  # last: bir öncekinin büyüklüğü; sayı okunurken hep küçülür
    for n, piece in enumerate(pieces):
        if piece == "buçuk":
            return total + group + 0.5 if n and n == len(pieces) - 1 else None
        if piece == "bin":
            if total or last == 1000:
                return None
            total, group, last = (group or 1) * 1000, 0, 1000
        elif piece == "yüz":
            if group > 9 or last == 100:
                return None
            group, last = (group or 1) * 100, 100
        elif piece in TENS:
            if last <= 10:
                return None
            group, last = group + TENS[piece], 10
        else:
            if last <= 1:
                return None
            group, last = group + UNITS[piece], 1
    return total + group


def numbers(text):
    text = text.replace("I", "ı").replace("İ", "i").lower()
    found = {float(n) for n in re.findall(r"\d+", text)}
    words = re.findall(r"\w+|[^\w\s]", text)
    run = []
    for word in [*words, "."]:
        pieces = re.findall(PIECE, word) if re.fullmatch(f"(?:{PIECE})+", word) else []
        if pieces and value_of(run + pieces) is not None:
            run += pieces  # "on" + "beş": aynı sayının devamı
            continue
        if run:
            found.add(float(value_of(run)))
        run = pieces if pieces and value_of(pieces) is not None else []
    return found


def invented(answer, prompt):
    """Cevapta olup maddelerde ve soruda olmayan sayılar. 10'dan küçük tam sayılara bakılmaz:

    "bir", "altı" ve "yedi" sayı dışında da çok kullanılır.
    """
    return {n for n in numbers(answer) - numbers(prompt) if n >= 10 or n % 1}
