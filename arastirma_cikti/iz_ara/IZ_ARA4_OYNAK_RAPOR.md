# İZ ARA 4 — OYNAK HAVUZ: SINAMA RAPORU (2. aşama; karar günleri 2021-01 .. 2025-08)

SINIR: yalnız ABD; yalnız bugün yaşayan hisseler (batanlar yok: yarıya inme payı eksik ölçülür, batmayı artıran bayrak olduğundan iyi görünür); SIC bugünkü değer; keşifte 51 bayrak sınandı, 3'ü seçildi.

Ön kayıt 97d7ba7; mühür (dondurulmuş seçim) {'commit': 'e03876168363633200641c7e17535230cbac0fb0', 'zaman': '2026-12-09T05:38:51+00:00'}; kod sha256 aa0f9e214071 (mühürdeki 0c005b894b7e; değişiklik gerekçesi: DUZELTME S1, S6, S7 (KONTROL): 2. asama dort komut; bozuk tarihli XBRL satiri atilir; birikimli farkta butun ciftler; tanim/esik/secim degismedi); sınama plasebosu 2026-12-09T06:08:38Z; sınama 2026-12-09T06:08:48Z.

## HAVUZ

Sınama: 46006 ölçülen satır, 2463 şirket, 56 ay, 336 hücre. Sayım: havuz 46307, giriş geçersiz 12, pencere yok 18, ileri x3 271, ölçülen 46006.

## KARAR (ön kayıt bölüm 4; tek birincil sınama: skor)

| grup | NET (puan) | geniş %95 | küme | yıllar 2021..2025 (NET puan) | aynı işaret | P(K250) | P(Z250) | r250 ortanca | KARAR |
|---|---|---|---|---|---|---|---|---|---|
| UST | 6,4 | [2,6; 11,1] | ceyrek | 2021: 17,6, 2022: 4,6, 2023: 3,6, 2024: 1,7, 2025: 0,1 | 5 / 5 | 8,5 | 13,8 | -7,1 | **ÖLÇÜLEMEDİ (CETVEL KUSURLU): sınama plasebosu temiz değil** |
| ALT | -25,0 | [-30,3; -19,3] | sirket | 2021: -17,5, 2022: -15,5, 2023: -30,3, 2024: -27,0, 2025: -35,1 | 5 / 5 | 7,0 | 49,7 | -49,4 | **ÖLÇÜLEMEDİ (CETVEL KUSURLU): sınama plasebosu temiz değil** |

ÖN KAYITLI KURAL GEREĞİ KARAR: ÖLÇÜLEMEDİ (CETVEL KUSURLU). Sınama plasebosunun (b) kolunda bir yapı (t_gelirsiz, yaygınlık %3,3, şirkete yapışık) ortalama NET'i -0,51 puan çıktı (eşik 0,3 puan); dışlama payı %5,0 (eşik %10). Öteki 11 plasebo hücresi temiz. KONTROL S3 bu durumda karar satırının ÖLÇÜLEMEDİ okunmasını önceden yazmıştı.

Plasebo kusuru olmasaydı tablo şunu verirdi (BİLGİ, karar değil): ÜST 'FARK VAR, KULLANILABİLİR DEĞİL' (aralık 0'ın üstünde, 5 / 5 yıl aynı işaret, ama ÜST'te P(K250) 8,5 < P(Z250) 13,8 ve r250 ortancası -%7,1); ALT 'KAÇINMA ADAYI' (üst uç -19,3 < 0, 5 / 5 yıl). Plasebo yanlılığı (0,5 puan) ÜST NET'inin (6,4) ve ALT NET'inin (-25,0) çok altında; kararın nasıl okunacağı ana modelindir.

Karar satırı şartları: UST: {'alt_uc_sifirdan_buyuk': True, 'yil_4_5': True, 'PK_buyuk_PZ_ve_ortanca_arti': False}; ALT: {'ust_uc_sifirdan_kucuk': True, 'yil_4_5': True, 'PK_buyuk_PZ_ve_ortanca_arti': None}.

Aynı hücrede eşe göre (hücre ağırlıklı): UST P(K) 8,5 / eş 8,2, P(Z) 13,8 / eş 20,0; ALT P(K) 7,0 / eş 12,0, P(Z) 49,7 / eş 29,8.

