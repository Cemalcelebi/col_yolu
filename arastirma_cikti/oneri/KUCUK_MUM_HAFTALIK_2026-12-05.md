# HAFTALIK EN KÜÇÜK MUM TARAMASI (BIST + ABD) — karar haftası 30 Kasım – 4 Aralık 2026

**ÖLÇÜLMÜŞ SİNYAL DEĞİL; ADAY LİSTESİ. Küçük mum yön söylemez (RKLB'de 14 küçük mumlu haftanın 6'sı sonra artı, 8'i eksi). Hiçbir satır 'al' ya da öneri değildir; karar Cemal'indir.**

Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py (kucuk_mum_haftalik 1.0 (2026-12-05)). İş tanımı: KUCUK_MUM_IS_TANIMI_2026-12-05.md (değişmedi). Bilgi tarihi <= 4 Aralık 2026. Oranlar düzeltilmiş seriden, gösterilen fiyatlar ham.

## ÖZET

| Pazar | Evren | Taranan (>= 20 geçerli hafta) | Karar haftası geçerli | Şartı geçen | Devralma şüphesi | Aşırı dar | Liste A havuzu | ORAN1 ortanca | %10 dilim | %90 dilim | ORAN1 <= 0,5 | ORAN1 <= 0,7 | Ardışık >= 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BIST | 586 | 584 | 555 | 440 | 0 | 0 | 440 | 0.96 | 0.61 | 1.62 | 15 | 88 | 2 |
| ABD | 4094 | 3759 | 3673 | 2316 | 20 | 17 | 2288 | 1.00 | 0.66 | 1.65 | 34 | 322 | 10 |

Şart: BIST karar haftası geçerli + 20 gün medyan işlem değeri evrenin alt %20'si dışında (eşik 5.9 M TL) + Uzak listesi hariç; ABD karar haftası geçerli + 20 gün medyan işlem değeri >= 5 M$ + kapanış >= 2 $ + fon hariç. ORAN dağılımı Liste A havuzunda (şart + süzgeç temiz).

### RKLB bilinen cevap sınaması (koşudan önce `test`)

| Hafta | Beklenen boy / oran | Bulunan boy / oran | Sonuç |
|---|---|---|---|
| 2026-03-09 | 8.6 % / 0.50 | 8.6 % / 0.45 | TUTTU |
| 2026-08-31 | 5.5 % / 0.30 | 5.5 % / 0.30 | TUTTU |
| 2026-03-23 | 24.0 % / 1.30 | 24.1 % / 1.28 | TUTTU |

## LİSTE A BIST — ORAN1 en küçük 30

| # | Sembol | ORAN1 | ORAN3 | Ardışık | Boy % | Gövde % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | BB yüzdelik | Likidite (M) | Dünkü puan / bayrak | Sektör |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KLSYN | 0.25 | 0.94 | 1 | 3.7 | 0.8 | 13.10 | 12.53 | -4.3 | 14.41 | RAF | -25 | 0.23 | -6.6 | 0.72 | 34.6 | 4 / 2 (zarar,nakit_yakan) | Tüketim-Döngüsel |
| 2 | GEDIK | 0.31 | 0.66 | 1 | 3.1 | 1.3 | 4.50 | 4.36 | -3.1 | 4.95 |  | -44 | 0.01 | -8.5 | 0.73 | 8.6 | 4 / 0 (-) | Finans |
| 3 | ZRGYO | 0.34 | 0.75 | 1 | 2.5 | 0.2 | 18.06 | 15.77 | -12.7 | 19.87 |  | -30 | 0.58 | -4.9 | 0.84 | 13.1 | 5 / 0 (-) | GYO |
| 4 | ALGYO | 0.38 | 0.83 | 1 | 4.0 | 0.8 | 2.53 | 2.39 | -5.5 | 2.78 |  | -70 | 0.05 | -13.9 | 0.26 | 23.8 | 5 / 0 (-) | GYO |
| 5 | EUPWR [TASFİYE>%1] | 0.39 | 0.87 | 2 | 7.9 | 0.9 | 32.50 | 28.85 | -11.2 | 35.75 |  | -70 | 0.04 | -34.5 | 0.74 | 605.0 | 4 / 0 (-) | Sanayi |
| 6 | AKFYE | 0.41 | 0.74 | 1 | 4.9 | 1.5 | 2.66 | 2.50 | -6.1 | 2.93 |  | -46 | 0.05 | -30.2 | 0.60 | 71.7 | 4 / 0 (-) | Kamu Hizmeti |
| 7 | HALKB | 0.42 | 0.92 | 1 | 3.7 | 1.7 | 37.34 | 35.14 | -5.9 | 41.07 |  | -31 | 0.23 | -14.9 | 0.64 | 567.2 | 4 / 0 (-) | Finans |
| 8 | BNTAS | 0.43 | 0.81 | 2 | 3.4 | 0.2 | 4.95 | 4.69 | -5.2 | 5.44 |  | -35 | 0.22 | -7.3 | 0.43 | 5.9 | 5 / 0 (-) | Tüketim-Döngüsel |
| 9 | OZYSR | 0.44 | 0.61 | 2 | 4.6 | 2.5 | 14.79 | 12.28 | -17.0 | 16.27 | RAF | +0 | 1.00 | +26.0 | 0.46 | 20.3 | 6 / 0 (-) | Sanayi |
| 10 | KRVGD | 0.47 | 1.18 | 1 | 3.7 | 1.9 | 1.62 | 1.57 | -3.2 | 1.78 |  | -54 | 0.01 | -26.7 | 0.98 | 10.8 | 4 / 1 (dusuk_fiyat) | Tüketim-Temel |
| 11 | KOCMT | 0.48 | 0.66 | 1 | 8.5 | 0.4 | 2.24 | 2.08 | -7.3 | 2.46 |  | -65 | 0.05 | -13.5 | 0.64 | 63.1 | 6 / 1 (zarar) | Temel Madde |
| 12 | BORLS | 0.48 | 0.92 | 1 | 10.5 | 3.5 | 1.43 | 1.34 | -6.1 | 1.57 |  | -84 | 0.01 | -25.1 | 0.44 | 46.1 | 2 / 4 (zarar,zirve_uzak,kucuk,dusuk_fiyat) | Sanayi |
| 13 | BLUME | 0.49 | 0.73 | 2 | 6.9 | 2.0 | 30.60 | 27.66 | -9.6 | 33.66 |  | -43 | 0.43 | -5.0 | 0.04 | 176.4 | 7 / 2 (zarar,nakit_yakan) | Teknoloji |
| 14 | TRALT | 0.49 | 0.91 | 1 | 6.2 | 0.3 | 35.90 | 31.34 | -12.7 | 39.49 |  | -43 | 0.19 | -18.2 | 0.33 | 2595.3 | 5 / 0 (-) | Temel Madde |
| 15 | OZKGY | 0.50 | 1.05 | 1 | 3.2 | 1.1 | 10.95 | 10.60 | -3.2 | 12.04 |  | -33 | 0.04 | -9.2 | 0.93 | 24.2 | 6 / 1 (nakit_yakan) | GYO |
| 16 | LRSHO | 0.51 | 0.95 | 1 | 5.7 | 0.7 | 1.41 | 1.32 | -6.2 | 1.55 |  | -77 | 0.03 | -23.4 | 0.75 | 11.6 | 3 / 3 (zarar,zirve_uzak,dusuk_fiyat) | Sanayi |
| 17 | BURVA | 0.52 | 0.99 | 1 | 11.2 | 4.4 | 200.00 | 193.06 | -3.5 | 220.00 |  | -85 | 0.02 | -63.2 | 0.19 | 16.2 | 3 / 3 (zarar,nakit_yakan,zirve_uzak) | Sanayi |
| 18 | ENDAE | 0.52 | 1.38 | 1 | 7.4 | 5.0 | 7.17 | 6.66 | -7.1 | 7.89 |  | -70 | 0.02 | -42.7 | 1.00 | 36.0 | 5 / 0 (-) | Kamu Hizmeti |
| 19 | METRO | 0.52 | 0.78 | 1 | 5.5 | 0.7 | 8.70 | 7.70 | -11.5 | 9.57 | RAF | -12 | 0.69 | +13.4 | 0.28 | 55.2 | 3 / 0 (-) | Finans |
| 20 | GOODY | 0.52 | 0.84 | 1 | 4.8 | 1.2 | 1.67 | 1.60 | -4.3 | 1.84 |  | -60 | 0.02 | -25.4 | 0.77 | 8.8 | 4 / 1 (zarar) | Tüketim-Döngüsel |
| 21 | AGHOL | 0.52 | 1.02 | 1 | 4.1 | 1.3 | 23.94 | 23.07 | -3.6 | 26.33 |  | -35 | 0.03 | -26.7 | 0.90 | 60.4 | 4 / 0 (-) | Sanayi |
| 22 | ULUSE | 0.53 | 0.81 | 1 | 7.7 | 3.1 | 121.30 | 115.25 | -5.0 | 133.43 |  | -67 | 0.02 | -19.5 | 0.76 | 19.0 | 5 / 0 (-) | Sanayi |
| 23 | GSDDE | 0.53 | 0.74 | 1 | 6.5 | 1.4 | 9.27 | 8.91 | -3.9 | 10.20 |  | -51 | 0.03 | -20.9 | 0.54 | 13.9 | 4 / 1 (nakit_yakan) | Sanayi |
| 24 | ATATP | 0.54 | 0.70 | 2 | 8.0 | 3.2 | 173.50 | 164.44 | -5.2 | 190.85 |  | -53 | 0.03 | -26.5 | 0.74 | 129.8 | 5 / 0 (-) | Teknoloji |
| 25 | MOGAN | 0.54 | 0.86 | 2 | 8.3 | 4.8 | 7.51 | 7.19 | -4.2 | 8.26 |  | -66 | 0.04 | -18.8 | 0.73 | 46.8 | 4 / 1 (zarar) | Kamu Hizmeti |
| 26 | KORDS | 0.54 | 0.74 | 1 | 7.6 | 0.9 | 2.25 | 2.08 | -7.7 | 2.48 |  | -57 | 0.04 | -26.0 | 0.65 | 40.6 | 6 / 0 (-) | Tüketim-Döngüsel |
| 27 | BURCE | 0.54 | 1.62 | 1 | 7.4 | 1.0 | 15.84 | 14.46 | -8.7 | 17.42 |  | -81 | 0.03 | -38.4 | 0.80 | 51.2 | 3 / 2 (nakit_yakan,zirve_uzak) | Sanayi |
| 28 | ESCOM | 0.55 | 0.83 | 1 | 6.9 | 3.6 | 3.04 | 2.94 | -3.3 | 3.34 |  | -56 | 0.01 | -29.8 | 0.56 | 28.0 | 5 / 1 (nakit_yakan) | Teknoloji |
| 29 | ASELS | 0.55 | 0.78 | 1 | 5.7 | 0.4 | 335.75 | 304.78 | -9.2 | 369.33 |  | -25 | 0.25 | -4.3 | 0.14 | 9462.1 | 7 / 0 (-) | Sanayi |
| 30 | SKYMD | 0.55 | 0.68 | 1 | 7.5 | 7.3 | 9.32 | 9.11 | -2.2 | 10.25 |  | -55 | 0.05 | -27.6 | 0.86 | 26.1 | 5 / 1 (zarar) | Finans |

## LİSTE A ABD — ORAN1 en küçük 30

| # | Sembol | ORAN1 | ORAN3 | Ardışık | Boy % | Gövde % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | BB yüzdelik | Likidite (M) | Dünkü puan / bayrak | Sektör |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BILL [DEVRALMA-TEYİT] | 0.11 | 0.76 | 2 | 1.0 | 0.5 | 61.99 | 50.96 | -17.8 | 68.19 | RAF | -7 | 0.87 | +38.3 | 0.77 | 202.3 | yok | yok |
| 2 | SYNA [DEVRALMA-TEYİT] | 0.21 | 0.23 | 9 | 2.1 | 2.0 | 115.25 | 112.79 | -2.1 | 126.78 | RAF | -23 | 0.46 | -3.8 | 0.08 | 193.5 | 3 / 1 (zarar) | Technology |
| 3 | QGEN [DEVRALMA-TEYİT] | 0.21 | 0.24 | 6 | 1.1 | 0.1 | 49.20 | 47.81 | -2.8 | 54.12 | RAF | -14 | 0.88 | +8.4 | 0.04 | 116.7 | yok | Healthcare |
| 4 | VRNS [DEVRALMA-TEYİT] | 0.21 | 0.14 | 7 | 1.8 | 0.5 | 49.78 | 47.84 | -3.9 | 54.76 | RAF | -1 | 0.97 | -0.7 | 0.06 | 169.0 | yok | BILINMIYOR |
| 5 | MG [DEVRALMA-TEYİT] | 0.22 | 0.13 | 5 | 1.4 | 0.1 | 20.25 | 19.74 | -2.5 | 22.28 | RAF | -8 | 0.77 | -2.5 | 0.02 | 6.5 | 3 / 0 (-) | yok |
| 6 | SGRY [DEVRALMA-TEYİT] | 0.29 | 0.24 | 6 | 2.9 | 1.1 | 26.46 | 25.25 | -4.6 | 29.11 | RAF | -3 | 0.95 | +90.5 | 0.17 | 52.1 | 2 / 1 (zarar) | Healthcare |
| 7 | RXO [DEVRALMA-TEYİT] | 0.29 | 0.34 | 9 | 2.8 | 0.1 | 29.54 | 27.07 | -8.4 | 32.49 | RAF | -1 | 0.97 | +1.6 | 0.11 | 104.5 | 5 / 2 (zarar,nakit_yakan) | Industrials |
| 8 | PGY | 0.39 | 1.13 | 1 | 5.2 | 0.3 | 14.95 | 12.54 | -16.1 | 16.44 |  | -44 | 0.20 | -17.9 | 0.69 | 23.5 | 4 / 2 (pay_ihrac,raf) | Technology |
| 9 | SSRM | 0.41 | 1.25 | 1 | 5.3 | 2.0 | 25.09 | 20.80 | -17.1 | 27.60 |  | -36 | 0.21 | -29.3 | 0.74 | 64.2 | yok | Basic Materials |
| 10 | KTB | 0.41 | 0.72 | 2 | 3.2 | 1.2 | 82.04 | 75.80 | -7.6 | 90.24 | RAF | -7 | 0.76 | +25.0 | 0.11 | 54.3 | 3 / 0 (-) | yok |
| 11 | LOGI | 0.43 | 0.79 | 1 | 3.0 | 1.1 | 98.57 | 93.76 | -4.9 | 108.43 |  | -23 | 0.37 | +0.3 | 0.10 | 73.9 | yok | yok |
| 12 | PRDO | 0.44 | 0.70 | 2 | 3.5 | 0.5 | 27.97 | 26.18 | -6.4 | 30.77 |  | -26 | 0.18 | -16.5 | 0.20 | 21.0 | 4 / 0 (-) | Consumer Defensive |
| 13 | HIMS | 0.44 | 1.12 | 1 | 7.2 | 1.5 | 14.87 | 13.19 | -11.3 | 16.36 |  | -64 | 0.06 | -51.9 | 0.84 | 190.2 | 5 / 1 (zarar) | Healthcare |
| 14 | CART | 0.44 | 0.38 | 5 | 3.7 | 2.0 | 56.23 | 54.50 | -3.1 | 61.85 | RAF | -9 | 0.74 | +17.7 | 0.03 | 180.3 | yok | Consumer Cyclical |
| 15 | IOVA | 0.44 | 0.70 | 1 | 7.3 | 0.4 | 7.16 | 6.39 | -10.8 | 7.88 | RAF | -53 | 0.30 | -51.0 | 0.13 | 67.3 | 4 / 4 (zarar,nakit_yakan,pay_ihrac,raf) | Healthcare |
| 16 | RGEN | 0.45 | 0.83 | 1 | 4.5 | 1.5 | 173.10 | 157.06 | -9.3 | 190.41 | RAF | -13 | 0.67 | -0.4 | 0.10 | 124.0 | yok | Healthcare |
| 17 | CLBT | 0.45 | 0.96 | 1 | 4.6 | 2.9 | 11.84 | 10.22 | -13.7 | 13.02 |  | -39 | 0.30 | +5.2 | 0.51 | 21.0 | yok | Technology |
| 18 | IMMX | 0.45 | 0.72 | 2 | 7.2 | 3.3 | 7.62 | 6.76 | -11.3 | 8.38 |  | -50 | 0.09 | -19.5 | 0.12 | 8.2 | yok | Healthcare |
| 19 | NEXA | 0.46 | 0.97 | 1 | 5.7 | 0.4 | 10.93 | 9.25 | -15.4 | 12.02 |  | -35 | 0.23 | -17.2 | 0.38 | 6.3 | yok | Basic Materials |
| 20 | MTD | 0.47 | 0.89 | 1 | 2.7 | 0.9 | 1711.17 | 1602.30 | -6.4 | 1882.29 | RAF | -5 | 0.86 | +10.4 | 0.09 | 246.7 | yok | yok |
| 21 | DRI | 0.47 | 0.89 | 1 | 3.0 | 0.1 | 243.13 | 220.21 | -9.4 | 267.44 | RAF | -1 | 0.94 | +23.0 | 0.63 | 213.3 | yok | Consumer Cyclical |
| 22 | THRM | 0.48 | 0.89 | 1 | 4.7 | 1.0 | 30.75 | 27.43 | -10.8 | 33.83 |  | -32 | 0.27 | +3.6 | 0.39 | 19.7 | 2 / 1 (pay_ihrac) | yok |
| 23 | WLFC | 0.48 | 0.89 | 1 | 5.3 | 0.9 | 40.66 | 38.12 | -6.2 | 44.73 |  | -50 | 0.10 | -0.2 | 0.41 | 6.5 | 5 / 1 (raf) | yok |
| 24 | VIR | 0.48 | 1.19 | 1 | 5.4 | 0.9 | 10.14 | 8.17 | -19.4 | 11.15 | RAF | -29 | 0.32 | -13.3 | 0.99 | 22.0 | 1 / 4 (zarar,nakit_yakan,pay_ihrac,raf) | BILINMIYOR |
| 25 | FERG | 0.48 | 1.02 | 1 | 2.8 | 1.5 | 258.83 | 235.30 | -9.1 | 284.71 | RAF | -3 | 0.87 | +18.1 | 0.42 | 329.9 | yok | Industrials |
| 26 | ZBRA | 0.48 | 1.07 | 1 | 3.5 | 0.5 | 332.15 | 291.74 | -12.2 | 365.36 | RAF | -15 | 0.66 | -14.2 | 0.14 | 166.2 | yok | yok |
| 27 | NUTX | 0.49 | 0.82 | 1 | 6.7 | 3.4 | 173.50 | 151.94 | -12.4 | 190.85 | RAF | -22 | 0.47 | -14.9 | 0.20 | 19.4 | 3 / 0 (-) | yok |
| 28 | ASM | 0.49 | 1.19 | 1 | 7.4 | 4.1 | 4.17 | 3.16 | -24.3 | 4.59 |  | -65 | 0.20 | -24.9 | 0.74 | 16.1 | yok | Basic Materials |
| 29 | RARE | 0.49 | 0.78 | 2 | 6.3 | 2.2 | 18.82 | 15.01 | -20.2 | 20.70 |  | -53 | 0.26 | +21.6 | 0.57 | 47.1 | 1 / 3 (zarar,nakit_yakan,pay_ihrac) | Healthcare |
| 30 | MDLZ | 0.49 | 0.85 | 1 | 2.6 | 1.4 | 66.53 | 63.53 | -4.5 | 73.18 | RAF | -3 | 0.79 | +10.1 | 0.05 | 552.6 | yok | Consumer Defensive |

## LİSTE B BIST — ARDIŞIK >= 3, ORAN3 en küçük 20 (bilgi; RKLB dairesine en yakın görüntü)

| # | Sembol | ORAN1 | ORAN3 | Ardışık | Boy % | Gövde % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | BB yüzdelik | Likidite (M) | Dünkü puan / bayrak | Sektör |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ENERY | 0.61 | 0.58 | 4 | 5.7 | 5.3 | 15.18 | 13.44 | -11.5 | 16.70 | RAF | -0 | 1.00 | +6.3 | 0.16 | 357.2 | 5 / 0 (-) | Kamu Hizmeti |
| 2 | AVGYO | 0.64 | 0.63 | 3 | 10.5 | 5.1 | 14.65 | 13.82 | -5.7 | 16.11 | RAF | -24 | 0.40 | -9.2 | 0.02 | 9.2 | 1 / 1 (nakit_yakan) | GYO |

## LİSTE B ABD — ARDIŞIK >= 3, ORAN3 en küçük 20 (bilgi; RKLB dairesine en yakın görüntü)

| # | Sembol | ORAN1 | ORAN3 | Ardışık | Boy % | Gövde % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | BB yüzdelik | Likidite (M) | Dünkü puan / bayrak | Sektör |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MG [DEVRALMA-TEYİT] | 0.22 | 0.13 | 5 | 1.4 | 0.1 | 20.25 | 19.74 | -2.5 | 22.28 | RAF | -8 | 0.77 | -2.5 | 0.02 | 6.5 | 3 / 0 (-) | yok |
| 2 | VRNS [DEVRALMA-TEYİT] | 0.21 | 0.14 | 7 | 1.8 | 0.5 | 49.78 | 47.84 | -3.9 | 54.76 | RAF | -1 | 0.97 | -0.7 | 0.06 | 169.0 | yok | BILINMIYOR |
| 3 | SYNA [DEVRALMA-TEYİT] | 0.21 | 0.23 | 9 | 2.1 | 2.0 | 115.25 | 112.79 | -2.1 | 126.78 | RAF | -23 | 0.46 | -3.8 | 0.08 | 193.5 | 3 / 1 (zarar) | Technology |
| 4 | QGEN [DEVRALMA-TEYİT] | 0.21 | 0.24 | 6 | 1.1 | 0.1 | 49.20 | 47.81 | -2.8 | 54.12 | RAF | -14 | 0.88 | +8.4 | 0.04 | 116.7 | yok | Healthcare |
| 5 | SGRY [DEVRALMA-TEYİT] | 0.29 | 0.24 | 6 | 2.9 | 1.1 | 26.46 | 25.25 | -4.6 | 29.11 | RAF | -3 | 0.95 | +90.5 | 0.17 | 52.1 | 2 / 1 (zarar) | Healthcare |
| 6 | RXO [DEVRALMA-TEYİT] | 0.29 | 0.34 | 9 | 2.8 | 0.1 | 29.54 | 27.07 | -8.4 | 32.49 | RAF | -1 | 0.97 | +1.6 | 0.11 | 104.5 | 5 / 2 (zarar,nakit_yakan) | Industrials |
| 7 | CART | 0.44 | 0.38 | 5 | 3.7 | 2.0 | 56.23 | 54.50 | -3.1 | 61.85 | RAF | -9 | 0.74 | +17.7 | 0.03 | 180.3 | yok | Consumer Cyclical |
| 8 | SEB | 0.50 | 0.50 | 3 | 3.5 | 2.1 | 3594.34 | 3498.63 | -2.7 | 3953.77 |  | -40 | 0.13 | -9.5 | 0.03 | 48.8 | 4 / 0 (-) | yok |
| 9 | FULC [DEVRALMA-TEYİT] | 0.61 | 0.61 | 17 | 2.6 | 1.5 | 3.89 | 3.61 | -7.3 | 4.28 |  | -75 | 0.81 | +3.2 | 0.28 | 5.3 | yok | Healthcare |
| 10 | MIAX | 0.67 | 0.62 | 3 | 6.2 | 1.3 | 38.42 | 33.47 | -12.9 | 42.26 |  | -33 | 0.51 | +25.1 | 0.21 | 36.3 | 5 / 1 (pay_ihrac) | yok |

Sütunlar: ORAN1 = karar haftası boyu / önceki 26 geçerli haftanın boy ortancası; ORAN3 = son 3 geçerli hafta boy ortalaması / aynı normal; Boy = (H - L) / C; Stop adayı = son 4 geçerli haftanın en düşük Low'u x 0,98 (ham); RAF = kapanış > 50 haftalık ortalama VE ortalama 8 hafta öncekinden yüksek ('-' = 58 hafta geçmiş yok); Konum26 = 26 haftalık dip-tepe aralığında yer (0 dip, 1 tepe); BB yüzdelik = günlük 20/2 Bollinger genişliğinin son 250 gündeki sırası (küçük = dar); Likidite = 20 gün medyan işlem değeri (BIST M TL, ABD M$); Dünkü puan / bayrak = dünkü TARAMA v2 profil puanı (0-8) / kırmızı bayrak sayısı (adlar); 'yok' = dünkü taramada yok (ABD'de 5 mlr $ üstü ya da dünkü süzgeç dışı).

