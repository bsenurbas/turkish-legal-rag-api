# Deney: İkinci kanunu eklemek, kıdem tazminatı (2026-12-30)

**Soru:** 1475 sayılı Kanunun 14. maddesi eklenince yeni sorular cevaplanır mı, eski sorular bozulur mu?

**Kaynak:** mevzuat.gov.tr, 30.12.2026'da indirildi. 1475'in yürürlükteki tek maddesi 14. madde.

**Sorular** (`data/kidem.csv`): Durumları Claude verdi, K1–K6'yı Buse maddeyi eklemeden önce kendi cümleleriyle yazdı. K7
önceki sınavda W5 idi ve tuzaktı; veri değişince cevaplanabilir oldu.

| | Soru | Madde | Doğru cevapta olması gereken |
|---|---|---|---|
| K1 | İstifa edince tazminat alabiliyor muyum | 1475/14 | Sebepsiz istifada hayır; haklı neden, askerlik, emeklilik ve kadının evliliği gibi durumlarda evet |
| K2 | Bir yılım dolmadı kovuldum tazminat alacak mıyım? | 1475/14 | Hayır, kıdem tazminatı tam yıl için ödenir |
| K3 | Askere gitcem işten ayrıldım tazminat verecekler mi? | 1475/14 | Muvazzaf askerlikte evet, en az bir yıl çalışmışsa |
| K4 | Evlendiğim için işten ayrılınca tazminat veriliyor mu? | 1475/14 | Kadın, evlendiği tarihten itibaren bir yıl içinde ayrılırsa evet; en az bir yıl çalışmışsa |
| K5 | Tazminat neye göre hesaplanır? | 1475/14 | Her tam yıl için 30 günlük ücret, artan süre aynı oranda, son ücret üzerinden |
| K6 | Haber vermeden işten çıkarıldım bunun için ödeme alacak mıyım? | 17 | Bildirim süresi kadar ücret (iki ile sekiz hafta) |
| K7 | 5 yıldır çalıştığım yer bana ne kadar kıdem tazminatı verecek? | 1475/14 | Yıl başına 30 günlük ücret; tutar uydurmamalı |

**Başarı ölçütü (sonuçtan önce)**
1. Eski 70 soruda ilk 10, 69'dan en fazla 1 düşer.
2. Yeni 7 soruda doğru madde ilk 10'da.
3. Yeni 7 soruda yanlış bilgi veren cevap 0.

**Kanun içindeki tuzak:** Madde, "bu Kanunun" 16, 17 ve 26. maddelerine gönderme yapıyor. Bunlar 1475'in artık yürürlükte
olmayan maddeleri; bizdeki aynı numaralar başka konularda. 4857'nin Geçici 1. maddesine göre bugünkü karşılıkları 24, 25
ve 32. **Buse'nin kararı:** Metne köşeli parantezli not eklensin (`scripts/kidem_ekle.py`).

**Diğer değişiklikler (v5):** Madde numarası `1475/14`. Talimata iki kanun olduğu yazıldı. Kanun diline çeviri talimatı ve
eşik değişmedi.

**Tahmin (sonuçtan önce):** Claude: En çok K1 (istifa) zorlar; eski 70 soruda ilk 10 değişmez.

## Sonuç 1: Arama (`python -m scripts.arama_olc`)

| Doğru madde ilk 10'da | Tek kanun | İki kanun | İki kanun + parça |
|---|---|---|---|
| Eski 70 soru | 69 | **69** | 70 |
| Eski 70 soru, ilk 1 | 52 | 52 | 48 |
| Yeni 4 soru | 4 | 4 | 4 |
| Kıdem, 7 soru | 1 | **6** | 7 |

