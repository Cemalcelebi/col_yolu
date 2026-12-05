# HAFTALIK KÜÇÜK MUM BÖLGESİ (v2, 4 haftalık pencere) — BIST + ABD, karar haftası 30 Kasım – 4 Aralık 2026

**ÖLÇÜLMÜŞ SİNYAL DEĞİL; ADAY LİSTESİ. Küçük mum yön söylemez. Hiçbir satır 'al' ya da öneri değildir; karar Cemal'indir.**

Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `bolge` (kucuk_mum_haftalik 1.0 (2026-12-05) + bolge v2). İş tanımı: KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md (sha256 b7a344651897…, değişmedi). Bilgi tarihi <= 4 Aralık 2026. Oranlar düzeltilmiş seriden, gösterilen fiyatlar ham. Sonrası getirisi hesaplanmadı.

Tanım: PENCERE = karar haftası dahil son 4 geçerli hafta (son 6 takvim haftası içinde); NORMAL_B = pencereden önceki 26 geçerli haftanın boy ortancası; p = hafta boyu / NORMAL_B; K4_SAY = p <= 0,75 hafta sayısı; KUTU4 = 4 haftalık kutu yüksekliği / kapanış / NORMAL_B; BÖLGE = K4_SAY >= 3 VE K4_MAX <= 1,50 VE KUTU4 <= 1,50; YAKIN = BÖLGE değil VE son 2 haftada p <= 0,75 VE K4_MAX <= 1,50.

## ÖZET

| Pazar | Evren | v2 ölçülebilir | Şartı geçen | Devralma şüphesi | Aşırı dar | Havuz | BÖLGE | YAKIN | Süzgece takılan BÖLGE | K4_MED ortanca | %10 | %90 | K4_SAY = 4 | K4_SAY = 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BIST | 586 | 543 | 436 | 7 | 0 | 429 | 15 | 24 | 0 | 1.07 | 0.77 | 1.59 | 5 | 22 |
| ABD | 4094 | 3642 | 2311 | 40 | 17 | 2270 | 37 | 35 | 16 | 1.11 | 0.83 | 1.53 | 6 | 46 |

K4_MED dağılımı havuzda (şart + süzgeç temiz). Taranmama nedenleri VERİ NOTU'nda.

## KALİBRASYON SONUCU (iş tanımı §2; koşudan önce `test`)

| Örnek | Hafta sonu | Pencere başı | K4_SAY (bek.) | K4_MED (bek.) | K4_MAX (bek.) | KUTU4 (bek.) | p1-p4 | BÖLGE (bek.) | Sayı | Karar |
|---|---|---|---|---|---|---|---|---|---|---|
| RKLB | 2026-03-13 | 2026-02-14 | 3 (3) | 0.66 (0.66) | 0.98 (0.98) | 1.08 (1.08) | 0.98 / 0.65 / 0.67 / 0.45 | EVET (EVET) | TUTTU | TUTTU |
| RKLB | 2026-03-20 | 2026-02-21 | 3 (3) | 0.67 (0.67) | 0.97 (0.97) | 1.15 (1.15) | 0.66 / 0.67 / 0.45 / 0.97 | EVET (EVET) | TUTTU | TUTTU |
| RKLB | 2026-03-27 | 2026-02-28 | 2 (2) | 0.82 (0.82) | 1.28 (1.28) | 1.59 (1.59) | 0.67 / 0.45 / 0.97 / 1.28 | HAYIR (HAYIR) | TUTTU | TUTTU |
| TEHOL | 2024-11-22 | 2024-10-26 | 3 (3) | 0.57 (0.62) | 1.03 (1.11) | 1.00 (1.08) | 0.48 / 1.03 / 0.66 / 0.44 | EVET (EVET) | TUTMADI | TUTTU |
| TEHOL | 2024-12-06 | 2024-11-09 | 4 (4) | 0.58 (0.58) | 0.71 (0.71) | 0.85 (0.85) | 0.71 / 0.47 / 0.35 / 0.68 | EVET (EVET) | TUTTU | TUTTU |
| TEHOL | 2024-12-13 | 2024-11-16 | 4 (4) | 0.53 (0.53) | 0.72 (0.72) | 0.82 (0.82) | 0.50 / 0.37 / 0.72 / 0.56 | EVET (EVET) | TUTTU | TUTTU |
| TEHOL | 2024-12-20 | 2024-11-23 | 3 (3) | 0.64 (0.64) | 2.58 (2.58) | 2.88 (2.88) | 0.37 / 0.72 / 0.56 / 2.58 | HAYIR (HAYIR) | TUTTU | TUTTU |
| OZYSR | 2026-12-04 | 2026-11-07 | 2 (2) | 0.68 (0.68) | 1.48 (1.48) | 1.41 (1.41) | 1.48 / 0.79 / 0.57 / 0.42 | HAYIR (HAYIR) | TUTTU | TUTTU |

Sayılar (K4_SAY birebir, K4_MAX / KUTU4 ± 0,05): TUTMADI (HATA başlığına bak); BÖLGE kararı: 8 / 8 TUTTU.

### Devralma süzgeci bilinen örnek sınaması (§3)

| Eşik | Şüpheli listesinde yakalanan (>= 7 / 8) | Temiz listede yanlış şüphe | Sonuç |
|---|---|---|---|
| 0.35 | 4 / 8 | yok | TUTMADI |
| 0.50 | 4 / 8 | yok | TUTMADI |

Kullanılan eşik: ORAN_S < 0.35. SAPMA: 0,35 ve 0,50 bilinen örnek sınamasını tutmadı; kural yazıldığı gibi 0,35 ile koşuldu

| Sembol | Liste | J günü | J getiri | ORAN_S | Şüphe |
|---|---|---|---|---|---|
| BILL | şüpheli | 2026-11-17 | +12.6 | 0.62 | - |
| SYNA | şüpheli | 2026-10-02 | +14.1 | 0.15 | ŞÜPHE |
| QGEN | şüpheli | 2026-07-09 | +10.5 | 0.73 | - |
| VRNS | şüpheli | 2026-09-02 | +10.4 | 0.54 | - |
| MG | şüpheli | 2026-08-11 | +17.7 | 0.90 | - |
| SGRY | şüpheli | 2026-11-09 | +14.0 | 0.11 | ŞÜPHE |
| RXO | şüpheli | 2026-10-05 | +22.5 | 0.33 | ŞÜPHE |
| FULC | şüpheli | 2026-06-05 | +9.5 | 0.24 | ŞÜPHE |
| PGY | temiz | 2026-11-23 | +8.2 | 0.64 | - |
| SSRM | temiz | 2026-08-19 | +11.6 | 0.86 | - |
| KTB | temiz | 2026-08-12 | +8.9 | 0.94 | - |
| LOGI | temiz | 2026-10-28 | -12.1 | 1.16 | - |
| PRDO | temiz | 2026-11-05 | -11.5 | 1.12 | - |
| RGEN | temiz | 2026-07-28 | +10.9 | 0.91 | - |
| RKLB | temiz | 2026-11-27 | +8.2 | 1.07 | - |
| LMB | temiz | 2026-11-04 | +16.4 | 1.14 | - |
| DCTH | temiz | 2026-11-11 | +8.3 | 0.53 | - |

