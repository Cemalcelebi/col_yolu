# COL_QWEN R2 — keşif ölçümü (G1-G4 ve bulucu; eğitim paketi; saklı sınav açılmadı)

Paket sha e76e13d419ef · kod sha 911a3964899c · R1 kod sha d0f3723db9d9 · ön kayıt commit 992235767f (2026-12-03T21:24:02+00:00) · koşu 2026-12-03T21:24:25.857848+00:00

Yalnız sayı; karar etiketi yok. Örneklem küçük: LIB_YES 37, LIB_NO 7 (oran yorumu yok), R 4, X 3. Hücre: geçen / TANIMSIZ (TANIMSIZ = geçmedi). Sözde-bölgeler 1. turla: esit.

## A) Cemal'in bölgelerinde

| grup | n | G1 | G2 | G3 | G4 | dördü |
|---|---|---|---|---|---|---|
| LIB_YES | 37 | 33 / 0 | 35 / 0 | 28 / 0 | 30 / 0 | 21 |
| LIB_NO | 7 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 3 |
| LIB_YES r2=B | 23 | 22 / 0 | 22 / 0 | 17 / 0 | 22 / 0 | 15 |
| LIB_YES r2=R | 4 | 4 / 0 | 4 / 0 | 4 / 0 | 1 / 0 | 1 |
| LIB_YES r2=S | 7 | 6 / 0 | 7 / 0 | 6 / 0 | 5 / 0 | 5 |
| LIB_YES r2=X | 3 | 1 / 0 | 2 / 0 | 1 / 0 | 2 / 0 | 0 |

Qwen'in el sayımı ile (LIB_YES / B / LIB_NO): G1 Qwen [37, 23, 6] ölçülen [33, 22, 5]; G2 Qwen [35, 22, 5] ölçülen [35, 22, 5]; G3 Qwen [28, 17, 5] ölçülen [28, 17, 5]; G4 Qwen [30, 22, 5] ölçülen [30, 22, 5]; dordu Qwen [23, 16, 4] ölçülen [21, 15, 3]

Dördünü geçen LIB_YES: W0003, W0020, W0025, W0056, W0081, W0145, W0181, W0209, W0244, W0265, W0268, W0292, W0313, W0314, W0318, W0328, W0345, W0349, W0355, W0395, W0439
Dördünü geçen LIB_NO: W0275, W0281, W0389

Qwen ile ayrışan pencereler (3):