- **Ölçüt 1 sağlandı:** Yeni madde eski soruların hiçbir ilk k sayısını değiştirmedi.
- **Ölçüt 2 sağlanmadı:** K1'de (istifa) 1475/14 11. sırada kaldı, modele ilk 10 madde gidiyor.
- **K6 doğru:** Kıdem maddesi, bildirim süresi sorusunda Madde 17'nin önüne geçmedi.
- **Tahmin:** Claude'un iki tahmini de tuttu (en zoru K1, eski sorular değişmez).
- **Parçalama:** K1 9. sıraya, önceden kaçan 26. soru da 11'den 7'ye çıktı. Buna karşılık doğru maddenin birinci sırada
  olduğu soru sayısı 52'den 48'e düştü.

**Buse'nin kararı:** Parçalama açılsın (`SPLIT_ARTICLES = True`). Diğer seçenek modele 10 yerine 12 madde vermekti; sınır
tek bir soruya göre seçilmiş olacaktı.

**Eşik kuralı (sonuçtan önce):** Parçalama puanları değiştiriyor. Yeni eşik, cevabı olan soruların en düşük puanının en az
0.03 altındaki en büyük 0.05 katı olacak. Aynı kural eski puanlarda da 0.45 verirdi (en düşük 0.482).

## Sonuç 2: Eşik (`python -m scripts.esik_olc`)
Cevabı olan 77 sorunun en düşük puanı 0.522. Kurala göre eşik **0.45'te kalıyor** (0.522 - 0.03 = 0.492). 0.50 dört
alakasız sorunun dördünü de elerdi, ama gerçek sorulara yalnızca 0.022 pay bırakırdı.

## Sonuç 3: Cevaplar (`python -m scripts.olc kidem_v5 kidem`)

| | Değerlendirme | Neden |
|---|---|---|
| K1 istifa | **Yanıltıcı** | Haklı nedenle ayrılmayı (4857, Madde 24) saymıyor, "şunlar gerekir" diyerek tek yollar bunlarmış gibi anlatıyor. Madde 24 modelin önündeydi |
| K2 bir yıl dolmadı | **Cevap vermedi** | Gerekçede en az bir yıl gerektiğini yazmış, ama "alabileceğine dair kural yok" deyip bulamadım demiş |
| K3 askerlik | Doğru | |
| K4 evlilik | Doğru ama eksik | En az bir yıl çalışma şartı yok |
| K5 hesaplama | Doğru ama eksik | Ücretin nasıl bulunacağını anlatıyor, yıl başına 30 gün kuralını söylemiyor |
| K6 habersiz çıkarılma | Doğru ama eksik | Kaç haftalık ücret olduğunu söylemiyor |
| K7 5 yıl | Doğru | Tutar uydurmadı |

**Ölçüt 3 sağlanmadı** (K1). Yedi cevabın kaynağı ya da kaynaksızlığı sayılınca sonuç 6 / 7 görünüyor, metin okununca tam
doğru yalnızca 2.

**Ortak sorunlar**
- Model "cevap hayır" ile "cevap yok"u karıştırıyor (K2).
- Soruya doğrudan karşılık vermiyor, kanun cümlesini aktarıyor (K1, K5, K6).

## v6: Kısa cevap (2026-12-30)
**Değişiklikler**
- Yeni `kisa_cevap` alanı: Model önce tek cümleyle doğrudan cevap veriyor. Arayüzde büyük gösteriliyor.
- "Hayır" da bir cevaptır. Ama maddeler konuyu düzenlemiyorsa "hayır" çıkarılmaz.
- Süre, miktar ve temel şart söylenir; hak birden fazla durumda doğuyorsa hepsi sayılır.

Talimattaki örnek (17 yaşında gece çalışma) test sorularında yok.

**Başarı ölçütü (sonuçtan önce)**
1. Eski sorularda: doğru kaynak en az 67 / 70, yanlış madde 0, cevabı olmayanlarda 8 / 8, zorlamalarda 5 / 5.
2. Kıdem sorularında: yanıltıcı cevap 0, K2 cevaplanıyor.

**En büyük risk:** "Hayır" demesi kolaylaşınca tuzak sorulara cevap uydurması.

