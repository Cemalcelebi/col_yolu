# COL_QWEN R5 — keşif ölçümü (Qwen'in V6 'erken' dedektör kodu aynen; eğitim paketi; saklı sınav açılmadı)

Paket sha e76e13d419ef · kod sha a7a160a342b0 · Qwen bloğu sha 43b4132402fc · ön kayıt commit 60ebf48257 (2026-12-04T09:47:26+00:00) · koşu 2026-12-04T09:47:48.444639+00:00

**REFERANS CIZGISINI GECMEDI** (referans çizgisi: rastgele <= %8 iken çöl >= %50; iki çizginin ikisi de). İz iddiası yok; sonrası fiyatı ölçülmedi. Örneklem küçük: 'değil' 7, kitaplık 12, R 4, X 3, S 7.

- Çizgi-1 bölge sonu: çöl %0.0, rastgele %0.0 -> sağlanmadı
- Çizgi-2 bölge içi isabet: çöl %4.3, sözde-bölge %0.0 -> sağlanmadı

## F) Karşılaştırma (önceki sayılar commit'li SONUC.json'lardan)

| tur | ölçü | çöl yakalama | rastgele ateş |
|---|---|---|---|
| R2 (Qwen 1. tur G1-G4) | dört kapı birden, Cemal'in bölgesinde / sözde-bölgede | %56.8 | %17.5 |
| R3 (Qwen V2 işlevi) | işlev T = bölge sonunda ateş (KISA hariç) / arka plan pencere sonu (KISA hariç) | %8.7 | %0.9 |
| R4 (Qwen V3.1 işlevi) | işlev T = bölge sonunda ateş (değerlendirilebilen) / arka plan pencere sonu (değerlendirilebilen) | %0.0 | %0.0 |
| ARAMA-1 AĞIRLIKLI | puan kesimi Cemal'in bölgesinde (kat dışı, 20 tohum ortancası) / sözde-bölge | %40.5 | %5.6 |
| ARAMA-1 bulucu | çapasız bulucu bölge sonunda ateş / arka plan pencere sonu | %44.6 | %14.8 |
| V6 (bu koşu) bölge sonu | işlev T = bölgenin son geçerli barında ateş (T-uygun) / arka plan pencere sonu (değerlendirilebilen) | %0.0 | %0.0 |
| V6 (bu koşu) bölge içi isabet | bölge içinde IoU >= 0,3 ateş (T-uygun) / sözde-bölge içinde aynı (T-uygun) | %4.3 | %0.0 |
| V6 (bu koşu) sekiz kapı bölgede | sekiz kapı birden, Cemal'in bölgesinde / sözde-bölgede (çapa aranmaz) | %2.7 | %0.2 |

Tanım sağlaması: 444 pencerede v6_T = aynen işlev; LIBRARY'de 1175 T ve arka planda 221 T'de df[0..T] çağrısı tam çağrıyla aynı. Hepsi uyuştu.

## A1) Bölge sonunda ateş (T = bölgenin son geçerli barı; T-uygun = T >= 250)

| grup | n | KISA | T-uygun | ateş | pay (uygun) | pay (hepsi) | farklı hisse |
|---|---|---|---|---|---|---|---|
| col_37 | 37 | 14 | 23 | 0 | %0.0 | %0.0 | 0 |
| kitaplik_12 | 12 | 2 | 10 | 0 | %0.0 | %0.0 | 0 |
| kalibre_25 | 25 | 12 | 13 | 0 | %0.0 | %0.0 | 0 |
| B | 23 | 11 | 12 | 0 | %0.0 | %0.0 | 0 |
| S | 7 | 1 | 6 | 0 | %0.0 | %0.0 | 0 |
| R | 4 | 1 | 3 | 0 | %0.0 | %0.0 | 0 |
| X | 3 | 1 | 2 | 0 | %0.0 | %0.0 | 0 |
| degil_7 | 7 | 1 | 6 | 0 | %0.0 | %0.0 | 0 |

İlk takılınan şart (T = bölge sonu, T-uygun): col_37: CAPA_BASTA 2, M_DISI 6, K2 13, K7 2; kitaplik_12: CAPA_BASTA 2, M_DISI 4, K2 4; kalibre_25: M_DISI 2, K2 9, K7 2; B: CAPA_BASTA 1, M_DISI 1, K2 8, K7 2; S: CAPA_BASTA 1, M_DISI 3, K2 2; R: K2 3; X: M_DISI 2; degil_7: M_DISI 4, K2 2

