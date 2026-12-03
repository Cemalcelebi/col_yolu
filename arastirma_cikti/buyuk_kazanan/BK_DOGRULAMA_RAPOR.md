# BK DOĞRULAMA RAPORU (mühürlü dönem: rüzgâr olayı, giriş >= 2025-04-01)

Kod: bk_dogrula.py (BK_DOGRULA v1.0 (2026-12-03)); ön kayıt BK_DOGRULAMA_ON_KAYIT.md D1-D5. Olay 2858; ay kümesi 15 (giriş ayı); bootstrap 5000, tohum 20261203.

## Kalibrasyon (D4; sonuçtan önce)
- (a) yanlış alarm (en az bir kural TUTTU): %7,20 (2000 karıştırma; sınır %10).
- (b) yakalama (p <= 0,05/7): tüm KAT 1,5 %80,2, KAT 2 %99,5; oynak KAT 1,5 %75,0, KAT 2 %99,6 (sınır KAT 2 >= %50).
- (c) oynaklık sahte kuralı TUTTU (p <= 0,05 / p <= 0,05/7): tüm %25,7 / %25,6; oynak %4,0 / %2,9 (sınır %10).

## Kural tablosu (D3)

| Kural | taban | taban n | R n | R BK / BKy | P(BK) R / dışı | P(BKy) R / dışı | KAT [%95] | p_KAT | Holm | NET puan [%95] | ham karar | KARAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | tum | 2858 | 482 | 46 / 19 | %9,5 / %10,6 | %3,9 / %4,3 | 0,90 [0,68; 1,10] | 0,8378 | geçmedi | -0,8 [-3,4; 2,3] | TUTMADI | **ÖLÇÜLEMEDİ** |
| R2 | oynak | 1688 | 336 | 50 / 28 | %14,9 / %16,1 | %8,3 / %5,8 | 0,93 [0,64; 1,27] | 0,6859 | geçmedi | -3,7 [-9,1; 2,0] | TUTMADI | **TUTMADI** |
| R3 | oynak | 1688 | 548 | 90 / 44 | %16,4 / %15,5 | %8,0 / %5,4 | 1,06 [0,81; 1,36] | 0,3627 | geçmedi | -1,7 [-7,8; 5,3] | TUTMADI | **TUTMADI** |
| R4 | oynak | 1688 | 25 | 12 / 0 | %48,0 / %15,3 | %0,0 / %6,4 | 3,13 [1,38; 5,40] | 0,0086 | geçmedi | 39,0 [11,7; 65,6] | ÖLÇÜLEMEDİ | **ÖLÇÜLEMEDİ** |
| R5 | oynak | 1688 | 225 | 45 / 17 | %20,0 / %15,2 | %7,6 / %6,1 | 1,32 [0,96; 1,67] | 0,0424 | geçmedi | 3,4 [-3,5; 10,3] | ÖLÇÜLEMEDİ | **ÖLÇÜLEMEDİ** |
| R6 | tum | 2858 | 375 | 54 / 21 | %14,4 / %9,9 | %5,6 / %4,0 | 1,46 [1,09; 1,84] | 0,0074 | geçmedi | 3,0 [-1,9; 7,5] | ÖLÇÜLEMEDİ | **ÖLÇÜLEMEDİ** |
| R7 | oynak | 1688 | 102 | 14 / 6 | %13,7 / %16,0 | %5,9 / %6,3 | 0,86 [0,45; 1,20] | 0,7876 | geçmedi | -1,8 [-8,0; 4,0] | TUTMADI | **TUTMADI** |

Mutlak paylar (60. gün r60 >= +%50 / <= -%33; R içi | R dışı): R1 %9,5 / %3,9 | %10,6 / %4,3; R2 %14,9 / %8,3 | %16,1 / %5,8; R3 %16,4 / %8,0 | %15,5 / %5,4; R4 %48,0 / %0,0 | %15,3 / %6,4; R5 %20,0 / %7,6 | %15,2 / %6,1; R6 %14,4 / %5,6 | %9,9 / %4,0; R7 %13,7 / %5,9 | %16,0 / %6,3.
Karar nedenleri / t ayı duyarlılığı: R1: t ayı TUTMADI (kalibrasyon (c) tum tabanında oynaklık sahte kuralı > %10); R2: t ayı TUTMADI; R3: t ayı TUTMADI; R4: t ayı ÖLÇÜLEMEDİ; R5: t ayı ÖLÇÜLEMEDİ; R6: t ayı ÖLÇÜLEMEDİ (kalibrasyon (c) tum tabanında oynaklık sahte kuralı > %10); R7: t ayı TUTMADI.

