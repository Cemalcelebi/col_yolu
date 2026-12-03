# F4 — HACİM DAVRANIŞI: keşif tablosu (BK)

Tarih 2026-12-03. Kod: aile/F4_hacim.py (sha256 4ce5981c…; satır penceresi, geçerli bar >= %80). Ön liste: onliste/F4_onliste.json (23 özellik, sha 34dafc54…, ölçümden önce yazıldı). Gelecek testi: 23 / 23 geçti (3 kesik). Değerlendirme: 35 test (günlükte F4 = 35 satır, her biri bir kez). Özellik sütunları: /root/.kasa/ham/bk/ozellik/F4.pkl. Keşif tablosu sonuç değildir; S1 (BH) bütün aileler bitince bk_kapilar ile.

Sütunlar: yüzdeler % (P, NET, fark, r60); K1 = 2016-22, K2 = 2023-24; kontrol = rüzgârsız kontrol örneklemi. Sıra NET'e göre.

| özellik | yön/sınıf | dolu % | UÇ n | P(BK) UÇ / dışı | KAT | p_KAT | P(BKy) UÇ / dışı | NET | p_NET | OYN-KAT | K1 KAT / NET | K2 KAT / NET | ort fark UÇ / dışı | ortanca r60 UÇ / dışı | kontrol KAT / NET |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clv_hacim60 | yuksek | 99.8 | 2301 | 4.30 / 4.04 | 1.06 | 0.281 | 3.95 / 5.36 | 1.67 | 0.011 | 1.19 | 1.20 / 1.69 | 0.89 / 1.62 | 1.75 / 0.25 | 2.18 / 1.33 | 0.95 / 0.27 |
| yd_oran60 | yuksek | 99.8 | 2301 | 5.78 / 3.67 | 1.57 | 0.000 | 5.65 / 4.94 | 1.40 | 0.032 | 1.47 | 1.67 / 0.80 | 1.45 / 2.60 | 2.86 / -0.03 | 1.57 / 1.51 | 1.20 / -0.76 |
| hacim_oyn60 | dusuk | 99.8 | 2301 | 1.65 / 4.70 | 0.35 | 1.000 | 1.56 / 5.96 | 1.34 | 0.050 | 0.71 | 0.36 / 1.20 | 0.34 / 1.62 | 0.28 / 0.61 | 2.45 / 1.28 | 0.45 / 1.03 |
| fh_uyum | fiyat_yukari_hacim_artan | 99.0 | 3681 | 5.32 / 3.52 | 1.51 | 0.000 | 5.38 / 4.84 | 1.26 | 0.062 | 1.41 | 1.59 / 0.91 | 1.40 / 1.96 | 2.24 / -0.12 | 1.90 / 1.46 | 1.02 / -0.12 |
| clv_hacim20 | yuksek | 99.9 | 2301 | 4.04 / 4.11 | 0.98 | 0.548 | 4.26 / 5.28 | 0.95 | 0.116 | 1.01 | 1.05 / 0.78 | 0.89 / 1.30 | 1.45 / 0.33 | 1.77 / 1.48 | 0.94 / 0.22 |
| obv_egim60 | yuksek | 99.8 | 2301 | 5.48 / 3.75 | 1.46 | 0.000 | 5.82 / 4.90 | 0.80 | 0.133 | 1.41 | 1.61 / 0.39 | 1.28 / 1.62 | 2.42 / 0.08 | 1.78 / 1.47 | 1.07 / -1.25 |
| fh_uyum | fiyat_asagi_hacim_azalan | 99.0 | 1822 | 5.21 / 3.89 | 1.34 | 0.040 | 5.49 / 4.92 | 0.76 | 0.237 | 1.31 | 1.45 / 0.94 | 1.15 / 0.41 | 0.62 / 0.64 | 2.19 / 1.50 | 1.04 / -0.59 |
| v20_250 | dusuk | 94.7 | 2193 | 4.88 / 3.73 | 1.31 | 0.002 | 5.34 / 4.82 | 0.64 | 0.189 | 1.30 | 1.29 / -0.10 | 1.34 / 2.05 | 1.11 / 0.45 | 1.07 / 1.50 | 1.17 / -0.74 |
| maxv_oran60 | dusuk | 99.8 | 2301 | 2.09 / 4.59 | 0.45 | 1.000 | 2.65 / 5.69 | 0.53 | 0.242 | 0.75 | 0.45 / 0.63 | 0.46 / 0.32 | 0.20 / 0.64 | 2.00 / 1.43 | 0.51 / -0.00 |
| v5_60 | yuksek | 99.8 | 2301 | 5.08 / 3.85 | 1.32 | 0.015 | 5.74 / 4.92 | 0.42 | 0.286 | 1.11 | 1.38 / 1.37 | 1.24 / -1.47 | 2.80 / -0.01 | 1.54 / 1.54 | 1.27 / 0.32 |
| vsin_60 | yuksek | 99.8 | 2301 | 6.13 / 3.59 | 1.71 | 0.000 | 6.78 / 4.66 | 0.42 | 0.333 | 1.35 | 1.73 / 0.06 | 1.68 / 1.14 | 2.71 / 0.01 | 1.66 / 1.52 | 1.49 / 0.38 |
| dv20_250 | yuksek | 94.7 | 2193 | 6.11 / 3.42 | 1.79 | 0.000 | 6.75 / 4.47 | 0.41 | 0.348 | 1.25 | 1.80 / 0.77 | 1.78 / -0.26 | 2.71 / 0.05 | 0.89 / 1.51 | 1.46 / 0.45 |
| v5_250 | dusuk | 95.2 | 2201 | 5.09 / 3.66 | 1.39 | 0.003 | 5.95 / 4.68 | 0.15 | 0.431 | 1.31 | 1.22 / -1.28 | 1.61 / 2.87 | 1.17 / 0.42 | 0.82 / 1.50 | 1.28 / -0.34 |
| patl20 | yuksek | 99.2 | 1993 | 7.83 / 3.33 | 2.35 | 0.000 | 8.63 / 4.25 | 0.12 | 0.457 | 1.48 | 2.54 / -0.10 | 2.12 / 0.55 | 4.00 / -0.09 | 1.48 / 1.57 | 1.81 / -0.29 |
| yd_oran20 | yuksek | 99.9 | 2301 | 4.91 / 3.90 | 1.26 | 0.018 | 5.82 / 4.89 | 0.08 | 0.457 | 1.15 | 1.38 / -0.28 | 1.11 / 0.81 | 1.79 / 0.24 | 1.76 / 1.48 | 1.23 / -0.22 |
| v20_60 | yuksek | 99.1 | 2286 | 6.52 / 3.51 | 1.86 | 0.000 | 7.48 / 4.39 | -0.08 | 0.534 | 1.35 | 2.03 / -0.02 | 1.65 / -0.20 | 2.10 / 0.27 | 1.22 / 1.67 | 1.40 / -0.38 |
| maxv_oran60 | yuksek | 99.8 | 2301 | 7.74 / 3.19 | 2.43 | 0.000 | 8.95 / 4.12 | -0.28 | 0.603 | 1.41 | 2.37 / -1.08 | 2.50 / 1.30 | 2.43 / 0.08 | 0.00 / 1.83 | 1.98 / -1.85 |
| bil_hacim | yuksek | 84.7 | 1955 | 3.94 / 3.87 | 1.02 | 0.460 | 5.06 / 4.69 | -0.31 | 0.626 | 0.95 | 1.07 / -1.25 | 0.94 / 1.57 | 0.63 / 0.64 | 1.94 / 1.86 | 1.04 / 0.48 |
| maxv_getiri60 | dusuk | 99.8 | 2299 | 4.78 / 3.91 | 1.22 | 0.044 | 6.05 / 4.85 | -0.33 | 0.650 | 0.90 | 1.33 / 0.31 | 1.08 / -1.60 | -0.51 / 0.81 | 1.15 / 1.67 | 1.72 / 0.98 |
| maxv_getiri60 | yuksek | 99.8 | 2299 | 7.53 / 3.23 | 2.33 | 0.000 | 8.87 / 4.14 | -0.44 | 0.644 | 1.27 | 2.53 / -0.59 | 2.08 / -0.13 | 3.60 / -0.21 | 0.41 / 1.77 | 2.05 / -0.11 |
| kuruma10 | dusuk | 99.8 | 2301 | 4.48 / 4.00 | 1.12 | 0.144 | 5.82 / 4.90 | -0.45 | 0.747 | 1.10 | 1.08 / -0.75 | 1.17 / 0.16 | 0.17 / 0.64 | 1.57 / 1.54 | 1.03 / -0.16 |
| fh_uyum | fiyat_asagi_hacim_artan | 99.0 | 1485 | 3.91 / 4.13 | 0.95 | 0.609 | 5.25 / 4.98 | -0.50 | 0.680 | 0.97 | 0.93 / -0.57 | 0.93 / -0.40 | -0.36 / 0.79 | 2.22 / 1.51 | 1.10 / 0.05 |
| v20_60 | dusuk | 99.1 | 2286 | 4.99 / 3.89 | 1.28 | 0.011 | 6.34 / 4.68 | -0.57 | 0.759 | 1.11 | 1.18 / -0.92 | 1.42 / 0.13 | 0.32 / 0.71 | 0.79 / 1.71 | 1.25 / -1.52 |
| patl20_dus | yuksek | 99.2 | 2160 | 6.25 / 3.61 | 1.73 | 0.000 | 7.64 / 4.40 | -0.60 | 0.737 | 1.22 | 1.86 / -0.46 | 1.50 / -0.88 | 2.97 / 0.07 | 1.08 / 1.71 | 1.52 / -0.94 |
| patl20_yuk | yuksek | 99.2 | 2119 | 7.36 / 3.37 | 2.18 | 0.000 | 8.78 / 4.16 | -0.63 | 0.698 | 1.41 | 2.18 / -1.25 | 2.18 / 0.58 | 3.85 / -0.11 | 1.49 / 1.56 | 2.07 / -0.23 |
| patl60_dus | yuksek | 98.6 | 2133 | 7.31 / 3.36 | 2.18 | 0.000 | 8.77 / 4.14 | -0.68 | 0.738 | 1.31 | 1.98 / -0.98 | 2.41 / -0.10 | 1.77 / 0.41 | 0.39 / 1.85 | 1.91 / -1.28 |
| v5_250 | yuksek | 95.2 | 2201 | 5.50 / 3.56 | 1.54 | 0.000 | 7.04 / 4.40 | -0.70 | 0.766 | 1.10 | 1.55 / -0.33 | 1.53 / -1.42 | 2.84 / 0.00 | 0.80 / 1.51 | 1.53 / 0.06 |
| dv20_250 | dusuk | 94.7 | 2193 | 5.88 / 3.47 | 1.69 | 0.000 | 7.48 / 4.29 | -0.78 | 0.770 | 1.31 | 1.53 / -1.84 | 1.91 / 1.23 | 0.80 / 0.53 | 0.41 / 1.57 | 1.94 / -0.85 |
| patl60_yuk | yuksek | 98.6 | 2092 | 8.27 / 3.16 | 2.61 | 0.000 | 9.85 / 3.92 | -0.82 | 0.735 | 1.46 | 2.44 / -1.34 | 2.85 / 0.20 | 3.05 / 0.13 | 0.44 / 1.80 | 2.52 / -0.72 |
| patl60 | yuksek | 98.6 | 2232 | 8.20 / 3.10 | 2.64 | 0.000 | 9.81 / 3.84 | -0.88 | 0.770 | 1.43 | 2.54 / -1.43 | 2.80 / 0.24 | 3.30 / 0.02 | 0.82 / 1.76 | 2.43 / -1.04 |
| v20_250 | yuksek | 94.7 | 2193 | 6.29 / 3.37 | 1.87 | 0.000 | 7.98 / 4.16 | -0.90 | 0.794 | 1.20 | 1.87 / -0.97 | 1.86 / -0.76 | 1.96 / 0.24 | 0.61 / 1.59 | 1.76 / -0.06 |
| v5_60 | dusuk | 99.8 | 2301 | 5.43 / 3.76 | 1.44 | 0.000 | 7.30 / 4.53 | -1.10 | 0.919 | 1.15 | 1.20 / -2.39 | 1.80 / 1.46 | 0.11 / 0.66 | 0.95 / 1.61 | 1.42 / -0.76 |
| vsin_60 | dusuk | 99.8 | 2301 | 4.26 / 4.05 | 1.05 | 0.360 | 6.21 / 4.80 | -1.21 | 0.956 | 1.02 | 1.01 / -1.16 | 1.11 / -1.30 | -0.79 / 0.88 | 0.45 / 1.79 | 1.07 / -0.92 |
| fh_uyum | fiyat_yukari_hacim_azalan | 99.0 | 4442 | 2.70 / 4.99 | 0.54 | 1.000 | 4.43 / 5.38 | -1.35 | 0.978 | 0.58 | 0.50 / -1.04 | 0.64 / -1.97 | -0.35 / 1.27 | 0.94 / 2.00 | 0.88 / 0.55 |
| hacim_oyn60 | yuksek | 99.8 | 2301 | 7.69 / 3.20 | 2.41 | 0.000 | 10.26 / 3.79 | -1.97 | 0.953 | 1.29 | 2.19 / -2.46 | 2.72 / -0.98 | 2.61 / 0.04 | 0.25 / 1.77 | 2.82 / -0.98 |

