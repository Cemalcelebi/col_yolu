# F1 — Fiyat konumu ve geçmiş getiri (BK keşif tablosu; 3 Aralık 2026)

Kod: aile/F1_fiyat.py. Ön liste: onliste/F1_onliste.json (22 özellik, sha 5eb3aad229de…; değerlendirmeden önce yazıldı). Gelecek testi: 22 / 22 geçti (3 kesik), red yok. Test sayısı (degerlendirme.jsonl, aile F1): 44 (20 sürekli 'iki' + 4 ikili 'iki' x 2; sma_dizilim 2 sınıf). Özellikler: /root/.kasa/ham/bk/ozellik/F1.pkl. Bütün pencereler hissenin son n GEÇERLİ kapanışıdır (t dahil). Keşif tablosudur; sonuç değildir.
Özellik denetimi (sonuçtan önce): dolu pay K1 / K2 = 1,00 / 1,00 (r5, r20, r60, sma20 / 50, yeni_zirve_60), 0,98 / 0,99 (r120, dusus_tum), 0,91 / 0,98 (250 kapanış isteyenler), 0,86 / 0,92 (dipten_toparlanma); sonsuz değer 0; sabit sütun yok. Elle yeniden hesap (ayrı pandas kodu, tarihe göre kesim, RS evren sırası ayrı döngüyle): 3 olay (2 rüzgâr, 1 kontrol) x 22 özellik, en büyük fark 0.

Sütunlar: kapsama %; UÇ n; P(BK) UÇ / dışı (%); KAT; p_KAT; P(BKy) UÇ / dışı (%); NET (puan); p_NET; OYN-KAT; K1 KAT / NET; K2 KAT / NET; ort. fark UÇ / dışı (%); ortanca r60 UÇ / dışı (%); kontrol örnekleminde KAT / NET. İkili özellikte 'dusuk' = sınıf 0 (yüksek testinin aynası).