**K7 sınırı:** evrende borsadan silinen hisse yok (yaşayan + nakdi biten ama işlem gören); büyük kayıp payı eksik sayılır, NET yukarı yanlıdır. Karar göreli (R içi / R dışı aynı evren).

## Bilgi satırları (D5; karar değil)

| Kural | 2025 n / BK / KAT / NET | 2026 n / BK / KAT / NET | P(ÇBK) R / dışı | ort. fark R / dışı | (r60<=20) | ortanca r60 R / dışı | kontrol KAT / NET (n_R) | ambargo KAT / NET (n_R) | kapsama keşif / doğ. |
|---|---|---|---|---|---|---|---|---|---|
| R1 | 306 / 38 / 1,01 / %0,9 | 176 / 8 / 0,55 / %-4,0 | %3,1 / %3,1 | %4,6 / %5,9 | %4,6 / %5,9 | %4,3 / %5,4 | 1,20 / %0,1 (415) | 1,32 / %4,6 (70) | %17,5 / %16,9 |
| R2 | 203 / 33 / 0,88 / %-3,4 | 133 / 17 / 1,10 / %-3,2 | %5,4 / %5,0 | %7,1 / %11,1 | %7,1 / %11,1 | %5,5 / %9,2 | 1,01 / %-3,3 (263) | 1,06 / %5,9 (62) | %23,4 / %19,9 |
| R3 | 370 / 74 / 1,18 / %0,1 | 178 / 16 / 0,69 / %-6,4 | %7,1 / %4,1 | %11,0 / %9,9 | %11,0 / %9,9 | %6,4 / %9,8 | 0,72 / %-5,1 (281) | 0,66 / %-0,6 (45) | %33,3 / %32,5 |
| R4 | 21 / 12 / 3,32 / %45,4 | 4 / 0 / 0,00 / %-4,0 | %24,0 / %4,8 | %97,1 / %9,0 | %97,1 / %9,0 | %46,6 / %8,3 | 0,00 / %-6,0 (5) | 6,23 / %5,3 (6) | %11,5 / %1,5 |
| R5 | 144 / 34 / 1,38 / %3,8 | 81 / 11 / 1,17 / %2,5 | %8,0 / %4,6 | %15,4 / %9,5 | %15,4 / %9,5 | %8,9 / %8,7 | 1,04 / %-6,4 (179) | 1,23 / %-4,8 (27) | %15,6 / %13,3 |
| R6 | 225 / 44 / 1,75 / %6,1 | 150 / 10 / 0,85 / %-1,7 | %5,6 / %2,7 | %10,9 / %4,9 | %10,9 / %4,9 | %4,7 / %5,0 | 1,12 / %-0,5 (124) | 4,24 / %-3,5 (56) | %14,9 / %13,1 |
| R7 | 72 / 14 / 1,09 / %1,3 | 30 / 0 / 0,00 / %-11,2 | %9,8 / %4,8 | %17,5 / %9,8 | %17,5 / %9,8 | %0,4 / %9,0 | 0,39 / %-11,4 (40) | 4,09 / %11,2 (9) | %7,4 / %6,0 |

## Anatomi yinelemesi (betimleme)
- A1 BK'lerin oynak dilimden payı: %89,3 (BK 299; keşif %86,9): yinelendi.
- A2 oynak dilim, rüzgâr - kontrol: P(BK) %15,8 - %12,4 = %3,4 [%-1,1; %9,2]; P(BKy) %6,3 - %6,5 = %-0,2 [%-3,2; %2,3] (n 1688 / 1125): yinelendi (aralık sıfırı kapsıyor).
- A3 Biotechnology payı: BK %29,8, olay %17,1 (keşif %28,3 / %10,5).
- A4 sakin dilimde P(BK): %2,7 (n 1170; keşif %0,9).
- Taban oran (doğrulama rüzgâr): P(BK) %10,5, P(BKy) %4,2; kontrol %5,8 / %3,7.

## Ayırmayan hipotezlerin ileri sayımı (§5 ölçüsü; UÇ; karar değil)