## BÖLGE LİSTESİ BIST — 15 hisse (K4_MED küçükten; raporda ilk 30, csv'de hepsi)

| # | Sembol | K4_SAY | K4_MED | K4_MAX | KUTU4 | p1 / p2 / p3 / p4 | Boy % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | 4h net % | Dünkü puan / bayrak | Sektör | Sepet > ort50 | Bilanço tepki | Geri alım 60g | Tasfiye pay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | PRKME | 3 | 0.51 | 1.20 | 1.48 | 0.47 / 1.20 / 0.52 / 0.50 | 7.1 | 10.25 | 9.70 | -5.3 | 11.28 |  | -63 | 0.02 | -30.4 | -11.9 | 2 / 2 (zarar,nakit_yakan) | Enerji | False | 0.01 | 8 | 0.000 |
| 2 | CELHA | 4 | 0.53 | 0.69 | 1.06 | 0.51 / 0.69 / 0.55 / 0.51 | 8.3 | 31.42 | 27.75 | -11.7 | 34.56 | RAF | -13 | 0.79 | -5.7 | +8.0 | 1 / 3 (zarar,nakit_yakan,ihrac) | Sanayi | False | -0.00 | 0 | 0.000 |
| 3 | BLUME | 3 | 0.56 | 1.14 | 1.18 | 0.63 / 1.14 / 0.50 / 0.47 | 6.9 | 30.60 | 27.66 | -9.6 | 33.66 |  | -43 | 0.43 | -5.0 | +7.8 | 7 / 2 (zarar,nakit_yakan) | Teknoloji | False | 0.08 | 7 | 0.000 |
| 4 | TKFEN | 3 | 0.57 | 1.01 | 1.09 | 1.01 / 0.71 / 0.31 / 0.42 | 6.6 | 192.10 | 177.48 | -7.6 | 211.31 | RAF | -32 | 0.45 | -27.5 | +0.0 | 4 / 1 (zarar) | Temel Madde | False | -0.03 | 0 | 0.000 |
| 5 | KOCMT | 3 | 0.61 | 0.76 | 1.44 | 0.42 / 0.76 / 0.74 / 0.48 | 8.5 | 2.24 | 2.08 | -7.3 | 2.46 |  | -65 | 0.05 | -13.5 | -13.8 | 6 / 1 (zarar) | Temel Madde | False | 0.02 | 11 | 0.002 |
| 6 | GSDHO | 4 | 0.62 | 0.74 | 1.15 | 0.74 / 0.54 / 0.68 / 0.56 | 6.3 | 3.79 | 3.63 | -4.3 | 4.17 |  | -45 | 0.10 | -12.3 | -5.7 | 4 / 0 (-) | Sanayi | False | -0.04 | 2 | 0.000 |
| 7 | KLYPV | 3 | 0.62 | 0.93 | 1.19 | 0.39 / 0.53 / 0.72 / 0.93 | 10.3 | 46.42 | 44.45 | -4.2 | 51.06 |  | -38 | 0.09 | -13.6 | -7.5 | 5 / 1 (ihrac) | Teknoloji | False | 0.00 | 26 | 0.000 |
| 8 | ENERY | 4 | 0.63 | 0.68 | 1.04 | 0.66 / 0.42 / 0.68 / 0.60 | 5.7 | 15.18 | 13.44 | -11.5 | 16.70 | RAF | -0 | 1.00 | +6.3 | +7.8 | 5 / 0 (-) | Kamu Hizmeti | False | 0.01 | 31 | 0.000 |
| 9 | MERCN | 3 | 0.63 | 0.77 | 1.36 | 0.59 / 0.66 / 0.77 / 0.60 | 9.2 | 3.06 | 2.85 | -6.8 | 3.37 |  | -67 | 0.07 | -16.8 | -6.1 | 3 / 2 (nakit_yakan,kucuk) | Temel Madde | False | 0.04 | 15 | 0.000 |
| 10 | AVGYO | 4 | 0.65 | 0.72 | 0.88 | 0.72 / 0.56 / 0.67 / 0.63 | 10.5 | 14.65 | 13.82 | -5.7 | 16.11 | RAF | -24 | 0.40 | -9.2 | +2.7 | 1 / 1 (nakit_yakan) | GYO | False | -0.01 | 0 | 0.000 |
| 11 | GSDDE | 4 | 0.65 | 0.74 | 1.39 | 0.65 / 0.74 / 0.66 / 0.44 | 6.5 | 9.27 | 8.91 | -3.9 | 10.20 |  | -51 | 0.03 | -20.9 | -11.2 | 4 / 1 (nakit_yakan) | Sanayi | False | -0.04 | 0 | 0.000 |
| 12 | ASELS | 3 | 0.66 | 1.07 | 1.45 | 0.61 / 1.07 / 0.72 / 0.55 | 5.7 | 335.75 | 304.78 | -9.2 | 369.33 |  | -25 | 0.25 | -4.3 | +0.9 | 7 / 0 (-) | Sanayi | False | 0.05 | 0 | 0.000 |
| 13 | EKSUN [TASFİYE>%1] | 3 | 0.67 | 0.77 | 1.05 | 0.68 / 0.66 / 0.77 / 0.57 | 6.9 | 3.77 | 3.64 | -3.6 | 4.15 |  | -55 | 0.13 | -16.4 | +0.5 | 5 / 1 (zarar) | Tüketim-Temel | False | -0.01 | 0 | 0.042 |
| 14 | KRDMA | 3 | 0.68 | 1.12 | 1.44 | 0.66 / 0.69 / 1.12 / 0.66 | 8.2 | 29.98 | 28.64 | -4.5 | 32.98 |  | -58 | 0.02 | -23.1 | -5.8 | 2 / 0 (-) | Temel Madde | False | -0.09 | 4 | 0.000 |
| 15 | YEOTK | 3 | 0.72 | 0.81 | 1.35 | 0.63 / 0.81 / 0.70 / 0.74 | 12.0 | 24.76 | 23.52 | -5.0 | 27.24 |  | -53 | 0.16 | -11.4 | -8.0 | 7 / 0 (-) | Sanayi | False | 0.10 | 0 | 0.000 |

## BÖLGE LİSTESİ ABD — 37 hisse (K4_MED küçükten; raporda ilk 30, csv'de hepsi)