## A2) Bölge içinde herhangi bir T'de ateş ve isabet (IoU([çapa, T], bölge) >= 0,3)

| grup | T-uygun | bölge içi ateş | isabet | pay isabet | ilk ateş konumu (0 baş, 1 son) | ilk ateş IoU | en iyi IoU | çapa - bölge başı |
|---|---|---|---|---|---|---|---|---|
| col_37 | 23 | 1 | 1 | %4.3 | 0.517241 / 0.517241 / 0.517241 | 0.525424 / 0.525424 / 0.525424 | 0.610169 / 0.610169 / 0.610169 | 0.0 / 0.0 / 0.0 |
| kitaplik_12 | 10 | 0 | 0 | %0.0 | - | - | - | - |
| kalibre_25 | 13 | 1 | 1 | %7.7 | 0.517241 / 0.517241 / 0.517241 | 0.525424 / 0.525424 / 0.525424 | 0.610169 / 0.610169 / 0.610169 | 0.0 / 0.0 / 0.0 |
| B | 12 | 1 | 1 | %8.3 | 0.517241 / 0.517241 / 0.517241 | 0.525424 / 0.525424 / 0.525424 | 0.610169 / 0.610169 / 0.610169 | 0.0 / 0.0 / 0.0 |
| S | 6 | 0 | 0 | %0.0 | - | - | - | - |
| R | 3 | 0 | 0 | %0.0 | - | - | - | - |
| X | 2 | 0 | 0 | %0.0 | - | - | - | - |
| degil_7 | 6 | 0 | 0 | %0.0 | - | - | - | - |

## A3) Bölgeden önceki 30 barda ateş

- col_37: değerlendirilebilen 0 / 37; ateş 0; OLCULEMEDI (bolge oncesi 30 barda T >= 250 yok)
- kitaplik_12: değerlendirilebilen 0 / 12; ateş 0; OLCULEMEDI (bolge oncesi 30 barda T >= 250 yok)
- kalibre_25: değerlendirilebilen 0 / 25; ateş 0; OLCULEMEDI (bolge oncesi 30 barda T >= 250 yok)
- degil_7: değerlendirilebilen 0 / 7; ateş 0; OLCULEMEDI (bolge oncesi 30 barda T >= 250 yok)

## A5) Arka plan 400 (payda: değerlendirilebilen pencere, len > 250)

| grup | n | KISA | değ. | pencere sonu ateş | pay | herhangi bir yerde | pay | sözde T-uygun | sözde isabet | pay | 1.000 T başına |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hepsi | 400 | 179 | 221 | 0 | %0.0 | 1 | %0.5 | 221 | 0 | %0.0 | 0.778715 |
| BG_TR_AYNI | 200 | 92 | 108 | 0 | %0.0 | 0 | %0.0 | 108 | 0 | %0.0 | 0.0 |
| BG_ESKI_ABD | 140 | 56 | 84 | 0 | %0.0 | 1 | %1.2 | 84 | 0 | %0.0 | 2.054795 |
| BG_ESKI_TR | 60 | 31 | 29 | 0 | %0.0 | 0 | %0.0 | 29 | 0 | %0.0 | 0.0 |

Paket bütünü: geçen T 12 / değerlendirilen T 8872 (%0.1).

## A6) Yapay seriler

- Rastgele yürüyüş (200 x 600 bar, %3): son barda ateş 0 (%0.0); seri boyunca 5 (%2.5)
- Karıştırılmış gerçek (200 arka plan penceresi, len >= 150; değerlendirilebilen 139): son barda ateş 0 (%0.0 değ.); seri boyunca 0 (%0.0 değ.)

## B) Sekiz kapı Cemal'in kendi bölgesinde (Z = etiketli bölge, s = ilk barı; çapa aranmaz) — geçen (TANIMSIZ varsa ' / t')