Kapı önbakışı (BH öncesi; S1 sayılmadı): S2 (NET > 0, p <= 0,05): yd_oran60 yüksek, clv_hacim60 yüksek, hacim_oyn60 düşük. S2 + S3 + S4 + KAT p < 0,001 birlikte yalnız yd_oran60 yüksek. clv_hacim60'ta KAT 1,06 (p 0,28), K2 KAT 0,89. hacim_oyn60 düşük: KAT 0,35; NET artısı BKy'nin düşmesinden (5,96 -> 1,56).

## Üç liste
1. NET'e göre en güçlü 5: clv_hacim60 yüksek (+1,67; p 0,011), yd_oran60 yüksek (+1,40; p 0,032), hacim_oyn60 düşük (+1,34; p 0,050; KAT 0,35), fh_uyum = fiyat_yukari_hacim_artan (+1,26; p 0,062), clv_hacim20 yüksek (+0,95; p 0,116).
2. İki kuyruğu birden büyütenler (KAT > 1, NET <= 0; 18 test): patl60 / patl60_yuk / patl60_dus / patl20_yuk / patl20_dus (KAT 1,7-2,6), maxv_oran60 yüksek (2,43), maxv_getiri60 yüksek (2,33) ve düşük (1,22), hacim_oyn60 yüksek (2,41), v20_250 yüksek (1,87), v20_60 yüksek (1,86) ve düşük (1,28), v5_250 yüksek (1,54), v5_60 düşük (1,44), dv20_250 düşük (1,69), vsin_60 düşük (1,05), kuruma10 düşük (1,12), bil_hacim (1,02). Patlama sayıları, maxv_oran60 ve hacim_oyn60 sg60 ile Spearman 0,24-0,46.
3. Hiçbir şey göstermeyenler (p_KAT ve p_NET 0,05-0,95 arası): clv_hacim20 yüksek, bil_hacim yüksek, kuruma10 düşük, fh_uyum = fiyat_asagi_hacim_artan.