| # | Sembol | K4_SAY | K4_MED | K4_MAX | KUTU4 | p1 / p2 / p3 / p4 | Boy % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | 4h net % | Dünkü puan / bayrak | Sektör | Sepet > ort50 | Bilanço tepki | Geri alım 60g | Tasfiye pay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MG [DEVRALMA-TEYİT] | 4 | 0.09 | 0.20 | 0.23 | 0.07 / 0.05 / 0.11 / 0.20 | 1.4 | 20.25 | 19.74 | -2.5 | 22.28 | RAF | -8 | 0.77 | -2.5 | +0.1 | 3 / 0 (-) | yok | yok | 0.00 | yok | yok |
| 2 | VRNS [DEVRALMA-TEYİT] | 4 | 0.10 | 0.20 | 0.29 | 0.10 / 0.10 / 0.11 / 0.20 | 1.8 | 49.78 | 47.84 | -3.9 | 54.76 | RAF | -1 | 0.97 | -0.7 | +1.9 | yok | BILINMIYOR | yok | yok | yok | yok |
| 3 | QGEN [DEVRALMA-TEYİT] | 4 | 0.23 | 0.31 | 0.70 | 0.31 / 0.26 / 0.21 / 0.20 | 1.1 | 49.20 | 47.81 | -2.8 | 54.12 | RAF | -14 | 0.88 | +8.4 | -2.7 | yok | Healthcare | yok | yok | yok | yok |
| 4 | CART [DEVRALMA-TEYİT] | 4 | 0.33 | 0.42 | 0.70 | 0.22 / 0.37 / 0.29 / 0.42 | 3.7 | 56.23 | 54.50 | -3.1 | 61.85 | RAF | -9 | 0.74 | +17.7 | -3.0 | yok | Consumer Cyclical | yok | yok | yok | yok |
| 5 | SEB | 3 | 0.55 | 1.04 | 1.08 | 1.04 / 0.61 / 0.35 / 0.49 | 3.5 | 3594.34 | 3498.63 | -2.7 | 3953.77 |  | -40 | 0.13 | -9.5 | +0.4 | 4 / 0 (-) | yok | yok | 0.01 | yok | yok |
| 6 | LH | 3 | 0.57 | 0.83 | 1.08 | 0.57 / 0.53 / 0.58 / 0.83 | 4.7 | 381.83 | 355.74 | -6.8 | 420.01 | RAF | -1 | 0.97 | +22.6 | +3.6 | yok | yok | yok | yok | yok | yok |
| 7 | IMAX | 3 | 0.58 | 1.41 | 1.41 | 0.53 / 0.60 / 0.56 / 1.41 | 11.0 | 50.16 | 44.53 | -11.2 | 55.18 | RAF | -13 | 0.64 | -1.3 | +4.9 | 6 / 0 (-) | Communication Services | True | -0.07 | yok | yok |
| 8 | SPT | 3 | 0.59 | 1.26 | 1.21 | 0.53 / 1.26 / 0.50 / 0.65 | 8.9 | 10.82 | 9.86 | -8.9 | 11.90 | RAF | -19 | 0.65 | -1.6 | -2.1 | 2 / 1 (zarar) | Technology | False | -0.10 | yok | yok |
| 9 | LNTH [DEVRALMA-TEYİT] | 4 | 0.60 | 0.74 | 1.10 | 0.74 / 0.55 / 0.42 / 0.66 | 1.1 | 102.26 | 98.51 | -3.7 | 112.49 | RAF | -9 | 0.31 | +2.1 | +1.5 | yok | Healthcare | yok | yok | yok | yok |
| 10 | DHR | 3 | 0.62 | 0.94 | 1.16 | 0.61 / 0.94 / 0.61 / 0.62 | 4.2 | 232.60 | 215.52 | -7.3 | 255.86 | RAF | -4 | 0.92 | +5.8 | +0.4 | yok | Healthcare | yok | yok | yok | yok |
| 11 | MORN | 3 | 0.62 | 1.02 | 1.08 | 0.50 / 1.02 / 0.60 / 0.65 | 5.5 | 236.11 | 224.85 | -4.8 | 259.72 | RAF | -6 | 0.86 | +15.5 | -3.3 | yok | yok | yok | yok | yok | yok |
| 12 | AVTR | 3 | 0.63 | 1.17 | 1.25 | 0.57 / 0.67 / 1.17 / 0.58 | 4.9 | 14.80 | 14.15 | -4.4 | 16.28 | RAF | -15 | 0.68 | -5.6 | -5.1 | yok | Healthcare | yok | yok | yok | yok |
| 13 | MYGN | 3 | 0.63 | 0.76 | 0.83 | 0.61 / 0.59 / 0.76 / 0.64 | 8.6 | 5.60 | 5.20 | -7.1 | 6.16 |  | -25 | 0.71 | +29.9 | -5.4 | 2 / 3 (zarar,nakit_yakan,raf) | Healthcare | True | 0.04 | yok | yok |
| 14 | MIAX | 3 | 0.63 | 0.96 | 1.46 | 0.96 / 0.65 / 0.42 / 0.60 | 6.2 | 38.42 | 33.47 | -12.9 | 42.26 |  | -33 | 0.51 | +25.1 | +11.1 | 5 / 1 (pay_ihrac) | yok | yok | 0.07 | yok | yok |
| 15 | SPSC | 3 | 0.63 | 0.95 | 1.12 | 0.61 / 0.95 / 0.65 / 0.61 | 5.8 | 80.11 | 73.97 | -7.7 | 88.12 |  | -17 | 0.69 | -5.3 | -2.0 | 4 / 0 (-) | yok | yok | -0.03 | yok | yok |
| 16 | GILD | 3 | 0.64 | 1.18 | 1.40 | 0.56 / 0.69 / 1.18 / 0.58 | 3.5 | 174.92 | 161.50 | -7.7 | 192.41 | RAF | -3 | 0.92 | +15.7 | +3.4 | yok | yok | yok | yok | yok | yok |
| 17 | ERIE | 4 | 0.64 | 0.72 | 0.79 | 0.57 / 0.63 / 0.64 / 0.72 | 5.8 | 277.70 | 260.18 | -6.3 | 305.47 |  | -6 | 0.82 | +25.1 | +1.2 | yok | yok | yok | yok | yok | yok |
| 18 | EFX | 3 | 0.64 | 1.00 | 1.03 | 0.51 / 1.00 / 0.70 / 0.59 | 5.4 | 178.77 | 171.07 | -4.3 | 196.65 |  | -21 | 0.70 | +23.0 | -6.2 | yok | Industrials | yok | yok | yok | yok |
| 19 | ROL | 3 | 0.65 | 1.17 | 1.19 | 0.62 / 1.17 / 0.59 / 0.68 | 4.4 | 37.16 | 35.92 | -3.3 | 40.88 |  | -43 | 0.42 | +16.8 | -2.9 | yok | Consumer Cyclical | yok | yok | yok | yok |
| 20 | MAS | 3 | 0.65 | 0.89 | 1.12 | 0.61 / 0.69 / 0.89 / 0.51 | 3.3 | 87.93 | 80.50 | -8.5 | 96.72 | RAF | -1 | 0.97 | +28.4 | +5.0 | yok | yok | yok | yok | yok | yok |
| 21 | BWA | 3 | 0.66 | 1.05 | 1.40 | 0.54 / 1.05 / 0.71 / 0.60 | 5.1 | 51.22 | 45.88 | -10.4 | 56.34 |  | -35 | 0.16 | -16.2 | +3.6 | yok | Consumer Cyclical | yok | yok | yok | yok |
| 22 | MCRI | 3 | 0.66 | 1.35 | 1.45 | 0.51 / 1.35 / 0.60 / 0.72 | 3.8 | 106.27 | 101.50 | -4.5 | 116.90 |  | -21 | 0.09 | -6.8 | -3.1 | 3 / 0 (-) | yok | yok | -0.03 | yok | yok |
| 23 | BCRX | 3 | 0.66 | 0.85 | 1.00 | 0.44 / 0.85 / 0.62 / 0.71 | 6.8 | 7.54 | 7.01 | -7.1 | 8.29 |  | -33 | 0.10 | -11.8 | -2.8 | 3 / 2 (zarar,pay_ihrac) | Healthcare | True | -0.04 | yok | yok |
| 24 | WMG | 3 | 0.67 | 1.06 | 1.13 | 0.62 / 1.06 / 0.61 / 0.72 | 5.8 | 33.19 | 30.28 | -8.8 | 36.51 | RAF | -4 | 0.94 | +16.3 | +5.9 | yok | BILINMIYOR | yok | yok | yok | yok |
| 25 | CARG | 3 | 0.67 | 1.19 | 1.29 | 0.74 / 1.19 / 0.61 / 0.57 | 5.8 | 32.64 | 30.69 | -6.0 | 35.90 |  | -21 | 0.40 | +13.1 | -5.0 | 4 / 0 (-) | yok | yok | -0.07 | yok | yok |
| 26 | BOBS | 3 | 0.68 | 0.81 | 0.87 | 0.81 / 0.63 / 0.62 / 0.73 | 9.8 | 20.85 | 18.91 | -9.3 | 22.94 | - | -11 | 0.91 | +47.0 | +4.7 | 4 / 1 (pay_ihrac) | yok | yok | 0.06 | yok | yok |
| 27 | LCLN | 3 | 0.68 | 0.89 | 1.26 | 0.71 / 0.65 / 0.89 / 0.61 | 6.3 | 28.74 | 25.27 | -12.1 | 31.61 | - | -3 | 0.92 | +17.0 | +8.3 | 3 / 0 (-) | yok | yok | -0.02 | yok | yok |
| 28 | SPGI | 3 | 0.68 | 1.45 | 1.37 | 0.42 / 1.45 / 0.71 / 0.65 | 3.9 | 469.16 | 429.57 | -8.4 | 516.08 |  | -9 | 0.86 | +15.3 | -0.1 | yok | Financial Services | yok | yok | yok | yok |
| 29 | H | 3 | 0.69 | 1.22 | 1.31 | 0.67 / 1.22 / 0.70 / 0.67 | 4.1 | 191.88 | 176.17 | -8.2 | 211.07 | RAF | -7 | 0.72 | +18.6 | +2.5 | yok | yok | yok | yok | yok | yok |
| 30 | VGNT | 3 | 0.69 | 1.09 | 1.36 | 0.58 / 0.74 / 0.63 / 1.09 | 9.9 | 45.21 | 39.71 | -12.2 | 49.73 | - | -11 | 0.56 | +2.6 | +8.5 | 3 / 0 (-) | yok | yok | 0.03 | yok | yok |

