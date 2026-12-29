"""Uzun maddeleri, aramada ayrı ayrı karşılaştırılacak parçalara böler."""
import re

# Cümle sonu: nokta/noktalı virgül/iki nokta + boşluk + büyük harf, parantez ya da "a) " gibi bent
SENTENCE_END = re.compile(r"(?<=[.;:])\s+(?=[A-ZÇĞİÖŞÜ(\"]|[a-zçğıöşü]\) )")


def split_text(text, max_words=80):
    """Cümleleri bölmeden, yaklaşık max_words kelimelik parçalar yapar."""
    chunks, current = [], []
    for sentence in SENTENCE_END.split(text):
        words = sentence.split()
        if current and len(current) + len(words) > max_words:
            chunks.append(" ".join(current))
            current = []
        current += words
    if current:
        chunks.append(" ".join(current))
    return chunks