## Ek bilgi (test sayılmaz)
- sg60 ile Spearman (rüzgâr olayları): hacim_oyn60 0,46; patl60 0,42; patl60_yuk 0,40; maxv_oran60 0,35; patl60_dus 0,31; v20_250 0,20; clv_hacim60 -0,17; yd_oran60 -0,08; obv_egim60 -0,08; öteki |r| <= 0,14.
- |Spearman| > 0,7 çiftler (birleştirmede teke inecek): yd_oran60-obv_egim60 0,90; patl60-patl60_yuk 0,83; patl20-patl20_yuk 0,81; v20_250-dv20_250 0,78; maxv_oran60-hacim_oyn60 0,78; patl60-patl60_dus 0,78; v5_60-v5_250 0,77; v5_60-kuruma10 0,76; patl60-maxv_oran60 0,76; patl60-hacim_oyn60 0,76; patl20-patl20_dus 0,75; v5_250-v20_250 0,72.
- Özellik denetimi (sonuca bakmadan): dolu pay rüzgâr K1 / K2 ve kontrol K1 / K2 hepsinde >= %93 (v*_250, dv20_250: K1 %93-95; bil_hacim %85); sonsuz değer 0; sabit sütun yok; patlama sayıları kesikli (p50 0-1, p99 4-19); 3 rastgele olayda (K_RNG_20180720, K_BULL_20241121, R_MDB_20200507) 8 özellik ayrı döngü koduyla yeniden hesaplandı: 24 / 24 eşit (rtol 1e-6); bil_hacim 2 olayda ayrıca elle eşit.

