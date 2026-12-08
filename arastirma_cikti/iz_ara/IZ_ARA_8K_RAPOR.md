# İZ ARAMA DEVRİ 2 / K3 — 8-K MADDELERİ, KEŞİF + DOĞRULAMA RAPORU (8 Aralık 2026)

Ön kayıt: `IZ_ARA_EK8_8K_MADDE_ON_KAYIT_2026-12-08.md` (f27a542); ortak kurallar `IZ_ARA_IS_TANIMI_2026-12-07.md`. Uygulama ayrıntıları ve kontrol listesi (V1-V15; olay tablosundan önce yazıldı, git'te c8bce13, 07:15): `IZ_ARA_8K_KONTROL.md`. Kod `iz_ara_8k.py` (önek `k8_`; cetvel `iz_ara_cetvel.py` 1.1 ve `iz_ara_t2.py` değiştirilmeden içe aktarıldı). Sonuçlar: `iz_ara_8k_kesif.json` (keşif kararı), `iz_ara_8k_sonuc.json` (doğrulama kararı + BİLGİ + K11). Satırlar `IA_SCR/k8/olay_<tanım>_<kol>_{kesif,dogrulama}.csv`; kimlik kopyası `IA_SCR/k8/olay_kimlik.csv` (tanım, sembol, T).

Sıra (koşu saatleri, 8 Aralık): kontrol kapısı her komutta EXIT 0 -> `olay` (07:17) -> `test` (geçti) -> `plasebo` (PL1 24 hipotez + kalibrasyon; 07:19-07:22) -> `kesif` (bir kez, 07:22; yalnız giriş <= 2019-12-31 satırları kuruldu, kod ayrıca denetledi) -> `dogrula` (bir kez, 07:23; karar yalnız keşif json'undaki 4 hipotez için yazıldı, BİLGİ ondan sonra). Sayılar puan (60 günlük getiri farkı x 100).

## SAYIMLAR (olay tablosu; getiri okunmadan)

8-K satırı 468.455; kabul saati boş 0; karar günü boş (2012 ya da 2026-08-31 sonrası) 32.579; takvim dışı 0; tanım adayı bildirim 435.876. İkiz kuralı için 8-K + 8-K/A bildirim günü 480.232.

| tanım | ham | tekil (60 gün) | U1 keşif | U1 doğrulama | U2 keşif | U2 doğrulama |
|---|---|---|---|---|---|---|
| A1 | 30.074 | 21.749 | 6.310 | 8.115 | 2.180 | 3.172 |
| A2 | 3.206 | 2.894 | 521 | 1.220 | 281 | 667 |
| A3 | 11.864 | 11.166 | 2.897 | 6.456 | 1.177 | 2.370 |
| A4 | 3.977 | 3.788 | 640 | 2.363 | 339 | 1.156 |
| A5 | 16.056 | 15.133 | 5.264 | 8.097 | 1.692 | 2.433 |
| A6 | 4.881 | 3.967 | 527 | 1.883 | 295 | 999 |
| A7 | 49.129 | 34.827 | 11.372 | 15.184 | 3.293 | 4.377 |
| A8 | 7.068 | 6.272 | 1.943 | 2.245 | 614 | 880 |
| N1 | 15.039 | 9.779 | 1.263 | 3.260 | 606 | 1.615 |
| N2 | 3.621 | 3.276 | 440 | 973 | 250 | 595 |
| N3 | 2.139 | 2.024 | 721 | 953 | 187 | 293 |
| N4 | 1.881 | 1.777 | 419 | 742 | 145 | 315 |

(evrende ve giriş barı geçerli olay; cetvelde ayrıca x3 sıçrama penceresi ve eş yetersizliği atılır, sayılar json `sayim` alanında.)

## TESTLER

- Bilinen cevap: 21 madde / ölçü vektöründe 12 tanım bayrağı 21 / 21 doğru (alt dize '12.01' sayılmıyor, TG boşken TG şartlılar yok, 1.01 + 1.02 hiçbir tanım değil). Yapay panelde T ölçüleri elle hesaplanan cevapla aynı (TG 0,12 / 0,07; HK 3,0 / 1,5; ÜY doğru / yanlış; DÜŞMÜŞ doğru / yanlış); T'den sonraki fiyat ve hacim bozulunca T ve öncesi ölçüler değişmiyor. İkiz seçici yapay matriste +-10 (12 ikiz), +-20'ye genişleme (4 + 8) ve yetersiz durum doğru.
- KESME: rastgele 300 gerçek olayda ham fiyat matrisleri ve bildirimler T'den sonra silinip TG, HK, ÜY, DÜŞMÜŞ, U1 / U2 evren üyeliği, OYN beşte biri, tanım bayrağı ve tekil tutulma bağımsız kodla yeniden hesaplandı: fark 0 / 300.
- Gömülü etki (olaysız rastgele 1.000 keşif olayı): +10 puan U1 +9,76 [+8,48; +11,01], U2 +10,48 [+9,57; +11,68]; -10 puan iki kolda da yakalandı; etkisiz tek çekiliş U1 -0,24 [-1,52; +1,01], U2 +0,48 [-0,43; +1,68].
- K10: her tanımdan 3 olay ham SEC önbelleğiyle bağımsız ayrıştırmayla 36 / 36 aynı (form, kabul saati, madde).
- K11 (`dogrula` sonu, bağımsız kod): satır dosyasından 6 / 6 hücre ortalaması json'la aynı, ham fiyat dosyasından 15 / 15 olayın r60'ı aynı.

## PLASEBO VE KALİBRASYON

- PL1 (keşif, 24 hipotez, 200 tekrar): hepsi temiz; 'beklenen yönde anlamlı' payı %1,0 - %5,0, yanlılık -0,11 .. +0,31 puan.
- Kalibrasyon (olaysız rastgele keşif kümeleri, 100 tekrar; tek taraflı p):

| kol | n | 0 puan: p <= 0,0042 / p <= 0,10 / aralık | aşağı yön 0 puan: aynı üç | +3 puan: aynı üç | +5 puan: aynı üç |
|---|---|---|---|---|---|
| U1 | 100 | %1 / %14 / %5 | %5 / %17 / %8 | %25 / %73 / %50 | %65 / %92 / %84 |
| U1 | 300 | %0 / %12 / %4 | %1 / %15 / %3 | %52 / %90 / %83 | %98 / %100 / %99 |
| U1 | 1.000 | %1 / %12 / %3 | %1 / %8 / %1 | %99 / %100 / %100 | %100 |
| U1 | 3.000 | %0 / %10 / %4 | %2 / %12 / %5 | %100 | %100 |
| U2 | 100 | %0 / %10 / %5 | %1 / %9 / %3 | %13 / %54 / %38 | %37 / %83 / %67 |
| U2 | 300 | %0 / %11 / %2 | %0 / %11 / %3 | %35 / %84 / %62 | %86 / %100 / %97 |
| U2 | 1.000 | %0 / %11 / %3 | %0 / %13 / %3 | %82 / %99 / %92 | %100 |
| U2 | 3.000 | %1 / %15 / %4 | %1 / %15 / %3 | %99 / %100 / %100 | %100 |

Okuma: p <= 0,10 eşiğinde yanlış alarm %8 - %17 (nominal %10; küçük n ve U2 n 3.000'de biraz üstünde); BH'nin en sıkı eşiğinde %0 - %5. +3 puan n >= 1.000'de neredeyse her zaman, n 300'de yarı yarıya yakalanır.

## KEŞİF TABLOSU (giriş 2013-01-01 .. 2019-12-31; 24 hipotez)

Y = yukarı, A = aşağı. FARK = r60 - kova eşleri ortalaması (ay kümeli %95). FARK_B = r60 - 'haber yok, aynı büyüklükte yükseliş günü' ikizleri (yalnız A2 - A6). q = Benjamini-Hochberg (24 tek taraflı p).

| hipotez | yön | n | FARK [%95] | medyan | SIRA | p (tek) | q | FARK_B [%95] (ölçülemeyen) | PL1 pay / yanlılık | keşif etiketi |
|---|---|---|---|---|---|---|---|---|---|---|
| A1_U1 | Y | 6308 | -0.27 [-0.90; +0.32] | -0.98 | -0.005 | 0.8221 | 0.897 | - | 0.030 / +0.03 | TUTMADI |
| A1_U2 | Y | 2179 | -0.05 [-1.44; +1.31] | -1.99 | -0.003 | 0.5407 | 0.763 | - | 0.035 / +0.04 | TUTMADI |
| A2_U1 | Y | 520 | +0.45 [-1.98; +3.20] | -2.03 | -0.003 | 0.3558 | 0.754 | +2.76 [+0.00; +5.53] (36) | 0.020 / +0.01 | ÖLÇÜLEMEDİ |
| A2_U2 | Y | 280 | +1.13 [-2.69; +4.96] | -3.53 | +0.014 | 0.2809 | 0.749 | +3.95 [-0.02; +8.08] (17) | 0.010 / +0.06 | ÖLÇÜLEMEDİ |
| A3_U1 | Y | 2897 | +1.40 [+0.35; +2.42] | -0.04 | +0.027 | 0.0050 | 0.060 | +4.64 [+1.95; +7.16] (862) | 0.015 / -0.00 | KEŞİF GEÇTİ |
| A3_U2 | Y | 1177 | +1.25 [-0.58; +3.10] | -0.43 | +0.034 | 0.0920 | 0.368 | +4.40 [+0.75; +8.23] (417) | 0.045 / +0.07 | ÖLÇÜLEMEDİ |
| A4_U1 | Y | 640 | +1.42 [-0.86; +3.67] | -0.44 | +0.022 | 0.1209 | 0.415 | +7.64 [+4.32; +11.12] (79) | 0.025 / -0.07 | ÖLÇÜLEMEDİ |
| A4_U2 | Y | 339 | +0.13 [-2.72; +2.97] | -1.54 | +0.016 | 0.4713 | 0.754 | +8.17 [+3.76; +13.23] (80) | 0.030 / +0.05 | TUTMADI |
| A5_U1 | Y | 5263 | +1.19 [+0.54; +1.86] | +0.31 | +0.027 | 0.0005 | 0.012 | +2.38 [+1.11; +3.62] (1134) | 0.050 / +0.05 | KEŞİF GEÇTİ |
| A5_U2 | Y | 1692 | +1.33 [-0.03; +2.70] | -0.26 | +0.034 | 0.0285 | 0.137 | +3.52 [+1.45; +5.67] (433) | 0.030 / +0.10 | TUTMADI |
| A6_U1 | Y | 526 | -0.90 [-5.04; +3.34] | -4.38 | -0.037 | 0.6757 | 0.811 | +2.36 [-2.70; +7.78] (56) | 0.020 / -0.04 | ÖLÇÜLEMEDİ |
| A6_U2 | Y | 294 | -0.91 [-6.62; +5.31] | -5.85 | -0.030 | 0.6157 | 0.778 | +3.00 [-3.58; +10.09] (27) | 0.040 / +0.17 | ÖLÇÜLEMEDİ |
| A7_U1 | Y | 11372 | -0.00 [-0.35; +0.37] | -0.54 | -0.001 | 0.5092 | 0.763 | - | 0.020 / -0.01 | TUTMADI |
| A7_U2 | Y | 3293 | +0.37 [-0.52; +1.34] | -1.25 | +0.000 | 0.2179 | 0.654 | - | 0.035 / +0.08 | TUTMADI |
| A8_U1 | Y | 1942 | -1.52 [-2.45; -0.60] | -1.91 | -0.026 | 0.9990 | 0.999 | - | 0.015 / +0.01 | TUTMADI (ters yönde anlamlı; ters hücre 2013-17, 2018-22) |
| A8_U2 | Y | 613 | -1.80 [-3.92; +0.42] | -2.47 | -0.026 | 0.9460 | 0.987 | - | 0.020 / -0.04 | TUTMADI |
| N1_U1 | A | 1261 | -1.81 [-3.45; -0.25] | -2.82 | -0.024 | 0.0140 | 0.084 | - | 0.040 / +0.01 | KEŞİF GEÇTİ |
| N1_U2 | A | 604 | -3.18 [-5.78; -0.52] | -4.72 | -0.041 | 0.0085 | 0.068 | - | 0.030 / +0.07 | KEŞİF GEÇTİ |
| N2_U1 | A | 440 | -0.32 [-2.87; +2.36] | -3.33 | -0.030 | 0.4133 | 0.754 | - | 0.020 / +0.03 | TUTMADI |
| N2_U2 | A | 250 | -0.34 [-4.02; +3.41] | -4.81 | -0.008 | 0.4358 | 0.754 | - | 0.035 / -0.11 | ÖLÇÜLEMEDİ |
| N3_U1 | A | 720 | +0.20 [-1.36; +1.92] | -0.77 | -0.000 | 0.6087 | 0.778 | - | 0.025 / -0.03 | TUTMADI |
| N3_U2 | A | 186 | +1.59 [-1.89; +5.26] | -0.90 | +0.028 | 0.8086 | 0.897 | - | 0.035 / +0.06 | TUTMADI |
| N4_U1 | A | 419 | -0.10 [-2.34; +2.20] | -2.06 | -0.005 | 0.4633 | 0.754 | - | 0.050 / -0.02 | TUTMADI |
| N4_U2 | A | 145 | -0.87 [-5.85; +4.32] | -2.09 | -0.010 | 0.3623 | 0.754 | - | 0.030 / +0.31 | ÖLÇÜLEMEDİ |

KEŞİF GEÇTİ: A3_U1, A5_U1, N1_U1, N1_U2. Eşiğe en çok yaklaşan geçmeyenler: A5_U2 (q 0,137), A3_U2 (q 0,368), A4_U1 (q 0,415). Geçmeyenlerin etiketi ön kayıt kuralıyla: yön tarafındaki uç 3 puanın altında -> TUTMADI, değilse (ya da n < 100) ÖLÇÜLEMEDİ.

## DOĞRULAMA (giriş 2020-01-01 .. 2026-05-29; yalnız KEŞİF GEÇTİ)

| hipotez | n | FARK [%95] | 2020-22 | 2023-26 | medyan | en büyük 10 hariç | FARK_B [%95] | PL1 | (a) (b) (c) (d) (e) (f) | ÖNERİLEN ETİKET |
|---|---|---|---|---|---|---|---|---|---|---|
| A3_U1 | 6.451 | +1,21 [+0,01; +2,42] | +0,73 [-1,12; +2,41] (2.217) | +1,46 [-0,07; +3,06] (4.234) | -2,34 | +0,61 | +2,77 [+1,12; +4,33] (ölçülemeyen 703) | %5,5 / +0,06 temiz | E E E E H H | ETKİ VAR, KULLANILABİLİR DEĞİL ((e) medyan ters; (f) portföy) |
| A5_U1 | 8.095 | +0,54 [-0,46; +1,50] | +0,74 [-0,85; +2,26] | +0,43 [-0,70; +1,64] | -1,77 | +0,11 | +1,33 [-0,02; +2,55] | %2,0 / -0,01 temiz | H E E H H H | DOĞRULANMADI (keşif şans olabilir) |
| N1_U1 | 3.238 | -6,83 [-8,87; -4,35] | -3,74 [-7,47; +1,24] (1.350) | -9,03 [-10,94; -7,14] (1.888) | -10,15 | -6,49 | - | %2,0 / +0,06 temiz | E E E - E - | ABD-ADAY (kaçınma adayı) |
| N1_U2 | 1.594 | -9,89 [-13,06; -6,22] | -4,51 [-10,46; +2,67] (620) | -13,30 [-16,12; -10,29] (974) | -16,67 | -8,91 | - | %2,5 / +0,04 temiz | E E E - E - | ABD-ADAY (kaçınma adayı) |

- A3_U1 (f): olay r60 ortancası +%1,33 (> 0) ama 10 yuvalı portföy +%193 ile rastgele aynı kova portföylerinin %89,5'ini geçiyor (gereken %90; rastgele %90'lık değer +%195, ortalama +%61); sıra karıştırmalı aralık +%85 .. +%1.203 (sonuç aynı gün sıraya çok bağlı). Mutlak: olay r60 ortalaması +%5,59, eş +%4,39; r > 0 payı %52.
- A5_U1: mutlak olay +%4,24 / eş +%3,70; portföy +%99 (rastgele payı %64,5).
- N1 (madde 3.02, kayıtsız pay satışı): mutlak olay r60 ortalaması U1 -%2,48 / eş +%4,34 (r > 0 payı %39,8); U2 -%6,45 / eş +%3,44 (%33,3). Etki 2023-26 hücresinde yoğun; 2020-22 hücresi aynı yönde ama aralığı sıfırı kesiyor (anlamlı ters değil). Ön kayıt gereği AŞAĞI yönlü doğrulanan tanım 'kaçınma adayı'dır; DURUM testi ayrı ön kayıt ister. Aynı şirket plasebosu (PL2) bu ön kayıtta yok: etkinin bir kısmı şirket türü olabilir (Devir 1 S5 / S2 dersleri).

## OLASILIK TABLOSU (250 işlem günü; doğrulama dönemi; eş = aynı gün, aynı kol evreni, aynı OYN beşte biri, aynı tanımda son 60 günde olayı yok)

| hipotez | n | ikiye katladı (pencerede): olay / eş, KAT [%95] | yarıya indi (pencerede): olay / eş, KAT [%95] | 250. gün >= 2x | 250. gün <= 0,5x |
|---|---|---|---|---|---|
| N1_U1 | 2.631 | %21,9 / %22,1; 0,99 [0,92; 1,05] | %42,5 / %29,8; 1,42 [1,36; 1,49] | %9,7 / %11,5; 0,85 [0,76; 0,93] | %29,8 / %18,2; 1,64 [1,55; 1,73] |
| N1_U2 | 1.275 | %25,3 / %27,3; 0,92 [0,83; 1,01] | %55,1 / %40,0; 1,38 [1,32; 1,44] | %8,2 / %12,6; 0,66 [0,55; 0,76] | %40,8 / %25,6; 1,59 [1,51; 1,68] |
| A3_U1 | 5.394 | %20,4 / %21,1; 0,97 [0,90; 1,03] | %23,9 / %29,2; 0,82 [0,76; 0,87] | %11,3 / %11,0; 1,03 [0,95; 1,10] | %13,1 / %17,3; 0,76 [0,69; 0,81] |
| A5_U1 | 6.806 | %15,3 / %16,3; 0,94 [0,88; 0,99] | %18,6 / %23,3; 0,80 [0,74; 0,85] | %8,8 / %8,5; 1,03 [0,96; 1,11] | %9,9 / %13,4; 0,74 [0,66; 0,81] |

Öteki 20 hipotezin keşif + doğrulama olasılık tablosu `iz_ara_8k_sonuc.json` > `bilgi` > `olasilik_kesif_dogrulama` (BİLGİ).

## BİLGİ (karardan SONRA; keşifte geçmeyen 20 hipotezin doğrulama dönemi; karar değildir)

| hipotez | n | FARK [%95] | FARK_B [%95] |
|---|---|---|---|
| A1_U1 | 8.084 | -2,41 [-3,23; -1,63] | - |
| A1_U2 | 3.147 | -5,08 [-6,93; -3,32] | - |
| A2_U1 | 1.210 | -3,26 [-6,07; -0,28] | -2,22 [-4,92; +0,84] |
| A2_U2 | 658 | -6,56 [-10,92; -2,19] | -4,99 [-9,01; -0,72] |
| A3_U2 | 2.366 | +4,37 [+2,52; +6,28] | +5,19 [+2,50; +7,81] |
| A4_U1 | 2.358 | +2,71 [+0,90; +4,73] | +6,19 [+3,54; +8,89] |
| A4_U2 | 1.152 | +5,97 [+2,81; +9,16] | +8,45 [+4,81; +12,04] |
| A5_U2 | 2.432 | +3,02 [+1,35; +4,64] | +3,55 [+1,23; +5,79] |
| A6_U1 | 1.873 | -3,01 [-5,76; -0,06] | -1,12 [-4,74; +2,12] |
| A6_U2 | 989 | -4,94 [-8,67; -1,32] | -3,59 [-8,50; +1,12] |
| A7_U1 | 15.169 | -0,04 [-0,64; +0,52] | - |
| A7_U2 | 4.362 | -0,55 [-1,89; +0,86] | - |
| A8_U1 | 2.238 | -4,20 [-5,74; -2,62] | - |
| A8_U2 | 874 | -5,95 [-8,89; -3,05] | - |
| N2_U1 | 971 | -4,16 [-7,30; -0,88] | - |
| N2_U2 | 593 | -4,17 [-9,05; +0,68] | - |
| N3_U1 | 951 | -0,55 [-2,54; +1,41] | - |
| N3_U2 | 291 | -2,38 [-7,67; +3,02] | - |
| N4_U1 | 740 | -3,75 [-7,23; -0,42] | - |
| N4_U2 | 313 | -7,97 [-13,70; -2,01] | - |

Okuma (sayıdan ayrı; karar değil): bilanço günü güçlü tepki ailesi (A3 - A5) doğrulama döneminde küçük hissede ve düşmüş hissede keşiften daha güçlü; ama keşifte BH'den geçmedikleri için bu dönemden seçilmeleri yeni bir ön kayıt ister (seçim yanlılığı). Doğrulama döneminde birçok 'iyi haber' tanımı (A1, A2, A6, A8) eşlerinden geride: 2020-26'da 8-K veren hisseler genel olarak eşlerinden kötü olabilir (şirket türü; PL2 yok).

## ÖNERİLEN ETİKETLER (karar ana modelindir)

- N1_U1, N1_U2 (3.02 kayıtsız pay satışı): ABD-ADAY (kaçınma adayı); Avrupa verisi yok; iz için ileri test ve ayrı ön kayıtlı DURUM testi + aynı şirket plasebosu gerekir.
- A3_U1 (2.02 + TG >= +%10): ETKİ VAR, KULLANILABİLİR DEĞİL ((e) medyan FARK -2,34; (f) portföy %89,5 < %90).
- A5_U1: DOĞRULANMADI (keşif şans olabilir).
- Öteki 20: keşif yok (TUTMADI 12, ÖLÇÜLEMEDİ 8; tablo yukarıda).

## SINIRLAR

1. Yalnız bugün yaşayan 3.749 ABD hissesi: kötü haber tanımlarında (N1 - N4) etki küçük ölçülür, olasılık tablosunda yarıya inme payı düşüktür.
2. Madde numarası şirketin beyanıdır; aynı içerik farklı maddeyle bildirilebilir. 2.02 tepki günü kabul saatine dayanır (çağrı saati değil); erken kapanış günleri ayrılmaz.
3. Düzeltilmiş kapanış Yahoo'nun bugünkü düzeltmesidir; TG ve DÜŞMÜŞ oran olduğu için geleceğe bağlı düzeltme çarpanından etkilenmez (kesme testi bunu ham matrisle sınadı). HK ham hacimdir; 60 gün içinde bölünme varsa bozulur.
4. FARK_B ikizi bulunamayan olay payı yüksek: keşifte A3_U1 862 / 2.897, A5_U1 1.134 / 5.263 (aynı OYN beşte birinde, 8-K'sız, aynı büyüklükte yükseliş günü +-20 günde 10'dan az). İkizler olayın kendi hissesini de içerebilir (ön kayıt dışlamıyor; A3_U1 doğrulamada 745 olayda).
5. Aynı şirket plasebosu (PL2) bu ön kayıtta yok; N1'in etkisinin bir kısmı şirket türü olabilir.
6. U2 kovaları U2 evreni içinde kesitsel kuruldu (V6).
7. Avrupa'da karşılık yok: en fazla ABD-ADAY.

## KONTROL LİSTESİ

`IZ_ARA_8K_KONTROL.md` (K1-K13 EVET, K14 UYGULANMAZ; her komutun başında `IZ_KARNE.ik_kontrol_kapisi` geçti). Uygulamada doğrulanan: K1 eşler cetvelden, ikinci eş V9, PL1 200 tekrar, portföy tabanı aynı kova; K2 kesme testi 300 / 300 fark 0, keşif doğrulama getirisini yüklemedi (kod denetimi + `kesif_yapildi.txt` 07:22, `dogrula_yapildi.txt` 07:23); K3 T barı ve giriş barı geçerlilik; K4 60 gün tekil, medyan ve en büyük 10 hariç her satırda; K5 T+1 açılışı; K6 tek kip; K7 SINIR 1; K8 keşif / doğrulama, BH 24, iki doğrulama hücresi; K9 ön kayıt f27a542, KONTROL dosyası olay tablosundan önce (c8bce13 07:15; olay 07:17); K10 36 / 36; K11 6 / 6 hücre, 15 / 15 r60; K12 sayı ve yorum ayrı; K13 yeni dosyalar yalnız `arastirma_cikti/iz_ara/` ve `IA_SCR/k8/`, defter / cetvel / T2 dosyalarına dokunulmadı, ağ yok, e-posta / anahtar taraması temiz, bu ajan commit yapmadı.

## HATA

1. (kendi hatam, düzeltildi; olay tablosundan önce) Giriş günü yardımcısı `np.where` ile Timestamp / NaT karıştırıyordu; NaT dizisiyle yeniden yazıldı. İlk sürümün kısa sınamasında yakalandı; sonuç etkilenmedi.
2. (kendi hatam, düzeltildi; ilk koşudan önce) İkiz kuralı için 2012 bildirimleri takvimin ilk satırına (2013-01-02) eşleniyordu; takvim başından önceki bildirim -1 yapıldı (yalnız ilk günlerin ikiz dışlamasını etkilerdi).
3. (kendi hatam, düzeltildi; ilk koşudan önce) Gömülü etki testinde rastgele olayların ilk 1.000'i alınıyordu (ilk aylara yanlı); rastgele örnekleme yapıldı.
4. (kendi hatam, etkisiz) NaT birimsiz yazılmıştı (NumPy uyarısı); birim eklendi (olay komutundan sonra, testten önce; sonuç değişmez).
5. (süreç, bilgi) Bu ajanın dosyaları (`iz_ara_8k.py`, `IZ_ARA_8K_KONTROL.md`, iki json) başka bir oturumun commit'lerine (c8bce13, cd1dcf6, d8bec1e) `git add` ile girmiş; bu ajan commit yapmadı. Rapor ve son kod sürümü commit edilmemiş olabilir; ana model denetlemeli.
6. (ön kayıt boşluğu, bilgi) Doğrulamada (a) EVET (b) HAYIR durumu ön kayıt tablosunda yok; kodda 'BELİRSİZ' etiketi yazılır (bu koşuda oluşmadı).
7. (kalibrasyon, bilgi) Tek taraflı p <= 0,10'da yanlış alarm U1 n 100 aşağı yönde %17, U2 n 3.000'de %15 (nominal %10); BH'nin en sıkı eşiğinde %0 - %5.

Kod değişirse Colab'da çalışma zamanını yeniden başlatın (exec önbelleği).
