# BİRLEŞİK SAYIM — K45 kutu çıkışı (Ç124) x sektör rüzgârı (Ç181c) x K47 T

Koşu: 2026-12-02 19:20:55 UTC · kasa kesiği 2022-12-31 (fiyatlar bu günde kesildi; kapı açık: en geç {'V_ABD.pkl': '2022-12-30', 'V_AVR.pkl': '2022-12-30', 'k34_yahoo.pkl': '2022-12-30'}) · YALNIZ SAYIM: olay sonrası hiçbir getiri / hedef / sınıf hesaplanmadı.

## K45 olay listesi

- Kaynak: k44_eslesme.csv (fon_izi_k45 girdisi ES), pencere 20. Bütün dönem (2015-2026): {'ABD': 317, 'AVR': 117} (k45_ozet.csv: ABD 317, AVR 117 — aynı).
- Süzülen: {'2015': 29, 'kesik_sonrasi': 102, 'pencere_tasar': 2, 'seri_yok': 0, 'giris_yok': 0} (2015 = giriş 2016 öncesi; pencere_tasar = 20 bar 2022-12-30'u aşan).
- Giriş kuralı (gun'den sonraki ilk birleşik takvim günü) kesik veride 301 / 301 olayda tutuyor.
- 2016-2022 payı: ABD 220 / 317 = %69, AVR 81 / 117 = %69 (Ç124 kaydı: ABD 2016-22 n 240 — 2015 dahil; AVR 92).

## Sayım tablosu

| Pazar | Dönem | K45 n | hisse | ay | en kalabalık ay (pay) | RÜZGÂR VAR | YOK | BİLİNMİYOR | c (rüzgâr ∧ ¬D9) | T VAR | rüzgâr ∧ T |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ABD | 2016-2019 | 111 | 98 | 31 | 2018-12 (14; %13) | 9 | 79 | 23 | 9 | 1 | 0 |
| ABD | 2020-2022 | 109 | 103 | 22 | 2021-12 (18; %17) | 11 | 80 | 18 | 11 | 1 | 0 |
| ABD | 2016-2022 | 220 | 187 | 53 | 2021-12 (18; %8) | 20 | 159 | 41 | 20 | 2 | 0 |
| AVR | 2016-2019 | 28 | 25 | 14 | 2016-01 (4; %14) | — | — | — | — | 2 | — |
| AVR | 2020-2022 | 53 | 43 | 20 | 2022-07 (10; %19) | — | — | — | — | 2 | — |
| AVR | 2016-2022 | 81 | 63 | 34 | 2022-07 (10; %12) | — | — | — | — | 4 | — |

Avrupa: sektör listesi yok (D9_YENIDEN: 'AVRUPA VERİSİ YOK'), rüzgâr bayrağı hesaplanamaz.

## Rüzgâr VAR alt kümesi (ABD 2016-2022)

- n 20, hisse 20, ay 16, en kalabalık ay 2020-04 (pay %15).
- SEKTÖR BİLİNMİYOR nedenleri: {'sepet < 4 üye ya da 60 bar geçmiş yok': 41}

## Ölçülebilirlik (oynaklık eşli rastgele, rüzgâr VAR bağlamı)

- fi_k45_rastgele_oynak tanımıyla (aynı yıl, 20 gün oynaklık yüzdeliği ±0,05, V_ABD) ve ek şart 'eşin karar gününde rüzgâr VAR': olay başına aday (hisse, gün) sayısı min 1602, medyan 4253.5; 10'dan az adayı olan olay 0.
- Mevcut fi_k45_rastgele_oynak rüzgâr şartı TAŞIMAZ (bütün V_ABD'den çeker); rüzgâr bağlamlı eş için fonksiyona aday süzgeci eklemek gerekir (yeni kod; ön kayıtla).

## K47 T

- U1 / T sayıları (kesik veri): {'ABD': {'U1': 4716, 'T': 924, 'T_2016_22': 918}, 'AVR': {'U1': 1798, 'T': 228, 'T_2016_22': 218}}

## Tanım kaynakları

- K45 olayları: FON_IZI.fon_izi_k45 girdisi ES = fon_izi_k44 eşleşmeleri (arastirma_cikti/fon_izi/k44_eslesme.csv), pencere 20; K45 ölçüm fonksiyonları (fi_k45_olc / fi_k45_kutu_cikis / fi_k45_ilk_hedef) ÇAĞRILMADI
- Rüzgâr: D9_YENIDEN.d9_ruzgar_panel + d9_sektor('ABD') (sektor_ABD.csv 'endustri'), D9_PARAM (RUZ_GERI 60, RUZ_ESIK 0,10, RUZ_MIN_UYE 4, RUZ_MUTLAK 0, RUZ_BAYAT 5); evren OC.oc_veri('ABD') kesik veride (V_ABD + k34_yahoo evren_bas'tan, fon / ETF hariç); karar günü = bölge sonu (gun) kapanışı
- c kolu: RÜZGÂR ∧ ¬D9, D9 = D9_YENIDEN.d9_uzun_seri (W 250 / 190 / 125) gun'de
- K47 T: MACD_UYUM.mu_pazar U1 + MACD_UYUM_KASA.mk_zincir T (PFc <= -0,10, MRc >= 0,30); Vd = CETVEL2.c2_veri (panel / R15 kurulmadı); bayrak: T olay günü gun ve önceki 19 geçerli bar içinde
- Eş adayı: FON_IZI.fi_k45_rastgele_oynak ondalık tanımı yeniden yazıldı (fonksiyon çağrılmadı; rüzgâr süzgeci eklemek için)

## Belirsizlikler / HATA

- K2 sınırı: K44 eşleşmesi, sekiz ölçünün 2015-2026 HAVUZ yüzdeliğine göre (fon_izi_k44); havuz 2022 sonrası pencereleri de içerir, yani 2016-22 olay listesi gelecekteki dağılımı bilerek kurulmuş. Kesik veride yeniden eşleşme yapılmadı, çünkü fi_k44_havuz -> fi_k23_parmak her pencerede sonrası yon20 / yon60 hesaplar (kasa kuralı: sonrası hesaplanmaz). Olay listesi Ç124'ün ölçtüğü listedir (tanım AYNEN), ama 'yalnız o güne kadarki bilgi' ile birebir yeniden kurulmuş değildir.
- Sektör listesi bugünkü (D9_YENIDEN'deki K2 sınırı aynen).
- Rüzgâr evreni (OC.oc_veri: V_ABD + k34) ile K45 evreni (V_ABD) farklı; K45 olayı fon / ETF ise rüzgâr evreninde yoktur -> BİLİNMİYOR.
- Rüzgâr bayrağı gun (bölge sonu) kapanışında; görevdeki 'giriş günü' ifadesi giriş açılışı öncesi bilgi diye yorumlandı (giriş kapanışı kullanılsaydı bir günlük geleceğe bakma olurdu).
- AVR: K44 AVR pencere 20 band 0,125; AVR rüzgâr yok.
- Rüzgâr evreni kesik veride kuruldu: OC min_bar (80) süzgeci 2022 sonu kesikli seride uygulandı; D9_YENIDEN koşusu tam seride uyguladı (2016-22 içinde küçük evren farkı olabilir; piyasa medyanı ve sepet buna duyarlı).
- SEKTÖR BİLİNMİYOR olaylarının hepsinin sektörü listede var; ruz NaN çünkü alt sektörde (endustri) hisse hariç 4'ten az taze üye (Conglomerates, Mortgage Finance, Coking Coal ... gibi küçük sektörler).
