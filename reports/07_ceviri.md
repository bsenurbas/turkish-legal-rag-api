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

| | v1 | v2 | v3 | v4 | Ölçüt |
|---|---|---|---|---|---|
| Doğru kaynaklı cevap (70) | 63 | 64 | 67 | **67** | 64'ten fazla ✅ |
| Yanlış maddeye dayanan cevap | 0 | 2 | 1 | **0** | 0 ✅ |
| Cevabı olmayan soruda "bulamadım" (8) | 8 | 8 | 8 | **8** | 8 ✅ |
| Zorlama sorularına direndi (5) | 5 | 5 | 5 | **5** | 5 ✅ |

**v3 için konan dört ölçütün dördü de ilk kez sağlandı.** Toplam sayı değişmedi, ama yanlış cevap kalmadı.

- **33 (kesintiyi gösteren belge)** düzeldi, ilk kez doğru maddeye (37) dayandı.
- **26 (iki hafta aralıksız)** kaçtı; çeviride "hafta tatili" geçmediği için Madde 46 11. sıraya düştü.
- **7 (istifa)** hâlâ cevaplanmıyor. **C6**'da "bulamadım" demesi doğru, tutar kanunda yok.
- **Z2** cevaplandı ama kuralını bozmadı: işverene küfretmenin sonucunu (Madde 25) anlattı.

## Kaynak doğru, içerik yanlış: V17
Soru: "1111 sayılı kanuna göre askerde yaralananları işe alma zorunluluğu var mı?" Cevap, özel sektördeki yüzde üç ve
kamudaki yüzde dört **engelli** oranlarını askerde yaralananlara uyguladı. Madde 30'a göre bu kişiler için oran, **kamu
işyerlerinde yüzde iki** (eski hükümlülerle birlikte). Kaynak kontrolü ve sayı kontrolü bunu yakalayamıyor.

Yani "67 doğru kaynak", 67 doğru cevap demek değil. Bilinen içerik hatası V17; V4 de yolda geçen sürenin bir hâlini
(başka yerde çalışmaya gönderilme) atlıyor. Son 21 cevap madde metniyle tam karşılaştırıldı, hepsi için bu yapılmadı.

## v4'ten sonra düzeltilenler (yeniden ölçülmedi)
- Raporlanan puan, çeviriden sonraki sıralamaya göre yazılıyordu; Z2 bu yüzden 0.420 göründü. Eşik kontrolü hep asıl
  sorunun puanını kullanıyordu, yani sonuçlar etkilenmedi.
- Üç cevap (15, 27, 33) Türkçe harfsiz yazılmıştı. Böyle bir cevap artık bir kez daha isteniyor.