| özellik | yön | kaps | UÇ n | P(BK) | KAT | p_KAT | P(BKy) | NET | p_NET | OYN | K1 | K2 | fark | ort r60 | kontrol |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r5 | yuksek | 100.0 | 2305 | 6.9 / 3.4 | 2.01 | 0.000 | 7.8 / 4.4 | 0.04 | 0.487 | 1.28 | 1.82 / -1.02 | 2.28 / 2.13 | 3.02 / -0.07 | 0.5 / 1.8 | 1.61 / -0.72 |
| r5 | dusuk | 100.0 | 2305 | 5.2 / 3.8 | 1.36 | 0.007 | 6.4 / 4.8 | -0.23 | 0.606 | 1.06 | 1.40 / -0.28 | 1.31 / -0.13 | 0.55 / 0.55 | 1.0 / 1.6 | 1.77 / -0.07 |
| r20 | yuksek | 100.0 | 2305 | 7.1 / 3.3 | 2.13 | 0.000 | 8.9 / 4.1 | -0.93 | 0.772 | 1.26 | 2.07 / -1.74 | 2.21 / 0.68 | 3.38 / -0.16 | 1.2 / 1.6 | 1.67 / -0.55 |
| r20 | dusuk | 100.0 | 2305 | 5.5 / 3.7 | 1.47 | 0.001 | 6.7 / 4.7 | -0.23 | 0.610 | 1.18 | 1.40 / -0.44 | 1.57 / 0.19 | 0.24 / 0.63 | 1.4 / 1.6 | 1.63 / -0.45 |
| r60 | yuksek | 100.0 | 2305 | 6.8 / 3.4 | 1.97 | 0.000 | 7.7 / 4.4 | 0.10 | 0.463 | 1.22 | 1.75 / -0.61 | 2.30 / 1.49 | 2.63 / 0.03 | 0.6 / 1.7 | 1.56 / -0.01 |
| r60 | dusuk | 100.0 | 2305 | 5.9 / 3.6 | 1.62 | 0.000 | 7.5 / 4.5 | -0.83 | 0.790 | 1.17 | 1.63 / -1.01 | 1.60 / -0.46 | -0.31 / 0.76 | 1.0 / 1.7 | 2.15 / -0.17 |
| r120 | yuksek | 98.6 | 2274 | 6.2 / 3.6 | 1.76 | 0.000 | 6.9 / 4.5 | 0.35 | 0.364 | 1.23 | 1.83 / 0.68 | 1.65 / -0.29 | 2.85 / 0.10 | 1.6 / 1.6 | 1.51 / 0.74 |
| r120 | dusuk | 98.6 | 2274 | 5.7 / 3.7 | 1.55 | 0.000 | 8.9 / 4.0 | -2.89 | 0.993 | 1.02 | 1.73 / -2.55 | 1.33 / -3.56 | -0.15 / 0.85 | 0.4 / 1.9 | 2.03 / -0.95 |
| r250 | yuksek | 93.4 | 2161 | 5.6 / 3.6 | 1.54 | 0.000 | 6.5 / 4.6 | 0.01 | 0.495 | 1.13 | 1.59 / 0.26 | 1.46 / -0.45 | 1.66 / 0.37 | 0.2 / 1.6 | 1.40 / 0.79 |
| r250 | dusuk | 93.4 | 2161 | 6.9 / 3.3 | 2.13 | 0.000 | 9.9 / 3.7 | -2.48 | 0.970 | 1.28 | 2.09 / -2.49 | 2.17 / -2.45 | 0.89 / 0.57 | 0.8 / 1.5 | 3.06 / -0.13 |
| mom_12_1 | yuksek | 93.4 | 2161 | 5.3 / 3.7 | 1.45 | 0.000 | 5.7 / 4.7 | 0.71 | 0.250 | 1.13 | 1.53 / 0.98 | 1.35 / 0.21 | 1.50 / 0.41 | 0.5 / 1.5 | 1.38 / 1.19 |
| mom_12_1 | dusuk | 93.4 | 2161 | 7.5 / 3.1 | 2.42 | 0.000 | 10.3 / 3.6 | -2.24 | 0.947 | 1.41 | 2.33 / -2.67 | 2.53 / -1.45 | 2.19 / 0.24 | 0.8 / 1.5 | 3.03 / -0.24 |
| zirve_yakin_250 | yuksek | 93.4 | 2240 | 2.1 / 4.5 | 0.47 | 1.000 | 2.4 / 5.6 | 0.79 | 0.197 | 0.83 | 0.47 / 0.58 | 0.47 / 1.19 | 0.45 / 0.68 | 1.7 / 1.3 | 0.55 / 1.42 |
| zirve_yakin_250 | dusuk | 93.4 | 2163 | 8.6 / 2.8 | 3.02 | 0.000 | 11.4 / 3.3 | -2.36 | 0.922 | 1.45 | 3.20 / -3.29 | 2.81 / -0.63 | 2.30 / 0.21 | -1.0 / 1.7 | 3.66 / -1.50 |
| dip_uzak_250 | yuksek | 93.4 | 2163 | 7.9 / 3.0 | 2.62 | 0.000 | 8.9 / 3.9 | -0.10 | 0.535 | 1.37 | 2.70 / -0.27 | 2.52 / 0.20 | 3.72 / -0.14 | 0.8 / 1.5 | 2.54 / 1.42 |
| dip_uzak_250 | dusuk | 93.4 | 2163 | 3.3 / 4.2 | 0.79 | 0.954 | 4.1 / 5.2 | 0.19 | 0.389 | 1.03 | 0.81 / 0.18 | 0.75 / 0.20 | -1.12 / 1.07 | 1.9 / 1.3 | 0.95 / -0.53 |
| aralik_konum_250 | yuksek | 93.4 | 2240 | 2.5 / 4.4 | 0.56 | 1.000 | 2.6 / 5.5 | 0.95 | 0.132 | 0.86 | 0.57 / 0.83 | 0.55 / 1.19 | 0.68 / 0.61 | 1.7 / 1.3 | 0.77 / 2.23 |
| aralik_konum_250 | dusuk | 93.4 | 2163 | 7.4 / 3.2 | 2.33 | 0.000 | 10.0 / 3.7 | -2.13 | 0.937 | 1.37 | 2.46 / -2.58 | 2.17 / -1.29 | 0.74 / 0.60 | 0.1 / 1.5 | 2.06 / -0.53 |
| dusus_tum | yuksek | 98.6 | 2289 | 1.6 / 4.7 | 0.33 | 1.000 | 1.5 / 5.9 | 1.23 | 0.063 | 0.79 | 0.34 / 0.85 | 0.32 / 1.99 | -0.07 / 0.83 | 1.9 / 1.5 | 0.43 / 1.67 |
| dusus_tum | dusuk | 98.6 | 2274 | 10.4 / 2.5 | 4.11 | 0.000 | 11.2 / 3.4 | 0.13 | 0.470 | 1.87 | 4.42 / -0.07 | 3.74 / 0.52 | 4.98 / -0.43 | -0.1 / 1.9 | 3.86 / -1.12 |
| yeni_zirve_250 | yuksek | 93.4 | 1261 | 2.6 / 4.2 | 0.63 | 0.982 | 3.3 / 5.1 | 0.25 | 0.399 | 1.04 | 0.59 / -0.25 | 0.74 / 1.53 | 0.83 / 0.60 | 2.1 / 1.2 | 1.04 / 2.44 |
| yeni_zirve_250 | dusuk | 93.4 | 9537 | 4.2 / 2.6 | 1.60 | 0.018 | 5.1 / 3.3 | -0.25 | 0.601 | 0.96 | 1.69 / 0.25 | 1.35 / -1.53 | 0.60 / 0.83 | 1.2 / 2.1 | 0.96 / -2.44 |
| yeni_zirve_60 | yuksek | 100.0 | 2299 | 3.3 / 4.3 | 0.76 | 0.906 | 4.0 / 5.4 | 0.31 | 0.368 | 0.84 | 0.71 / -0.11 | 0.88 / 1.33 | 0.78 / 0.49 | 2.2 / 1.3 | 0.92 / 1.00 |
| yeni_zirve_60 | dusuk | 100.0 | 9249 | 4.3 / 3.3 | 1.32 | 0.094 | 5.4 / 4.0 | -0.31 | 0.632 | 1.19 | 1.41 / 0.11 | 1.13 / -1.33 | 0.49 / 0.78 | 1.3 / 2.2 | 1.09 / -1.00 |
| sma20_konum | yuksek | 100.0 | 2305 | 6.8 / 3.4 | 1.99 | 0.000 | 9.0 / 4.1 | -1.48 | 0.860 | 1.18 | 2.01 / -2.16 | 1.96 / -0.13 | 2.59 / 0.04 | 0.2 / 1.8 | 1.60 / -0.66 |
| sma20_konum | dusuk | 100.0 | 2305 | 5.2 / 3.8 | 1.36 | 0.011 | 5.9 / 4.9 | 0.31 | 0.359 | 1.13 | 1.46 / 0.94 | 1.25 / -0.95 | 0.22 / 0.63 | 1.2 / 1.6 | 1.87 / 0.31 |
| sma50_konum | yuksek | 100.0 | 2305 | 7.1 / 3.4 | 2.11 | 0.000 | 9.2 / 4.1 | -1.37 | 0.851 | 1.26 | 1.94 / -1.91 | 2.36 / -0.30 | 2.81 / -0.02 | 0.5 / 1.7 | 1.60 / -0.45 |
| sma50_konum | dusuk | 100.0 | 2305 | 5.6 / 3.7 | 1.50 | 0.000 | 7.1 / 4.6 | -0.61 | 0.761 | 1.16 | 1.43 / -0.52 | 1.60 / -0.78 | 0.31 / 0.61 | 0.7 / 1.7 | 1.98 / 0.04 |
| sma200_konum | yuksek | 95.7 | 2212 | 6.0 / 3.5 | 1.72 | 0.000 | 6.7 / 4.5 | 0.26 | 0.398 | 1.18 | 1.94 / 0.86 | 1.47 / -0.89 | 2.58 / 0.11 | 1.1 / 1.5 | 1.48 / 1.32 |
| sma200_konum | dusuk | 95.7 | 2212 | 6.3 / 3.4 | 1.85 | 0.000 | 9.4 / 3.8 | -2.68 | 0.982 | 1.19 | 1.79 / -3.27 | 1.93 / -1.55 | 0.26 / 0.69 | 0.6 / 1.6 | 2.21 / -1.54 |
| sma200_egim | yuksek | 94.9 | 2195 | 6.1 / 3.5 | 1.75 | 0.000 | 5.6 / 4.8 | 1.82 | 0.024 | 1.32 | 1.85 / 2.21 | 1.63 / 1.09 | 3.20 / -0.06 | 1.8 / 1.4 | 1.45 / 1.79 |
| sma200_egim | dusuk | 94.9 | 2195 | 6.8 / 3.3 | 2.09 | 0.000 | 10.0 / 3.7 | -2.79 | 0.976 | 1.27 | 1.88 / -3.87 | 2.36 / -0.73 | 1.20 / 0.44 | 1.0 / 1.5 | 2.82 / -1.32 |
| sma_dizilim | boga | 95.7 | 4096 | 3.2 / 4.4 | 0.72 | 0.998 | 3.7 / 5.7 | 0.66 | 0.184 | 1.11 | 0.71 / 0.82 | 0.77 / 0.36 | 0.72 / 0.54 | 2.1 / 1.0 | 0.78 / 0.96 |
| sma_dizilim | ayi | 95.7 | 700 | 5.7 / 3.9 | 1.48 | 0.037 | 8.7 / 4.7 | -2.16 | 0.892 | 1.09 | 1.74 / -1.73 | 1.16 / -2.83 | -0.36 / 0.67 | 0.8 / 1.5 | 1.87 / 0.22 |
| minervini_sablon | yuksek | 93.4 | 2559 | 3.3 / 4.2 | 0.79 | 0.958 | 3.4 / 5.4 | 1.12 | 0.099 | 1.05 | 0.89 / 1.06 | 0.66 / 1.23 | 1.29 / 0.43 | 1.9 / 1.2 | 1.20 / 2.06 |
| minervini_sablon | dusuk | 93.4 | 8236 | 4.2 / 3.3 | 1.27 | 0.042 | 5.4 / 3.4 | -1.12 | 0.901 | 0.95 | 1.12 / -1.06 | 1.50 / -1.23 | 0.43 / 1.29 | 1.2 / 1.9 | 0.84 / -2.06 |
| bilgi_surekliligi | yuksek | 93.4 | 2155 | 5.2 / 3.7 | 1.39 | 0.012 | 7.1 / 4.4 | -1.32 | 0.919 | 1.09 | 1.49 / -0.72 | 1.26 / -2.45 | 0.94 / 0.55 | 0.8 / 1.5 | 0.83 / -1.28 |
| bilgi_surekliligi | dusuk | 93.4 | 2159 | 3.2 / 4.2 | 0.77 | 0.935 | 4.5 / 5.0 | -0.45 | 0.690 | 0.93 | 0.63 / -1.24 | 0.97 / 1.02 | 0.61 / 0.64 | 1.3 / 1.5 | 1.18 / 1.08 |
| maks_geri_cekilme_250 | yuksek | 93.4 | 2163 | 0.5 / 4.9 | 0.09 | 1.000 | 0.6 / 6.0 | 1.00 | 0.150 | 0.39 | 0.10 / 1.07 | 0.08 / 0.86 | -0.48 / 0.91 | 2.2 / 1.0 | 0.06 / -0.30 |
| maks_geri_cekilme_250 | dusuk | 93.4 | 2163 | 9.6 / 2.6 | 3.71 | 0.000 | 13.5 / 2.8 | -3.63 | 0.976 | 1.58 | 3.79 / -4.09 | 3.61 / -2.78 | 2.69 / 0.11 | -1.7 / 1.8 | 4.06 / -2.13 |
| dipten_toparlanma | yuksek | 88.1 | 2035 | 3.8 / 4.2 | 0.91 | 0.758 | 3.8 / 5.3 | 1.07 | 0.152 | 1.01 | 1.05 / 1.04 | 0.75 / 1.12 | 1.15 / 0.47 | 1.3 / 1.5 | 0.89 / 0.69 |
| dipten_toparlanma | dusuk | 88.1 | 2035 | 7.3 / 3.4 | 2.17 | 0.000 | 9.4 / 3.9 | -1.63 | 0.886 | 1.37 | 2.10 / -2.27 | 2.25 / -0.46 | 1.12 / 0.48 | 1.1 / 1.5 | 2.18 / -0.52 |
| yartseva_dip | yuksek | 93.4 | 1439 | 7.1 / 3.5 | 2.01 | 0.000 | 11.8 / 3.9 | -4.37 | 0.993 | 1.10 | 1.97 / -6.29 | 1.89 / -1.86 | 0.98 / 0.58 | -2.7 / 1.8 | 1.88 / -1.27 |
| yartseva_dip | dusuk | 93.4 | 9359 | 3.5 / 7.1 | 0.50 | 1.000 | 3.9 / 11.8 | 4.37 | 0.007 | 0.91 | 0.51 / 6.29 | 0.53 / 1.86 | 0.58 / 0.98 | 1.8 / -2.7 | 0.53 / 1.27 |
**NET'e göre en güçlü 5** (ayna testler dahil): yartseva_dip=0 (NET +4,37, p 0,007; ayna: yartseva_dip=1 KAT 2,01 NET -4,37); sma200_egim yüksek (+1,82, p 0,024; K1 +2,21, K2 +1,09; kontrol KAT 1,45 NET +1,79); dusus_tum yüksek (= tepeye yakın; +1,23, p 0,063; KAT 0,33); minervini_sablon=1 (+1,12, p 0,099; KAT 0,79); dipten_toparlanma yüksek (+1,07, p 0,152; KAT 0,91). S2+S3+S4 birlikte yalnız sma200_egim yüksek (S1 BH bütün aileler bitince).
**İki kuyruğu birden büyütenler (KAT > 1, NET <= 0)**: 23 test (4 ikili ayna dahil). En belirginleri: maks_geri_cekilme_250 düşük (KAT 3,71, NET -3,63), yartseva_dip=1 (2,01, -4,37), sma200_egim düşük (2,09, -2,79), r120 düşük (1,55, -2,89), sma200_konum düşük (1,85, -2,68), r250 düşük (2,13, -2,48), zirve_yakin_250 düşük (3,02, -2,36), mom_12_1 düşük (2,42, -2,24), aralik_konum_250 düşük, sma_dizilim ayı, sma20 / sma50 yüksek, r20 her iki yön, bilgi_surekliligi yüksek, dipten_toparlanma düşük. KAT > 1 ve NET hafif artı (0,01-0,35, p >= 0,36): r5 / r60 / r120 / r250 yüksek, dusus_tum düşük (KAT 4,11, NET +0,13).
**Hiçbir şey göstermeyenler (KAT 0,8-1,25 ve p_KAT, p_NET > 0,05)**: dipten_toparlanma yüksek (KAT 0,91), bilgi_surekliligi düşük (0,77, sınırda). Geri kalan 'p > 0,05' testlerin çoğunda KAT < 1 (UÇ'ta büyük kazanan da büyük kayıp da az): zirve_yakin yüksek 0,47, aralik_konum yüksek 0,56, maks_geri_cekilme yüksek 0,09, yeni_zirve_250 0,63.

Ek (iki yönlü çelişki; George-Hwang ile Yartseva): zirveye yakın uç (zirve_yakin yüksek) P(BK) %2,1, P(BKy) %2,4; zirveden uzak uç P(BK) %8,6, P(BKy) %11,4 (dışı %2,8 / %3,3). Uzak uç büyük kazananı 3 kat, büyük kaybı 3,5 kat taşıyor (NET -2,36; OYN-KAT 1,45). Yakın uçta iki olasılık birlikte düşük (NET +0,79, p 0,20). Ortalama eşli fark: uzak uç +2,30, yakın uç +0,45; ortanca r60: uzak uç -1,0, yakın uç +1,7.

## KONTROL LİSTESİ
K1 EVET: eşli fark ve kontrol örneklemi bk_ortak'tan; mekanik oynaklık NET / OYN-KAT ile ayrı yazıldı (KAT > 1 olan 32 testin 23ünde NET <= 0). K2 EVET: yalnız C[0..t_i] dilimi; bk_gelecek_testi 22 / 22; RS t satırı kesiti (bk_evren_sira). K3 EVET: yalnız C sonlu barlar. K4 EVET: olaylar rb_satir (60 gün tekil); ortanca r60 yazılı. K5 EVET: r60 bk_ortak (t+1 açılış). K6 EVET: tek kip düzeltilmiş USD (V_ABD); oran ölçüleri birimsiz. K7 EVET: borsadan silinenler yok; P(BKy) eksik, NET yukarı yanlı. K8 EVET: n UÇ >= 700; K1 / K2 ayrı; BH bk_kapilar'da. K9 EVET: ön liste sha 09:10:26 UTC, gelecek testi sonrası, değerlendirme 09:11:28 UTC tek koşu. K10 UYGULANMAZ (ayrıştırma yok; 3 olay elle hesap). K11 EVET: 3 olay x 22 özellik bağımsız kodla, fark 0; tablo F1_sonuc.json'dan. K12 EVET: iz / aday sözcüğü yok. K13 EVET: yasak dosyalara dokunulmadı, commit yok, ağ yok, mühür / tam veri yolu kodda yok. K14 UYGULANMAZ.

## HATA
- bk_ortak'ta, veride ve kendi kodumda hata bulunmadı (elle hesap farkı 0).
- NOT (benim tanımım): ikili özelliklerde 'iki' yön iki test sayıldı ama 'düşük' testi yükseğin aynasıdır (aynı bölünme; NET tam ters). 8 test bilgi katmıyor; BH sayımında test sayısını şişirir.
- NOT: 'dusus_tum' tüm geçmişi veri başlangıcıyla (2015-06-01) sınırlı; K1'in ilk yıllarında 250 gün düşüşüne yakın.
- NOT: dipten_toparlanma, pencerenin dibi başa yakınsa çok büyür (yüzdelik 99 = 116); UÇ sıra tabanlı olduğu için etkisi sınırlı.
- NOT: zirve_yakin_250 = 1 eşitlikleri (yeni zirve günleri) yüzünden 'yüksek' UÇ n 2.240 (%20'den fazla). 250 gün düşüş derinliği = 1 - zirve_yakin_250 (aynı sıra) ayrıca test edilmedi.