## SÜZGECE TAKILANLAR

- BIST devralma şüphesi: 0; ilk 15: yok.
- BIST aşırı dar (boy < %1, devralma dışı): 0; ilk 15: yok.
- ABD devralma şüphesi: 20; ilk 15: BRZE (oran1 0.05; 2026-10-20 +51.7%; sonra std 0.0028 < önce 0.0495/3), SLN (oran1 0.05; 2026-10-19 +125.6%; sonra std 0.0025 < önce 0.0534/3), BMBL (oran1 0.07; 2026-10-13 +56.6%; sonra std 0.0025 < önce 0.0705/3), PTC (oran1 0.09; 2026-10-05 +33.5%; sonra std 0.0027 < önce 0.0277/3), ADT (oran1 0.10; 2026-10-29 +33.2%; sonra std 0.0032 < önce 0.0198/3), LIND (oran1 0.12; 2026-11-30 +24.8%; sonra std 0.0028 < önce 0.0340/3), OPCH (oran1 0.15; 2026-10-06 +32.6%; sonra std 0.0035 < önce 0.0195/3), GFR (oran1 0.16; 2026-11-09 +38.0%; sonra std 0.0053 < önce 0.0316/3), ARX (oran1 0.59; 2026-08-13 +43.4%; sonra std 0.0021 < önce 0.0451/3), NTNX (oran1 0.67; 2026-11-25 -15.2%; sonra std 0.0057 < önce 0.0242/3), MRNA (oran1 0.67; 2026-08-20 -23.5%; sonra std 0.0575 < önce 0.2326/3), USAS (oran1 0.71; 2026-11-27 +16.8%; sonra std 0.0086 < önce 0.0502/3), SRZN (oran1 0.80; 2026-10-12 -16.6%; sonra std 0.0440 < önce 0.1494/3), MKTX (oran1 0.88; 2026-07-30 +29.5%; sonra std 0.0010 < önce 0.0212/3), NRGV (oran1 1.08; 2026-12-01 +17.3%; sonra std 0.0069 < önce 0.0631/3).
- ABD aşırı dar (boy < %1, devralma dışı): 8; ilk 15: INSM (boy 0.53 %), CCC (boy 0.78 %), BWIN (boy 0.74 %), PAG (boy 0.50 %), RNW (boy 0.94 %), CZR (boy 0.99 %), SLAB (boy 0.90 %), OGN (boy 0.86 %).

