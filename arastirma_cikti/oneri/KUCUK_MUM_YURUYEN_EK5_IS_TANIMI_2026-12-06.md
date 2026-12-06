# EK İŞ TANIMI 5 (DÜZELTME-5): POZ-2'nin dördüncü maddesinin yazımı - 6 Aralık 2026 gece

Ana iş tanımı ve ek 1 - 4 değişmez. DEDEKTÖR DEĞİŞMEZ. `kos` sonucu görülmedi (test EXIT 1 olduğu için koşmadı).

## Neyi neden yanlış bulduk
EK4'te POZ-2'nin dördüncü maddesi "kutunun son haftası yatay bölgenin içindedir" idi. Bu, G2' izniyle ÇELİŞİYOR (ana modelin ikinci test yazım hatası): yatay bölgeden sonra gelen, bandın içinde kalan normal (küçük olmayan) haftalar izin kadar (max(2, floor(0,20 x L))) kutuya katılır; "bir iki uzun mum bozmaz" kuralının gereği. POZ ve POZ-2b'de de kutu yatay bölgeden sonra aynı sayıda hafta sürüyor.

## POZ-2 beklentisi (dört madde; ANA eşikte TUTMAK ZORUNDA)
1. Kutu bulunur. 2. Gövde yüksekliği <= 2,50 x S. 3. Basamaktan en çok floor((2,50 - bant yüksekliği) / adım) hafta içerir (bu seride 2); kalan basamak haftaları dışarıda.
4. (yeni yazım) Kutu yatay bölgenin 12 haftasının HEPSİNİ kapsar ve yatay bölgeden sonra en çok G2' izni kadar hafta içerir (L 17'de 3).
POZ-2b'ye aynı 4. madde eklenir. Öteki beklentiler aynen.

## Sonra
test (EXIT 0) -> kos -> bağımsız iki hücre -> rapor (EK2 + EK3 rapor ekleri) -> KM_SCR/yuruyen/BITTI_YURUYEN3.md. PDF yok. Yasaklar aynen.
