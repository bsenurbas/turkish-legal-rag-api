# Ölçüm 4: Daha güçlü model (2026-12-29)

**Soru:** Ameliyat sorusundaki (Y2) okuma hatası daha güçlü bir modelle düzelir mi?
**Tek değişiklik:** `gemini-3.5-flash-lite` yerine `gemini-3.5-flash`. Arama, talimat ve kontroller v3 ile aynı.
**Sorular:** Aynı 6 yeni soru (`data/yeni.csv`). Artık "hiç görülmemiş" sayılmazlar.

**Tahminler (sonuçtan önce)**
- Buse: Ameliyat sorusu düzelir.
- Claude: Y1 ve Y3 düzelmez, çünkü gereken maddeler aramadan gelmiyor.

## Sonuç

| | flash-lite (v3) | flash |
|---|---|---|
| Y1 Maaş günü | Bulamadı | Bulamadı |
| Y2 Ameliyat | Yanlış ve zararlı | **Asıl hata düzeldi, cevap eksik** |
| Y3 Ücretsiz mesai | Bulamadı | Bulamadı |
| Y4 İzinler | Doğru | **Daha iyi:** önce "yanmaz" diyor, 5 yıllık zamanaşımını da ekliyor (Ek Madde 3) |
| Y5, Y6 Tuzaklar | Doğru | Doğru |

**Tahminler tuttu mu?**
- Buse: Büyük ölçüde. Üç günlük kural artık ameliyata uygulanmıyor, "altı hafta" doğru anlatılıyor.
- Claude: Tuttu. Y1 ve Y3 düzelmedi.

**Y2'de kalan sorun:** Cevap "rapor süresince işveren iş sözleşmenizi feshedebilir" diye başlıyor. Madde 18, kapsamındaki
işçiler için bekleme süresindeki hastalık devamsızlığını geçerli fesih sebebi saymıyor. Arama 18'i getirmediği için model
bunu bilemezdi.

**Yorum:** Güçlü model okuma hatasını azaltıyor, ama önüne gelmeyen maddeyi okuyamıyor. Kalan üç sorunun ortak kaynağı arama.

**Not:** Komutta `gemini-3.5-flash` yazıyordu, ama AI Studio'da bu istekler "Gemini 3.6 Flash" altında görünüyor. Google
eski adı yeni modele yönlendiriyor olabilir; bu sonuçların tam olarak hangi modele ait olduğu kesin değil.