## ÖZ DENETİM — Yahoo interval=1wk karşılaştırması (Liste A ilk 5, her pazar)

| Pazar | Sembol | Bizim O / H / L / C | Yahoo O / H / L / C | En büyük fark | Sonuç |
|---|---|---|---|---|---|
| BIST | KLSYN | 13.20 / 13.45 / 12.96 / 13.10 | 13.20 / 13.45 / 12.96 / 13.10 | +0.00 | AYNI |
| BIST | GEDIK | 4.56 / 4.59 / 4.45 / 4.50 | 4.56 / 4.59 / 4.45 / 4.50 | +0.00 | AYNI |
| BIST | ZRGYO | 18.09 / 18.48 / 18.03 / 18.06 | 18.09 / 18.48 / 18.03 / 18.06 | +0.00 | AYNI |
| BIST | ALGYO | 2.55 / 2.61 / 2.51 / 2.53 | 2.55 / 2.61 / 2.51 / 2.53 | +0.00 | AYNI |
| BIST | EUPWR | 32.80 / 33.38 / 30.82 / 32.50 | 32.80 / 33.38 / 30.82 / 32.50 | +0.00 | AYNI |
| ABD | BILL | 61.71 / 62.30 / 61.65 / 61.99 | 61.71 / 62.30 / 61.65 / 61.99 | +0.00 | AYNI |
| ABD | SYNA | 117.58 / 117.66 / 115.25 / 115.25 | 117.58 / 117.66 / 115.25 / 115.25 | +0.00 | AYNI |
| ABD | QGEN | 49.15 / 49.32 / 48.79 / 49.20 | 49.15 / 49.32 / 48.79 / 49.20 | +0.00 | AYNI |
| ABD | VRNS | 49.51 / 50.10 / 49.19 / 49.78 | 49.51 / 50.10 / 49.19 / 49.78 | +0.00 | AYNI |
| ABD | MG | 20.23 / 20.47 / 20.19 / 20.25 | 20.23 / 20.47 / 20.19 / 20.25 | +0.00 | AYNI |

