# F3 — BÜYÜKLÜK, LİKİDİTE, FİYAT (BK keşif; 3 Aralık 2026)

Kod: aile/F3_buyukluk.py (komutlar onliste / gelecek / denetim / degerlendir). Ön liste: onliste/F3_onliste.json (19 özellik, sha e48d7b53f27c).
Özellik sütunları: /root/.kasa/ham/bk/ozellik/F3.pkl. Denetim: aile/F3_denetim.json. Sonuç: aile/F3_sonuc.json. Gelecek testi: aile/F3_gelecek.json.
Keşif tablosu sonuç değildir; aşağıda yalnız sayı ve betimleme var.

## Özet
- Ön liste 19 özellik. 8'i ön kararla DEĞERLENDİRİLMEDİ (düzeltilmiş fiyat düzeyine dayanıyor; HATA 1): fiyat_duzey, fiyat_lt5, fiyat_lt10, piyasa_degeri, pd_lt250m, pd_lt2b, devir_hizi_60, evren_sira_piyasa_degeri.
- Gelecek testi: 19 / 19 geçti (3 kesik). Değerlendirilen 11 özellik, 21 test (10 'iki' yön x 2 + pay_lt20m 1), her biri bir kez (degerlendirme.jsonl'de 21 F3 satırı).
- Genel görünüm: likidite / küçüklük / gençlik uçları P(BK)'yi 1,6-4,6 kat artırıyor, P(BKy)'yi de aynı ölçüde; NET hepsinde -0,032 .. +0,013. Kontrol örnekleminde de KAT benzer (rüzgâra özgü değil).

## Tablo (rüzgâr olayları, birleşik K1 + K2; NET'e göre sıralı; S sütunu: S1 BH öncesi, S2, S3, S4)
| özellik | yön | dolu % | UÇ n | P(BK) UÇ / dışı % | KAT | p_KAT | P(BKy) UÇ / dışı % | NET | p_NET | OYN-KAT | K1 KAT / NET | K2 KAT / NET | ort. fark UÇ / dışı % | ortanca r60 UÇ / dışı % | kontrol KAT / NET | S geçen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pay_sayisi | yük | 92 | 2129 | 2.2 / 4.5 | 0.49 | 1.000 | 2.3 / 5.9 | 0.013 | 0.033 | 0.79 | 0.37 / 0.012 | 0.65 / 0.015 | 0.2 / 0.7 | 2.2 / 1.4 | 0.43 / 0.010 | S2 |
| cs_spread_60 | düş | 100 | 2305 | 0.4 / 5.0 | 0.08 | 1.000 | 0.6 / 6.2 | 0.010 | 0.149 | 0.34 | 0.09 / 0.010 | 0.06 / 0.010 | 0.0 / 0.7 | 2.8 / 0.9 | 0.10 / -0.001 |  |
| sirket_yasi_sec | yük | 99 | 2272 | 1.8 / 4.7 | 0.40 | 1.000 | 2.0 / 5.8 | 0.010 | 0.113 | 0.72 | 0.49 / 0.016 | 0.28 / -0.001 | -0.1 / 0.7 | 2.3 / 1.2 | 0.31 / 0.004 |  |
| islem_degeri_60 | düş | 100 | 2305 | 8.6 / 3.0 | 2.91 | 2e-24 | 9.1 / 4.1 | 0.007 | 0.286 | 1.79 | 2.55 / -0.001 | 3.46 / 0.023 | 4.4 / -0.4 | 1.0 / 1.6 | 2.51 / -0.004 | S1S4 |
| evren_sira_islem_degeri | düş | 100 | 2305 | 8.4 / 3.0 | 2.76 | 2e-20 | 8.9 / 4.1 | 0.006 | 0.302 | 1.71 | 2.40 / -0.004 | 3.32 / 0.026 | 4.1 / -0.3 | 1.1 / 1.6 | 2.56 / -0.001 | S1S4 |
| islem_degeri_20 | düş | 100 | 2305 | 8.3 / 3.0 | 2.74 | 9e-20 | 8.9 / 4.1 | 0.005 | 0.351 | 1.69 | 2.40 / -0.004 | 3.26 / 0.023 | 3.9 / -0.3 | 1.0 / 1.6 | 2.46 / -0.003 | S1S4 |
| veri_yasi | yük | 100 | 2295 | 2.7 / 4.4 | 0.62 | 0.992 | 3.4 / 5.5 | 0.005 | 0.302 | 0.87 | 0.77 / 0.009 | 0.43 / -0.005 | -0.5 / 0.8 | 2.1 / 1.4 | 0.68 / 0.004 |  |
| ilgi_artisi_20_250 | yük | 92 | 2138 | 6.1 / 3.5 | 1.75 | 1e-06 | 6.8 / 4.5 | 0.003 | 0.405 | 1.22 | 1.74 / 0.007 | 1.76 / -0.005 | 2.7 / 0.1 | 0.8 / 1.5 | 1.52 / 0.006 | S1S4 |
| amihud_60 | yük | 100 | 2305 | 9.6 / 2.7 | 3.52 | 2e-34 | 10.4 / 3.8 | 0.003 | 0.422 | 1.83 | 3.41 / 0.000 | 3.67 / 0.007 | 4.4 / -0.4 | 0.5 / 1.7 | 3.09 / -0.013 | S1S3S4 |
| islem_degeri_20 | yük | 100 | 2305 | 2.1 / 4.6 | 0.46 | 1.000 | 3.0 / 5.6 | 0.001 | 0.422 | 0.71 | 0.54 / -0.001 | 0.37 / 0.007 | -0.4 / 0.8 | 1.9 / 1.5 | 0.58 / 0.004 |  |
| evren_sira_islem_degeri | yük | 100 | 2305 | 2.1 / 4.6 | 0.46 | 1.000 | 3.0 / 5.6 | 0.001 | 0.421 | 0.71 | 0.52 / -0.002 | 0.39 / 0.008 | -0.3 / 0.8 | 2.0 / 1.4 | 0.57 / 0.004 |  |
| amihud_60 | düş | 100 | 2305 | 1.0 / 4.9 | 0.21 | 1.000 | 2.0 / 5.9 | 0.001 | 0.455 | 0.46 | 0.24 / 0.001 | 0.19 / 0.000 | -0.6 / 0.8 | 2.3 / 1.3 | 0.41 / 0.007 |  |
| islem_degeri_60 | yük | 100 | 2305 | 2.0 / 4.6 | 0.44 | 1.000 | 3.1 / 5.6 | -0.001 | 0.565 | 0.69 | 0.52 / -0.004 | 0.34 / 0.005 | -0.5 / 0.8 | 2.1 / 1.4 | 0.56 / 0.004 |  |
| pay_sayisi | düş | 92 | 2129 | 6.6 / 3.4 | 1.93 | 3e-09 | 8.2 / 4.4 | -0.007 | 0.741 | 1.30 | 1.73 / -0.013 | 2.19 / 0.005 | 2.1 / 0.2 | 1.6 / 1.6 | 2.41 / -0.003 | S1S4 |
| ilgi_artisi_20_250 | düş | 92 | 2138 | 6.0 / 3.5 | 1.69 | 2e-06 | 7.6 / 4.3 | -0.009 | 0.782 | 1.32 | 1.54 / -0.020 | 1.89 / 0.012 | 0.7 / 0.6 | 0.3 / 1.5 | 1.95 / -0.007 | S1S4 |
| cs_spread_60 | yük | 100 | 2305 | 10.9 / 2.4 | 4.57 | 4e-24 | 12.8 / 3.1 | -0.012 | 0.743 | 1.83 | 4.32 / -0.019 | 4.93 / 0.004 | 4.5 / -0.4 | -1.8 / 1.9 | 5.10 / -0.021 | S1S4 |
| sirket_yasi_sec | düş | 99 | 2272 | 5.9 / 3.6 | 1.63 | 3e-04 | 8.1 / 4.3 | -0.015 | 0.869 | 1.11 | 1.10 / -0.041 | 2.51 / 0.036 | 0.9 / 0.5 | 0.4 / 1.8 | 2.11 / -0.017 | S1S4 |
| veri_yasi | düş | 100 | 2266 | 6.7 / 3.5 | 1.94 | 5e-07 | 9.0 / 4.1 | -0.017 | 0.871 | 1.27 | 1.59 / -0.038 | 2.45 / 0.025 | 2.0 / 0.2 | 0.8 / 1.7 | 2.44 / -0.009 | S1S4 |
| pay_lt20m | yük | 92 | 170 | 12.9 / 3.9 | 3.32 | 8e-12 | 15.9 / 5.0 | -0.019 | 0.672 | 1.81 | 4.35 / -0.006 | 2.06 / -0.045 | -0.4 / 0.6 | -1.0 / 1.6 | 5.41 / 0.044 | S1S4 |
| gecersiz_gun_payi_250 | yük | 100 | 244 | 7.8 / 4.0 | 1.94 | 0.003 | 11.9 / 4.9 | -0.032 | 0.866 | 1.33 | 1.59 / -0.080 | 2.18 / 0.039 | -0.8 / 0.6 | 0.3 / 1.5 | 2.89 / -0.023 | S1S4 |
| gecersiz_gun_payi_250 | düş | 100 | 0 | - / 4.1 | - | - | - / 5.1 | - | - | - | - / - | - / - | - / 0.5 | - / 1.5 | - / - |  |

## Üç liste
- NET'e göre en güçlü 5: pay_sayisi yük (+0,013, p 0,033; KAT 0,49), cs_spread_60 düş (+0,010, p 0,15; KAT 0,08), sirket_yasi_sec yük (+0,010, p 0,11; KAT 0,40), islem_degeri_60 düş (+0,007, p 0,29; KAT 2,91), evren_sira_islem_degeri düş (+0,006, p 0,30; KAT 2,76). İlk üçü KAT < 1: iki kuyruğu birden KÜÇÜLTENLER (büyük / likit / yaşlı hisse); BKy daha çok düşüyor.
- İki kuyruğu birden büyütenler (KAT > 1, NET <= 0): cs_spread_60 yük (KAT 4,57; NET -0,012), pay_lt20m (3,32; -0,019), gecersiz_gun_payi_250 yük (1,94; -0,032), veri_yasi düş (1,94; -0,017), pay_sayisi düş (1,93; -0,007), ilgi_artisi_20_250 düş (1,69; -0,009), sirket_yasi_sec düş (1,63; -0,015). Sınırda (KAT > 1, NET > 0 ama p_NET >= 0,29): amihud_60 yük (3,52; +0,003), islem_degeri_20 / 60 düş, evren_sira_islem_degeri düş, ilgi_artisi_20_250 yük (1,75; +0,003). Bu grubun hepsinde P(BKy) UÇ'ta P(BK) kadar ya da daha çok artıyor.
- Hiçbir şey göstermeyenler: gecersiz_gun_payi_250 düş (UÇ boş: olayların %97,9'unda değer 0, ay içi orta sıra 0,2'nin altına inmiyor). Öteki 20 testin hepsinde KAT bir yönde belirgin (p_KAT ya da 1 - p_KAT < 0,01); NET'te yalnız pay_sayisi yük p <= 0,05.
- S1-S4 dördünü birden geçen yok. S2 yalnız pay_sayisi yük (KAT < 1 olduğu için S1 / S4 yok). S1 (BH öncesi) + S3 + S4: amihud_60 yük (S2 yok, NET +0,003 p 0,42).

## Ek bilgi (test sayılmaz)
- Piyasa değeri kapsaması (SEC pay sayısı, yayin <= t, 'end' <= 400 gün): rüzgâr %92,1 (K1 %91,0, K2 %94,1); kontrol %92,0. Kaynak: dei EntityCommonStockSharesOutstanding 50.403 başvuru, WeightedAverage 3.794, CommonStockSharesOutstanding 1.137.
- Değerlendirilmeyen 8 özelliğin yüzdelikleri (1 / 25 / 50 / 75 / 99; düzeltilmiş fiyatla): fiyat 1,74 / 13,4 / 30,6 / 67,3 / 406 $; fiyat < 5 $ %7,1, < 10 $ %17,6; piyasa değeri 0,08 / 1,55 / 4,46 / 15,7 / 245 milyar $; < 250 milyon $ %4,1, < 2 milyar $ %29,9; devir 0,04 / 0,44 / 0,67 / 1,12 / 13 % günlük.
- Bölünme sızıntısı ölçüsü (t SONRASI pay sayısında bölünme oranına %2 yakın sıçrama; yalnız denetim): 249 sıçrama, 197 sembol (190 ileri, 59 ters); rüzgâr olaylarının %6,8'inde t'den sonra en az bir tane (K1 %8,3, K2 %3,6). Alt sınır: 2025-03-31 sonrası bölünmeler (paket düzeltmesinde VAR) ve ihraçla ayırt edilemeyenler sayılmadı.
- Sansür: veri_yasi olayların %71,8'inde panel başına (2015-06-01) dayanıyor; sirket_yasi_sec %31,7'sinde ilk başvuru <= 1996 (EDGAR başlangıcı). İki yaş ölçüsünün 'yüksek' ucu bu yüzden 'en az şu kadar yaşlı' okunur.
- Elle yeniden hesap (ayrı kod, 3 rastgele rüzgâr olayı: HXL 2021-04-08, SMTC 2020-11-04, KGC 2020-04-22): 10 özelliğin hepsi kodla aynı (en büyük göreli fark ~1e-15).

## KONTROL LİSTESİ
| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | bk_degerlendir ay içi sıra + OYN-KAT + kontrol örneklemi (altyapı); özelliğe özgü kontrol yok |
| K2 geleceğe bakma | EVET (8 özellik HAYIR -> değerlendirilmedi) | pencereler t_i'de biter; SEC yayin <= t; gelecek testi 19 / 19; düzeltilmiş fiyat düzeyi geleceği taşır (HATA 1) |
| K3 geçerli bar | EVET | yalnız C sonlu barlar (paket H>L, V>0); geçersiz gün payı ayrıca ölçüldü |
| K4 tekilleştirme | EVET | altyapı (rb_satir 60 gün tek olay); tabloda ortanca r60 |
| K5 giriş fiyatı | UYGULANMAZ | özellik t kapanışına kadar; giriş altyapıda t+1 açılış |
| K6 veri birimi | EVET (sınır) | C bölünme + temettü düzeltmeli, V bölünme düzeltmeli; C x V bölünmeden bağımsız; SEC birim 'shares'; ölçek hatası filtresi |
| K7 hayatta kalma | EVET (sınır) | silinen hisse yok (§9); BKy eksik sayılır, NET yukarı yanlı |
| K8 örneklem / dönem | EVET | K1 / K2 ayrı; pay_lt20m UÇ n 170 (küçük); BH bütün aileler bitince |
| K9 ön kayıt | EVET | ön liste değerlendirmeden önce (09:14 UTC), değiştirilmedi; değerlendirme bir kez |
| K10 ayrıştırma | EVET | SEC pay: 3 olayda dei kaydı elle (ham satırdan) aynı; ölçek hataları ve sınıf toplamı denetlendi (HATA 3-4) |
| K11 yeniden üretim | EVET | 3 olay x 10 özellik bağımsız kodla aynı; tablo F3_sonuc.json'dan üretildi |
| K12 ifade | EVET | 'iz / aday / tuttu' yok |
| K13 süreç | EVET | yasak dosyalara dokunulmadı; commit yok; tam veri yolu kodda yok; ağ yok; çakışma kapısı var |
| K14 boyut | UYGULANMAZ | gerçek para işi değil |

## HATA
1. VERİ / GELECEĞE BAKMA (K2, K6): paket fiyatı (V_ABD) bölünme + temettü düzeltmeli (AAPL 2016-06-01 C = 22,40; NVDA 1,15). Düzeltilmiş fiyat düzeyi t SONRASI bölünmeleri taşır: sonradan bölünen (yükselen) hisse geçmişte ucuz / küçük, sonradan ters bölünen (çöken) mikro hisse pahalı / büyük görünür. Kesik veri aynı matrisin dilimi olduğu için bk_gelecek_testi bunu yakalamaz. Etki: 8 F3 özelliği değerlendirilmedi. Başka ailelerde fiyat düzeyi ya da piyasa değeri kullanan özellikler (ör. F7 fiyat / satış) aynı sızıntıyı taşır. Düzeltme yolu: pakete ham kapanış ya da bölünme takvimi eklenmesi (altyapı işi).
2. VERİ (K6, küçük): C x V temettü çarpanını taşır (C temettü düzeltmeli, V değil; AAPL 2016'da ~0,92). Ay içi sırada etkisi küçük sayıldı; değerlendirildi.
3. VERİ (K10): SEC pay sayısında XBRL ölçek hataları (46 sembolde > 2e10 kayıt; AEP 4,8e14, AMD 7,1e14) ve halka arz öncesi küçük sayılar. Ön listede yazılı akla yatkınlık filtresi (1e5..3e10; önceki 8 kaydın ortancasına 1/300..300) 17 kaydı göreli olarak attı; x1000 hatalarının bir kısmı kalabilir.
4. KOD (kendi; değerlendirmeden önce düzeltildi): WeightedAverage pay sayısında aynı 'end' tarihli 3 aylık ve yıl başından beri satırlar toplanıyordu (pay 2 kat; MKC). Denetimde bulundu; en kısa dönem tek satır alındı.
5. KOD (kendi; düzeltildi): aynı gün birden çok SEC başvurusunda (FCX 2016-11-09) kararsız sıralama gelecek testinde 7-21 olayda fark verdi; kararlı sıra (yayin, end, accn) ile 19 / 19 geçti.
6. YÖNTEM NOTU: ay içi orta sıra, çoğu 0 olan özellikte (gecersiz_gun_payi_250) 'düşük' UÇ'u boş bırakır; test sonuçsuz kaldı. bk_ortak'ta hata bulunmadı.