| Özellik | geçerli / UÇ n | P(BK) UÇ / dışı | P(BKy) UÇ / dışı | KAT [%95] | NET puan [%95] | p_KAT (se) |
|---|---|---|---|---|---|---|
| F7.siki_dosya | 2487 / 347 | %8,9 / %10,7 | %4,3 / %4,5 | 0,83 [0,55; 1,19] | -1,7 [-6,1; 2,7] | 0,825 |
| F10.daralma_kirilim | 2847 / 102 | %8,8 / %10,5 | %1,0 / %4,4 | 0,84 [0,38; 1,17] | 1,7 [-3,6; 6,2] | 0,728 |
| F4.patl60 | 2850 / 533 | %16,3 / %9,1 | %6,9 / %3,6 | 1,79 [1,53; 2,26] | 3,9 [0,3; 8,2] | 0,000 |
| F2.sg60 | 2854 / 571 | %20,8 / %7,8 | %9,5 / %2,9 | 2,66 [1,99; 3,60] | 6,5 [-1,7; 14,9] | 0,000 |
| F8.iceriden_180 | 2284 / 558 | %13,4 / %11,0 | %4,1 / %4,3 | 1,23 [0,93; 1,53] | 2,7 [-1,3; 6,4] | 0,055 |

## K6: r60 > 20 olan satırlar (0)
- yok

## KONTROL LİSTESİ (K1-K14)
- K1 EVET: KAT / NET aynı tabandaki R dışı rüzgâr olaylarına göre; kontrol örneklemi ve A2 bilgi. K2 EVET: 2 kesikte (2025-09-30, 2026-01-30) 7 kuralın bayrağı tam veriyle birebir (0 fark); yan veri sonu (8-K Y = 2026-10-29) 0 olay çıkardı. K3 EVET: matrisler temiz bar; sg60 bk_sg60 = olaylar.sg60 (fark 0). K4 EVET: rb_satir olayları; ortanca r60 yazıldı.
- K5 EVET: r60 50 rastgele olayda matristen bağımsız (en büyük fark 5e-8). K6 EVET: r60 > 20 satır yok (doğrulama + ambargo). K7 EVET (sınır yukarıda). K8 EVET: 2.858 olay, 15 ay; R4 n 25 < 100.
- K9 EVET: sha D1 ile aynı, aile dosyaları 0123e78 ile aynı, IZ_KARNE kontrol kapısı geçti, kalibrasyon dosyası sonuçtan önce yazıldı. K10 UYGULANMAZ. K11 EVET: R3, R6 nokta değerleri satır dosyasından bağımsız pandas ile aynı; bayraklar kaynak özelliklerden bağımsız yeniden üretildi (0 fark).
- K12 EVET: yalnız D3 etiketleri. K13 EVET: defter dosyalarına dokunulmadı, commit yok, keşif günlüğüne yazılmadı, satır verisi repo dışında, e-posta taraması temiz. K14 UYGULANMAZ.

## HATA / SAPMA / YORUM
- YORUM: D4 (c) karar eşiği ön kayıtta açık değil; en tutucu okuma p_KAT <= 0,05 (Holm'un en gevşek basamağı). Sonuç eşikten bağımsız: tüm %25,7 / %25,6, oynak %4,0 / %2,9.
- YORUM: D3 'giriş ayı' kümesi; BK_ON_KAYIT §13 ve bk_kural_degerlendir t ayını kullanıyor (108 olayda farklı). Karar giriş ayıyla; t ayı duyarlılık, farklı çıkarsa ÖLÇÜLEMEDİ (hiçbir kuralda farklı çıkmadı).
- YORUM: (a) karıştırma ay x taban içinde, aynı tabanlı kurallar ortak permütasyonla; (b) 'tüm' tabandaki sahte kuralın ay payları da R3'ün (oynak taban) ay kapsamasından.
- YORUM: hipotez sayımı taban 'tüm' (koşulsuz §5); F2.sg60 = bk_sg60 (F2 ön liste formülü); F8.iceriden_180 için D2 yan veri sonu ilkesi uygulandı (k30 son yayın 2026-03-31; t > 2026-03-24 NaN).
- ÖN KAYIT KUSURU (karar kuralı): (c) tüm tabanda oynaklık sahte kuralı %25,7 TUTTU: koşulsuz tabanda NET kapısı oynaklığı ayıklamıyor; R1 ve R6 bu yüzden ÖLÇÜLEMEDİ.
- GÖZLEM (keşif kural tasarımı): R4 kapsaması keşif %11,5 -> doğrulama %1,5 (n 25); evren içi likidite yüzdeliği dönemle kaydı (evren bileşimi). D4 (b) gücü %20 kapsamada ölçüldü, gerçek kapsamada değil.
- GÖZLEM: oynak taban payı keşif %41 -> doğrulama %59; taban P(BK) keşif %4,1 -> %10,5 (tek rejim, §9).