- W0009 LIB_YES r2=X L=5: Qwen dördü True, ölçülen False; geçmeyen ['G1'] (Qwen'in sorumlu kapısı None); ham G1 1.004454, G2 1.002227, G3 5, G4 0.781229
- W0205 LIB_YES r2=B L=22: Qwen dördü True, ölçülen False; geçmeyen ['G1'] (Qwen'in sorumlu kapısı None); ham G1 1.001094, G2 0.999453, G3 22, G4 0.46438
- W0386 LIB_NO r2=None L=20: Qwen dördü True, ölçülen False; geçmeyen ['G1'] (Qwen'in sorumlu kapısı None); ham G1 1.004551, G2 0.996114, G3 18, G4 0.488147

Hisse başına tekil: 25 hisse, dördünü geçen 15

## B) Arka plan sözde-bölgeleri (1. turdakiyle aynı)

| grup | n | G1 | G2 | G3 | G4 | dördü |
|---|---|---|---|---|---|---|
| hepsi | 400 | 280 / 0 | 302 / 0 | 173 / 0 | 253 / 0 | 70 |
| BG_TR_AYNI | 200 | 144 / 0 | 148 / 0 | 81 / 0 | 123 / 0 | 32 |
| BG_ESKI_ABD | 140 | 91 / 0 | 104 / 0 | 59 / 0 | 101 / 0 | 25 |
| BG_ESKI_TR | 60 | 45 / 0 | 50 / 0 | 33 / 0 | 29 / 0 | 13 |

| kapı | LIB_YES | arka plan | p (iki yanlı) | p x 4 | Qwen tahmini (arka plan payı) |
|---|---|---|---|---|---|
| G1 | 33/37 | 280/400 | 0.012532 | 0.050128 | 0.8 |
| G2 | 35/37 | 302/400 | 0.006762 | 0.027049 | 0.5 |
| G3 | 28/37 | 173/400 | 0.000207 | 0.000828 | 0.4 |
| G4 | 30/37 | 253/400 | 0.031186 | 0.124742 | 0.6 |
| dordu | 21/37 | 70/400 | 0.0 | None | 0.1 |

Qwen'in kendi çizgisi: dördü birden arka planda > ~0.15 ise tasarım hedefi tutmuyor (onun sözü).

## C) Aynı hissenin öncesi (giren 30, atlanan 7)

| grup | n | G1 | G2 | G3 | G4 | dördü |
|---|---|---|---|---|---|---|
| öncesi | 30 | 22 / 0 | 23 / 0 | 18 / 0 | 17 / 0 | 7 |
| aynı pencerelerin kendi bölgesi | 30 | 27 / 0 | 28 / 0 | 23 / 0 | 23 / 0 | 17 |

## D) 1. turun sekiz yapı kapısı (geçen)

| grup | n | pos120 | onceki_tepe | yukseklik | tr_oran | dip_erken | ikinci_yari | son10 | yuvarlak | hepsi |
|---|---|---|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 24 | 4 | 30 | 17 | 31 | 35 | 34 | 19 | 1 |
| LIB_NO | 7 | 4 | 1 | 5 | 3 | 4 | 5 | 5 | 3 | 0 |
| BG_hepsi | 400 | 156 | 12 | 190 | 66 | 224 | 302 | 254 | 173 | 1 |
| BG_TR_AYNI | 200 | 82 | 2 | 96 | 33 | 111 | 148 | 129 | 96 | 0 |
| BG_ESKI_ABD | 140 | 53 | 9 | 70 | 22 | 73 | 104 | 80 | 44 | 1 |
| BG_ESKI_TR | 60 | 21 | 1 | 24 | 11 | 40 | 50 | 45 | 33 | 0 |

## E1) Bulucu, LIBRARY (T = bölge sonu)

| grup | n | KISA | ateşledi | n min/med/max | IoU q25/med/q75 | baş. hatası q25/med/q75 | IoU>=0,5 |
|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 0 | 35 | 10.0/81.0/130.0 | 0.265385/0.461538/0.61119 | -65.5/-34.0/-16.0 | 14 |
| LIB_NO | 7 | 0 | 6 | 12.0/65.0/115.0 | 0.345588/0.39166/0.459769 | -57.0/-36.0/9.75 | 0 |
| LIB_YES_r2_B | 23 | 0 | 23 | 10.0/71.0/130.0 | 0.298366/0.490566/0.657982 | -43.0/-27.0/-0.5 | 11 |
| LIB_YES_r2_R | 4 | 0 | 4 | 70.0/121.0/130.0 | 0.407692/0.467376/0.490625 | -77.0/-64.5/-52.25 | 1 |
| LIB_YES_r2_S | 7 | 0 | 6 | 31.0/121.5/130.0 | 0.215385/0.299308/0.736193 | -95.0/-75.5/-27.5 | 2 |
| LIB_YES_r2_X | 3 | 0 | 2 | 25.0/77.5/130.0 | 0.217308/0.234616/0.251923 | -76.25/-57.5/-38.75 | 0 |

Hisse başına tekil: {'n_hisse': 25, 'atesledi': 23, 'iou50': 12}

## E2) Bulucu, arka plan (T = pencere sonu; Qwen'in 1. tur hedefi %2-5)

| grup | n | KISA | ateşledi | pay | pay (KISA hariç) | seçilen n q0/q25/q50/q75/q100 | son 20 barda | pay |
|---|---|---|---|---|---|---|---|---|
| hepsi | 400 | 0 | 297 | 0.7425 | 0.7425 | 8.0/36.0/76.0/119.0/130.0 | 384 | 0.96 |
| BG_TR_AYNI | 200 | 0 | 153 | 0.765 | 0.765 | 8.0/35.0/79.0/119.0/130.0 | 192 | 0.96 |
| BG_ESKI_ABD | 140 | 0 | 102 | 0.728571 | 0.728571 | 10.0/45.0/85.5/120.5/130.0 | 134 | 0.957143 |
| BG_ESKI_TR | 60 | 0 | 42 | 0.7 | 0.7 | 8.0/31.0/49.5/94.0/130.0 | 58 | 0.966667 |

## F) Sessiz şeridin sonu (LIB_YES)

- LIB_YES: n 37, T'den önce biten 30, (t-s)/(T-s) medyan 0.217391
- B: n 23, T'den önce biten 19, (t-s)/(T-s) medyan 0.217391
- R: n 4, T'den önce biten 4, (t-s)/(T-s) medyan 0.310551
- S: n 7, T'den önce biten 5, (t-s)/(T-s) medyan 0.181818
- X: n 3, T'den önce biten 2, (t-s)/(T-s) medyan 0.323529

## H) Ham değer çeyreklikleri (q10 / q25 / medyan / q75 / q90)

- LIB_YES G1: n 37, 1.005167 / 1.026795 / 1.067172 / 1.104408 / 1.187905
- LIB_YES G2: n 37, 0.987793 / 1.006255 / 1.022575 / 1.068966 / 1.112548
- LIB_YES G3: n 37, 2.0 / 4.0 / 5.0 / 9.0 / 12.4
- LIB_YES G4: n 37, 0.419651 / 0.531838 / 0.781932 / 1.135899 / 1.649775
- BG G1: n 400, 1.0 / 1.0 / 1.052135 / 1.133778 / 1.310424
- BG G2: n 400, 0.888276 / 0.951329 / 1.004624 / 1.06998 / 1.175056
- BG G3: n 400, 1.0 / 2.0 / 3.0 / 5.0 / 8.0
- BG G4: n 400, 0.535305 / 0.712868 / 1.016642 / 1.483256 / 2.37312

## Öz denetim (koşudan sonra; bağımsız kod, repo dışı: scratchpad/colqwen/oz_denetim2.py; col_qwen_kesif / kesif2 içe aktarılmadı)

- A: G3 LIB_YES 28 (kos 28), dördü birden LIB_YES 21 (kos 21): eşit. B: dördü birden arka plan 70 (kos 70; sözde-bölge sınırları SATIR.csv'den): eşit.
- Fisher 'dördü' kesin p = 4,89e-07 (SONUC.json 6 haneye yuvarladığı için 0.0 yazıyor).
- SATIR.csv'den 3 satır (W0003, W0259, W0386) ham barlardan döngüyle: G1-G4 ham değerleri ve dördü birden eşit.
- Bulucu seçilen n bağımsız kaba kuvvetle: W0003 n 51 (kos 51), W0275 n 115 (kos 115): eşit.
