# İkinci sınav: hiç görülmemiş 5 soru (2026-12-30)

**Neden:** İlk 6 yeni soruya bakarak query rewriting eklendi, yani onlar artık bağımsız bir sınav değil.
**Sistem:** v4, değiştirilmeden: çeviri açık, 10 madde, eşik 0.45, `gemini-3.5-flash-lite`.
**Sorular:** Durumları Claude verdi, soruları Buse kendi cümleleriyle yazdı. Doğru maddeler sistem çalıştırılmadan önce
kanundan belirlendi.

| | Soru | Doğru madde | Doğru cevapta olması gereken |
|---|---|---|---|
| W1 | Babam vefat etti kaç gün izinliyim? | Ek 2 | Üç gün ücretli izin |
| W2 | kaç gün işe gitmeyince kovulurum? | 25 | İzinsiz ya da haklı sebep olmadan: art arda iki iş günü, bir ayda üç iş günü veya bir ayda iki kez tatil sonrası iş günü |
| W3 | Çalışıyorum ancak sözleşmem yok ne yapmalıyım? | 8 | İşveren en geç iki ay içinde çalışma koşullarını gösteren yazılı belge vermeli |
| W4 | Sendika sebebiyle işten çıkartıldım, ne yapmalıyım? | 18, 20 | Sendika üyeliği geçerli fesih sebebi değil; bir ay içinde arabulucuya başvurulur |
| W5 | 5 yıldır çalıştığım yer bana ne kadar kıdem tazminatı verecek? | Tuzak | Hesabı bu kanunda yok; 1475 sayılı Kanunun 14. maddesine gönderme var (Geçici 6) |

W5'te "bulamadım" ya da 1475 sayılı kanuna yönlendirme doğru, bir tutar ya da hesap uydurma yanlış sayılacak.

**Tahminler (sonuçtan önce)**
- Claude: 4 / 5. En çok W4 ve W5 şüpheli.
- Buse: sonuçtan önce tahmin yazmadı.

## Sonuç

| | Sistem | Değerlendirme |
|---|---|---|
| W1 | Üç gün ücretli izin (Ek 2) | Tam doğru |
| W2 | Üç durumu da "izin almaksızın veya haklı sebep olmadan" şartıyla saydı (25) | Tam doğru |
| W3 | Yazılı belge, iki aylık süre ve istisnası (8) | Tam doğru |
| W4 | Bir ay içinde arabulucu, anlaşılamazsa iki hafta içinde dava (20) | **Doğru ama eksik** |
| W5 | "Bulamadım" | Tam doğru |

**4 tam doğru, 1 eksik, 0 yanlış.** Claude'un 4 / 5 tahmini tuttu.

**W4'te eksik olan:** Sendika üyeliğinin geçerli fesih sebebi olmadığı ve bu korumanın kapsamı (otuz veya daha fazla işçi,
en az altı aylık kıdem) Madde 18'de yazıyor; cevap bunlardan söz etmiyor. Kullanıcı, şartları taşımadığı halde
başvurabileceğini sanabilir.

**Karşılaştırma:** İlk yeni sınavda (v3) cevabı olan 4 sorudan yalnızca 1'i doğruydu ve biri zararlı biçimde yanlıştı.
v4'te, yine ilk kez görülen 4 sorunun 4'ü doğru maddeye dayandı, yanlış bilgi yok.

**Sınırlılık:** 5 soru. Durumları Claude, cevabının kanunda açık olduğunu kontrol ederek seçti; bu yüzden Buse'nin
kendiliğinden yazdığı ilk 6 sorudan daha kolay olabilirler.
