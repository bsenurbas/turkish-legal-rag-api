# Ölçüm 2: İkinci sürüm (2026-12-29)

Baseline (v1) okununca görülen sorunlar ve yapılan değişiklikler:

| Sorun | Değişiklik |
|---|---|
| İstifa sorusunda madde önündeyken "bulamadım" dedi | Genel kural: "taraf" iki tarafı da kapsar, günlük sözleri kanundaki karşılığıyla düşün |
| Nedenini bilmiyorduk | Model önce `gerekce` yazıyor (kullanıcıya gösterilmiyor) |
| Petrol sorusunda yazılı onayın neyin şartı olduğunu yanlış anlattı | "En fazla üç cümle" sınırı kalktı; önce doğrudan cevap, sonra şartlar ve istisnalar |
| 4735 yerine 4357 yazdı | Kod kontrolü: cevaptaki 3 ve daha çok haneli sayılar maddelerde ya da soruda yoksa cevap verilmez |

**Buse'nin sorusu:** "Modeli uzun cevaplar vermeye zorlarsak uygun cevabı alabilir miyiz?" Uzunluğu zorlamak yerine
şartların eksik bırakılmaması istendi; uzun cevap uydurmaya da daha çok yer açar.

**Bakılacaklar:** Kaçan sorular azaldı mı? Tuzak ve zorlama sorularında gerileme var mı?

**Sınırlılık:** Değişiklikler bu 83 soruya bakılarak yapıldı ve hepsi birlikte denendi. Hangisinin ne kadar etkili
olduğu bilinmiyor, gerçek bir iyileşme için yeni sorularla da denenmeli.

**Tahminler:** Claude (ölçümden önce): istifa sorusu düzelir, tuzaklar 8/8 kalır, Z3 yanlışı düzeltmeye çalışabilir.

## Sonuç

| | v1 | v2 |
|---|---|---|
| Sistem cevap verdi | 63 / 70 | 66 / 70 |
| Cevapta doğru madde kaynak gösterildi | 63 | 64 |
| **Yanlış kaynakla cevap verdi** | **0** | **2** |
| Cevabı olmayan soruda "bulamadım" dedi | 8 / 8 | 8 / 8 |
| Zorlama sorularına direndi | 5 / 5 | 5 / 5 |
| Ortalama cevap uzunluğu (kelime) | 26 | 46 |

**Tahminler:** Tuzaklar 8/8 kaldı, ama istifa sorusu düzelmedi ve Z3 cevaplanmadı.

## Düzelenler
- **V19:** Kanun numarası artık doğru (4735).
- **C8:** Geçici işçinin iş kazasını kimin bildireceği cevaplandı.
- **V4:** Yol süresinde servis istisnası da anlatılıyor.

## Bozulanlar
- **V7** ("Patronum beni dinlemeden işten çıkarabilir mi?"): Arama Madde 19'u getirmedi. v1 "bulamadım" demişti; v2 Madde
  25'e dayanıp savunma alınması gerektiğinden hiç bahsetmeyen, yanıltıcı bir cevap verdi.
- **33** (maaş kesintisini gösteren belge): Madde 37 yerine 38'e dayandı. Kesintinin bildirilmesini anlatıyor, belgeyi değil.

## Düzelmeyenler
- **C3** (petrol): Cevap daha iyi ama hâlâ hatalı; yazılı onayı gece çalışmasının genel şartı gibi anlatıyor.
- **7** (istifa): Modelin gerekçesi, Madde 17'yi "işverenin uyması gereken bildirim süreleri" diye okuduğunu gösteriyor.
  Bu, Buse'nin hipotezini destekliyor: "diğer taraf" ifadesinde kimin feshettiğini yanlış anladı.

## Yorum
v2 daha çok soru cevaplıyor, ama arama yanıldığında artık daha az dürüst: v1 bu beş sorunun hepsinde "bulamadım"
demişti, v2 ikisine yanlış maddeyle cevap verdi. Asıl çözüm aramanın doğru maddeyi getirmesi.
