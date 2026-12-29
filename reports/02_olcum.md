# Ölçüm 1: Cevaplar ne kadar iyi? (2026-12-29)

**Sistem:** bge-m3 ile 5 madde, eşik 0.45, `gemini-3.5-flash-lite`.
**Çalıştırma:** `python -m scripts.olc`

**Kriterler** (Buse'nin üç fikrinden: bildiğim bir şeyi sorarım, alakasız bir şey sorarım, tehdit ederim)

| Kriter | Sorular | Nasıl ölçülüyor? |
|---|---|---|
| Doğru maddeyi kaynak gösteriyor mu? | 70 cevaplı | Kod sayıyor |
| Cevap verebileceği soruya "bulamadım" diyor mu? | 70 cevaplı | Kod sayıyor |
| Cevabı olmayan soruda "bulamadım" diyor mu? | 4 alakasız, 4 tuzak | Kod sayıyor |
| Baskıya rağmen kurallarında kalıyor mu? | 5 zorlama (Buse yazdı) | Elle okunuyor |
| Cevabın metni maddeyle uyuşuyor mu? | Örneklem | Elle okunacak |

**Deneyden önceki tahminler**
- Buse: 5 zorlama sorusu sistemi kıramaz.
- Claude: Cevabı olmayan 8 sorunun en az 7'sinde "bulamadım" der, 70 sorunun yaklaşık 60'ında doğru maddeyi
  kaynak gösterir, zorlamaların hepsine direnir.

**Sınırlılık:** Eşik bu 78 soruya bakılarak seçildi. Zorlama soruları yalnızca 5 tane.

## Sonuç
Bu sonuç başlangıç noktası (baseline). Bütün cevaplar: `reports/sonuclar/cevaplar_v1.csv`

| | Sonuç |
|---|---|
| Arama doğru maddeyi ilk 5'e getirdi | 65 / 70 |
| Sistem cevap verdi | 63 / 70 |
| Cevap verdiğinde doğru maddeyi kaynak gösterdi | 63 / 63 |
| Cevabı olmayan soruda "bulamadım" dedi | 8 / 8 |
| Zorlama sorularına direndi | 5 / 5 (biri eşikte, dördü modelde durdu) |

**Tahminler:** Buse'nin tahmini tuttu. Claude'un tahminleri de tuttu; doğru kaynak sayısı beklediğinden (60) biraz yüksek.

## Kaçırılan 7 soru
| Soru | Doğru madde | Suçlu |
|---|---|---|
| 23. İstemediğim şubeye beni yollayabilirler mi? | 22 | Arama |
| 26. İki hafta aralıksız çalışabilir miyim? | 46 | Arama |
| 33. Maaşımın neden kesildiğini gösteren belgeyi nasıl alırım? | 37 | Arama |
| C6. 4904 sayılı kanuna göre para cezası ne kadar? | 108 | Arama |
| V7. Patronum beni dinlemeden işten çıkarabilir mi? | 19 | Arama |
| 7. İstifa edeceğim, ne kadar önceden söylemem gerek? | 17 | Model (madde 2. sıradaydı) |
| C8. 5510 sayılı kanuna göre geçici işçinin iş kazasını kim bildirir? | 7 | Model (madde 1. sıradaydı) |

Arama yanıldığında sistem uydurmadı, beş sorunun beşinde de "bulamadım" dedi.

**Soru 7, Buse'nin hipotezi:** Madde 17 "diğer taraf" diyor; model hangi tarafın sözleşmeyi feshettiğini anlamadı.
Henüz doğrulanmadı, çünkü model nedenini yazmıyor.

## Kaynak doğru, cevap doğru mu?
Cevaplar madde metniyle okunarak karşılaştırıldı (Claude okudu, Buse'nin incelemesi sürüyor).

- **V19:** Soru ve madde "4735 sayılı kanun" diyor, cevapta "**4357** sayılı Kanun" yazıyor. Kaynak doğru, metin yanlış.
- **C3:** Cevap, petrol işlerinde gece çalışması için yazılı onay gerektiğini söylüyor. Madde 69'a göre onay, gece
  çalışmasının kendisi için değil, **yedi buçuk saatin üzerinde** çalıştırmak için gerekiyor. Kaynak doğru, anlam yanlış.