## YAKIN (bilgi; bölge oluşuyor olabilir)

### YAKIN BIST — 24 hisse; ilk 15 (son 2 haftanın ortalama p'si küçükten)

| # | Sembol | K4_SAY | K4_MED | K4_MAX | KUTU4 | p1 / p2 / p3 / p4 | Boy % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | 4h net % | Dünkü puan / bayrak | Sektör | Sepet > ort50 | Bilanço tepki | Geri alım 60g | Tasfiye pay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ULUUN | 2 | 0.68 | 0.93 | 2.26 | 0.80 / 0.93 / 0.37 / 0.56 | 6.7 | 5.25 | 5.07 | -3.5 | 5.78 |  | -51 | 0.02 | -23.9 | -17.1 | 5 / 0 (-) | Tüketim-Temel | False | -0.05 | 42 | 0.000 |
| 2 | OZYSR | 2 | 0.68 | 1.48 | 1.41 | 1.48 / 0.79 / 0.57 / 0.42 | 4.6 | 14.79 | 12.28 | -17.0 | 16.27 | RAF | +0 | 1.00 | +26.0 | +16.9 | 6 / 0 (-) | Sanayi | False | 0.02 | 9 | 0.000 |
| 3 | GEDIK | 2 | 0.77 | 0.93 | 1.66 | 0.84 / 0.93 / 0.70 / 0.30 | 3.1 | 4.50 | 4.36 | -3.1 | 4.95 |  | -44 | 0.01 | -8.5 | -11.2 | 4 / 0 (-) | Finans | False | -0.04 | 35 | 0.000 |
| 4 | PNSUT | 3 | 0.55 | 1.15 | 1.78 | 0.50 / 1.15 / 0.42 / 0.59 | 6.5 | 8.20 | 7.85 | -4.3 | 9.02 |  | -57 | 0.04 | -22.1 | -12.8 | 6 / 1 (zarar) | Tüketim-Temel | False | 0.02 | 0 | 0.000 |
| 5 | ALFAS | 3 | 0.69 | 1.16 | 1.70 | 0.72 / 1.16 / 0.37 / 0.66 | 10.2 | 21.72 | 20.82 | -4.2 | 23.89 |  | -67 | 0.01 | -26.7 | -19.5 | 6 / 0 (-) | Teknoloji | False | -0.06 | 0 | 0.000 |
| 6 | SANEL | 3 | 0.64 | 1.00 | 1.82 | 0.70 / 1.00 / 0.47 / 0.58 | 13.5 | 25.90 | 24.50 | -5.4 | 28.49 |  | -71 | 0.05 | -18.9 | -9.3 | 5 / 1 (kucuk) | Sanayi | False | 0.10 | 0 | 0.000 |
| 7 | BNTAS | 2 | 0.79 | 1.27 | 1.72 | 0.93 / 1.27 / 0.65 / 0.41 | 3.4 | 4.95 | 4.69 | -5.2 | 5.44 |  | -35 | 0.22 | -7.3 | -2.9 | 5 / 0 (-) | Tüketim-Döngüsel | False | 0.03 | 15 | 0.000 |
| 8 | KORDS | 3 | 0.63 | 0.83 | 1.63 | 0.55 / 0.83 / 0.71 / 0.50 | 7.6 | 2.25 | 2.08 | -7.7 | 2.48 |  | -57 | 0.04 | -26.0 | -14.4 | 6 / 0 (-) | Tüketim-Döngüsel | False | 0.02 | 0 | 0.000 |
| 9 | GESAN | 2 | 0.93 | 1.32 | 2.00 | 1.32 / 1.23 / 0.58 / 0.64 | 9.6 | 30.96 | 28.79 | -7.0 | 34.06 |  | -68 | 0.04 | -26.2 | -16.3 | 4 / 1 (nakit_yakan) | Sanayi | False | -0.10 | 0 | 0.004 |
| 10 | BOBET | 2 | 0.73 | 1.06 | 1.70 | 1.06 / 0.85 / 0.60 / 0.62 | 6.5 | 14.44 | 13.68 | -5.3 | 15.88 |  | -43 | 0.12 | -8.1 | -2.4 | 5 / 1 (zarar) | Temel Madde | False | -0.02 | 7 | 0.000 |
| 11 | DITAS | 3 | 0.69 | 1.16 | 1.74 | 0.74 / 1.16 / 0.59 / 0.64 | 11.3 | 6.10 | 5.84 | -4.2 | 6.71 |  | -89 | 0.01 | -30.3 | -9.6 | 2 / 4 (zarar,ihrac,zirve_uzak,kucuk) | Tüketim-Döngüsel | False | -0.02 | 0 | 0.000 |
| 12 | ULUSE | 2 | 0.82 | 1.09 | 2.30 | 0.89 / 1.09 / 0.75 / 0.51 | 7.7 | 121.30 | 115.25 | -5.0 | 133.43 |  | -67 | 0.02 | -19.5 | -20.4 | 5 / 0 (-) | Sanayi | False | 0.10 | 0 | 0.000 |
| 13 | HATSN | 2 | 0.73 | 1.08 | 1.80 | 0.76 / 1.08 / 0.56 / 0.70 | 12.5 | 20.82 | 19.99 | -4.0 | 22.90 |  | -77 | 0.05 | -27.7 | -19.2 | 4 / 2 (zarar,zirve_uzak) | Sanayi | False | -0.02 | 0 | 0.001 |
| 14 | ECILC | 2 | 0.83 | 1.27 | 2.00 | 0.95 / 1.27 / 0.57 / 0.71 | 6.7 | 46.02 | 42.88 | -6.8 | 50.62 |  | -65 | 0.11 | -26.1 | -8.2 | 4 / 1 (zarar) | Sağlık | False | -0.04 | 0 | 0.000 |
| 15 | MOGAN | 2 | 0.93 | 1.44 | 2.36 | 1.14 / 1.44 / 0.72 / 0.57 | 8.3 | 7.51 | 7.19 | -4.2 | 8.26 |  | -66 | 0.04 | -18.8 | -13.7 | 4 / 1 (zarar) | Kamu Hizmeti | False | 0.04 | 0 | 0.000 |

