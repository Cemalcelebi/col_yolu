# BK DOĞRULAMA — BAĞIMSIZ DENETİM (denetçi; doğrulama ajanının kodu / raporu görülmedi)

Kod: bk_dogrula_denetim.py; kural sha 35bcd5e9834d (uydu); B = 5000, tohum 20261203, küme = giriş ayı.

## Sayım
- Doğrulama rüzgâr olayı 2858 (beklenen 2.858); kontrol 2858; giriş 2025-04-01 .. 2026-06-05; giriş ayı 15, t ayı 16; oynak taban 1688; BK 299, BKy 121.

## Bağımsız yeniden hesap
- sg60: tablo ile en büyük fark 0.0e+00, kural fonksiyonuyla 0.0e+00; oynak bayrağı uyumsuz 0 / 0.
- R3: kural 548 bayrak; satır okuması (F4 belge dizgisi) 548 (uyumsuz 0); geçerli bar okuması 549 (uyumsuz 1).
- R1 (8-K sayımı kendi kodumla): 482 / kural 482 (uyumsuz 0); R7 uyumsuz 0.
- r60 (50 olay, tohum 7): giriş satırı uyumsuz 0; C(g+59)/O(g)-1 en büyük fark 3.7e-08 (C(g+60) okuması 0.41); etiket uyumsuz 0.
- SEC 8-K son yayın 2026-10-29; kesik (Y - 5 iş günü) 2026-10-22; R1 / R7'den çıkan olay 0; 2025-26 aylık 8-K en az 1974 (ort 2824).

## Hafif kalibrasyon (kural tablosundan önce koşuldu)
- (a) ay x taban içinde karıştırma 500 x B500: en az bir kural TUTTU oranı 9.6%.
- (b) KAT 2,0 sahte kural, 300 x B500: yakalama tüm taban 99.7% (n 2858, BK 299), oynak taban 99.7% (n 1688, BK 267).

## Kural tablosu (D3; NET puan; aralık %95 yüzdelik; ham karar kalibrasyon şartı uygulanmadan)
| Kural | taban | taban n | R n | BK / BKy (R) | P(BK) R / dış | P(BKy) R / dış | KAT [aralık] | NET [aralık] | p_KAT | Holm | karar |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | tum | 2858 | 482 | 46 / 19 | 9,5 / 10,6 | 3,9 / 4,3 | 0,90 [0,68; 1,10] | -0,8 [-3,4; 2,3] | 0,8378 | yok | TUTMADI |
| R2 | oynak | 1688 | 336 | 50 / 28 | 14,9 / 16,1 | 8,3 / 5,8 | 0,93 [0,64; 1,27] | -3,7 [-9,1; 2,0] | 0,6859 | yok | TUTMADI |
| R3 | oynak | 1688 | 548 | 90 / 44 | 16,4 / 15,5 | 8,0 / 5,4 | 1,06 [0,81; 1,36] | -1,7 [-7,8; 5,3] | 0,3627 | yok | TUTMADI |
| R4 | oynak | 1688 | 25 | 12 / 0 | 48,0 / 15,3 | 0,0 / 6,4 | 3,13 [1,38; 5,40] | 39,0 [11,7; 65,6] | 0,0086 | yok | ÖLÇÜLEMEDİ |
| R5 | oynak | 1688 | 225 | 45 / 17 | 20,0 / 15,2 | 7,6 / 6,1 | 1,32 [0,96; 1,67] | 3,4 [-3,5; 10,3] | 0,0424 | yok | ÖLÇÜLEMEDİ |
| R6 | tum | 2858 | 375 | 54 / 21 | 14,4 / 9,9 | 5,6 / 4,0 | 1,46 [1,09; 1,84] | 3,0 [-1,9; 7,5] | 0,0074 | yok | ÖLÇÜLEMEDİ |
| R7 | oynak | 1688 | 102 | 14 / 6 | 13,7 / 16,0 | 5,9 / 6,3 | 0,86 [0,45; 1,20] | -1,8 [-8,0; 4,0] | 0,7876 | yok | TUTMADI |