## SEÇİLEN ÜÇ BAYRAK (ayrı ayrı)

| bayrak | yön | keşif NET | sınama NET | geniş %95 | aynı işaret (5 yıl) | P(K) F / değil | P(Z) F / değil | yaygınlık % | KARAR |
|---|---|---|---|---|---|---|---|---|---|
| t_pd_alt50 | - | -26,7 | -36,6 | [-46,0; -27,3] | 5 | 3,7 / 12,3 | 62,1 / 34,0 | 4,0 | **DOĞRULANDI** |
| b_tb | - | -17,5 | -20,7 | [-26,7; -14,2] | 5 | 7,7 / 11,7 | 45,9 / 29,2 | 6,1 | **DOĞRULANDI** |
| g_tepe | + | 7,6 | 6,5 | [2,6; 11,4] | 4 | 8,5 / 8,2 | 14,3 / 20,5 | 12,5 | **DOĞRULANDI** |

## OLASILIK TABLOSU (sınama; skor grubuna ve skor değerine göre)

Skor dağılımı {'-2.0': 802, '-1.0': 2464, '0.0': 37238, '1.0': 5502}; ÜST payı 12,0, ALT payı 7,1.

| grup | n | P(K250) | P(Z250) | +%100 dokunma | -%50 dokunma | r250 ortanca | r250 ortalama | P(K60) | P(Z60) | r60 ortanca |
|---|---|---|---|---|---|---|---|---|---|---|
| UST | 5502 | 8,5 | 13,8 | 16,6 | 23,9 | -7,1 | 11,3 | 5,6 | 9,1 | -1,6 |
| ORTA | 37238 | 9,6 | 19,4 | 19,5 | 32,9 | -8,4 | 11,5 | 7,7 | 12,6 | -3,4 |
| ALT | 3266 | 7,0 | 49,7 | 23,7 | 62,8 | -49,4 | -19,3 | 9,5 | 29,5 | -16,4 |
| HAVUZ | 46006 | 9,3 | 20,9 | 19,5 | 34,0 | -10,5 | 9,3 | 7,5 | 13,4 | -3,9 |
| skor -2.0 | 802 | 2,4 | 67,7 | 22,4 | 79,8 | -69,2 | -53,1 | 8,7 | 43,4 | -28,7 |
| skor -1.0 | 2464 | 8,5 | 43,9 | 24,1 | 57,2 | -41,9 | -8,3 | 9,7 | 25,0 | -13,7 |
| skor 0.0 | 37238 | 9,6 | 19,4 | 19,5 | 32,9 | -8,4 | 11,5 | 7,7 | 12,6 | -3,4 |
| skor 1.0 | 5502 | 8,5 | 13,8 | 16,6 | 23,9 | -7,1 | 11,3 | 5,6 | 9,1 | -1,6 |

## DÜZ DİLLE (mutlak sayılar; sınama)

- ÜST grupta (5502 satır) 100 hisseden yaklaşık 8 tanesi bir yılda ikiye katladı, 14 tanesi yarıya indi; bir yıllık getiri ortancası %-7,1.
- ALT grupta (3266 satır) 100 hisseden yaklaşık 7 tanesi bir yılda ikiye katladı, 50 tanesi yarıya indi; bir yıllık getiri ortancası %-49,4.
- ORTA grupta (37238 satır) 100 hisseden yaklaşık 10 tanesi bir yılda ikiye katladı, 19 tanesi yarıya indi; bir yıllık getiri ortancası %-8,4.
- Havuzda (46006 satır) 100 hisseden yaklaşık 9 tanesi bir yılda ikiye katladı, 21 tanesi yarıya indi; bir yıllık getiri ortancası %-10,5.

## TABAN PAYLAR (sınama)