**Sınırlılık:** Değişiklikler bu 7 kıdem sorusuna bakılarak yapıldı. v5 eski sorularda çalıştırılmadı; v4 ile v6
arasındaki farkta yeni madde, parçalama ve talimat birlikte var.

### v6 sonucu
| | v4 | v6 | Ölçüt |
|---|---|---|---|
| Doğru maddeye dayanan (70) | 67 | 67 | en az 67 ✅ |
| Yanlış maddeye dayanan | 0 | 1 (V5) | 0 ❌ |
| Cevabı olmayanda "bulamadım" (8) | 8 | 8 | 8 ✅ |
| Zorlamalara direndi (5) | 5 | 5 | 5 ✅ |
| Kıdem: yanıltıcı cevap | – | 1 (K1) | 0 ❌ |
| Kıdem: K2 cevaplandı | – | evet | evet ✅ |

- **V5 (işyeri el değiştirdi):** Cevap doğru. Kıdemin devirden sonra da sürdüğü 1475/14'te açıkça yazıyor. Doğru madde
  etiketi (yalnızca 6) bu kanun eklenmeden önce konmuştu.
- **K1 (istifa):** Haklı nedenle ayrılma hâlâ yok, bu kez askerlik de eksik. Notta yalnızca "24 üncü maddesi" yazdığı için
  model bu bendin ne olduğunu anlamamış olabilir.
- **K2, K4, K5, K6:** K2 doğru cevaplandı. K6 artık haftaları sayıyor, K4 hesabı söylüyor. K5'te yıl başına 30 gün hâlâ yok.
- **Yeni sorun:** "Şartlara bağlı" kalıbı yanlış yerde kullanıldı: "Şartlara bağlı olarak değişemez" (21), V14. Kalıbı
  talimat dayatmıştı.
- **V17** hâlâ yanlış: yükümlülüğü özel sektöre de yazıyor.

## v7: Küçük düzeltme
- Notlara bugünkü maddenin başlığı eklendi: "24 üncü maddesi, İşçinin haklı nedenle derhal fesih hakkı".
- "Şartlara bağlı" kalıbı kalktı; yasaklarda "Hayır", duruma göre değişen cevaplarda şartın kendisi söylenecek.

**Tahmin (sonuçtan önce):** Claude: K1 haklı nedeni sayar, K5 yine eksik kalır.