| grup | n | K1 | K2 | K3 | K4 | K5 | K6 | K7 | K8 | hepsi8 | cemal4 | m_ok | on_ok | islev_tam |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| col_37 | 37 | 36 | 12 | 33 | 36 | 28 | 32 | 23 | 15 | 1 | 6 | 36 | 37 | 1 |
| kitaplik_12 | 12 | 12 | 6 | 10 | 12 | 10 | 10 | 10 | 6 | 1 | 4 | 11 | 12 | 1 |
| kalibre_25 | 25 | 24 | 6 | 23 | 24 | 18 | 22 | 13 | 9 | 0 | 2 | 25 | 25 | 0 |
| degil_7 | 7 | 7 | 2 | 6 | 6 | 4 | 5 | 7 | 2 | 0 | 2 | 7 | 7 | 0 |
| sozde_400 | 400 | 285 | 51 | 222 | 362 | 189 | 163 | 189 | 106 | 1 | 8 | 389 | 400 | 1 |
| B | 23 | 22 | 9 | 23 | 23 | 16 | 21 | 14 | 10 | 1 | 6 | 23 | 23 | 1 |
| S | 7 | 7 | 2 | 6 | 7 | 6 | 7 | 3 | 3 | 0 | 0 | 7 | 7 | 0 |
| R | 4 | 4 | 0 | 2 | 4 | 4 | 1 | 4 | 1 | 0 | 0 | 4 | 4 | 0 |
| X | 3 | 3 | 1 | 2 | 2 | 2 | 3 | 2 | 1 | 0 | 0 | 2 | 3 | 0 |

Fisher iki yanlı (çöl 37 x sözde-bölge), Bonferroni x 8 (hepsi8 / cemal4 çarpansız):

| kapı | çöl | sözde | p | p x Bonf. |
|---|---|---|---|---|
| K1 | 36/37 | 285/400 | 0.000144 | 0.00115 |
| K2 | 12/37 | 51/400 | 0.00288 | 0.023 |
| K3 | 33/37 | 222/400 | 3.59e-05 | 0.000287 |
| K4 | 36/37 | 362/400 | 0.232 | 1 |
| K5 | 28/37 | 189/400 | 0.000967 | 0.00773 |
| K6 | 32/37 | 163/400 | 5.11e-08 | 4.09e-07 |
| K7 | 23/37 | 189/400 | 0.0882 | 0.706 |
| K8 | 15/37 | 106/400 | 0.0832 | 0.666 |
| hepsi8 | 1/37 | 1/400 | 0.162 | - |
| cemal4 | 6/37 | 8/400 | 0.000449 | - |

Ham ölçüler (q25 / medyan / q75; eşik oynatılmadı):

| ölçü | col_37 | kitaplik_12 | kalibre_25 | degil_7 | sozde_400 |
|---|---|---|---|---|---|
| K1 öncesi max kapanış / dip | 1.232222 / 1.286543 / 1.431724 | 1.265477 / 1.438916 / 1.757029 | 1.221996 / 1.27957 / 1.367347 | 1.278389 / 1.304205 / 1.345388 | 1.105031 / 1.21109 / 1.357039 |
| K2 TR ortanca oranı | 0.686822 / 0.775007 / 0.999997 | 0.513983 / 0.71657 / 0.839082 | 0.701754 / 0.794064 / 0.999997 | 0.717948 / 0.851851 / 0.992753 | 0.795759 / 0.999999 / 1.242498 |
| K3 son %20 dip / dip | 1.026795 / 1.067172 / 1.104408 | 1.010766 / 1.064402 / 1.170405 | 1.029126 / 1.067172 / 1.100962 | 1.012065 / 1.045346 / 1.094294 | 1.0 / 1.052135 / 1.133778 |
| K4 alt çeyrek teması | 6.0 / 12.0 / 16.0 | 9.5 / 14.5 / 18.75 | 6.0 / 10.0 / 16.0 | 9.5 / 12.0 / 25.5 | 6.0 / 10.0 / 15.25 |
| K5 dip konumu | 0.027778 / 0.125 / 0.321429 | 0.032807 / 0.160645 / 0.284324 | 0.019231 / 0.095238 / 0.428571 | 0.0 / 0.226415 / 0.633972 | 0.114317 / 0.441176 / 0.809524 |
| K6 Bollinger son10 / geçmiş max | 0.148122 / 0.200984 / 0.29662 | 0.140271 / 0.188103 / 0.27524 | 0.148122 / 0.222179 / 0.29662 | 0.132472 / 0.158502 / 0.287463 | 0.271518 / 0.385669 / 0.587517 |
| K7 alt / üst fitil | 0.636182 / 0.816398 / 1.015978 | 0.547739 / 0.64573 / 0.823877 | 0.736697 / 0.847509 / 1.049195 | 0.503998 / 0.520889 / 0.593338 | 0.669167 / 0.883587 / 1.121511 |
| K8 EMA uzaklığı | 0.014935 / 0.024128 / 0.044267 | 0.014783 / 0.019414 / 0.040257 | 0.016694 / 0.026463 / 0.044267 | 0.019447 / 0.022496 / 0.035264 | 0.018855 / 0.038034 / 0.07316 |