### YAKIN ABD — 35 hisse; ilk 15 (son 2 haftanın ortalama p'si küçükten)

| # | Sembol | K4_SAY | K4_MED | K4_MAX | KUTU4 | p1 / p2 / p3 / p4 | Boy % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | 52h zirveden % | Konum26 | 8h getiri % | 4h net % | Dünkü puan / bayrak | Sektör | Sepet > ort50 | Bilanço tepki | Geri alım 60g | Tasfiye pay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | LIND | 3 | 0.69 | 1.38 | 2.39 | 0.74 / 1.38 / 0.65 / 0.11 | 1.2 | 40.43 | 29.41 | -27.3 | 44.47 | RAF | -1 | 0.98 | +12.9 | +16.6 | 3 / 1 (pay_ihrac) | Consumer Cyclical | True | -0.11 | yok | yok |
| 2 | IRTC | 2 | 0.77 | 1.16 | 1.76 | 1.16 / 0.94 / 0.39 / 0.60 | 6.7 | 101.00 | 81.19 | -19.6 | 111.10 |  | -47 | 0.33 | -5.3 | +11.4 | 4 / 1 (zarar) | yok | yok | -0.31 | yok | yok |
| 3 | MD | 2 | 0.73 | 1.02 | 1.30 | 0.75 / 1.02 / 0.29 / 0.71 | 5.2 | 30.58 | 28.51 | -6.8 | 33.64 | RAF | -9 | 0.72 | +14.8 | -3.7 | 3 / 0 (-) | yok | yok | 0.01 | yok | yok |
| 4 | NI | 2 | 0.79 | 1.23 | 1.22 | 0.99 / 1.23 / 0.46 / 0.59 | 2.5 | 44.69 | 43.17 | -3.4 | 49.16 | RAF | -8 | 0.63 | +10.4 | +0.2 | yok | yok | yok | yok | yok | yok |
| 5 | KTB | 2 | 0.81 | 1.03 | 1.15 | 0.94 / 1.03 / 0.68 / 0.40 | 3.2 | 82.04 | 75.80 | -7.6 | 90.24 | RAF | -7 | 0.76 | +25.0 | +4.4 | 3 / 0 (-) | yok | yok | -0.03 | yok | yok |
| 6 | IOVA | 2 | 0.78 | 1.07 | 1.91 | 1.07 / 0.89 / 0.68 / 0.42 | 7.3 | 7.16 | 6.39 | -10.8 | 7.88 | RAF | -53 | 0.30 | -51.0 | -10.8 | 4 / 4 (zarar,nakit_yakan,pay_ihrac,raf) | Healthcare | True | -0.11 | yok | yok |
| 7 | PRDO | 2 | 0.84 | 1.31 | 1.35 | 1.31 / 1.03 / 0.66 / 0.45 | 3.5 | 27.97 | 26.18 | -6.4 | 30.77 |  | -26 | 0.18 | -16.5 | +4.0 | 4 / 0 (-) | Consumer Defensive | True | 0.01 | yok | yok |
| 8 | KODK | 2 | 0.82 | 1.12 | 1.52 | 1.07 / 1.12 / 0.56 / 0.56 | 4.7 | 8.05 | 7.58 | -5.9 | 8.86 |  | -46 | 0.23 | -12.6 | -1.0 | 3 / 3 (zarar,pay_ihrac,raf) | Industrials | True | -0.13 | yok | yok |
| 9 | DTE | 2 | 0.82 | 1.22 | 1.20 | 1.00 / 1.22 / 0.48 / 0.65 | 2.5 | 138.06 | 132.18 | -4.3 | 151.87 |  | -11 | 0.53 | +8.8 | +1.0 | yok | Utilities | yok | yok | yok | yok |
| 10 | IMMX | 2 | 0.83 | 0.99 | 1.63 | 0.98 / 0.99 / 0.68 / 0.45 | 7.2 | 7.62 | 6.76 | -11.3 | 8.38 |  | -50 | 0.09 | -19.5 | -5.8 | yok | Healthcare | yok | yok | yok | yok |
| 11 | BC | 2 | 0.78 | 0.97 | 1.57 | 0.90 / 0.97 / 0.66 / 0.48 | 3.7 | 74.50 | 70.39 | -5.5 | 81.95 |  | -16 | 0.51 | +21.9 | -4.7 | 4 / 0 (-) | yok | yok | 0.08 | yok | yok |
| 12 | FDS | 2 | 0.74 | 0.94 | 0.97 | 0.81 / 0.94 / 0.51 / 0.66 | 6.5 | 332.06 | 301.30 | -9.3 | 365.27 | RAF | -4 | 0.90 | +16.0 | +1.6 | yok | Financial Services | yok | yok | yok | yok |
| 13 | PAA | 2 | 0.92 | 1.29 | 1.47 | 1.29 / 1.08 / 0.42 / 0.75 | 3.4 | 23.98 | 22.69 | -5.4 | 26.38 | RAF | -10 | 0.57 | +0.1 | +0.8 | yok | Energy | yok | yok | yok | yok |
| 14 | RARE | 3 | 0.70 | 1.21 | 1.57 | 0.72 / 1.21 / 0.67 / 0.50 | 6.3 | 18.82 | 15.01 | -20.2 | 20.70 |  | -53 | 0.26 | +21.6 | +19.5 | 1 / 3 (zarar,nakit_yakan,pay_ihrac) | Healthcare | True | 0.03 | yok | yok |
| 15 | XOM | 2 | 0.96 | 1.39 | 1.64 | 1.30 / 1.39 / 0.55 / 0.63 | 3.3 | 162.30 | 153.54 | -5.4 | 178.53 | RAF | -13 | 0.54 | -3.3 | -0.3 | yok | BILINMIYOR | yok | yok | yok | yok |

