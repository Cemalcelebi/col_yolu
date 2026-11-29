# Öneri / izleme karnesi — 29 Kas 2026 (ERKEN KARNE, KANIT DEĞİL)

Son kapanışlar: ABD 27 Kas 2026, BIST 27 Kas 2026. Kaynak: Yahoo günlük kapanış. Üreten: `python karne.py`.
İki rapordaki ve 9 Kas canlı taramalardaki **her ad** burada; alınmayanlar ve elenenler dahil.

## 1. Grup özeti

**ABD** (endeks: IWM; sepet: emsal sepeti (7))

| Grup | Ref. | n | Ort. | Medyan | IWM | Sepet | Ort. fazla (endeks) | Endeksi geçen | Sepeti geçen | Medyan en büyük düşüş |
|---|---|---|---|---|---|---|---|---|---|---|
| izleme 1-3 | 3 Kas | 3 | −%37,2 | −%42,5 | −%2,1 | −%27,8 | −%35,0 | 0 / 3 | 1 / 3 | −%42,5 |
| mevcut dörtlü | 3 Kas | 4 | −%20,3 | −%28,3 | −%2,1 | −%27,8 | −%18,1 | 1 / 4 | 2 / 4 | −%35,5 |
| elenenler | 3 Kas | 12 | +%0,5 | −%28,7 | −%2,1 | −%27,8 | +%2,6 | 3 / 12 | 6 / 12 | −%40,0 |
| diğer taranan | 3 Kas | 9 | −%24,8 | −%27,5 | −%2,1 | −%27,8 | −%22,6 | 1 / 9 | 5 / 9 | −%35,4 |
| emsal sepeti | 3 Kas | 7 | −%27,8 | −%27,1 | −%2,1 | −%27,8 | −%25,7 | 0 / 7 | 4 / 7 | −%35,0 |
| canlı tarama 9 Kas | 9 Kas | 2 | −%20,8 | −%20,8 | −%3,1 | −%20,8 | −%17,7 | 0 / 2 | 1 / 2 | −%31,1 |

**BIST** (endeks: XU100; sepet: karnedeki bütün BIST adları (eş ağırlık))

| Grup | Ref. | n | Ort. | Medyan | XU100 | Sepet | Ort. fazla (endeks) | Endeksi geçen | Sepeti geçen | Medyan en büyük düşüş |
|---|---|---|---|---|---|---|---|---|---|---|
| izleme 1-3 | 4 Kas | 3 | −%6,4 | −%2,5 | −%4,4 | +%1,0 | −%2,1 | 2 / 3 | 1 / 3 | −%12,4 |
| izleme listesi | 4 Kas | 7 | −%6,5 | −%10,0 | −%4,4 | +%1,0 | −%2,1 | 2 / 7 | 2 / 7 | −%20,1 |
| elenenler | 4 Kas | 26 | +%4,7 | −%4,7 | −%4,4 | +%1,0 | +%9,0 | 13 / 26 | 10 / 26 | −%18,6 |
| referans | 4 Kas | 1 | −%2,9 | −%2,9 | −%4,4 | +%1,0 | +%1,5 | 1 / 1 | 0 / 1 | −%17,8 |
| diğer taranan | 4 Kas | 3 | −%8,6 | −%6,2 | −%4,4 | +%1,0 | −%4,2 | 0 / 3 | 0 / 3 | −%13,1 |
| canlı tarama 9 Kas | 9 Kas | 2 | −%3,2 | −%3,2 | −%6,3 | −%8,1 | +%3,1 | 2 / 2 | 2 / 2 | −%12,3 |

n = ölçülen / toplam ad. İsabet = karşılaştırmayı geçen ad sayısı. 'mevcut dörtlü' izleme 1-3 ve elenenlerle örtüşür (DGXX, AIB, VIVO).
Duyarlılık: ABD elenenler, raporun §1 kısa listesi + NUAI, SLNH (POLA, BEEM, NVVE hariç): n = 9, ort. +%13,5, medyan −%23,2.