| grup | n | P(K250) | P(Z250) | r250 ortanca | +%100 dokunma | -%50 dokunma | P(K60) | P(Z60) |
|---|---|---|---|---|---|---|---|---|
| hepsi | 46006 | 9,3 | 20,9 | -10,5 | 19,5 | 34,0 | 7,5 | 13,4 |
| sg_dilim_0 | 19874 | 6,9 | 13,0 | -3,3 | 13,1 | 22,7 | 4,4 | 7,6 |
| sg_dilim_1 | 17434 | 10,6 | 22,2 | -12,9 | 21,6 | 37,0 | 8,6 | 14,4 |
| sg_dilim_2 | 8698 | 12,0 | 36,2 | -29,1 | 29,7 | 53,7 | 12,6 | 24,7 |
| yil_2021 | 8651 | 3,8 | 40,3 | -38,7 | 11,7 | 49,5 | 4,5 | 14,0 |
| yil_2022 | 11216 | 4,7 | 17,2 | -9,9 | 11,0 | 30,9 | 3,9 | 15,2 |
| yil_2023 | 8273 | 10,6 | 15,2 | -2,3 | 20,8 | 30,2 | 8,9 | 13,9 |
| yil_2024 | 9160 | 11,1 | 19,2 | -9,9 | 22,4 | 36,9 | 8,2 | 15,2 |
| yil_2025 | 8706 | 17,5 | 13,4 | 12,2 | 33,7 | 23,0 | 13,2 | 8,1 |

## PORTFÖY (bilgi; her ay gruptan rastgele 2 hisse, 1.000 portföy; getiri = seçilenlerin bir yıllık getirisi ortalaması)

| grup | ortanca | %5 | %95 | eksi biten portföy payı | dolu ay |
|---|---|---|---|---|---|
| UST | 10,2 | -0,9 | 23,1 | 6,6 | 56 |
| ALT | -18,7 | -32,7 | 8,2 | 89,9 | 56 |
| HAVUZ | 6,2 | -6,1 | 25,7 | 20,9 | 56 |

## AMBARGO YILI 2020 (bilgi; ne keşifte ne sınamada)

| grup | n | P(K250) | P(Z250) | r250 ortanca |
|---|---|---|---|---|
| HAVUZ | 13068 | 27,5 | 2,8 | 55,4 |
| UST | 1805 | 15,0 | 4,0 | 30,8 |
| ORTA | 10559 | 29,4 | 2,1 | 60,8 |
| ALT | 704 | 31,7 | 10,5 | 32,0 |

## PLASEBO (sınama satırlarında; gerçek tablodan önce)

Temiz: False (a True, b False); zaman 2026-12-09T06:08:38Z.

| yapı / tür | yaygınlık % | ortalama NET puan | dışlama payı % | temiz |
|---|---|---|---|---|
| t_gelirsiz / a | 3,3 | -0,26 | 3,5 | True |
| t_gelirsiz / b | 3,3 | -0,51 | 5,0 | False |
| b_gb / a | 8,3 | 0,05 | 2,5 | True |
| b_gb / b | 8,3 | -0,10 | 5,5 | True |
| g_dipte / a | 15,6 | 0,04 | 4,0 | True |
| g_dipte / b | 15,6 | -0,05 | 4,0 | True |
| b_raf / a | 24,6 | -0,03 | 4,5 | True |
| b_raf / b | 24,6 | -0,05 | 4,5 | True |
| t_fk_arti / a | 40,5 | -0,03 | 4,5 | True |
| t_fk_arti / b | 40,5 | 0,04 | 5,5 | True |
| t_nakit_akisi_arti / a | 54,9 | -0,03 | 3,5 | True |
| t_nakit_akisi_arti / b | 54,9 | 0,12 | 3,0 | True |

## KESME TESTİ (tam panel, 3 kesim)

- 2021-09-30: karşılaştırılan satır 19469 / 19469, fark 0
- 2023-03-31: karşılaştırılan satır 34681 / 34681, fark 0
- 2024-11-29: karşılaştırılan satır 48883 / 48883, fark 0

Geçti: True.

## 51 BAYRAĞIN SINAMA NET'i (BİLGİ; seçim yapılmaz)