## C) Çapa (T-uygun bölgelerde T = bölgenin son geçerli barı)

| grup | T-uygun | çapa bölge içinde | bölgeden önce | sonra | çapa başta (ilk 2 bar) | m dışı | bölge başına +-5 | çapa - bölge başı (q10/25/50/75/90) |
|---|---|---|---|---|---|---|---|---|
| col_37 | 23 | 4 | 19 | 0 | 2 | 6 | 3 | -210.0 / -120.0 / -58.0 / -1.5 / 31.0 |
| kitaplik_12 | 10 | 1 | 9 | 0 | 2 | 4 | 2 | -228.6 / -173.75 / -104.0 / -15.25 / 4.8 |
| kalibre_25 | 13 | 3 | 10 | 0 | 0 | 2 | 1 | -104.2 / -70.0 / -43.0 / -2.0 / 31.0 |
| degil_7 | 6 | 3 | 3 | 0 | 0 | 4 | 1 | -186.5 / -170.5 / -68.0 / 9.0 / 52.5 |

## D) Ölü kapı sınaması (ön adımları geçen bütün (pencere, T); kapılar kısa-devresiz)

| grup | T | K1 geçme | K2 geçme | K3 geçme | K4 geçme | K5 geçme | K6 geçme | K7 geçme | K8 geçme | K5 eledi | K3 alt eledi | K3 üst eledi | dip Z başında değil | yalnız K3 | yalnız K5 | GEÇTİ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LIB_YES | 471 | %98.5 | %23.1 | %72.8 | %83.9 | %100.0 | %63.9 | %53.9 | %34.4 | 0 | 0 | 128 | 0 | 0 | 0 | 6 |
| hepsi | 3406 | %95.8 | %8.6 | %56.5 | %90.1 | %100.0 | %44.4 | %42.0 | %29.9 | 0 | 16 | 1465 | 0 | 6 | 0 | 12 |
| BG | 2716 | %95.0 | %6.7 | %52.7 | %90.5 | %100.0 | %39.2 | %35.5 | %29.8 | 0 | 12 | 1274 | 0 | 6 | 0 | 6 |
| LIB_NO | 219 | %100.0 | %0.0 | %69.4 | %97.7 | %100.0 | %66.2 | %96.3 | %21.0 | 0 | 4 | 63 | 0 | 0 | 0 | 0 |

## E) Kod kusurları (yapay örnekler)

- E1_tarih_indeksi: {'ayni_sinyaller': True, 'signal_idx_turu': 'konum (int)'}
- E2_ters_sira: {'sinyal_sayisi_ters': 0, 'sinyal_sayisi_duz': 20, 'siralama_denetimi': 'yok'}
- E3a_gecerli_bar_yok: IndexError: index 0 is out of bounds for axis 0 with size 0
- E3b_nan_kapanis: {'T_ates_once': True, 'T_ates_sonra': True, 'v6_T_durum': 'GECTI'}
- E4_sifira_bolme_low0: {'T_ates': False, 'v6_T_durum': 'K2', 'r1': 'inf', 'r3': 'inf', 'uyarilar': {'RuntimeWarning: divide by zero encountered in scalar divide': 59}}
- E5_loc_iloc: {'ayni_sinyaller': True, 'not': 'reset_index(drop=True) sonrası loc = iloc; Z.iloc[-k:] Z içinde konum'}
- E6_gecersiz_bar_bollinger: {'ates_once': False, 'ates_sonra': True, 'bh_once': 0.217589, 'bh_sonra': 1.842983, 'r6_once': 0.802541, 'r6_sonra': 0.094751}
- E7_K5_K3alt: çapa = son L geçerli barın İLK en düşük low'u ve Z = [çapa, T] ⊂ W -> Z'nin dibi 0. sırada (K5 hep geçer); son %20 0. sırayı içermez -> oran >= 1, yalnız eşitlikte 1,000
- E8_uzunluk: {'len_250': 0, 'len_251': 0}
- paket koşusunda işlevin uyarıları: yok
