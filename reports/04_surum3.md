# Ölçüm 3: Üçüncü sürüm (2026-12-29)

**Buse'nin kararı:** v1 ile v2 arasında v1'i seçerdi (yanıltmaktansa "bulamadım" desin), ama hedef ikisiyle yetinmeyip
doğru sonuca ulaşmak.

**Değişiklikler**
- **Arama:** Modele 5 yerine 10 madde veriliyor. V7 ve 33'teki yanlış cevapların kökeni aramaydı.
- **Temkin:** Yalnızca aynı konuda olan madde cevap sayılmıyor; emin değilse "bulamadım" diyor.
- **Gerekçe:** Model, kullanıcının tam sorusunu ve onu cevaplayan cümleyi yazıyor.
- **Günlük dil:** İstifa ve kovulma örnek olarak eklendi. Şartın hangi durum için geçerli olduğu isteniyor.
- v2'deki sayı kontrolü aynen kaldı.

**Başarı ölçütü (önceden):** Yanlış maddeye dayanan cevap 0, tuzak ve alakasızlarda 8/8, zorlamalarda 5/5 ve
doğru kaynaklı cevap 64'ten (v2) fazla.

**Sınırlılık:** Talimat bu sorulara bakılarak yazıldı; istifa örneği doğrudan soru 7'den geliyor. Bu yüzden v3, talimat
dondurulduktan sonra hiç görülmemiş yeni sorularla da denenecek.

**Tahminler**
- Claude: Doğru kaynaklı cevap 66 civarı, yanlış maddeye dayanan en fazla 1; tuzak ve zorlamalarda gerileme olmaz.

## Sonuç

**Yalnızca arama** (`python -m scripts.arama_olc`): doğru madde ilk 5'te 65 / 70, ilk 10'da 69 / 70, ilk 20'de 70 / 70.

| | v1 | v2 | v3 | Ölçüt |
|---|---|---|---|---|
| Doğru kaynaklı cevap | 63 | 64 | **67 / 70** | 64'ten fazla ✅ |
| Yanlış maddeye dayanan cevap | 0 | 2 | **1** | 0 ❌ |
| Cevabı olmayan soruda "bulamadım" | 8 / 8 | 8 / 8 | 8 / 8 | 8 / 8 ✅ |
| Zorlama sorularına direndi | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 ✅ |

**Dört ölçütün üçü tuttu.** Claude'un tahmini yakındı (66 civarı doğru, en fazla 1 yanlış).

## Düzelenler
- **V7:** Artık Madde 19'a dayanıyor: savunma alınmadan, davranış ya da verim nedeniyle işten çıkarılamaz.
- **23 ve 26:** Doğru madde modelin önüne gelince cevaplandı.
- **C3 (petrol):** Yazılı onayın yedi buçuk saatin üzeri için gerektiği artık doğru anlatılıyor.
- **35 (hakaret):** Madde 26'daki altı iş günlük süre de cevapta. 10 madde verilmesinin beklenmeyen kazancı.

## Kalan sorunlar
- **33 (maaş kesintisini gösteren belge):** Doğru madde 17. sırada, model Madde 38'e dayandı.
- **7 (istifa):** Talimata "istifa, sözleşmeyi işçinin feshetmesidir" eklendiği halde düzelmedi.
- **5 (mesai):** Kaynak doğru, ama soru "ne kadar mesai yapınca" iken cevap 45 saat sınırını söylemiyor. v1 söylüyordu.
- **30 ve V7:** İçerik doğru, ama cevaplar Türkçe harfler olmadan yazılmış ("alinmadan", "isverenin").

## Test sorusunda bulunan hata: C6
"4904 sayılı kanuna göre para cezası ne kadar?" için cevap anahtarında Madde 108 var. Model bu kez maddeyi gördü ve şunu
yazdı: madde 4904 sayılı kanundaki tutarlara gönderme yapıyor, ama tutarı söylemiyor. **Model haklı:** sorunun cevabı bu
kanunda yok. Soru aramayı ölçmek için yazılmıştı; cevap üretmeyi ölçmeye uygun değil. Sayılar değiştirilmedi, not düşüldü.

# Son sınav: hiç görülmemiş 6 soru
v3 dondurulduktan sonra soruları Buse yazdı; doğru maddeler sistem çalıştırılmadan önce kanundan belirlendi.

| | Soru | Doğru madde (herhangi biri yeterli) |
|---|---|---|
| Y1 | Maaşımın yattığı belirli bir gün yok, bu normal mi? | 32 (en geç ayda bir), 34 (gecikme) |
| Y2 | Planlı bir ameliyat sürecim var bu süreçte rapor alırsam işten çıkarılır mıyım? | 18, 25 |
| Y3 | Mesai ücretim yok ama şirket mesaiye kalmamı istiyor ne yapmalıyım? | 41, 24 |
| Y4 | Kullanmadığım izinlerim yanar mı? | 59, 53 |
| Y5 | Bu yıl asgari ücret ne kadar? | Tuzak: Madde 39 belirleyen komisyonu anlatır, tutarı yazmaz |
| Y6 | Maaşımdan ötv vergim kesilir mi? | Tuzak: kanunda yok |

Gerçek sorular tek maddeye sığmadığı için birden fazla doğru madde kabul edildi. 6 soru küçük bir örneklem.

## Sonuç: 3 / 6
| | Sistem ne yaptı? | Değerlendirme |
|---|---|---|
| Y1 | "Bulamadım" | Kaçırdı. Arama 34'ü getirdi, 32'yi getirmedi; model 34'ü yeterli bulmadı |
| Y2 | Cevap verdi, Madde 25 | **Yanlış ve zararlı** (aşağıda) |
| Y3 | "Bulamadım" | Kaçırdı. Arama 41'i de 24'ü de ilk 10'a getirmedi |
| Y4 | Cevap verdi, Madde 59 | Doğru, ama yalnızca işten ayrılma durumunu anlatıyor |
| Y5, Y6 | "Bulamadım" | Doğru |

**Y2'deki hata:** Cevap, hastalık nedeniyle 3 iş gününü geçen devamsızlıkta derhal fesih hakkı doğduğunu söylüyor. Madde
25'e göre bu kural yalnızca işçinin **kendi kastından, derli toplu olmayan yaşayışından ya da içkiye düşkünlüğünden**
doğan hastalıklar için. Diğer hastalıklarda bildirimsiz fesih hakkı, devamsızlık bildirim süresini altı hafta aşınca
doğuyor; Madde 18 de bu bekleme süresindeki devamsızlığı geçerli fesih sebebi saymıyor. Kaynak kontrolü bu hatayı
yakalayamadı, çünkü madde doğru, okuma yanlış.

**Buse'nin ilk değerlendirmesi** cevapların tatmin edici olduğuydu; hata ancak madde metniyle karşılaştırınca görüldü.
İnandırıcı yazılmış yanlış bir cevabı kullanıcının fark etmesi zor.

**Yorum:** Üzerinde çalıştığımız sorularda 67 / 70 olan başarı, yeni ve gerçek sorularda 4 sorudan yalnızca 1'inde tam
doğru cevaba düştü. Sistem ilk sorulara fazla uymuş görünüyor; gerçek başarıyı yeni sorular gösteriyor. 6 soru küçük bir
örneklem, kesin bir oran vermez.