Bilgi, küme = t ayı (§13 tanımı): R1 KAT [0,68; 1,09] p 0,8502; R2 KAT [0,68; 1,22] p 0,7081; R3 KAT [0,80; 1,38] p 0,3557; R4 KAT [1,90; 5,12] p 0,0004; R5 KAT [0,95; 1,68] p 0,0398; R6 KAT [1,12; 1,83] p 0,0058; R7 KAT [0,51; 1,14] p 0,8350

## Yıllara göre (bilgi; KAT / NET / R n / R BK)
- R1: 2025 1,01 / 0,9 / 306 / 38, 2026 0,55 / -4,0 / 176 / 8; R2: 2025 0,88 / -3,4 / 203 / 33, 2026 1,10 / -3,2 / 133 / 17; R3: 2025 1,18 / 0,1 / 370 / 74, 2026 0,69 / -6,4 / 178 / 16; R4: 2025 3,32 / 45,4 / 21 / 12, 2026 0,00 / -4,0 / 4 / 0; R5: 2025 1,38 / 3,8 / 144 / 34, 2026 1,17 / 2,5 / 81 / 11; R6: 2025 1,75 / 6,1 / 225 / 44, 2026 0,85 / -1,7 / 150 / 10; R7: 2025 1,09 / 1,3 / 72 / 14, 2026 0,00 / -11,2 / 30 / 0

## Anatomi (D5)
- A1 BK'lerin oynak dilim payı %89,3 (keşif 86,9; eşik 75).
- A2 oynak dilim rüzgâr / kontrol: P(BK) 15,82 / 12,44 (fark 3,37 [-1,10; 9,18]); P(BKy) 6,28 / 6,49 (fark -0,21 [-2,99; 2,23]); n 1688 / 1125.
- A3 Biotechnology BK payı %29,8, olay payı %17,1. A4 sakin dilim P(BK) %2,74 (n 1170).

## Çürütme gözü
- r60 > 20: rüzgâr yok; kontrol yok; rüzgâr en büyük r60 9,80.
- R1: sg60 ortanca R / dış 0,0368 / 0,0332; sg60 üçlüklerinde KAT 0,91 / 0,76 / 0,85 (R n 155/119/208); MH KAT 0,83
- R2: sg60 ortanca R / dış 0,0477 / 0,0433; sg60 üçlüklerinde KAT 0,55 / 1,24 / 0,88 (R n 108/79/149); MH KAT 0,86
- R3: sg60 ortanca R / dış 0,0457 / 0,0432; sg60 üçlüklerinde KAT 0,94 / 0,98 / 1,06 (R n 170/163/215); MH KAT 1,01
- R4: sg60 ortanca R / dış 0,0572 / 0,0436; sg60 üçlüklerinde KAT 0,00 / 6,44 / 2,41 (R n 5/6/14); MH KAT 2,79; çıkarınca KAT / NET: 3 ay 1,72 / 17,8, 3 alt sektör 1,30 / 10,7, 3 sektör-ay 2,02 / 22,2, Biotech 2,18 / 23,2, tek hisse (2 BK) 2,96 / 36,5
- R5: sg60 ortanca R / dış 0,0539 / 0,0430; sg60 üçlüklerinde KAT 0,86 / 0,98 / 1,30 (R n 47/52/126); MH KAT 1,16; çıkarınca KAT / NET: 3 ay 1,02 / -0,8, 3 alt sektör 1,31 / 1,2, 3 sektör-ay 1,17 / 1,2, Biotech 1,50 / 4,2, tek hisse (4 BK) 1,22 / 1,8
- R6: sg60 ortanca R / dış 0,0337 / 0,0337; sg60 üçlüklerinde KAT 3,21 / 1,18 / 1,49 (R n 137/103/135); MH KAT 1,49; çıkarınca KAT / NET: 3 ay 1,10 / -1,0, 3 alt sektör 1,32 / 0,2, 3 sektör-ay 1,42 / 2,0, Biotech 1,43 / 1,6, tek hisse (2 BK) 1,42 / 2,5
- R7: sg60 ortanca R / dış 0,0538 / 0,0435; sg60 üçlüklerinde KAT 0,35 / 1,41 / 0,70 (R n 23/21/58); MH KAT 0,76

