# GÖZ ÖĞREN — tohum dosyası raporu (v1; goz_tohum_kur v1.0 (2026-12-17))

Yalnız sayılar. Kaynak: arastirma_cikti/goz_ogren/goz_tohum_kur.py; ön kayıt GOZ_OGREN_ON_KAYIT_2026-12-17.md §1.

- Ham satır: 542; tohum (birleşmiş bölge): 415; belirsiz: 97

## 1. Kaynak başına ham satır (tohuma giren / belirsize düşen)

| kaynak | ham | tohum satırına katkı | belirsiz |
|---|---|---|---|
| COL_SKOR6.py | 20 | 18 | 2 |
| arastirma_cikti/col_qwen/CEMAL_BOLGELER.json | 2 | 2 | 0 |
| arastirma_cikti/goz_tespit/cemal_gt10_onay.json | 24 | 19 | 5 |
| arastirma_cikti/goz_tespit/cemal_gt12_onay.json | 24 | 19 | 5 |
| arastirma_cikti/goz_tespit/cemal_gt3_onay.json | 32 | 19 | 13 |
| arastirma_cikti/goz_tespit/cemal_gt4_onay.json | 20 | 11 | 9 |
| arastirma_cikti/goz_tespit/cemal_gt5_onay.json | 21 | 14 | 7 |
| arastirma_cikti/goz_tespit/cemal_gt9_onay.json | 24 | 12 | 12 |
| arastirma_cikti/goz_tespit/cemal_gt_onay.json | 30 | 20 | 10 |
| arastirma_cikti/iz_ara/sert/CEMAL_ISARET_COL_H_2026-12-09.json | 100 | 100 | 0 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_bolge_butun_2026_12_06 | 4 | 1 | 3 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_bollinger_2026_12_07 | 12 | 10 | 2 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_iki_gorunum_2026_12_06 | 34 | 18 | 16 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_isaret_2026_12_06 | 34 | 33 | 1 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_kor_set_2026_12_06 | 32 | 31 | 1 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_ornek_2026_12_06 | 2 | 2 | 0 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_yuruyen_2026_12 | 2 | 1 | 1 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_zemin_kor_2026_12_07 | 28 | 24 | 4 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_zemin_tara_2026_12_07 | 1 | 1 | 0 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_zemin_v3_2026_12_07 | 30 | 23 | 7 |
| arastirma_cikti/oneri/kucuk_mum_ornekler.json#ornekler | 7 | 5 | 2 |
| goz_esle/etiket_2026-10-20.csv | 21 | 21 | 0 |
| kalibre_etiketler.csv | 38 | 38 | 0 |

Not: sayılar birleşmeden önceki kaynak satırıdır (bir tohum / belirsiz satırı birden çok kaynaktan gelebilir); ham = tohum katkısı + belirsiz katkısı (çelişkiden belirsize düşen bölgenin kaynakları belirsiz sütunundadır).

Satırı olmayan Cemal kaynakları: cemal_abd_calisma_2026_12_07 (24 kod bölgesi, 'cemal' alanı boş; genel söz), cemal_abd_sonra_goster_2026_12_07 ('isaretler' boş; genel söz), GT2 / GT6 / GT7 / GT8 / GT11 (Cemal işareti yok).

## 2. Etiket x pazar x periyot x kör (tohum)

| pazar | periyot | kör | etiket 1 | etiket 0 | toplam |
|---|---|---|---|---|---|
| ABD | 1D | 0 | 4 | 1 | 5 |
| ABD | 1D | 1 | 107 | 64 | 171 |
| ABD | 1W | 0 | 7 | 6 | 13 |
| ABD | 1W | 1 | 3 | 14 | 17 |
| BIST | 1D | boş | 0 | 21 | 21 |
| BIST | 1D | 0 | 53 | 21 | 74 |
| BIST | 1D | 1 | 38 | 24 | 62 |
| BIST | 1W | 0 | 10 | 22 | 32 |
| BIST | 1W | 1 | 7 | 13 | 20 |
| **toplam** | | | **229** | **186** | **415** |

Pazar x kör özet: ABD kör=0 etiket=0: 7; ABD kör=0 etiket=1: 11; ABD kör=1 etiket=0: 78; ABD kör=1 etiket=1: 110; BIST kör=boş etiket=0: 21; BIST kör=0 etiket=0: 43; BIST kör=0 etiket=1: 63; BIST kör=1 etiket=0: 37; BIST kör=1 etiket=1: 45