| bayrak | keşif NET | sınama NET | geniş %95 | aynı işaret (5 yıl) | BH (bilgi) | keşifle aynı yön |
|---|---|---|---|---|---|---|
| g_dusus50 | -3,6 | -7,3 | [-11,9; -3,1] | 4 | EVET | EVET |
| g_dusus30 | -4,3 | -9,6 | [-13,6; -5,5] | 5 | EVET | EVET |
| g_tepe | 7,6 | 6,5 | [2,6; 11,4] | 4 | EVET | EVET |
| g_dipte | -1,6 | -3,0 | [-5,4; -0,7] | 4 | EVET | EVET |
| g_toparlandi | 1,2 | 3,7 | [-0,9; 7,5] | 4 | EVET | EVET |
| g_sma200_ustu | 3,2 | 6,3 | [1,7; 10,9] | 4 | EVET | EVET |
| g_altin | 4,0 | 7,3 | [2,2; 11,9] | 4 | EVET | EVET |
| g_mom60_ust | 2,8 | 2,5 | [-0,8; 6,1] | 4 | - | EVET |
| g_mom60_alt | 0,1 | -4,7 | [-8,0; -2,1] | 5 | EVET | hayır |
| g_mom250_ust | 2,5 | 2,3 | [-1,7; 5,8] | 3 | - | EVET |
| g_mom250_alt | -3,2 | -5,5 | [-8,2; -2,7] | 5 | EVET | EVET |
| g_yeni_dip20 | -0,5 | -4,2 | [-7,3; -1,3] | 4 | EVET | EVET |
| g_cokus60 | 0,4 | -6,0 | [-10,9; -1,8] | 4 | EVET | hayır |
| g_hacim_artis | -1,0 | -5,0 | [-9,2; -0,5] | 3 | EVET | EVET |
| g_hacim_kuruma | 1,0 | -8,4 | [-13,7; -2,2] | 2 | EVET | hayır |
| g_oyn6 | - | - | - | - | - | hücre içi sabit (sg60 dilimi); NET hesaplanamaz |
| g_col | -2,6 | -3,3 | [-7,8; 0,7] | 2 | - | EVET |
| g_fiyat_alt1 | -13,6 | -12,6 | [-21,0; -4,3] | 4 | EVET | EVET |
| g_fiyat_ust5 | 1,4 | 5,7 | [1,5; 10,4] | 4 | EVET | EVET |
| b_tb | -17,5 | -20,7 | [-26,7; -14,2] | 5 | EVET | EVET |
| b_gb | -4,6 | -13,0 | [-17,2; -8,6] | 5 | EVET | EVET |
| b_raf | -3,7 | -10,0 | [-14,0; -6,1] | 5 | EVET | EVET |
| b_s3 | -4,4 | -13,3 | [-16,5; -10,2] | 5 | EVET | EVET |
| b_13d | -3,1 | -5,2 | [-8,5; -1,9] | 5 | EVET | EVET |
| b_301 | -3,6 | -15,3 | [-20,4; -10,3] | 5 | EVET | EVET |
| t_veri_yok | -3,2 | -1,9 | [-8,7; 5,2] | 3 | - | EVET |
| t_gelirsiz | -12,1 | -13,6 | [-23,1; -5,4] | 3 | EVET | EVET |
| t_gelir10 | 5,3 | 11,6 | [5,3; 19,4] | 5 | EVET | EVET |
| t_gelir100 | 6,2 | 11,2 | [5,5; 17,5] | 4 | EVET | EVET |
| t_buyume30 | 1,7 | -3,3 | [-7,0; -0,1] | 3 | EVET | hayır |
| t_kuculme | 2,0 | 0,6 | [-3,5; 5,1] | 2 | - | EVET |
| t_fk_arti | 0,2 | 8,3 | [5,2; 12,1] | 5 | EVET | EVET |
| t_fk_ttm_arti | -0,5 | 6,9 | [4,5; 9,7] | 5 | EVET | hayır |
| t_nakit_akisi_arti | -1,7 | 10,6 | [6,4; 16,3] | 5 | EVET | hayır |
| t_pist_dar | 5,1 | -15,8 | [-20,4; -11,3] | 5 | EVET | hayır |
| t_pist_genis | -2,7 | 9,4 | [5,4; 14,1] | 5 | EVET | hayır |
| t_seyrelme20 | -3,6 | -20,3 | [-24,7; -15,7] | 5 | EVET | EVET |
| t_seyrelme_yok | 0,1 | 8,9 | [5,6; 13,6] | 5 | EVET | EVET |
| t_ozkaynak_eksi | 5,9 | -2,5 | [-7,2; 1,9] | 3 | - | hayır |
| t_brut_marj40 | 2,8 | -3,6 | [-8,2; 0,6] | 2 | - | hayır |
| t_borc80 | 3,3 | 3,0 | [0,0; 6,3] | 4 | EVET | EVET |
| t_pd_alt50 | -26,7 | -36,6 | [-46,0; -27,3] | 5 | EVET | EVET |
| t_pd_300_2000 | 2,4 | 1,7 | [-0,8; 4,1] | 4 | - | EVET |
| t_pd_ust2000 | 1,0 | 3,7 | [0,7; 6,8] | 5 | EVET | EVET |
| t_net_nakit | 0,3 | -8,7 | [-14,3; -3,7] | 4 | EVET | hayır |
| t_ps_alt | 0,4 | 5,3 | [0,9; 10,6] | 3 | EVET | EVET |
| t_ps_ust | -4,5 | -12,0 | [-20,4; -3,4] | 3 | EVET | EVET |
| t_biyotek | 0,6 | -6,6 | [-12,9; -0,5] | 3 | EVET | hayır |
| t_maden_enerji | -13,3 | 23,4 | [11,6; 36,2] | 4 | EVET | hayır |
| t_yazilim | 9,9 | -5,0 | [-12,4; 1,6] | 3 | - | hayır |
| t_finans | 0,8 | 2,0 | [-5,5; 9,0] | 2 | - | EVET |