Sütunlar: p1..p4 = pencere haftalarının boy / NORMAL_B (p4 = karar haftası); Boy = karar haftası (H - L) / C; Stop adayı = pencerenin en düşük Low'u x 0,98 (ham); Hedef +10 = kapanış x 1,10; RAF = kapanış > 50 haftalık ortalama VE ortalama 8 hafta öncekinden yüksek ('-' = 58 hafta geçmiş yok); Konum26 = 26 haftalık dip-tepe aralığında yer; 4h net = karar haftası kapanışı / pencerenin ilk açılışı - 1; Dünkü puan / bayrak, sepet, bilanço, geri alım, tasfiye: dünkü TARAMA v2 csv'lerinden ('yok' = orada yok).

## SÜZGECE TAKILANLAR

- BIST: devralma şüphesi 7 (KUYAS 0.24, IHLGM 0.25, KRGYO 0.27, IZFAS 0.29, CRDFA 0.32, KGYO 0.32, MARTI 0.32); aşırı dar 0 (yok).
- ABD: devralma şüphesi 40 (INSM 0.03, BMBL 0.03, OGN 0.04, SLN 0.05, MKTX 0.05, ARX 0.05, BRZE 0.06, SAFT 0.09, PTC 0.10, SGRY 0.11, RNW 0.12, SLAB 0.12, PAG 0.12, NUAI 0.15, SYNA 0.15, GSAT 0.16, REAX 0.16, ADT 0.16, GFR 0.17, USAS 0.17, SRZN 0.18, OPCH 0.18, PEN 0.19, PPTA 0.19, CZR 0.20, VREX 0.22, NTNX 0.23, OMER 0.23, FULC 0.24, TMDX 0.24, QXO 0.24, PAYO 0.24, CCC 0.25, AGIO 0.25, VZLA 0.26, QMCO 0.30, EWTX 0.32, RXO 0.33, JANX 0.34, AVBP 0.34); aşırı dar 1 (BWIN 0.74 %).

BÖLGE şartını sağlayıp süzgece takılanlar (web teyidi: şirket duyurusu / SEC 8-K):

| Pazar | Sembol | Süzgeç | K4_SAY | K4_MED | KUTU4 | Devralma notu | Teyit |
|---|---|---|---|---|---|---|---|
| ABD | SLN | devralma | 4 | 0.05 | 0.15 | J 2026-10-19 +125.6%; ORAN_S 0.05 | TEYİT: Merck KGaA, 20,00 $ / ADS nakit (19 Eki 2026; İngiltere scheme, kapanış 2027 Ç1) |
| ABD | ARX | devralma | 4 | 0.05 | 0.14 | J 2026-08-13 +43.4%; ORAN_S 0.05 | TEYİT: Thoma Bravo, 20,25 $ nakit (13 Ağu 2026; kapanış 2027 ilk yarı) |
| ABD | BMBL | devralma | 4 | 0.06 | 0.11 | J 2026-10-13 +56.6%; ORAN_S 0.03 | TEYİT: Ithaca Holdings, 6,05 $ nakit (13 Eki 2026) |
| ABD | BRZE | devralma | 4 | 0.07 | 0.15 | J 2026-10-20 +51.7%; ORAN_S 0.06 | TEYİT: Salesforce, 47,50 $ nakit (20 Eki 2026) |
| ABD | CCC | devralma | 4 | 0.08 | 0.15 | J 2026-10-12 +8.1%; ORAN_S 0.25 | TEYİT: GTCR + Elliott, 7,75 $ nakit (15 Eki 2026) |
| ABD | OPCH | devralma | 4 | 0.09 | 0.14 | J 2026-10-06 +32.6%; ORAN_S 0.18 | TEYİT: CD&R + McKesson, 32,05 $ nakit (6 Eki 2026) |
| ABD | BWIN | aşırı dar | 4 | 0.09 | 0.16 | J 2026-06-26 +9.2%; ORAN_S 0.51 | - |
| ABD | PAG | devralma | 4 | 0.12 | 0.27 | J 2026-10-15 +8.8%; ORAN_S 0.12 | TEYİT: Penske Corp. + Mitsui (Motown Acquisition), 212 $ nakit (15 Eki 2026) |
| ABD | PTC | devralma | 4 | 0.13 | 0.17 | J 2026-10-05 +33.5%; ORAN_S 0.10 | TEYİT: Schneider Electric, 205 $ nakit (13 Eki 2026) |
| ABD | ADT | devralma | 4 | 0.13 | 0.18 | J 2026-10-29 +33.2%; ORAN_S 0.16 | TEYİT: Thrive Holdings, 10,00 $ nakit (29 Eki 2026; go-shop 28 Kas) |
| ABD | SYNA | devralma | 4 | 0.19 | 0.27 | J 2026-10-02 +14.1%; ORAN_S 0.15 | TEYİT (v1): onsemi, 123 $ nakit (1 Eki 2026) |
| ABD | GFR | devralma | 4 | 0.19 | 0.32 | J 2026-11-09 +38.0%; ORAN_S 0.17 | TEYİT: Strathcona Resources, 11,00 C$ nakit ya da 0,25 hisse (8 Kas 2026) |
| ABD | RNW | devralma | 4 | 0.26 | 0.35 | J 2026-08-11 +11.7%; ORAN_S 0.12 | TEYİT: CPP Investments + kurucu konsorsiyumu, 7,02 $ nakit (işlem anlaşması 11 Ağu 2026, SEC dosyası) |
| ABD | SGRY | devralma | 4 | 0.26 | 0.55 | J 2026-11-09 +14.0%; ORAN_S 0.11 | TEYİT (v1): HealthSpan, 25 $ nakit (Eki-Kas 2026) |
| ABD | RXO | devralma | 4 | 0.30 | 0.72 | J 2026-10-05 +22.5%; ORAN_S 0.33 | TEYİT (v1): C.H. Robinson, 30,25 $ nakit + hisse (4 Eki 2026) |
| ABD | FULC | devralma | 4 | 0.41 | 0.87 | J 2026-06-05 +9.5%; ORAN_S 0.24 | TEYİT (v1): Slate Medicines ile ters birleşme + nakit temettü (17 Ağu 2026) |

## GEÇMİŞ SIKLIK (bilgi; getiri yok) — son 26 karar haftasında BÖLGE = EVET hisse adedi (aynı şart ve süzgeç, o güne kadarki veri)