## VERİ NOTU

- BIST: dosya bist/fiyat.pkl (scratchpad); sembol 587; evren kaynağı: dünkü BIST taraması (bist_tarama_2026-12-05.csv); 4 Aralık sonrası atılan bar 0; NaN satır atılan 0; veride olmayan evren sembolü 0 ().
- ABD: dosya abd/fiyat/fiyat.pkl (scratchpad); sembol 4094; evren kaynağı: hazır ABD fiyat seti (SEC'te geliri olan şirketler); 4 Aralık sonrası atılan bar 0; NaN satır atılan 0; veride olmayan evren sembolü 0 ().
- ABD fon / ETF listesi: K55_EVREN_DISI.csv fon_evren_disi (evren_disi_ABD.csv repo kökünde yok) + piyasa vekili ETF'ler ['SPY', 'IWM', 'QQQ', 'DIA']; veride bulunup çıkarılan: AGQ, FXE, FXY, IWM, SPY, USO. Hazır set SEC'te geliri olan şirketlerden kurulduğu için fonlar zaten büyük ölçüde dışarıdadır.
- BIST: < 20 geçerli hafta yüzünden taranmayan 2; karar haftası geçersiz (eksik gün / kilitli / hacimsiz gün) 29; son 150 günde tek gün |getiri| >= %40 (bilgi, sicrama40) 5.
- ABD: < 20 geçerli hafta yüzünden taranmayan 335; karar haftası geçersiz (eksik gün / kilitli / hacimsiz gün) 86; son 150 günde tek gün |getiri| >= %40 (bilgi, sicrama40) 631.
- Hayatta kalma: evren bugünün listesi; tarama olduğu için sonuç ölçülmez, yanlılık yorumu yapılmaz.
- İleri test kaydı (§6) csv'de: ileri_kayit = A_ilk20 / ters_uc / taban; giriş 7 Aralık açılışı, stop = stop_aday, hedef +%10, 40 işlem günü (ana model IK_ILERI'ye yazar).

