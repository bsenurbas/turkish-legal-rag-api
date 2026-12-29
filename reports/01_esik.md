# Karar 1: Kapsam dışı sorular ve eşik (2026-12-29)

**Sorun:** Arama her soruya 5 madde getirir, alakasız olsa bile. Dil modeli bunlardan yanlış bir hukuki cevap uydurabilir.

**Buse'nin fikri:** Sistem kendini tanıtsın, cevap veremeyeceğini söylesin ve buna embedding karar versin.

## Ölçüm
Her soru için en yakın maddenin benzerlik puanı (`python -m scripts.esik_olc`):

| Grup | Soru | En düşük | Ortanca | En yüksek |
|---|---|---|---|---|
| Cevabı kanunda olan | 70 | 0.482 | 0.652 | 0.797 |
| Alakasız | 4 | 0.352 | 0.427 | 0.495 |
| Tuzak (iş hayatıyla ilgili, bu kanunda yok) | 4 | 0.531 | 0.575 | 0.674 |

**Tahminler:** Buse: alakasızlar ayrılır, tuzaklar mutlaka karışır. Claude: alakasızlar ayrılır, en az bir tuzak karışır.
**Sonuç:** 4 tuzağın 4'ü de karıştı. Alakasızlardan biri (kira, 0.495) gerçek bir soruyu (bonservis, 0.482) geçti.

## Karar: eşik 0.45
| Eşik | Elenen alakasız | Yanlışlıkla reddedilen gerçek soru |
|---|---|---|
| **0.45** | 2 / 4 | 0 / 70 |
| 0.48 | 3 / 4 | 0 / 70 (en yakın soru 0.482) |
| 0.50 | 4 / 4 | 2 / 70 |

**Gerekçe:** Gerçek bir soruyu reddetmek daha pahalı: kullanıcı cevap alamaz ve bunu düzeltecek başka bir adım yok.
Eşiği geçen alakasız ve tuzak soruları ikinci kontrol, yani dil modeli yakalamalı. Bu henüz ölçülmedi.

**Sınırlılık:** Eşik, aynı sorulara bakılarak seçildi ve cevabı olmayan yalnızca 8 soru var.
