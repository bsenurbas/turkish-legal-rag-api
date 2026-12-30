# Önbellek ve benzer sorular (2026-12-30)

**Neden:** Aynı soru yeniden gelince dil modeline gitmemek; Gemini yoğunken de cevap verebilmek.

**Kararlar**
- Yalnızca bulunan cevaplar saklanır (Buse'nin kararı). "Bulamadım" denen soru bir dahaki sefere yeniden denenir.
- Harf, noktalama ve boşluk farkı soruyu değiştirmez. Kelimeler farklıysa yeni soru sayılır.
- Bellekte, en çok 500 cevap. Sorular kişisel bilgi içerebileceği için diske yazılmaz.

## Deney: Anlamca benzeyen sorular aynı sayılabilir mi?
**Soru:** BGE-M3 benzerliğinde, cevabı aynı ve farklı olan soru çiftlerini ayıran bir eşik var mı?

**Veri** (`data/benzer.csv`): Cevabı aynı 7 çift test setinden seçildi. Cevabı farklı 7 çiftin 5'inin ikinci sorusunu Buse
yazdı, kalanları Claude yazdı.

**Karar kuralı (sonuçtan önce):** Cevabı aynı olan bütün çiftler, cevabı farklı olan bütün çiftlerden yüksek puan alırsa
anlamca benzer soruları önbellekten cevaplamak düşünülür. Aksi hâlde önbellek şimdiki gibi kalır.

**Tahmin (sonuçtan önce):** Claude: Eşik yok; cevabı farklı çiftlerin ortalaması daha yüksek çıkar.

**Sınırlılık:** 14 çift. Cevabı farklı çiftler, bilerek birbirine benzesin diye yazıldı.

## Sonuç (`python -m scripts.benzer_olc`)
| | En düşük | Ortalama | En yüksek |
|---|---|---|---|
| Cevabı aynı 7 çift | 0.678 | 0.738 | 0.797 |
| Cevabı farklı 7 çift | 0.735 | 0.871 | **0.982** |

**İki grubu ayıran bir eşik yok.** Cevabı farklı 7 çiftin 6'sı, cevabı aynı olan bütün çiftlerden daha benzer bulundu. En
yüksek puanı "Bir yılım doldu" / "dolmadı" aldı (0.982), cevapları birbirinin tersi.

**Karar:** Önbellek şimdiki gibi kalıyor, yalnızca aynı kelimelerle sorulan soruyu tanıyor.

**Tahmin:** Claude'un tahmini tuttu.

**Neden:** Embedding, sorunun konusunu yakalıyor; olumsuzluk, kişi ya da yaş gibi cevabı değiştiren küçük farkları çok az
yansıtıyor. Aramada bu sorun değil: iki soru da aynı maddeyi bulmalı, cevabı maddeyi okuyan dil modeli veriyor.

**Sınırlılık:** Cevabı aynı çiftlerin biri günlük dilde, diğeri kanun dilinde; bu onların puanını düşürüyor. Günlük dilde
yazılmış eş anlamlı sorular daha yüksek çıkabilir. Yine de 0.982'lik ters çift, güvenli bir eşik bırakmıyor.

## Öneri: "Şunu mu demek istedin?"
Benzer soruya kendiliğinden cevap verilmiyor, ama cevabı hazırsa öneriliyor; aynı soru olup olmadığına kullanıcı karar
veriyor. İstemezse kendi sorusu normal yoldan soruluyor.

- **Eşik 0.70:** Cevabı aynı 7 çiftin 6'sını yakalıyor. Aynı 14 çifte bakılarak seçildi. Yanlış öneri burada yanlış cevap
  değil, fazladan bir tık demek.
- **Gizlilik:** Yalnızca test setimizdeki sorular önerilir. Başka bir kullanıcının sorusu kimseye gösterilmez, çünkü kişisel
  bilgi içerebilir.