## BAĞIMSIZ YENİDEN ÜRETİM (K11)

- UST_b: kod NET 6,389, bağımsız 6,389, fark 1.39e-17
- ALT_b: kod NET -24,976, bağımsız -24,976, fark 0.00e+00

## KONTROL LİSTESİ

IZ_ARA4_OYNAK_KONTROL.md K1-K14 (kapı geçti; 2. aşama ekleri S1-S5). K2: fiyat 2026-08-31 kesik, XBRL / SEC / ÇÖL_H bilgi <= 2025-08-31 ve satırda <= karar günü; kesme 3 / 3 fark 0. K9: seçim ve eşikler mühürlü dosyadan; tanım değişmedi. K11: ÜST / ALT NET bağımsız groupby yoluyla yeniden üretildi. K7: SINIR yukarıda.

## HATA

- DÜZELTME S7 (geleceğe bakma; 2. aşama kesme testi yakaladı, sınama sonucu görülmeden düzeltildi): çeyrek türetmede 'aynı start'tan birikimli fark' yalnız ardışık olgu çiftlerinden yapılıyordu; sonradan dosyalanan arada kalan bir olgu (ASTC hatalı uçlu olgu; ICHR çift uçlu olgular) karar gününde bilinen çifti bozuyordu (kesimlerde 4, 19, 2 fark; ttm_ocf, t_nakit_akisi_arti, t_pist_*). Düzeltme: bütün çiftler. Seçilen üç bayrak ve skor bu türetmeyi kullanmıyor. 1. aşama özelliklerinde düzeltilmiş kodla 17.209 satırda fark 0 (keşif etkilenmedi). Düzeltmeden sonra kesme 3 / 3 fark 0.
- DÜZELTME S6 (çökme): 2. aşama XBRL önbelleğinde 1 olgunun tarihi bozuk ('202-02-01'); okuma çöktü; bozuk tarihli satır atıldı. 1. aşama önbelleği değişmedi (956.182 satır).
- DÜZELTME S1 (yöntem; ana modelin 2. aşama iş tanımı): mühürlü kodda sınama tek adımdı; plasebo, kesme ve ek çıktılar için dört komuta bölündü; kod sha'sı mühürdekinden farklı (gerekçeli koşu).
- PLASEBO KUSURU: sınama plasebosu (b) t_gelirsiz yapısında -0,51 puan yanlı (eşik 0,3); ön kayıtlı kural gereği karar ÖLÇÜLEMEDİ. Keşif plasebosunda aynı yöntem temizdi. Düşük yaygınlıklı, şirkete yapışık rastgele bayrakta az sayıda şirket seçildiği için ortalama çarpık olabilir; neden ölçülmedi.
- BİLGİ (hata değil): keşifte seçilmeyen birçok bayrak sınamada da aynı yönde ve aralığı 0'ı dışlıyor (seyrelme, raf / S-3 / 8-K 3.01 / geç bildirim, gelirli şirket, kârlı faaliyet); keşifte işareti ters dönenler de var (t_maden_enerji -13,3 -> +23,4; t_yazilim +9,9 -> -5,0; t_pist_dar +5,1 -> -15,8). Bu tablo seçim değildir.