## 2. Alınan iki ad

| Ad | Rapor ref. kapanışı | Son kapanış | Rapordan beri | Endeks / sepet | Fazla (endeks / sepet) | En büyük düşüş | Alımdan beri |
|---|---|---|---|---|---|---|---|
| DGXX | 2,27 $ (3 Kas) | 1,95 $ (27 Kas) | −%14,1 | −%2,1 / −%27,8 | −%12,0 / +%13,7 | −%18,9 | −%3,0 (2,01 $'den) |
| YEOTK | 24,32 TL (4 Kas) | 26,26 TL (27 Kas) | +%8,0 | −%4,4 / +%1,0 | +%12,3 / +%7,0 | −%12,1 | +%2,4 (25,64 TL'den; endeks −%4,4) |

- DGXX: ort. maliyet 2,01 $ (Midas ekranı); alım günleri bilinmiyor, endeks karşılaştırması yok; sepet dibinden (20 Kas kapanışı) beri DGXX +%5,4, sepet +%8,7.
- YEOTK: maliyet bildirilmedi; alım günü (6 Kas, tavan) kapanışı vekil alındı.

## 3. Dürüstlük notu (önce bunu oku)

- **Pencere çok kısa:** ABD 3 Kas → 27 Kas: 17 işlem günü, ABD 9 Kas → 27 Kas: 13 işlem günü, BIST 4 Kas → 27 Kas: 17 işlem günü, BIST 9 Kas → 27 Kas: 14 işlem günü. Bu sürede hiçbir tez sınanmış olmaz.
- **n çok küçük:** izleme 1-3 grubunda pazar başına 3 ad var; tek bir ad ortalamayı belirler.
- **ABD, ortak hareket:** 3 Kas kapanışından beri IWM −%2,1, emsal sepeti (7) −%27,8. Sepetin pencere içi dibi 20 Kas (−%33,6); dipten beri sepet +%8,7, IWM +%6,7. Dipten ya da dip yakınından alınan her ad bu ortak tepkiyle artıda görünür; karşılaştırmayı aşmayan getiri seçimin değil pazarın getirisidir.
- **BIST, ortak hareket:** 4 Kas kapanışından beri XU100 −%4,4, karnedeki bütün BIST adları (eş ağırlık) +%1,0. Adların çoğu birlikte hareket etti; karşılaştırmayı aşmayan getiri seçimin değil pazarın getirisidir.
- **ABD, izleme 1-3 eksi elenenler:** fark −%37,7 puan (n = 3 ve 12, 17 gün). Bu penceredeki adlar arası dağılım (std) %67,1; farkın standart hatası %43,3; z = −0,9 (2'nin altı şanstan ayrılmaz). Aylık std %20-25 varsayımıyla aynı pencerede standart hata %11,6-%14,5. Bu büyüklükte bir fark her ay gerçekten olsaydı bile, ayda 3 adla ayırt etmek için yaklaşık 1-2 ay gerekirdi.
- **BIST, izleme 1-3 eksi elenenler:** fark −%11,1 puan (n = 3 ve 26, 17 gün). Bu penceredeki adlar arası dağılım (std) %27,5; farkın standart hatası %16,7; z = −0,7 (2'nin altı şanstan ayrılmaz). Aylık std %20-25 varsayımıyla aynı pencerede standart hata %11,0-%13,7. Bu büyüklükte bir fark her ay gerçekten olsaydı bile, ayda 3 adla ayırt etmek için yaklaşık 10-15 ay gerekirdi.
- **Kapsam:** 76 satırın hepsi ölçüldü; eksik ya da işlemi durmuş ad yok.
- **Sonuç:** bu tablo bir yön göstergesi değil, ayda bir güncellenecek kaydın ilk satırıdır. Hiçbir grup farkı şanstan ayrılmıyor.

**Fark şanstan ne zaman ayrılır? (basit hesap)** Gereken seçim-ay sayısı N = (2,8 × σ / Δ)²; σ = bir mikro-cap'in aylık getirisinin adlar arası std'si, Δ = seçilenlerin aylık fazla getirisi, 2,8 = %5 anlamlılık + %80 güç. İki küçük grup birbiriyle kıyaslanırsa N iki katına çıkar.

| σ (aylık) | Δ (aylık fazla) | N (endekse karşı) | N (iki küçük grup, grup başına) | Ayda 2 seçimle | Ayda 3 seçimle |
|---|---|---|---|---|---|
| %20,0 | %5,0 / ay | 126 | 251 | 63 ay | 42 ay |
| %20,0 | %10,0 / ay | 32 | 63 | 16 ay | 11 ay |
| %20,0 | %20,0 / ay | 8 | 16 | 4 ay | 3 ay |
| %25,0 | %5,0 / ay | 196 | 392 | 98 ay | 66 ay |
| %25,0 | %10,0 / ay | 49 | 98 | 25 ay | 17 ay |
| %25,0 | %20,0 / ay | 13 | 25 | 7 ay | 5 ay |

Aynı sektördeki adlar birlikte oynar; bağımsız gözlem sayısı ad sayısından azdır, süreler alt sınırdır. Aylık 5 puanlık gerçek bir üstünlük bile yıllarca veri ister; ancak 20 puan / ay gibi çok büyük bir fark bir yıl içinde görünür.

## 4. Ad ad tablo

**ABD** (son kapanış 27 Kas; para $)

| Ad | Rol | Ref. | Ref. kapanış | Son kapanış | Getiri | IWM | Fazla (endeks) | Fazla (sepet) | En büyük düşüş |
|---|---|---|---|---|---|---|---|---|---|
| DGXX | izleme 1-3, mevcut dörtlü | 3 Kas | 2,27 | 1,95 | −%14,1 | −%2,1 | −%12,0 | +%13,7 | −%18,9 |
| DUOT | izleme 1-3 | 3 Kas | 6,16 | 2,78 | −%55,0 | −%2,1 | −%52,8 | −%27,2 | −%58,0 |
| AIB | izleme 1-3, mevcut dörtlü | 3 Kas | 0,87 | 0,50 | −%42,5 | −%2,1 | −%40,4 | −%14,7 | −%42,5 |
| QMLS | mevcut dörtlü | 3 Kas | 3,54 | 1,99 | −%43,8 | −%2,1 | −%41,6 | −%16,0 | −%46,0 |
| VIVO | mevcut dörtlü, elenenler | 3 Kas | 1,60 | 1,91 | +%19,4 | −%2,1 | +%21,5 | +%47,2 | −%28,4 |
| GPUS | elenenler | 3 Kas | 0,17 | 0,15 | −%11,8 | −%2,1 | −%9,6 | +%16,0 | −%31,6 |
| BGDE | elenenler | 3 Kas | 3,15 | 2,42 | −%23,2 | −%2,1 | −%21,0 | +%4,6 | −%37,7 |
| DRK | elenenler | 3 Kas | 1,86 | 1,22 | −%34,2 | −%2,1 | −%32,1 | −%6,4 | −%35,3 |
| PWCM | elenenler | 3 Kas | 0,57 | 0,35 | −%38,4 | −%2,1 | −%36,3 | −%10,6 | −%38,8 |
| SGRX † | elenenler | 3 Kas | 0,76 | 2,30 | +%204,2 | −%2,1 | +%206,4 | +%232,0 | −%52,1 |
| SOBR | elenenler | 3 Kas | 0,04 | 0,03 | −%25,6 | −%2,1 | −%23,4 | +%2,2 | −%52,0 |
| POLA | elenenler | 3 Kas | 0,52 | 0,26 | −%50,0 | −%2,1 | −%47,9 | −%22,2 | −%55,8 |
| BEEM | elenenler | 3 Kas | 0,80 | 0,54 | −%31,9 | −%2,1 | −%29,7 | −%4,1 | −%40,2 |
| NVVE | elenenler | 3 Kas | 0,76 | 0,50 | −%34,1 | −%2,1 | −%32,0 | −%6,3 | −%39,9 |
| NUAI | elenenler | 3 Kas | 2,78 | 4,92 | +%77,0 | −%2,1 | +%79,1 | +%104,8 | −%41,4 |
| SLNH | elenenler | 3 Kas | 0,57 | 0,31 | −%45,6 | −%2,1 | −%43,5 | −%17,8 | −%46,6 |
| HOST | diğer taranan | 3 Kas | 2,59 | 1,86 | −%28,2 | −%2,1 | −%26,0 | −%0,4 | −%40,9 |
| SLNG | diğer taranan | 3 Kas | 4,32 | 3,47 | −%19,7 | −%2,1 | −%17,5 | +%8,1 | −%21,8 |
| VIP | diğer taranan | 3 Kas | 1,18 | 0,60 | −%49,2 | −%2,1 | −%47,0 | −%21,4 | −%51,7 |
| TSSI | diğer taranan | 3 Kas | 7,03 | 4,86 | −%30,9 | −%2,1 | −%28,7 | −%3,1 | −%35,8 |
| IPWR | diğer taranan | 3 Kas | 2,47 | 1,79 | −%27,5 | −%2,1 | −%25,4 | +%0,3 | −%30,0 |
| TGEN | diğer taranan | 3 Kas | 1,88 | 1,91 | +%1,6 | −%2,1 | +%3,7 | +%29,4 | −%30,6 |
| PPSI | diğer taranan | 3 Kas | 2,46 | 2,09 | −%15,0 | −%2,1 | −%12,9 | +%12,8 | −%20,3 |
| ZSQR | diğer taranan | 3 Kas | 3,73 | 1,88 | −%49,5 | −%2,1 | −%47,3 | −%21,7 | −%53,5 |
| AGPU | diğer taranan | 3 Kas | 7,56 | 7,21 | −%4,6 | −%2,1 | −%2,5 | +%23,2 | −%35,4 |
| CRWV | emsal sepeti | 3 Kas | 53,74 | 44,15 | −%17,8 | −%2,1 | −%15,7 | +%10,0 | −%35,0 |
| NBIS | emsal sepeti | 3 Kas | 151,64 | 89,46 | −%41,0 | −%2,1 | −%38,9 | −%13,2 | −%47,4 |
| APLD | emsal sepeti | 3 Kas | 17,81 | 12,99 | −%27,1 | −%2,1 | −%24,9 | +%0,7 | −%35,8 |
| IREN | emsal sepeti | 3 Kas | 24,46 | 13,61 | −%44,4 | −%2,1 | −%42,2 | −%16,6 | −%51,7 |
| WULF | emsal sepeti | 3 Kas | 12,53 | 10,77 | −%14,0 | −%2,1 | −%11,9 | +%13,8 | −%26,3 |
| CIFR | emsal sepeti | 3 Kas | 8,12 | 5,68 | −%30,0 | −%2,1 | −%27,9 | −%2,3 | −%33,1 |
| CORZ | emsal sepeti | 3 Kas | 14,24 | 11,36 | −%20,2 | −%2,1 | −%18,1 | +%7,6 | −%25,7 |
| CENX | canlı tarama 9 Kas | 9 Kas | 36,62 | 31,32 | −%14,5 | −%3,1 | −%11,4 | +%6,3 | −%22,9 |
| AEHR | canlı tarama 9 Kas | 9 Kas | 59,81 | 43,60 | −%27,1 | −%3,1 | −%24,0 | −%6,3 | −%39,4 |

**BIST** (son kapanış 27 Kas; para TL)

| Ad | Rol | Ref. | Ref. kapanış | Son kapanış | Getiri | XU100 | Fazla (endeks) | Fazla (sepet) | En büyük düşüş |
|---|---|---|---|---|---|---|---|---|---|
| YEOTK | izleme 1-3 | 4 Kas | 24,32 | 26,26 | +%8,0 | −%4,4 | +%12,3 | +%7,0 | −%12,1 |
| GWIND | izleme 1-3 | 4 Kas | 17,95 | 17,50 | −%2,5 | −%4,4 | +%1,9 | −%3,5 | −%12,4 |
| EUPWR | izleme 1-3 | 4 Kas | 43,02 | 32,36 | −%24,8 | −%4,4 | −%20,4 | −%25,8 | −%33,3 |
| GESAN | izleme listesi | 4 Kas | 35,56 | 31,32 | −%11,9 | −%4,4 | −%7,6 | −%12,9 | −%21,6 |
| ORGE | izleme listesi | 4 Kas | 18,45 | 17,49 | −%5,2 | −%4,4 | −%0,8 | −%6,2 | −%12,4 |
| VBTYZ | izleme listesi | 4 Kas | 20,80 | 17,45 | −%16,1 | −%4,4 | −%11,7 | −%17,1 | −%22,7 |
| FORTE | izleme listesi | 4 Kas | 77,70 | 84,50 | +%8,8 | −%4,4 | +%13,1 | +%7,8 | −%12,4 |
| INDES | izleme listesi | 4 Kas | 11,09 | 8,05 | −%27,4 | −%4,4 | −%23,0 | −%28,4 | −%34,0 |
| CWENE | izleme listesi | 4 Kas | 16,36 | 19,05 | +%16,4 | −%4,4 | +%20,8 | +%15,5 | −%15,8 |
| ULUSE | izleme listesi | 4 Kas | 138,00 | 124,20 | −%10,0 | −%4,4 | −%5,6 | −%11,0 | −%20,1 |
| KONTR | elenenler | 4 Kas | 2,43 | 2,20 | −%9,5 | −%4,4 | −%5,1 | −%10,4 | −%20,7 |
| ODINE | elenenler | 4 Kas | 52,95 | 66,65 | +%25,9 | −%4,4 | +%30,2 | +%24,9 | −%37,8 |
| ANELE | elenenler | 4 Kas | 5,69 | 9,06 | +%59,2 | −%4,4 | +%63,6 | +%58,3 | −%32,1 |
| MANAS | elenenler | 4 Kas | 1,85 | 3,76 | +%103,2 | −%4,4 | +%107,6 | +%102,3 | −%34,3 |
| IEYHO | elenenler | 4 Kas | 5,84 | 9,90 | +%69,5 | −%4,4 | +%73,9 | +%68,5 | −%36,7 |
| GEREL | elenenler | 4 Kas | 21,90 | 22,30 | +%1,8 | −%4,4 | +%6,2 | +%0,9 | −%17,0 |
| NETAS | elenenler | 4 Kas | 69,30 | 45,40 | −%34,5 | −%4,4 | −%30,1 | −%35,5 | −%37,0 |
| SMRTG | elenenler | 4 Kas | 3,80 | 4,01 | +%5,5 | −%4,4 | +%9,9 | +%4,6 | −%15,4 |
| MAGEN | elenenler | 4 Kas | 4,82 | 3,35 | −%30,5 | −%4,4 | −%26,1 | −%31,5 | −%52,0 |
| ESEN | elenenler | 4 Kas | 1,97 | 1,87 | −%5,1 | −%4,4 | −%0,7 | −%6,0 | −%19,9 |
| EMKEL | elenenler | 4 Kas | 4,86 | 5,44 | +%11,9 | −%4,4 | +%16,3 | +%11,0 | −%18,2 |
| PAPIL | elenenler | 4 Kas | 5,65 | 5,41 | −%4,2 | −%4,4 | +%0,1 | −%5,2 | −%16,0 |
| MIATK | elenenler | 4 Kas | 24,28 | 21,54 | −%11,3 | −%4,4 | −%6,9 | −%12,3 | −%14,3 |
| ARENA | elenenler | 4 Kas | 11,52 | 10,23 | −%11,2 | −%4,4 | −%6,8 | −%12,2 | −%20,9 |
| LINK | elenenler | 4 Kas | 2,70 | 2,52 | −%6,7 | −%4,4 | −%2,3 | −%7,6 | −%17,8 |
| EDATA | elenenler | 4 Kas | 2,98 | 3,20 | +%7,4 | −%4,4 | +%11,7 | +%6,4 | −%24,4 |
| INGRM | elenenler | 4 Kas | 206,00 | 188,80 | −%8,3 | −%4,4 | −%4,0 | −%9,3 | −%16,2 |
| ALFAS | elenenler | 4 Kas | 23,00 | 22,10 | −%3,9 | −%4,4 | +%0,5 | −%4,9 | −%16,9 |
| SAYAS | elenenler | 4 Kas | 32,68 | 41,28 | +%26,3 | −%4,4 | +%30,7 | +%25,3 | −%12,9 |
| KRONT | elenenler | 4 Kas | 16,92 | 14,72 | −%13,0 | −%4,4 | −%8,6 | −%14,0 | −%18,9 |
| ATATP | elenenler | 4 Kas | 213,00 | 177,00 | −%16,9 | −%4,4 | −%12,5 | −%17,9 | −%24,9 |
| FONET | elenenler | 4 Kas | 3,82 | 3,84 | +%0,5 | −%4,4 | +%4,9 | −%0,5 | −%16,1 |
| KFEIN | elenenler | 4 Kas | 5,14 | 4,65 | −%9,5 | −%4,4 | −%5,2 | −%10,5 | −%15,3 |
| ESCOM | elenenler | 4 Kas | 3,62 | 3,13 | −%13,5 | −%4,4 | −%9,2 | −%14,5 | −%17,9 |
| DGATE | elenenler | 4 Kas | 45,60 | 38,80 | −%14,9 | −%4,4 | −%10,5 | −%15,9 | −%24,8 |
| PENTA | elenenler | 4 Kas | 9,00 | 9,28 | +%3,1 | −%4,4 | +%7,5 | +%2,1 | −%11,1 |
| ASTOR | referans | 4 Kas | 165,70 | 160,90 | −%2,9 | −%4,4 | +%1,5 | −%3,9 | −%17,8 |
| ARDYZ | diğer taranan | 4 Kas | 53,80 | 45,84 | −%14,8 | −%4,4 | −%10,4 | −%15,8 | −%29,3 |
| TCELL | diğer taranan | 4 Kas | 93,95 | 89,40 | −%4,8 | −%4,4 | −%0,5 | −%5,8 | −%11,5 |
| TTKOM | diğer taranan | 4 Kas | 48,90 | 45,88 | −%6,2 | −%4,4 | −%1,8 | −%7,1 | −%13,1 |
| PNLSN | canlı tarama 9 Kas | 9 Kas | 30,60 | 29,90 | −%2,3 | −%6,3 | +%4,0 | +%5,9 | −%12,2 |
| FORTE | canlı tarama 9 Kas | 9 Kas | 88,05 | 84,50 | −%4,0 | −%6,3 | +%2,2 | +%4,1 | −%12,4 |

† düzeltme: bölünme 16 Kas: SGRX.

## 5. Yöntem

- Getiri = son kapanış / referans kapanışı − 1 (Yahoo düzeltilmiş kapanış: bölünme ve temettü dahil; tabloda görünen fiyat ham kapanış).
- Referans günü: ABD raporu 3 Kas, BIST raporu 4 Kas, canlı taramalar 9 Kas kapanışı.
- Karşılaştırma aynı pencerede: ABD için IWM ve 7'li emsal sepeti (CRWV, NBIS, APLD, IREN, WULF, CIFR, CORZ; eş ağırlık); BIST için XU100 ve karnedeki bütün BIST adlarının eş ağırlıklı ortalaması.
- En büyük düşüş: pencere içinde kapanıştan kapanışa tepe-dip (gün içi fitiller yok).
- ABD elenenler listesi raporun §9'undaki tam listedir (POLA, BEEM, NVVE dahil); 'diğer taranan' = raporda tabloda olup sıralamaya girmeyen adlar.
- Roller ve tarihler karne.py içindeki KR_KURAL'dadır; yeni öneri oraya bir satır olarak eklenir.

