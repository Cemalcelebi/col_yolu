# COL_QWEN R1 — keşif ölçümü (eğitim paketi; saklı sınav açılmadı)

Paket sha e76e13d419ef · kod sha d0f3723db9d9 · ön kayıt commit d2d993b687 (2026-12-03T20:50:45+00:00) · koşu 2026-12-03T20:51:19.181165+00:00

Yalnız sayı; karar etiketi yok. Örneklem küçük (LIB_YES 37, LIB_NO 7: LIB_NO için yalnız sayı, oran yorumu yok). Hücreler: geçen / TANIMSIZ (TANIMSIZ = geçmedi sayılır).

## A) Cemal'in bölgelerinde U1-U5 (geçen / TANIMSIZ)

| grup | n | U1 | U2 | U3 | U4 | U5 | U4m | skor>=3 | skor 0/1/2/3/4/5 |
|---|---|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 6 / 1 | 5 / 0 | 2 / 1 | 11 / 0 | 16 / 0 | 13 / 0 | 2 | 11/14/10/2/0/0 |
| LIB_NO | 7 | 0 / 0 | 0 / 0 | 2 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 0 | 4/2/1/0/0/0 |
| LIB_YES r2=B | 23 | 3 / 0 | 4 / 0 | 2 / 0 | 6 / 0 | 10 / 0 | 8 / 0 | 1 | 6/10/6/1/0/0 |
| LIB_YES r2=R | 4 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 0 | 0 / 0 | 0 | 2/1/1/0/0/0 |
| LIB_YES r2=S | 7 | 2 / 0 | 1 / 0 | 0 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 1 | 2/2/2/1/0/0 |
| LIB_YES r2=X | 3 | 0 / 1 | 0 / 0 | 0 / 1 | 2 / 0 | 1 / 0 | 2 / 0 | 0 | 1/1/1/0/0/0 |

Hisse başına tekil (LIB_YES, 25 hisse): U1 5, U2 5, U3 2, U4 9, U5 14, U4m 11, skor>=3 2

## B) Arka plan sözde-bölgeleri (son n bar; n = karıştırılmış LIB_YES uzunlukları)

| grup | n | U1 | U2 | U3 | U4 | U5 | U4m | skor>=3 | skor 0/1/2/3/4/5 |
|---|---|---|---|---|---|---|---|---|---|
| hepsi | 400 | 49 / 11 | 17 / 0 | 39 / 11 | 56 / 0 | 131 / 0 | 58 / 0 | 12 | 186/148/54/12/0/0 |
| BG_TR_AYNI | 200 | 25 / 6 | 10 / 0 | 20 / 6 | 31 / 0 | 71 / 0 | 28 / 0 | 9 | 89/74/28/9/0/0 |
| BG_ESKI_ABD | 140 | 16 / 5 | 3 / 0 | 13 / 5 | 18 / 0 | 38 / 0 | 22 / 0 | 3 | 73/49/15/3/0/0 |
| BG_ESKI_TR | 60 | 8 / 0 | 4 / 0 | 6 / 0 | 7 / 0 | 22 / 0 | 8 / 0 | 0 | 24/25/11/0/0/0 |

Fisher iki yanlı, LIB_YES vs arka plan (5 kapı; Bonferroni = p x 5; U4m bilgi):

| kapı | LIB_YES | arka plan | p | p x 5 |
|---|---|---|---|---|
| U1 | 6/37 | 49/400 | 0.443149 | 1.0 |
| U2 | 5/37 | 17/400 | 0.02997 | 0.14985 |
| U3 | 2/37 | 39/400 | 0.559129 | 1.0 |
| U4 | 11/37 | 56/400 | 0.016819 | 0.084097 |
| U5 | 16/37 | 131/400 | 0.2064 | 1.0 |
| U4m | 13/37 | 58/400 | 0.003684 | None |
| skor3 | 2/37 | 12/400 | 0.335512 | None |

## C) Aynı hissenin öncesi (aynı uzunluk, bitiş = bölge başı - 60; giren 30, atlanan 7)

| grup | n | U1 | U2 | U3 | U4 | U5 | U4m | skor>=3 | skor 0/1/2/3/4/5 |
|---|---|---|---|---|---|---|---|---|---|
| öncesi | 30 | 4 / 1 | 0 / 0 | 3 / 1 | 7 / 0 | 8 / 0 | 5 / 0 | 2 | 16/8/4/2/0/0 |
| aynı pencerelerin kendi bölgesi | 30 | 3 / 1 | 4 / 0 | 1 / 1 | 10 / 0 | 14 / 0 | 10 / 0 | 2 | 9/12/7/2/0/0 |

## D) Bulucunun yapı kapıları Cemal'in kendi bölgesinde (geçen / TANIMSIZ)