- BIST: ortanca 15.5, en az 0, en çok 72; bu hafta 15 (26 hafta içinde 14. en yüksek; eşitlerle birlikte 14 hafta >= bu hafta).
- ABD: ortanca 65.0, en az 6, en çok 433; bu hafta 37 (26 hafta içinde 21. en yüksek; eşitlerle birlikte 21 hafta >= bu hafta).

| Hafta (cuma) | BIST ölçülen | BIST şart | BIST BÖLGE | BIST veri yok | ABD ölçülen | ABD şart | ABD BÖLGE | ABD veri yok |
|---|---|---|---|---|---|---|---|---|
| 2026-06-12 | 569 | 452 | 7 | 17 | 3570 | 2321 | 38 | 524 |
| 2026-06-19 | 565 | 446 | 16 | 21 | 3589 | 2332 | 46 | 505 |
| 2026-06-26 | 564 | 447 | 29 | 22 | 3573 | 2344 | 24 | 521 |
| 2026-07-03 | 566 | 447 | 45 | 20 | 3586 | 2350 | 46 | 508 |
| 2026-07-10 | 570 | 452 | 30 | 16 | 3573 | 2349 | 62 | 521 |
| 2026-07-17 | 574 | 453 | 28 | 12 | 3585 | 2335 | 52 | 509 |
| 2026-07-24 | 566 | 450 | 48 | 20 | 3580 | 2309 | 70 | 514 |
| 2026-07-31 | 566 | 449 | 27 | 20 | 3583 | 2285 | 68 | 511 |
| 2026-08-07 | 566 | 448 | 53 | 20 | 3586 | 2301 | 43 | 508 |
| 2026-08-14 | 564 | 448 | 33 | 22 | 3591 | 2309 | 56 | 503 |
| 2026-08-21 | 567 | 447 | 33 | 19 | 3600 | 2338 | 70 | 494 |
| 2026-08-28 | 565 | 449 | 72 | 21 | 3592 | 2329 | 207 | 502 |
| 2026-09-04 | 564 | 446 | 34 | 22 | 3582 | 2321 | 384 | 512 |
| 2026-09-11 | 559 | 447 | 38 | 27 | 3591 | 2307 | 360 | 503 |
| 2026-09-18 | 508 | 401 | 1 | 78 | 3602 | 2317 | 433 | 492 |
| 2026-09-25 | 485 | 385 | 0 | 101 | 3594 | 2335 | 372 | 500 |
| 2026-10-02 | 511 | 407 | 0 | 75 | 3602 | 2337 | 286 | 492 |
| 2026-10-09 | 527 | 421 | 0 | 59 | 3604 | 2337 | 245 | 490 |
| 2026-10-16 | 526 | 421 | 5 | 60 | 3602 | 2322 | 127 | 492 |
| 2026-10-23 | 521 | 417 | 2 | 65 | 3601 | 2309 | 74 | 493 |
| 2026-10-30 | 526 | 425 | 2 | 60 | 3603 | 2306 | 71 | 491 |
| 2026-11-06 | 538 | 434 | 2 | 48 | 3627 | 2315 | 9 | 467 |
| 2026-11-13 | 545 | 438 | 1 | 41 | 3617 | 2311 | 11 | 477 |
| 2026-11-20 | 551 | 442 | 3 | 35 | 3631 | 2322 | 6 | 463 |
| 2026-11-27 | 545 | 438 | 2 | 41 | 3630 | 2311 | 10 | 464 |
| 2026-12-04 | 543 | 436 | 15 | 43 | 3642 | 2311 | 37 | 452 |

Geçmiş sıklık bugünkü evrenle sayıldı (o haftaki evren değil; hayatta kalma). 'veri yok' = o hafta v2 ölçüsü kurulamayan (karar haftası geçersiz, pencere ya da NORMAL_B için geçmiş yok).

## VERİ NOTU

- BIST: dosya bist/fiyat.pkl (scratchpad); sembol 587; evren: dünkü BIST taraması (bist_tarama_2026-12-05.csv); 4 Aralık sonrası atılan bar 0; NaN satır atılan 0; v2 ölçülemeyen nedenleri: karar_gecersiz 29, pencere_yok 12, normal_yok 2.
- ABD: dosya abd/fiyat/fiyat.pkl (scratchpad); sembol 4094; evren: hazır ABD fiyat seti (SEC'te geliri olan şirketler); 4 Aralık sonrası atılan bar 0; NaN satır atılan 0; v2 ölçülemeyen nedenleri: karar_gecersiz 371, normal_yok 43, pencere_yok 38.
- BIST likidite eşiği (alt %20, v1 ile aynı hesap): 5.9 M TL. ABD fon listesi: K55_EVREN_DISI.csv fon_evren_disi (evren_disi_ABD.csv repo kökünde yok) + ['SPY', 'IWM', 'QQQ', 'DIA'] + ['AGQ', 'USO', 'FXE', 'FXY'].
- ABD hazır fiyat seti 2 Haziran 2025'te başlıyor: karar haftası için pencere + 26 geçerli hafta yetiyor; yeni halka arzlar 'normal_yok'. TEHOL kalibrasyon verisi yfinance TEHOL.IS (2023-06 .. 2025-01), hazır sette 2024 yok.
- İleri test kaydı (§6): csv'de bolge, yakin, bolge_sira, stop_aday_b; taban = sart_b (ana model IK_ILERI'ye yazar).
- Levhalar scratchpad oneri/kucuk/levha/ (9 dosya).

## ÖZ DENETİM (iş tanımı §7)