Sınır kimin: ana_model 1, cemal 73, kod 341; ilk mumu boş: 199; derece dolu: 98; etiket_degisti = 1: 3

ABD 9 Aralık derece dağılımı (tohum): etiket 0 derece 1: 2, etiket 0 derece 2: 23, etiket 0 derece 3: 5, etiket 0 derece 4: 5, etiket 0 derece None: 1, etiket 1 derece 1: 20, etiket 1 derece 2: 28, etiket 1 derece 3: 11, etiket 1 derece 4: 4, etiket 1 derece None: 1

## 3. Belirsiz (97)

| neden | sayı |
|---|---|
| dört sınıflı | 54 |
| yaklaşık | 10 |
| işaretsiz | 6 |
| ✓ / ✗ yok | 6 |
| öbek dairesi | 6 |
| ikili etiket yok | 5 |
| düşük | 3 |
| etiketler çelişiyor | 3 |
| ilk / son tarihi | 2 |
| erken_belirsiz | 2 |

## HATA

Kaynaklarda görülen çelişki / eksik (kod bulguları):

- ÇELİŞKİ RALYH 1W 2019-06-21..2019-08-16: arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_kor_set_2026_12_06/s21=0(kör 1), arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_iki_gorunum_2026_12_06/s23=1(kör 0)
- ÇELİŞKİ HDFGS 1D 2025-04-28..2025-06-23: COL_SKOR6.py#CS_KITAPLIK/9=1(kör 0), arastirma_cikti/goz_tespit/cemal_gt_onay.json#s5=0(kör 1)
- ÇELİŞKİ KAPLM 1D 2025-07-14..2025-08-25: COL_SKOR6.py#CS_KITAPLIK/19=1(kör 0), arastirma_cikti/goz_tespit/cemal_gt3_onay.json#s7=0(kör 1)
- CLAUDE.md '18 Eylül göz setinden gözle onayladıkları' der; IZ_DEFTERI H448 ve GOZ_ESLE.py 'Cemal'in kendi çizdiği / gözü' der. Tohumda kalibre_etiketler.csv satırları sinir = cemal yazıldı (dosyanın kendi tanımı).
- CS_KITAPLIK 20 bölgedir; CLAUDE.md / COL_QWEN 'kitaplık 12' der (8'i fiyat verisi yok / veri kusuru yüzünden paketten çıkmıştı). Tohuma 20'si de alındı (etiket kaynağı; veri bulunurluğu tohumun işi değil).
- GT1 s.17: sinif4 'HAYIR' ama 'isaretsiz' listesinde ('ters çöl bulmuş' yazısı, kutu işareti yok): belirsiz.
- GT1 s.29: üç sınıflı okuma HAYIR, dört sınıflı ERKEN; GT1 s.8 ve s.28 'erken_belirsiz': belirsiz.
- Kör set 1 s.21: kör ✗, iki görünüm s.23 (sonrası görünür) ✓: çelişki, belirsiz.
- Zemin kör s.22 ve s.24: ✓ -> ✗ -> ✓ (iki kez değişti; son teyit kör değil): tohumda ✓, etiket_degisti = 1.
- ABD 9 Aralık 100: bölgenin ilk mumu koddan tanımlı (t dahil son 20 geçerli günlük mum) ama fiyat verisi olmadan tarihe çevrilemez: ilk boş.
- GT3 - GT12 anahtarlarında 'bas' yok (yalnız bar sırası s, t ve L): ilk boş, pencere_notu'nda L yazılı.
- cemal_isaret_2026_12_06 '1' kutularının uçları json'da ana model okuması, kucuk_mum_cemal_kutu_2026-12-06.csv'de mürekkep ölçümü; farklı olanlarda not sütununda ikisi de var (tohumda json).
- cemal_isaret_2026_12_06 'onay' ✓'leri kodun v4 kutusu içindir ama bazıları yalnız günlük panelde (ESTA): periyot panel notundan okundu.
- goz_esle/etiket_2026-10-20.csv: Cemal'in DEGIL'leri; körlük kaynakta yazılı değil (kor boş).
- HDFGS: kitaplık (2025-04-28..06-23) ✓ ama GT1 s.5'te aynı kutu kör ✗ (belirsize düştü); 18 Eylül seti HDFGS 2025-04-22..06-12 ✓ uçları 6 / 11 gün farklı olduğu için ayrı bölge sayıldı ve tohumda 1 kaldı (aynı hisse, yakın bölge, kör ✗ ile gerilim).
- TEHOL kitaplık 2026-01-26..03-02 ✓; aynı kutu GT1 s.28'de kör HAYIR ama 'erken_belirsiz' (belirsiz kaynak; tohum satırının notunda).
- KAPLM: kitaplık ✓, GT3 s.7 (kitaplık kopyası, kör) HAYIR: çelişki, belirsiz.
- cemal_iki_gorunum bölüm 1 ve GT3 - GT12 satırlarında ilk boş: bölge yalnız son tarihle tanımlı (199 satır ilk boş, 100'ü ABD 9 Aralık).
- Kapsam dışı bırakılan Cemal işaret dosyaları (çöl / kutu sorusu değil): mum_izi (mum parmak izi), goz_uyum DS (dip savunması), goz_etiket hakem turları (S6 taban kırılımı), fitil_obek / fitil_v2, bollinger_toparlanma, buyuk_kazanan, fon_izi k23, goz_tespit cemal_isaret_* (alım mumu / kırılım / sonrası).

## KONTROL

Rastgele 6 tohum satırı (tohum 20261217); her biri kaynağından elle okundu:

- ABD_CIFR_1W_20241011 | etiket 0 | 2024-08-16..2024-10-11 | kör 1 | kaynak: arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_kor_set_2026_12_06/s15;arastirma_cikti/oneri/kucuk_mum_kor_anahtar_2026-12-06.json#s15;arastirma_cikti/oneri | DOĞRULAMA: kör anahtar s15 = CIFR ABD 2024-08-16..2024-10-11 kol S; kör karar ✗; iki görünüm s18 ✗ (= kör s.15): TUTTU
- BIST_GSDDE_1W_20260403 | etiket 0 | -..2026-04-03 | kör 0 | kaynak: arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_iki_gorunum_2026_12_06/s10 | DOĞRULAMA: iki görünüm s10 'GSDDE GEVŞEK ▲2026-04-03' işaret ✗ (bölüm 1, ad görünür): TUTTU
- ABD_SEDG_1D_20230414 | etiket 0 | -..2023-04-14 | kör 1 | kaynak: arastirma_cikti/iz_ara/sert/CEMAL_ISARET_COL_H_2026-12-09.json#hucre/2;arastirma_cikti/iz_ara/sert/SERT_COL_H_RASTGELE100_kimlik.json#2 | DOĞRULAMA: kimlik no 2 = SEDG t 2023-04-14; hücre 2 ✗ derece 2: TUTTU
- ABD_WT_1D_20220218 | etiket 0 | -..2022-02-18 | kör 1 | kaynak: arastirma_cikti/iz_ara/sert/CEMAL_ISARET_COL_H_2026-12-09.json#hucre/47;arastirma_cikti/iz_ara/sert/SERT_COL_H_RASTGELE100_kimlik.json#47 | DOĞRULAMA: kimlik no 47 = WT t 2022-02-18; hücre 47 ✗ derece 2: TUTTU
- ABD_BCTX_1D_20210415 | etiket 1 | -..2021-04-15 | kör 1 | kaynak: arastirma_cikti/goz_tespit/cemal_gt10_onay.json#s2;arastirma_cikti/goz_tespit/GT10_onay_anahtar.json#s2 | DOĞRULAMA: GT10 anahtar s2 = BCTX ABD son 2021-04-15 L 20 kol K3+C; sinif4 s2 EVET: TUTTU
- ABD_PFE_1W_20171124 | etiket 0 | 2017-09-29..2017-11-24 | kör 1 | kaynak: arastirma_cikti/oneri/kucuk_mum_ornekler.json#cemal_kor_set_2026_12_06/s14;arastirma_cikti/oneri/kucuk_mum_kor_anahtar_2026-12-06.json#s14 | DOĞRULAMA: kör anahtar s14 = PFE ABD 2017-09-29..2017-11-24; kör karar ✗; iki görünüm s17 hükümsüz (belirsizde): TUTTU