## ÖZ DENETİM — bağımsız yeniden hesap ve günlük bar incelemesi

- ORAN1 bağımsız kısa kodla (scratchpad oneri/kucuk/bagimsiz_oran1.py; ana modülü içe aktarmaz, pandas resample W-FRI) Liste A havuzundaki 2.728 hissenin tamamı için yeniden hesaplandı: en büyük fark 4e-16, farklı satır 0. Haftalık O / H / L / C Yahoo interval=1wk ile her pazarda ilk 5'te birebir aynı (yukarıdaki tablo).
- RKLB bilinen cevap: üç haftanın üçü de toleransta (9 Mart oranı 0,45; iş tanımındaki 'yaklaşık 0,5'e en uzak olan bu).
- Günlük bar incelemesi (her pazarda Liste A ilk 10 + Liste B; son 120 gün: kilitli / hacimsiz gün, |getiri| >= %8 günler, bölünme / temettü, son 20 gün oynaklığı / önceki 120 gün):
  - ABD Liste A ilk 10'un 7'si BEKLEYEN DEVRALMADIR (web'de teyit, 5 Aralık 2026): BILL (TPG + Corpay, 63,25 $ nakit, 19 Kas), SYNA (onsemi, 123 $ nakit), QGEN (EQT, 46,50 EUR teklif), VRNS (Proofpoint, 49,75 $), MG (H.I.G., 20,35 $; ortaklar onayladı), SGRY (HealthSpan, 25 $ + gecikme ücreti), RXO (C.H. Robinson, 30,25 $ nakit + hisse). Fiyat teklif fiyatına yapışık olduğu için mum küçük; bu 'sakinleşme' değil. Liste B ABD'nin 10'unun 7'si de aynı (MG, VRNS, SYNA, QGEN, SGRY, RXO + FULC ters birleşme). Tanım değiştirilmedi; satırlar [DEVRALMA-TEYİT] işaretli, csv'de devralma_teyit sütunu.
  - ABD ilk 10'un geri kalanı (PGY, SSRM, KTB): kilitli gün yok, bölünme yok, son 20 gün oynaklığı öncekine yakın (0,88-1,11); devralma görüntüsü yok. CART (Liste A 14, Liste B 7): son 20 gün oynaklığı öncekinin 0,27'si ama web'de devralma haberi bulunmadı (yalnız kendi küçük alımları). IOVA, MDLZ: web'de devralma anlaşması yok.
  - BIST ilk 10: bölünme / bedelsiz izi yok (sicrama40 yok), devralma görüntüsü yok. EUPWR: son 120 günde 21 gün ±%8-10 (tavan / taban serileri) ve 1 kilitli gün (karar haftası dışında); tasfiye fonu payı > %1 bayrağı. HALKB: Ağustos sonu - Eylül başı tavan serisi, 3 kilitli gün (karar haftası dışında). KLSYN: son 120 günde 5 adet ±%10 gün; karar haftası boyu %3,7 ama son 3 hafta ortalaması normalin 0,94'ü (ORAN3), yani tek haftalık küçülme. Bunlar tanım gereği elenmez (yalnız karar haftasının geçerliliğine bakılır); bilgi.
  - ABD aşırı dar ve devralma süzgeçlerine takılanların ilk sıraları (BRZE, SLN, BMBL, PTC, ADT, LIND, OPCH, GFR) da tek gün büyük sıçrama + yapışık fiyat görüntüsü; süzgeç bunları doğru ayırdı.

## KONTROL LİSTESİ

Ön kayıt: scratchpad oneri/kucuk/ONKAYIT_KUCUK.md (kod koşmadan önce yazıldı; `kos` başında IZ_KARNE.ik_kontrol_kapisi açık geçti, 14 madde).

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | tarama; getiri / eş karşılaştırması yok; ileri testte taban = şartı geçen bütün hisseler (csv ileri_kayit = taban) |
| K2 | geleceğe bakma | EVET | km_veri_yukle 4 Aralık sonrası barı mekanik atar (atılan 0) ve kalırsa durur; dünkü csv bilgileri 4 Aralık verisiyle; web teyidi yalnız bilgi sütunu |
| K3 | geçerli bar | EVET | geçerli gün V > 0 ve H > L; kilitli / hacimsiz günlü ya da < 4 günlük hafta geçersiz; `test` T2 / T2b / T2c geçti |
| K4 | tekilleştirme | UYGULANMAZ | olay sayımı yok; her hisse bir satır, sembol tekilliği kodda denetlenir |
| K5 | giriş fiyatı | UYGULANMAZ | getiri ölçülmedi; ileri test girişi 7 Aralık açılışı (§6) |
| K6 | veri birimi | EVET | oranlar düzeltilmiş seriden, fiyatlar ham; Yahoo 1wk ile ilk 5 / pazar birebir; sicrama40 bilgi sütunu (BIST 5, ABD 631; ilk 10'larda yok) |
| K7 | hayatta kalma | EVET | evren bugünün listesi; tarama olduğu için sonuç ölçülmedi, yanlılık yorumu yok (VERİ NOTU) |
| K8 | örneklem ve dönem | UYGULANMAZ | bulgu iddiası yok; aday listesi |
| K9 | ön kayıt | EVET | iş tanımı + ONKAYIT koşudan önce; eşikler KM_ESIK; koşudan sonraki iki değişiklik HATA'da SAPMA olarak yazılı |
| K10 | ayrıştırma | EVET | haftalık mum Yahoo 1wk ile 10 / 10 aynı; ilk 10 günlük barlar incelendi (yukarıda) |
| K11 | yeniden üretim | EVET | ORAN1 bağımsız kodla 2.728 / 2.728 aynı (en büyük fark 4e-16) |
| K12 | ifade | EVET | 'al / öneri / kesin' yok; başta uyarı cümlesi |
| K13 | süreç | EVET | çakışma kapısı + e-posta sızıntı kapısı (yazılan her dosyada); yasak dosyalara dokunulmadı (git status: yalnız bu rapor ve kod yeni); commit yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; stop adayı yalnız bilgi |

## HATA

- H1 (BULGU / tanım kusuru; tanım DEĞİŞTİRİLMEDİ): §3 devralma süzgeci (tek gün |getiri| >= %15 + sonrası oynaklık < önceki 60 günün 1/3'ü) bekleyen devralmaların çoğunu kaçırıyor. ABD Liste A ilk 10'un 7'si, Liste B'nin 10'unun 7'si web'de teyitli bekleyen devralma / birleşme. Kaçış nedenleri: duyuru sıçraması %15'in altında (SYNA %14,1, QGEN %10,5, VRNS %10,4, BILL %12,6), söylenti günleri sıçramayı böldü, ya da sonrasında ikinci sıçrama oldu (SGRY karşı teklif, MG go-shop) ve 'sonrası oynaklık' büyüdü. Yapılan: sıralama aynı bırakıldı, satırlar [DEVRALMA-TEYİT] işaretlendi, csv'ye devralma_teyit (web teyidi, yalnız ABD ilk sıraları için bakıldı) ve iki bilgi sütunu eklendi: std20_oran (son 20 gün oynaklığı / önceki 120 gün) ve max_sicrama120. Ana model kararı için öneri (ön kayıtla, sonraki koşuda): süzgece ikinci yazım, ör. 'son 120 günde |getiri| >= %8 gün VE std20_oran < 0,35' ya da SEC 8-K 1.01 'merger agreement' kaydı; BILL gibi duyurusu son 20 gün içinde olanı yalnız SEC / haber ayırır (std20_oran 1,12). Teyitsiz okuma (bilgi): teyitli 7 ad çıkarılırsa ABD Liste A ilk 10 = PGY, SSRM, KTB, LOGI, PRDO, HIMS, CART, IOVA, RGEN, CLBT.
- H2 (SAPMA, koşudan sonra): ABD fon listesi eksik. evren_disi_ABD.csv repo kökünde yok; K55_EVREN_DISI.csv'deki 7 fon + SPY / IWM kullanıldı, ama hazır sette SEC'e dosya veren emtia / döviz fonları da var (aşırı dar listesinde FXE görüldü). Ad taramasıyla bulunan AGQ, USO, FXE, FXY 'fon / ETF hariç' şartının uygulaması olarak KM_ABD_FON_EK ile çıkarıldı (ilk koşuda sıraları 1.038-1.529 ve aşırı dar; Liste A ilk 30 / Liste B etkilenmedi). Ad taraması anahtar sözcüklerledir; başka fon kalmış olabilir.
- H3 (kod, düzeltildi): ilk `test` sürümünde T4 (aşırı dar) sentetik seriyi yanlış kurmuştu (hafta içinde fiyat yürüyor, boy > %1); fiyatı sabit bir hafta ile yeniden yazıldı. Koşu sonucunu etkilemedi (`kos` test geçmeden çalışmıyor).
- H4 (okuma): NORMAL için 26 geçerli haftaya pencere tavanı konmadı (geçersiz haftalar atlanır; O3). ARDIŞIK zincirinde geçersiz hafta zinciri kırmaz, atlanır (O4). Devralma süzgecinde 'sonrası' en az 3 getiri, 'öncesi' en az 20 getiri şartı (O7). Ters uç Liste A havuzundan (O11).
- H5 (veri notu): ABD'de 335 hisse < 20 geçerli hafta yüzünden taranmadı (hazır set 2 Haziran 2025'ten başlıyor; yeni halka arzlar). ABD'de sicrama40 = 631 (son 150 günde tek gün |getiri| >= %40; küçük şirketler); ilk 10'larda yok.
- H6 (süreç notu): csv `.gitignore` (*.csv) kapsamında; dünkü csv'ler gibi repoya girmesi için ana model `git add -f` kullanmalı.
- H7 (bağlam notu): ABD ilk sıralardaki büyük şirketlerde (BILL, QGEN, VRNS, LOGI ...) dünkü puan / bayrak 'yok' (dünkü evren 0,1-5 mlr $ PD); sektör adı sektor_ABD.csv'den, yoksa dünkü csv'den; VRNS / VIR sektör 'BILINMIYOR' (sektor_ABD.csv'deki değer).

Önerilen defter satırı (ana model yazar): IK_ILERI — 'Haftalık en küçük mum taraması 2026-12-05: BIST 440 / ABD 2.288 havuz; kayıt csv ileri_kayit (A_ilk20 / ters_uc / taban); giriş 7 Ara açılış, stop = stop_aday, hedef +%10, 40 gün; ölçüm Şubat 2027 başı; ABD A_ilk20 içinde 7 bekleyen devralma (ayrı satır okunmalı)'.

Web kaynakları (devralma teyidi, 5 Aralık 2026 aramaları): onsemi.com (onsemi ve Synaptics revize birleşme anlaşması, 1 Eki 2026); mddionline.com (EQT - Qiagen); storagenewsletter.com / technode.global (Proofpoint - Varonis); finviz.com (Mistras - H.I.G. Capital, 20,35 $); fool.com / ajot.com (C.H. Robinson - RXO); bill.com basın bülteni / cpapracticeadvisor.com (BILL - TPG + Corpay); whtc.com / rttnews.com (HealthSpan - Surgery Partners); biopharmadive.com (Fulcrum - Slate ters birleşme).

Not: kod değiştiyse Colab'da 'çalışma zamanını yeniden başlat'.