## KONTROL LİSTESİ (denetçi)
- K1 EVET: KAT / NET aynı tabanda R dışına göre; A2 aynı oynaklık diliminde rüzgâr - kontrol. K2 EVET: kural bayrakları dondurulmuş dosyadan; sg60, R1 (8-K yayin <= t), R3 bağımsız kodla yalnız <= t satırlarından yeniden üretildi (kesik testi bu işte yok; doğrulama ajanının işi).
- K3 EVET: mühür matrislerinde C sonlu her hücrede V > 0, H > L, O sonlu (ihlal 0). K4 EVET: rb_satir olayları; küme ay; ortanca bilgi yok (iş tanımında yok).
- K5 EVET: 50 olayda giriş t+1 ilk geçerli açılış, r60 = C(g+59) (fark ~1e-8). K6 EVET: r60 > 20 satır yok. K7 EVET: borsadan silinen yok, NET yukarı yanlı.
- K8 EVET: R4 n 25 < 100 (yapısal ÖLÇÜLEMEDİ); tek dönem (15 ay). K9 EVET: kural / bk_ortak sha uydu; kalibrasyon json'a tablodan önce yazıldı.
- K10 UYGULANMAZ (yeni ayrıştırma yok). K11 EVET: tablo baştan kendi kodumla. K12 EVET: yalnız D3 etiketleri. K13 EVET: defter / ön kayıt / kural dosyasına dokunulmadı; commit yok; ağ yok; e-posta / anahtar yok; ara dosya BK_KOK/denetim. K14 UYGULANMAZ.

## HATA / belirsizlik
- KALİBRASYON SINIRDA: (a) karıştırmada 'en az bir TUTTU' %9.6 (500 tekrar, se ~1,3 puan); D4 sınırı %10. Holm %5 nominal iken bu oran, 15 ay kümesiyle yüzdelik bootstrap'ın p_KAT'ı küçük verdiğini gösterir. Karıştırma kural başına bağımsız (kurallar arası ilişki korunmadı).
- KÜME TANIMI ÇELİŞKİSİ: D3 'giriş ayı', BK_ON_KAYIT §13 'sinyal günü t ayı' (15 / 16 küme). D3 uygulandı, t ayı bilgi satırında; kararlar değişmiyor.
- HOLM SINIRDA: en küçük p R6 0,0074 > 0,05/7 = 0,00714; t ayıyla R4 0,0004 ve R6 0,0058 Holm'dan geçer, ama R4 n < 100, R6 NET alt ucu < 0: karar aynı.
- R4 KAPSAMA KAYMASI: evren içi yüzdelik eşik (es_islem_20 <= 0,236) rüzgâr olaylarında keşif %11,5, ambargo %3,1, doğrulama %1,5 (oynak taban); ön kayıttaki %5-40 kapsama şartı doğrulamada sağlanmıyor; R4 doğrulamada ölçülemez büyüklükte.
- p_KAT paydası: B = sıfır paydasız çekim sayısı olarak yorumlandı (sıfır paydalı çekim hiçbir kuralda yok).
- R3 tanımı: iş tanımındaki 'geçerli gün' cümlesi ile F4 kodu (satır penceresi, C 5 satır ileri taşıma, pencerede %80 geçerli) 1 olayda ayrışıyor; kural F4 koduyla birebir.
- Yan veri: SEC 8-K son yayın 2026-10-29, en geç sinyal 2026-06: D2 kuralı hiçbir olayı çıkarmıyor; aylık 8-K sayısında düşüş yok.
