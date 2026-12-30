"""Terminalden soru sorma aracı. Çıkmak için boş satırda Enter.

Kullanım: python -m scripts.sor
"""
from app.answer import answer
from app.llm import LLMError
from app.search import Search, load_articles

if __name__ == "__main__":
    print("Maddeler hazırlanıyor...")
    search = Search(load_articles())
    while question := input("\nSoru: ").strip():
        try:
            result = answer(question, search)
        except LLMError as error:
            print("\nHata:", error)
            continue
        print(f"\n{result.short}\n{result.text}")
        if result.found:
            print("Kaynak:", ", ".join(f"Madde {s}" for s in result.sources))
        print("Aramanın bulduğu:", ", ".join(f"{r.id} ({r.score:.2f})" for r in result.results))