| grup | n | sınır | pos120 | onceki_tepe | yukseklik | tr_oran | dip_erken | ikinci_yari | son10 | yuvarlak | hepsi |
|---|---|---|---|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 37 | 24 / 0 | 4 / 0 | 30 / 0 | 17 / 0 | 31 / 0 | 35 / 0 | 34 / 0 | 19 / 1 | 1 |
| LIB_NO | 7 | 7 | 4 / 0 | 1 / 0 | 5 / 0 | 3 / 0 | 4 / 0 | 5 / 0 | 5 / 0 | 3 / 0 | 0 |
| LIB_YES_r2_B | 23 | 23 | 19 / 0 | 4 / 0 | 21 / 0 | 14 / 0 | 18 / 0 | 22 / 0 | 22 / 0 | 12 / 0 | 1 |
| LIB_YES_r2_R | 4 | 4 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 3 / 0 | 0 |
| LIB_YES_r2_S | 7 | 7 | 1 / 0 | 0 / 0 | 6 / 0 | 1 / 0 | 7 / 0 | 7 / 0 | 7 / 0 | 4 / 0 | 0 |
| LIB_YES_r2_X | 3 | 3 | 2 / 0 | 0 / 0 | 3 / 0 | 2 / 0 | 2 / 0 | 2 / 0 | 1 / 0 | 0 / 1 | 0 |

LIB_YES ham değer dağılımı (q25 / medyan / q75; eşik parantezde):

- pos120_v (<= 0,35): n 37, 0.142589 / 0.268204 / 0.423892
- onceki_tepe_v (>= 2,0): n 37, 1.148663 / 1.350844 / 1.545894
- yukseklik_v (<= 6): n 37, 2.857142 / 3.488373 / 5.06646
- tr_oran_v (<= 0,70): n 37, 0.618422 / 0.733333 / 1.014389
- dip_erken_v (<= 0,5): n 37, 0.027027 / 0.117647 / 0.310345
- ikinci_yari_v (>= 0,95): n 37, 1.006255 / 1.022575 / 1.068966
- son10_v (> 1,001): n 37, 1.015707 / 1.046629 / 1.084687
- yuvarlak_a (> 0): n 36, -0.126815 / 0.009659 / 0.137822
- yuvarlak_uc (> 0): n 36, -0.050756 / 0.085837 / 0.282113

## E) Bulucu (T = pencere sonu)

| grup | n | KISA | ateşledi | IoU medyan | baş. hatası medyan | IoU>=0,5 |
|---|---|---|---|---|---|---|
| LIB_YES | 37 | 1 | 0 | None | None | 0 |
| LIB_NO | 7 | 1 | 0 | None | None | 0 |
| LIB_YES_r2_B | 23 | 1 | 0 | None | None | 0 |
| LIB_YES_r2_R | 4 | 0 | 0 | None | None | 0 |
| LIB_YES_r2_S | 7 | 0 | 0 | None | None | 0 |
| LIB_YES_r2_X | 3 | 0 | 0 | None | None | 0 |

Hisse başına tekil (LIB_YES): 25 hisse, ateşleyen 0, IoU>=0,5 0

Huni (ateşlemeyen LIB_YES 36; adıma kadar en az bir n'nin geçtiği pencere): sinir 36, pos120 27, onceki_tepe 5, yukseklik 5, tr_oran 5, dip_erken 4, ikinci_yari 4, son10 4, yuvarlak 4, skor3 0

| arka plan | n | KISA | ateşledi | pay | pay (KISA hariç) | son 20 barda herhangi | pay |
|---|---|---|---|---|---|---|---|
| hepsi | 400 | 29 | 0 | 0.0 | 0.0 | 2 | 0.005 |
| BG_TR_AYNI | 200 | 19 | 0 | 0.0 | 0.0 | 0 | 0.0 |
| BG_ESKI_ABD | 140 | 5 | 0 | 0.0 | 0.0 | 2 | 0.014286 |
| BG_ESKI_TR | 60 | 5 | 0 | 0.0 | 0.0 | 0 | 0.0 |

Huni (ateşlemeyen arka plan 371): sinir 371, pos120 237, onceki_tepe 12, yukseklik 12, tr_oran 11, dip_erken 5, ikinci_yari 5, son10 5, yuvarlak 4, skor3 0

## Öz denetim (koşudan sonra; bağımsız kod, repo dışı: scratchpad/colqwen/oz_denetim.py; col_qwen_kesif içe aktarılmadı)

- A tablosu iki hücre paketten yeniden üretildi: U1 LIB_YES 6 geçen / 1 TANIMSIZ (kos 6 / 1), U5 LIB_YES 16 (kos 16): eşit.
- SATIR.csv'den 3 LIB_YES satırı (W0003, W0259, W0439) ham barlardan döngüyle yeniden hesaplandı (U5 aşağı açılış sayısı ve geri alma payı, U4 yön oranı ve hacim oranı, U2 dokunuş sayısı, ATR30): hepsi eşit.
- SATIR.csv'de fiyat sütunu yok (o / h / l / c / v yok); 474 satır.
- Not: D'de bütün yapı kapılarını geçen tek LIB_YES bölgesinde (W0025, 26 bar) skor 1; bölge uzunluğu bulucunun n listesinde değil; bulucu bu pencerede huninin 9. adımına (yuvarlak) kadar geldi, skor 3'e ulaşan n yok.
