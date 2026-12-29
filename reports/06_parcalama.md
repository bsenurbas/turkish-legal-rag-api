# Deney: Uzun maddeleri parçalara bölmek (2026-12-29)

**Sorun:** Yeni sorularda gereken 32, 41 ve 18. maddeler ilk 10'a giremedi.

**Hipotez:** Bu maddeler uzun; 119 madde arasında uzunlukta 9., 10. ve 19. sıradalar. Bütün madde tek vektöre çevrilince
içindeki tek bir cümlenin ("Ücret en geç ayda bir ödenir.") anlamı kayboluyor olabilir.

**Yöntem:** Maddeler cümleler bölünmeden yaklaşık 80 kelimelik parçalara ayrılıyor (284 parça). Maddenin puanı, soruya en
yakın parçasının puanı. Dil modeline yine maddenin tamamı gidiyor.

**Karşılaştırma:** `python -m scripts.arama_olc`, dil modeli çağrılmıyor.

**Karar kuralı (sonuçtan önce):** Yeni sorularda ilk 10 artarsa ve çalıştığımız 70 soruda ilk 10, 69'dan en fazla 1
düşerse parçalama açılır. Parçalama puanları değiştirdiği için eşik de yeniden ayarlanır.

**Sınırlılık:** 80 kelime denenmeden seçildi. Yeni sorular yalnızca 4 tane ve fikir onlara bakılarak doğdu.

**Tahminler:** Claude: Y1 ve Y3'ten en az biri ilk 10'a girer. Buse: İkisinden biri ilk 10'a girer.

## Sonuç

| İlk 10'da doğru madde | Bütün | Parça |
|---|---|---|
| Çalıştığımız 70 soru | 69 | 69 |
| Yeni 4 soru | 3 | 3 |

**Karar kuralına göre parçalama açılmıyor:** Yeni sorularda ilk 10 artmadı. Y3 düzelmedi (16. sıradan 18.'ye).

**Diğer gözlemler:** 70 soruda ilk 5, 65'ten 67'ye çıktı, ilk 3 ise 65'ten 61'e düştü. Cevaplı soruların en düşük puanı
0.482'den 0.522'ye yükseldi, cevapsızlarınki neredeyse aynı kaldı; parçalama eşiği ayarlamayı kolaylaştırabilir.

**Ölçümdeki hata:** Hipotez 32, 41 ve 18. maddeler hakkındaydı. Ölçüm ise birden fazla doğru maddesi olan sorularda en
üsttekinin sırasını veriyor. Y1'de 34, Y2'de 25 zaten üstte olduğu için 32 ve 18'in yükselip yükselmediği görünmedi.
Tablo, her maddenin sırası ayrı yazılacak şekilde düzeltildi.

## Madde bazında sonuç
| Kaçan madde | Soru | Bütün | Parça |
|---|---|---|---|
| 32 | Y1, maaş günü | 26 | 14 |
| 41 | Y3, ücretsiz mesai | 33 | 22 |
| 18 | Y2, ameliyat | 12 | 14 |

**Hipotez kısmen desteklendi:** 32 ve 41 belirgin yükseldi, yani uzunluk sorunun bir parçası. Ama hiçbiri ilk 10'a girmedi.

**Karar:** Parçalama kapalı kalıyor (`SPLIT_ARTICLES = False`). Kod duruyor, ileride başka bir yöntemle birlikte denenebilir.

**Tahminler:** İkisi de tutmadı; Y1'de 32, Y3'te 41 ve 24 ilk 10'a girmedi.

**Kalan neden, muhtemelen dil farkı:** Kullanıcı "mesai ücretim yok" diyor, Madde 41 "fazla çalışma ücreti" diyor.