## KONTROL LİSTESİ
- K1: eş / kontrol bk_ortak'tan (eşli fark, kontrol örneklemi); oynaklık mekaniği NET ve OYN-KAT ile; sg60 korelasyonu ek tabloda.
- K2: bk_gelecek_testi 23 / 23 geçti; rolling yalnız geçmiş satırlar; pencere t_i'de biter; 8-K yalnız yayin <= t.
- K3: matris geçersiz barları NaN; V ve C birlikte geçerli değilse bar atlanır; getiri iki ardışık geçerli satırdan; CLV yalnız H > L.
- K4: olaylar bk_ortak (60 gün tekil); tabloda ortanca r60 ve ortalama fark var.
- K5: giriş t+1 açılış (bk_ortak); özellikler t kapanışına kadar.
- K6: hacim hissenin kendi geçmişine oran (birimden bağımsız); C x V yalnız dv20_250'de oran olarak.
- K7: evren yaşayan + nakdi biten; silinen yok; BKy eksik, NET yukarı yanlı (§9).
- K8: UÇ n 1.485-4.442; 35 test; S1 BH bütün ailelerle; keşif tablosu bulgu değildir.
- K9: ön liste ölçümden önce bk_onliste_yaz ile; her test bir kez; eşik / kesim araması yok.
- K10: ham kaynak ayrıştırması yok; 8-K items '2.02' regex ile; 2 olayda elle doğrulandı.
- K11: 3 olay x 8 özellik bağımsız kodla eşit; tablo sayıları F4_sonuc.json'dan (rapor_tablosu).
- K12: yalnız sayı ve betimleme.
- K13: yasak dosyalara dokunulmadı; commit yok; ağ yok; e-posta yok; mühür / tam veri yolu kodda yok.
- K14: UYGULANMAZ.

## HATA
- Kendi kodumda bulunan hata yok (denetim 24 / 24 + 2 eşit; gelecek testi temiz).
- Gözlem (hata olup olmadığı belirsiz): kontrol olay kimliğindeki tarih olayın tarih sütunundan farklı (K_MDT_20190621 -> tarih 2019-06-17); kimlik eşlenen rüzgâr olayından geliyor olabilir. Özellikler tarih / t_i sütununu kullanır, kimliği değil.
- Şablondan sapma: F4_sonuc.json test kayıtlarına rapor için 'tablo' alanı (bk_tablo ruzgar çıktısı) eklendi; şablon alanları aynen var.
- Biçim notu: ikili / kesikli sayımlarda (patl*) çok sayıda sıfır bağı var; 'yüksek' UÇ ay içi sıra >= 0,80 ile sıfır olmayanların bir kısmıdır (UÇ n 1.993-2.232); 'düşük' yön bu yüzden ön listede kullanılmadı.
