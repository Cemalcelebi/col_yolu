# COL_QWEN R3 — keşif ölçümü (Qwen'in V2 dedektör kodu aynen; eğitim paketi; saklı sınav açılmadı)

Paket sha e76e13d419ef · kod sha 3b7e39c4948f · Qwen bloğu sha 8386a2f65a38 · ön kayıt commit a6ab043fe1 (2026-12-04T06:35:45+00:00) · koşu 2026-12-04T06:36:32.972755+00:00

Tanım sağlaması: LIBRARY 1175 T, arka plan 221 son T, birleştirme 444 pencere: hepsi uyuştu. ok bayrağı ile Qwen geçerliliği farkı: ok 0 / Qwen-geçerli 0, ok 1 / Qwen-geçersiz 0 bar.

Yalnız sayı; karar etiketi yok. Örneklem küçük: LIB_NO 7, R 4, X 3. KISA (len <= 250, işlev hiçbir T'yi değerlendirmez) her tabloda ayrı.

## A) LIBRARY, T = bölge sonu

| grup | n | KISA | ateşledi | bölge uzunluğu min/med/max | IoU q25/med/q75 | baş. hatası q25/med/q75 | IoU>=0,5 | var. ok | var. kısa L |
|---|---|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 14 | 2 | 73.0/74.0/75.0 | 0.511552/0.612146/0.712739 | -35.75/-28.5/-21.25 | 1 | 2 | 1/14 |
| LIB_NO | 7 | 1 | 0 | None/None/None | None/None/None | None/None/None | 0 | 0 | 0/1 |
| LIB_YES_r2_B | 23 | 11 | 2 | 73.0/74.0/75.0 | 0.511552/0.612146/0.712739 | -35.75/-28.5/-21.25 | 1 | 2 | 1/11 |
| LIB_YES_r2_R | 4 | 1 | 0 | None/None/None | None/None/None | None/None/None | 0 | 0 | 0/1 |
| LIB_YES_r2_S | 7 | 1 | 0 | None/None/None | None/None/None | None/None/None | 0 | 0 | 0/1 |
| LIB_YES_r2_X | 3 | 1 | 0 | None/None/None | None/None/None | None/None/None | 0 | 0 | 0/1 |

Durum hunisi (ateşlemeyenler, T = son bar): LIB_YES: CAPA_BASTA 2, M_DISI 6, K1 13, KISA 14; LIB_NO: M_DISI 4, K1 2, KISA 1

## B) LIBRARY, işlev bütün pencerede

| grup | n | KISA | en az bir bölge | en iyi IoU q25/med/q75 | en iyi IoU>=0,5 | bölge içinde ateşleyen pencere | ilk ateş konumu q25/med/q75 | bölge içi ateşleyen T / değerlendirilen T |
|---|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 14 | 3 | 0.519039/0.627119/0.720226 | 2 | 3 | 0.083334/0.166667/0.186782 | 106 / 822 |
| LIB_NO | 7 | 1 | 0 | None/None/None | 0 | 0 | None/None/None | 0 / 353 |
| LIB_YES_r2_B | 23 | 11 | 3 | 0.519039/0.627119/0.720226 | 2 | 3 | 0.083334/0.166667/0.186782 | 106 / 490 |
| LIB_YES_r2_R | 4 | 1 | 0 | None/None/None | 0 | 0 | None/None/None | 0 / 130 |
| LIB_YES_r2_S | 7 | 1 | 0 | None/None/None | 0 | 0 | None/None/None | 0 / 162 |
| LIB_YES_r2_X | 3 | 1 | 0 | None/None/None | 0 | 0 | None/None/None | 0 / 40 |

## C) Arka plan (Qwen'in 1. tur hedefi %2-5; bu yanıttaki iddiası: 'çapa mantığı rastgele düzlüklerde yanlış alarmı engeller')

| grup | n | KISA | T=son ateşledi | pay | pay (KISA hariç) | en az bir bölge | pay | pay (KISA hariç) | değerlendirilen T medyanı | 1.000 T başına ateş | var. ok | var. kısa L |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hepsi | 400 | 179 | 2 | 0.005 | 0.00905 | 7 | 0.0175 | 0.031674 | 16.0 | 7.656372 | 2 | 4 |
| BG_TR_AYNI | 200 | 92 | 1 | 0.005 | 0.009259 | 3 | 0.015 | 0.027778 | 16.0 | 3.103983 | 1 | 1 |
| BG_ESKI_ABD | 140 | 56 | 1 | 0.007143 | 0.011905 | 4 | 0.028571 | 0.047619 | 23.0 | 16.09589 | 1 | 3 |
| BG_ESKI_TR | 60 | 31 | 0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 |

Durum hunisi (arka plan, T = son bar): CAPA_BASTA 14, M_DISI 136, K1 64, K45 4, K6 1, GECTI 2, KISA 179

## D) Kapılar Cemal'in kendi bölgesinde ve arka plan sözde-bölgelerinde (geçen / TANIMSIZ)

| grup | n | m aralığı | ön>=10 | K1 | K2 | K3 | K45 | K6 | hepsi |
|---|---|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 36 / 0 | 37 / 0 | 12 / 0 | 36 / 0 | 28 / 0 | 33 / 0 | 36 / 0 | 6 / 0 |
| LIB_NO | 7 | 7 / 0 | 7 / 0 | 2 / 0 | 7 / 0 | 4 / 0 | 6 / 0 | 6 / 0 | 0 / 0 |
| LIB_YES_r2_B | 23 | 23 / 0 | 23 / 0 | 9 / 0 | 22 / 0 | 16 / 0 | 23 / 0 | 23 / 0 | 5 / 0 |
| LIB_YES_r2_R | 4 | 4 / 0 | 4 / 0 | 0 / 0 | 4 / 0 | 4 / 0 | 2 / 0 | 4 / 0 | 0 / 0 |
| LIB_YES_r2_S | 7 | 7 / 0 | 7 / 0 | 2 / 0 | 7 / 0 | 6 / 0 | 6 / 0 | 7 / 0 | 1 / 0 |
| LIB_YES_r2_X | 3 | 2 / 0 | 3 / 0 | 1 / 0 | 3 / 0 | 2 / 0 | 2 / 0 | 2 / 0 | 0 / 0 |
| BG_hepsi | 400 | 389 / 0 | 400 / 0 | 51 / 0 | 285 / 0 | 189 / 0 | 222 / 0 | 362 / 0 | 10 / 0 |
| BG_TR_AYNI | 200 | 194 / 0 | 200 / 0 | 30 / 0 | 148 / 0 | 93 / 0 | 117 / 0 | 184 / 0 | 5 / 0 |
| BG_ESKI_ABD | 140 | 135 / 0 | 140 / 0 | 12 / 0 | 96 / 0 | 62 / 0 | 72 / 0 | 123 / 0 | 2 / 0 |
| BG_ESKI_TR | 60 | 60 / 0 | 60 / 0 | 9 / 0 | 41 / 0 | 34 / 0 | 33 / 0 | 55 / 0 | 3 / 0 |

| kapı | LIB_YES | arka plan | p (iki yanlı) | p x 5 |
|---|---|---|---|---|
| K1 | 12/37 | 51/400 | 0.00288 | 0.0144 |
| K2 | 36/37 | 285/400 | 0.000144 | 0.000718 |
| K3 | 28/37 | 189/400 | 0.000967 | 0.00483 |
| K45 | 33/37 | 222/400 | 3.59e-05 | 0.00018 |
| K6 | 36/37 | 362/400 | 0.232 | 1 |
| hepsi | 6/37 | 10/400 | 0.00105 | - |

Ham değer çeyreklikleri (q10 / q25 / medyan / q75 / q90):

- LIB_YES k1: n 37, 0.500076 / 0.686822 / 0.775007 / 0.999997 / 1.198209
- LIB_YES k2: n 37, 1.182912 / 1.232222 / 1.286543 / 1.431724 / 1.808077
- LIB_YES k45: n 37, 1.005167 / 1.026795 / 1.067172 / 1.104408 / 1.187905
- LIB_YES k6: n 37, 5.0 / 6.0 / 12.0 / 16.0 / 21.0
- LIB_YES k3: n 37, 0.0 / 0.027778 / 0.125 / 0.321429 / 0.641582
- BG k1: n 400, 0.673486 / 0.795759 / 0.999999 / 1.242498 / 1.716161
- BG k2: n 400, 1.056329 / 1.105031 / 1.21109 / 1.357039 / 1.575601
- BG k45: n 400, 1.0 / 1.0 / 1.052135 / 1.133778 / 1.310424
- BG k6: n 400, 4.0 / 6.0 / 10.0 / 15.25 / 26.0
- BG k3: n 400, 0.0 / 0.114317 / 0.441176 / 0.809524 / 0.965739

## E) Çapa tanısı (LIBRARY, T = bölge sonu, KISA hariç)

- LIB_YES: n 23, çapa bölge içinde 4, çapa - bölge başı q25/med/q75 -120.0/-58.0/-1.5, bölgeden önce 19 (kaç bar önce q25/med/q75 28.5/70.0/136.0)
- LIB_NO: n 6, çapa bölge içinde 3, çapa - bölge başı q25/med/q75 -170.5/-68.0/9.0, bölgeden önce 3 (kaç bar önce q25/med/q75 159.0/182.0/186.5)
- LIB_YES_r2_B: n 12, çapa bölge içinde 4, çapa - bölge başı q25/med/q75 -46.75/-5.0/14.5, bölgeden önce 8 (kaç bar önce q25/med/q75 6.5/28.5/77.25)
- LIB_YES_r2_R: n 3, çapa bölge içinde 0, çapa - bölge başı q25/med/q75 -65.5/-58.0/-53.0, bölgeden önce 3 (kaç bar önce q25/med/q75 53.0/58.0/65.5)
- LIB_YES_r2_S: n 6, çapa bölge içinde 0, çapa - bölge başı q25/med/q75 -208.5/-161.5/-110.0, bölgeden önce 6 (kaç bar önce q25/med/q75 110.0/161.5/208.5)
- LIB_YES_r2_X: n 2, çapa bölge içinde 0, çapa - bölge başı q25/med/q75 -79.0/-53.0/-27.0, bölgeden önce 2 (kaç bar önce q25/med/q75 27.0/53.0/79.0)

## F) Hisse başına tekil (LIB_YES): 25 hisse (KISA olmayan pencereli 16), ateşleyen 2, IoU>=0,5 1

## G) Kod sağlamlığı (yapay veri)

- tarih_indeksi: KeyError: 0
- nan_satir: hata yok; 1 bölge (NaN'sız 1); son bölge NaN'lı {'start': 249, 'end': 369, 'length': 121} / NaN'sız {'start': 249, 'end': 369, 'length': 121}
- uzunluk_250: len 250: []; len 251: 0 bölge

## Öz denetim (koşudan sonra; bağımsız betik, kesif modülleri içe aktarılmadan; Qwen işlevi yanıt dosyasından ayrıca çıkarıldı)

Betik: scratchpad colqwen/oz_denetim3.py (repo dışı). Paket doğrudan açıldı; sözde-bölge uzunlukları ayrı yazıldı.

| hücre | bağımsız | SONUC.json |
|---|---|---|
| A LIB_YES, T = bölge sonu ateşleyen | 2 | 2 |
| A LIB_YES IoU >= 0,5 | 1 | 1 |
| C1 arka plan, T = pencere sonu ateşleyen | 2 | 2 |
| D K1 geçen, LIB_YES (düz döngü) | 12 | 12 |
| D K1 geçen, arka plan sözde-bölge (düz döngü) | 51 | 51 |

SATIR.csv'den 3 satır ham barlardan (K1 oranı, geçerli bar m, ön bar sayısı, T'de ateşleme, bulunan bölge):
- W0145 LIB_YES: K1 1,125 / 1,125; m 30 / 30; ön 30 / 30; ateşledi / ateşledi; bölge 207..279 / 207..279.
- W0094 LIB_NO: K1 1,150002 / 1,150002; m 109 / 109; ön 30 / 30; ateşlemedi / ateşlemedi.
- W0010 arka plan: K1 0,875 / 0,875; m 34 / 34; ön 30 / 30; ateşlemedi / ateşlemedi.
Hepsi uyuştu.