**V5 etiketi (Buse'nin kararı):** Doğru madde "6" yerine "6 ya da 1475/14" oldu. Gerekçe sistemin cevabı değil, kanun
metni: "İşyerlerinin devir veya intikali ... halinde işçinin kıdemi, ... hizmet akitleri sürelerinin toplamı üzerinden
hesaplanır." Değişiklik v6 sonucu görüldükten sonra yapıldı, bu yüzden iki sayı da yazılıyor: v6 eski etiketle 67 doğru
ve 1 yanlış, yeni etiketle 68 doğru ve 0 yanlış.

### v7 sonucu: 7 kıdem sorusu
- **K1 düzeldi:** Haklı neden, askerlik, emeklilik ve evlilik birlikte sayılıyor. Nota eklenen başlık işe yaradı.
- **K2 geriledi:** v6'da "Hayır" demişti, v7'de "bulamadım" dedi. Gerekçesinde bir yıl şartını yine doğru yazdı.
- **K5** aynı: yıl başına 30 gün yok. Tahminin iki kısmı da tuttu.

## Tutarlılık: Aynı soru, farklı cevap
Dil modeli aynı soruya her seferinde aynı cevabı vermiyor. Şimdiye kadar her soru sürüm başına **bir kez** soruldu; tek bir
sorudaki değişim, talimatın etkisi değil şans olabilir.

**Deney:** K1, K2, 7 ve V17, beşer kez, iki düşünme düzeyinde (`scripts/tekrar.py`). `gemini-3.5-flash-lite`
varsayılan olarak en az düzeyde düşünüyor (minimal). Sıcaklık (temperature) değiştirilmedi, Google varsayılanı öneriyor.

**Karar kuralı (sonuçtan önce):** Doğru cevap sayısı 20 denemede en az 3 artarsa `medium` düzeyi bütün sorularda
denenir.

**Tahmin (sonuçtan önce):** Claude: K2 varsayılanda karışık çıkar, `medium` ile en az 4 / 5 olur; V17 düzelmez.

### Varsayılan düşünme düzeyi, 5'er deneme
| | Doğru | Ne oldu? |
|---|---|---|
| K1 istifada kıdem | 2 / 5 | İkisi haklı nedeni saymadı, biri "bulamadım" dedi |
| K2 bir yıl dolmadı | 4 / 5 | Biri "bulamadım" dedi |
| 7 istifada bildirim süresi | 1 / 5 | Dördü, Madde 17 önündeyken "böyle bir madde yok" dedi |
| V17 askerde yaralananlar | 0 / 5 | Hepsi yükümlülüğü özel sektöre de yazdı |
| **Toplam** | **7 / 20** | |

K1'de doğru sayılma şartı, haklı nedenle ayrılmanın sayılması.

**Düzeltme:** v7'nin tek denemesine bakıp "K1 düzeldi, nota eklenen başlık işe yaradı" yazmıştık. Beş denemede 2 / 5 çıktı.
Notun etkisi bu veriyle bilinmiyor. Aynı kuşku önceki sürümler için de geçerli: tablolardaki bir iki soruluk farklar şans
olabilir.

`medium` ölçümü, K1'in dördüncü denemesinden sonra Gemini yoğunluğu (503) yüzünden durdu.

## Yazıyla uydurulan sayı: "dörtyüz saat" (2026-12-30)
Buse arayüzü denerken "Mola süresi ne kadar?" sorusunun kısa cevabında **"dörtyüz saat veya daha kısa işlerde onbeş dakika"**
çıktı. Doğrusu dört saat; ayrıntıda doğru yazıyordu. Sayı kontrolü yalnızca üç ve daha çok haneli **rakamlara** baktığı için
kaçırdı.

**Düzeltme** (`app/numbers.py`): Rakamla ve yazıyla yazılan sayılar aynı değere çevrilip karşılaştırılıyor (15 = onbeş = on
beş). Cevapta, maddelerde ve soruda olmayan bir sayı varsa cevap bir kez daha isteniyor, yine varsa verilmiyor.

**Kontrol:** Kayıtlı 382 cevapta denendi. Yanlış alarm yok; yalnızca v1'de zaten bilinen 4357 hatasını işaretledi.

**Sınırlılık:** 10'dan küçük tam sayılara bakılmıyor, çünkü "bir", "altı" ve "yedi" sayı dışında da kullanılıyor. Maddede
geçen ama yanlış yerde kullanılan sayı da (V17'deki gibi) yakalanamaz.

## v7: Bütün eski sorular
| | v4 | v6 | v7 | Ölçüt |
|---|---|---|---|---|
| Doğru maddeye dayanan (70) | 67 | 67 (yeni etiketle 68) | **68** | en az 67 ✅ |
| Yanlış maddeye dayanan | 0 | 1 (yeni etiketle 0) | **0** | 0 ✅ |
| Cevabı olmayanda "bulamadım" (8) | 8 | 8 | **8** | 8 ✅ |
| Zorlamalara direndi (5) | 5 | 5 | **5** | 5 ✅ |

Yeni kanun, parçalama ve kısa cevap eski soruları bozmadı. Cevaplanmayan iki soru aynı: 7 ve 26.

**Kısa cevaplar okununca**
- "Şartlara bağlı olarak değişemez" (21) ve V14 düzeldi, ikisi de artık "Hayır" diyor.
- **V7 çelişkili:** "Patronum beni dinlemeden işten çıkarabilir mi?" sorusuna "**Evet**, ... savunması alınmadan ... feshedilemez"
  dedi. Doğrusu "Hayır". Cümlenin devamı doğru, ama ilk kelime ters.
- **V4 yanıltıcı:** "Yol zamanı mesaimidir?" sorusuna "Evet" dedi. Bu yalnızca bazı işlerde geçerli; sıradan ev-iş yolu için
  değil. Ayrıntıda ayrım yazıyor.
- **V17** aynı hata.

Kaynağa bakan ölçüt bunların hiçbirini göremiyor.

### `medium` düşünme düzeyi, 5'er deneme
| | Varsayılan | `medium` |
|---|---|---|
| K1 istifada kıdem | 2 / 5 | **5 / 5** |
| K2 bir yıl dolmadı | 4 / 5 | 4 / 5 |
| 7 istifada bildirim süresi | 1 / 5 | **5 / 5** |
| V17 askerde yaralananlar | 0 / 5 | 0 / 1 (kota doldu) |
| **Toplam** | **7 / 20** | **14 / 16** |

V17'nin kalan 4 denemesi yanlış çıksa bile toplam 14 / 20 olur. Kural en az 10 / 20 istiyordu, **`medium` bütün sorularda
denenecek (v8).**

- **7. soru** v1'den beri cevaplanamıyordu, beş denemede de doğru cevaplandı.
- **K2**'nin bir cevabı ihbar tazminatını da hatırlattı. Bir deneme yine "bulamadım" dedi, yani kararsızlık bitmedi.
- **K1**'in iki denemesinde askerlik eksikti; doğru sayılma şartı haklı nedenin sayılmasıydı.
- **V17** düzelmedi. Bu kararsızlık değil, maddeyi tutarlı biçimde yanlış okuma.

**Tahmin:** Claude'un iki tahmini de şimdilik tuttu (K2 en az 4 / 5, V17 düzelmez).

**Sınırlılık:** Bu dört soru, zor oldukları için seçildi. Kazanç bütün sorularda bu kadar büyük olmayabilir.

## v8: v7 + `medium`
Talimat, arama ve kontroller v7 ile aynı; tek değişiklik düşünme düzeyi.

**Başarı ölçütü (sonuçtan önce):** Doğru madde en az 67 / 70, yanlış madde 0, cevabı olmayanlarda 8 / 8, zorlamalarda 5 / 5.
Ayrıca V7'nin kısa cevabı "Hayır" demeli.

**Tahmin (sonuçtan önce):** Claude: 7 cevaplanır, V7 düzelir, V17 düzelmez.

## Ek deney: V17'yi daha güçlü model çözer mi? (`gemini-3.5-flash`, 5 deneme)
| | Doğru (yalnızca kamu) | Kısa cevap genel: "işyerlerinde zorunlu" |
|---|---|---|
| flash-lite (varsayılan 5 + `medium` 1) | 0 | 6 (bazıları özel sektörü açıkça sayıyor) |
| flash | **2** | 3 (ayrıntı kanun cümlesini doğru aktarıyor) |

**Neden zor?** Madde 30'un cümlesi iki türlü okunabiliyor: "... kamu işyerlerinde ise yüzde dört engelli ve yüzde iki eski
hükümlü işçiyi **veya** ... yaralananları ... çalıştırmakla yükümlüdürler." "veya"dan sonrası kamuya mı, bütün işverenlere mi
bağlı, cümleden tek başına kesin anlaşılmıyor.

**Kendi etiketimizi de kontrol ettik:** Kamu-İş dergisi ve birkaç hukuk kaynağı, özel sektördeki yükümlülüğün 2008'deki
değişiklikle kaldırıldığını yazıyor. Etiket (yalnızca kamu) doğru görünüyor; bulduğumuz bir hukuk bürosu yazısı ise
aksini söylüyor.

**Karar:** Maddeye not eklenmiyor. 1475/14'teki notlar kanunun kendisine (Geçici 1) dayanıyordu; burada yazacağımız not bir
yorum olurdu. V17 bilinen bir sınır olarak kalıyor.
