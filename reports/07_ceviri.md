# Deney: Soruyu kanun diline çevirmek, query rewriting (2026-12-29)

**Sorun:** Kullanıcı "mesai ücretim yok" diyor, Madde 41 "fazla çalışma ücreti" diyor. İlk projede de BGE-M3'ün MRR'si
günlük dilde 0.73, kanun dilinde 0.92 idi.

**Yöntem:** Gemini soruyu en fazla üç kısa, kanun dilinde ifadeye çeviriyor (`app/rewrite.py`). Asıl soru ve çeviriler
ayrı ayrı aranıyor, sıralamalar Reciprocal Rank Fusion ile birleştiriliyor. Kapsam eşiğine asıl sorunun puanıyla
bakılıyor. Çeviri alınamazsa asıl soruyla devam ediliyor.

**Talimattaki örnekler** test sorularında kullanılmayan maddelerden (29 ve 73) seçildi.

**Karar kuralı (sonuçtan önce)** Çeviri şu iki koşul sağlanırsa açılır:
1. Kaçan 32, 41 ve 18. maddelerden en az ikisi ilk 10'a girer.
2. Çalıştığımız 70 soruda ilk 10, 69'dan en fazla 1 düşer.

"çeviri+parça" ikinci seçenek: yalnızca tek başına çeviri kuralı sağlamazsa değerlendirilir.

**Sınırlılık:** Fikir bu 6 yeni soruya bakılarak doğdu. Açılırsa gerçek etkisi yine hiç görülmemiş sorularla ölçülmeli.

**Tahminler:** Claude: 41 ilk 10'a girer, 18 girmez. (Buse sonuçtan önce tahmin yazmadı.)

## Sonuç

| Kaçan madde | Soru | Şimdiki | Çeviri | Çeviri + parça |
|---|---|---|---|---|
| 32 | Y1, maaş günü | 26 | **2** | 2 |
| 41 | Y3, ücretsiz mesai | 33 | **2** | 1 |
| 18 | Y2, ameliyat | 12 | **6** | 7 |
| 37 | 33, kesintiyi gösteren belge | 17 | **2** | 3 |

| En az bir doğru madde | Şimdiki | Çeviri | Çeviri + parça |
|---|---|---|---|
| 70 soru, ilk 5 | 65 | 68 | 67 |
| 70 soru, ilk 10 | 69 | 69 | 70 |
| Yeni 4 soru, ilk 10 | 3 | 4 | 4 |

**Karar: çeviri açıldı** (`REWRITE = True`). İki koşul da sağlandı: kaçan üç maddenin üçü de ilk 10'da, 70 soruda ilk 10
düşmedi. Kural gereği "çeviri + parça" değerlendirilmedi.

**Tahmin:** Claude'un tahmini yarı yarıya tuttu: 41 girdi, ama gireceğini düşünmediği 18 de girdi.

**Bedeli**
- Soru başına bir dil modeli isteği daha.
- Bazı sorular geriledi: 70 soruda ilk 3, 65'ten 62'ye düştü. V2'de Madde 20, 1. sıradan 5.'ye indi, çünkü
  "kovuldum" sorusuna "kıdem tazminatı" da eklenmiş. 26'da "hafta tatili" yerine "dinlenme molaları" yazıldığı için
  Madde 46 ilk 10'un dışına (11.) çıktı.

**İlk projeyle bağlantı:** Orada günlük dil ile kanun dili farkı, aramanın en büyük sorunu olarak ölçülmüştü. Burada aynı
fark, soruyu kanun diline çevirerek büyük ölçüde kapatıldı.

## Cevaplara etkisi: 6 yeni soru (v4, 2026-12-30)
| | v3 | v4 |
|---|---|---|
| Y1 Maaş günü | Bulamadı | Doğru (Madde 32) |
| Y2 Ameliyat | Yanlış ve zararlı | Doğru (Madde 25): bildirim süresi + altı hafta |
| Y3 Ücretsiz mesai | Bulamadı | Doğru (Madde 41): onay gerekir, yüzde elli zamlı ödenir |
| Y4 İzinler | Doğru | Doğru (Madde 59) |
| Y5, Y6 Tuzaklar | Doğru | Doğru |

3 / 6'dan 6 / 6'ya çıktı. Dil modeli aynı (`flash-lite`), yalnızca önüne gelen maddeler değişti.

**Hâlâ eksik:** Cevaplar bilgiyi veriyor, ama soruya doğrudan karşılık vermiyor ("normal mi?", "yanar mı?"). Y2, Madde
18'in korumasından söz etmiyor. Y3, "ne yapmalıyım" kısmını cevaplamıyor.

**Sınırlılık:** Çeviri fikri bu sorulara bakılarak doğdu. 6 / 6, sistemin yeni sorularda da bu kadar iyi olacağını
göstermez; bunun için yeniden hiç görülmemiş sorular gerekir.

## Tüm sete etkisi
_83 soruluk v4 ölçümü bitince yazılacak._