- K4 ölçüleri bağımsız kısa kodla (scratchpad oneri/kucuk/oz_bolge.py; km_ fonksiyonları kullanılmadı, pandas resample W-FRI) BÖLGE listesinin TAMAMINDA (BIST 15, ABD 37) yeniden hesaplandı: 52 / 52 K4_SAY aynı; K4_MED, K4_MAX, KUTU4 ve stop adayı farkı 0 (< 1e-9).
- Yahoo interval=1wk (başlangıç = pencerenin ilk pazartesisi), 4 pencere haftasının ham O / H / L / C'si: 52 / 52 AYNI (en büyük göreli fark %0,09, MYGN; %0,05 PDM; diğerleri 0).
- Günlük barlar: BÖLGE listesinde bölünme yok (SPGI'de 1 Temmuz 2026'da 1,057 'Stock Splits' kaydı: ayrılma düzeltmesi; pencereden önce, oranlar düzeltilmiş seriden); son 60 günde kilitli gün yalnız KOCMT'de 3 (pencere haftaları dışında; pencere haftaları tanım gereği kilitsiz); son bar hepsinde 2026-12-04.
- DEVRALMA (günlük bar + web): süzgeçten geçip BÖLGE listesine giren ABD hisselerinden 5'i web'de teyitli bekleyen devralma: MG (#1), VRNS (#2), QGEN (#3) [v1 teyidi], CART (#4; DoorDash, 65 $, 29 Eki 2026), LNTH (#9; Curium, 102,50 $ + CVR, Ağu 2026). Dördünde son 30 gün / önceki 120 gün oynaklık oranı 0,14-0,28 (fiyat teklife yapışık); CART'ta 0,91 (karşılık kısmen alıcı hissesi). MYGN (#13, 20 Eki +%31,6) devralma DEĞİL: iş kolu satışı (Labcorp). Diğer 31 ABD BÖLGE hissesinde oynaklık oranı 0,49-1,41; ayrıca aranmadı. BIST BÖLGE'de devralma yok (oynaklık oranı 0,48-1,11).
- Teyitli devralmalar ÇIKARILIRSA (bilgi okuma; sıralama değiştirilmedi) ABD BÖLGE ilk 10: SEB, LH, IMAX, SPT, DHR, MORN, AVTR, MYGN, MIAX, SPSC.
- Geçmiş sıklığın son satırı (karar haftası) listeyle aynı: BIST 15 / 15, ABD 37 / 37.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | tarama; getiri ölçülmedi; ileri test tabanı = sart_b (ana model) |
| K2 | geleceğe bakma | EVET | 4 Aralık sonrası bar 0 (log); geçmiş sıklıkta her hafta o cumaya kadar; kalibrasyonda o cumaya kadar |
| K3 | geçerli bar | EVET | kilitli / hacimsiz günlü hafta pencereye ve NORMAL_B'ye girmez; sentetik S3 testi geçti |
| K4 | tekilleştirme | UYGULANMAZ | her hisse tek satır; olay sayımı yok |
| K5 | giriş fiyatı | UYGULANMAZ | getiri yok; ileri test girişi 7 Aralık açılışı |
| K6 | veri birimi | EVET | oranlar düzeltilmiş seriden; Yahoo 1wk 52 / 52 aynı; bölünme / ayrılma denetlendi |
| K7 | hayatta kalma | EVET | evren bugünün listesi; geçmiş sıklık bugünkü evrenle (yazılı, yorum yok) |
| K8 | örneklem ve dönem | UYGULANMAZ | bulgu iddiası yok |
| K9 | ön kayıt | EVET | ONKAYIT_BOLGE.md 13:56Z, kod sonra; iş tanımı sha256 b7a34465…; eşik sonuca göre değişmedi |
| K10 | ayrıştırma | EVET | Yahoo 1wk + günlük bar denetimi (yukarıda) |
| K11 | yeniden üretim | EVET | oz_bolge.py bağımsız: 52 / 52 aynı |
| K12 | ifade | EVET | 'al / öneri / kesin' yok; başta uyarı |
| K13 | süreç | EVET | çakışma ve e-posta kapıları korundu; yasak dosyalara dokunulmadı (git status); commit yok |
| K14 | boyut | UYGULANMAZ | öneri değil |

## HATA

- H1 KALİBRASYON SAYISI (fark sürüyor; tanım değişmedi): TEHOL 2024-11-22 satırı K4_MED 0,57 (bek. 0,62), K4_MAX 1,03 (1,11), KUTU4 1,00 (1,08); K4_SAY 3 = 3 ve BÖLGE = EVET tuttu. Pencere aynı (26 Eki – 22 Kas 2024; p = 0,48 / 1,03 / 0,66 / 0,44); fark NORMAL_B'de: bizde 0,1448, beklenen sayılar 0,1348 ile birebir çıkıyor. 0,1348, pencere öncesi 26 haftaya kilitli günlü haftalar (TEHOL 14-20 ve 21-27 Eylül 2024 taban serisi, 1-7 Haziran 2024) GEÇERLİ sayılınca bulunuyor (okumalar 'n_gec >= 4', 'kilit serbest >= 4 gün', 'bütün haftalar' üçü de 0,1348). Tanım (v1 §2: kilitli günlü hafta geçersiz) uygulandı; kalibrasyon tablosunun bu satırı kilit kuralı uygulanmadan hesaplanmış görünüyor (ana model denetlesin). Diğer 7 satır sayıda da tuttu. BÖLGE kararı 8 / 8 TUTTU -> koşuya devam edildi.
- H2 SAPMA (devralma süzgeci): §3 bilinen örnek sınaması 0,35'te 4 / 8 (SYNA 0,15, SGRY 0,11, RXO 0,33, FULC 0,24 yakalandı; BILL 0,62, QGEN 0,73, VRNS 0,54, MG 0,90 kaçtı), yedek 0,50'de de 4 / 8; temiz listede yanlış şüphe yok. Kural yazıldığı gibi 0,35 ile koşuldu. Neden: J = SON >= %8 gün; kaçanlarda J ya söylenti / ilk sıçrama (MG 11 Ağu, anlaşma 18 Eyl; QGEN 9 Tem; VRNS 2 Eyl, anlaşma 15 Eki) ya da J sonrası anlaşma haberiyle ikinci hareket (BILL 17 Kas, anlaşma 19 Kas) var. Sonuç: ABD BÖLGE ilk 4'ünün 4'ü ve #9 bekleyen devralma (MG, VRNS, QGEN, CART, LNTH); sıralama değiştirilmedi, tabloda [DEVRALMA-TEYİT] işaretli. Ana model kararı gerekir (ör. 'son 30 gün oynaklığı / önceki 120 gün < 0,30' ya da SEC 8-K madde 1.01 sorgusu); CART tipi (hisse karşılıklı) anlaşmayı oynaklık ölçüsü ayırmaz.
- H3 KENDİ HATAM (düzeltildi): ilk koşuda geçmiş sıklıkta BIST likidite alt %20 eşiği yalnız v2'de ölçülebilir hisselerden hesaplandı (v1 evrenin tamamından): karar haftası 14 çıktı, liste 15. Düzeltildi (bütün veri olan hisseler), yeniden koşuldu: 15 / 15, ABD 37 / 37. Liste ve csv ikinci koşudan.
- H4 okuma: geçmiş sıklık bugünkü evrenle sayıldı (hayatta kalma); ABD'de Haziran 2026 haftalarında 505-525 hisse 'veri yok' (çoğu yeni halka arz / NORMAL_B için 20 geçerli hafta yok). Geçmiş sıklıkta 'en çok' (BIST 72, ABD 433) tatil / dar piyasa haftalarıdır; incelenmedi (getiri yok, bilgi).
- H5 RNW teyidi web özetinden (SEC dosyasına atıf: işlem anlaşması 11 Ağu 2026, 7,02 $); kaynağın kendisi açılmadı. Diğer teyitler şirket / alıcı basın bülteni ya da SEC dosyası özetinden; URL'ler WebFetch ile ayrıca açılmadı.
- H6 BIST'te devralma şüphesiyle süzülen 7 hisse (KUYAS, IHLGM, KRGYO, IZFAS, CRDFA, KGYO, MARTI) BÖLGE şartını sağlamadığı için web'de aranmadı (iş tanımı yalnız BÖLGE şartını sağlayanlar için ister).
- H7 csv gitignore'da (`*.csv`): repoya almak için `git add -f` gerekir. col_qwen/ altında izlenmeyen 5 dosya bu işten değil (dokunulmadı).
- H8 `test` komutuna v2 testleri eklendi (iş tanımı §7 gereği): v1 testleri önce ve aynen koşar, test_sonuc.json bayt bayt aynı kaldı; v2 sonucu ayrı dosyada (test_bolge.json). v1 rapor / csv md5 aynı (denetlendi).
