# BK DENETİM B (F6-F10), 3 Aralık 2026. Bağımsız denetim alt ajanı; repo dosyası değiştirilmedi, ağ yok.

## Aile x madde (EVET = sorun yok)
| Madde | F6 | F7 | F8 | F9 | F10 |
|---|---|---|---|---|---|
| 1 Yeniden üretim (KAT / NET, 3 hücre) | EVET | EVET | EVET | EVET | EVET |
| 2 Ön liste sırası / sayım | EVET | EVET | EVET | EVET | EVET |
| 3 Geleceğe bakma (kod okuması) | EVET | EVET | EVET | EVET | EVET |
| 4 Fiyat düzeyi | HAYIR | EVET | EVET | EVET | EVET |
| 5 Yasak yollar | EVET | EVET | EVET | EVET | EVET |
| 6 Özellik yeniden hesabı | EVET (5/5) | EVET (3/3) | EVET (5/5) | EVET (5/5) | EVET (5/5) |
| 7 Yasak dosyalar değişmedi | EVET | EVET | EVET | EVET | EVET |

## Madde 1: sayı tablosu (rapor = F<k>_sonuc.json; benim = §5'ten pkl + olaylar.pkl; yalnız tur == ruzgar, 11.557 olay)
| Aile / özellik / yön | n_UC / n_DIŞ | Birleşik KAT (rapor = benim) | Birleşik NET | K1 KAT / NET | K2 KAT / NET | Fark |
|---|---|---|---|---|---|---|
| F6 ilk3_r120 (=1) | 2740 / 8609 | 1,281468 = 1,281468 | 0,015100 | 1,297982 / 0,013179 | 1,315778 / 0,019510 | 0 |
| F6 sic_r120 yüksek | 2264 / 9085 | 1,569188 = 1,569188 | 0,009462 | 1,558544 / 0,004120 | 1,580756 / 0,019876 | 0 |
| F7 seyrelme_12a düşük | 1854 / 7388 | 0,442766 = 0,442766 | 0,016907 | 0,618287 / 0,015899 | 0,304321 / 0,018703 | 0 |
| F7 siki_dosya (=1) | 1568 / 7822 | 0,740137 = 0,740137 | -0,009804 | 0,550565 / -0,022333 | 0,908234 / 0,010856 | 0 |
| F8 n8k_90 yüksek | 2232 / 9147 | 1,323472 = 1,323472 | 0,013250 | 1,285874 / 0,010485 | 1,367881 / 0,018600 | 0 |
| F8 m302_90 yüksek | 574 / 10805 | 2,617001 = 2,617001 | 0,021281 | 1,800668 / -0,018091 | 3,566810 / 0,088359 | 0 |
| F9 gen_sma50 düşük | 2282 / 9266 | 1,201455 = 1,201455 | 0,024864 | 1,178366 / 0,020830 | 1,237408 / 0,033011 | 0 |
| F9 piy_oyn20 yüksek | 2320 / 9228 | 1,219647 = 1,219647 | 0,024760 | 1,415930 / 0,021698 | 0,967444 / 0,030323 | 0 |
| F10 taban_yeri yüksek | 2160 / 8628 | 0,397406 = 0,397406 | 0,014600 | 0,476021 / 0,020660 | 0,306675 / 0,003335 | 0 |
| F10 ust_fitil_20 yüksek | 2305 / 9243 | 1,456073 = 1,456073 | 0,005829 | 1,269738 / 0,001289 | 1,727248 / 0,014897 | 0 |
Kapsam: 60 değerin (10 test x KAT / NET x birleşik, K1, K2) hepsinde mutlak fark 0,0; n_UC ve n_DIŞ rapordakiyle aynı. Kod: scratchpad/denetim_b/m1.py (bk_degerlendir çağrılmadı).

## Madde 2
- Ön liste zamanı (içindeki zaman_utc) ilk günlük satırından önce: F6 09:11:17 < 09:14:05; F7 09:15:25 < 09:18:36; F8 09:13:40 < 09:15:38; F9 09:12:20 < 09:12:46; F10 09:10:52 < 09:11:41. Günlükteki onliste_dosya_sha, ön liste dosyasının şimdiki sha'sıyla aynı (dosya sonradan değişmemiş) ve onliste_sha içerik sha'sıyla tutarlı.
- Günlük satırı = rapor test sayısı: F6 48 = 48; F7 30 = 30 (22 özellik; nakit_pd, fiyat_satis değerlendirilmedi); F8 36 = 36; F9 42 = 42 (yil_ay, ocak değerlendirilmedi, ön listede 'ölçü uygun değil'); F10 32 = 32. Aynı (özellik, yön) iki kez: yok. Günlükte ön listede olmayan özellik: yok.

## Madde 3 (kod okuması)
- F6, F7, F8, F9, F10: ozellik() içinde t_i'den sonraki satırı okuyan dilim, merkezli pencere ya da bütün seriden hesaplanan yüzdelik / ortalama yok (F6 C[a0:t+1]; F10 a:t+1; F9 yalnız rolling / lag; F8 matriste e+1 <= t_i koşulu, yan tabloda searchsorted(t, 'right')). Olaylar tablosunun sonuç sütunları (r60, fark, BK*, sira, esli_r60, cikis, g_i, sg60, hucre) hiçbir ozellik() içinde kullanılmamış (yalnız t_i, j, sembol, tarih, tur, sektor).
- Yan veri: sec_bildirim yayin = başvuru günü; k30_alim yayin = Form 4 FILING_DATE (FON_IZI.py:6247); k28_bilanco yayin = tepki_son (bildirim gününden sonra, muhafazakâr); sec_temel yayin = filed. F7 dönem değeri 'ilk yayımlanan' (_ilk_yayim, F7_temel.py:~190), yayin <= t süzgeci _zincir / _son_anlik / pay_oran içinde; sonradan düzeltilmiş değer kullanılmıyor. Pay oranı aynı başvuru içi karşılaştırma (bölünme düzeltmesi başvuru gününde bilinir).
- F6 'kaçıncı rüzgâr olayı' (F6_sektorici.py:176-189, ruz_olay250 / 750, ruz_son_gun): searchsorted(side='left') ile yalnız t_i'den önceki rüzgâr olayları. Seçim yanlılığı sorusu: olay tablosu r60'ı ölçülebilen olaylardan oluşuyor (r60 = giriş + 59 bar, cikis = g_i + 59). Önceki olayın tabloya girmesi t'+60. bara bağlı; ardışık aynı sembol rüzgâr olayları arasındaki en küçük aralık 59 bar, aralığı 59 olan yalnız 1 çift var (toplam 10.443 çift). Yani t_i'den sonraki bir fiyata bağlı seçim pratikte yok (etki: ihmal edilebilir); gelecek testi bunu yakalamaz (kesikte olay tablosu aynı), bu yüzden kod ve sayımla ayrıca doğrulandı.
- Zayıf nokta (HATA değil, sınır): sektör ve alt sektör (F6 sic_*, fark_*, kor / beta, F7 gelir_var 'Financial Services' koşulu F7_temel.py:431, F9 ruz_sektor_n) bugünkü statik sektör listesiyle tanımlı; t'de sektör farklı olabilir. Fiyat bilgisi taşımıyor.

## Madde 4 (mutlak fiyat düzeyi / fiyat x pay)
- F6: sic_fiyat (F6_sektorici.py:84, 262: sektör içi C[t] sırası) DEĞERLENDİRİLDİ (2 yön). F6 diğer özellikler getiri, oran, sıra ya da C x V (sic_islem, serbest).
- F7: fiyat x pay kullanan nakit_pd, fiyat_satis ön listede, hesaplandı ama değerlendirilmedi (günlükte yok; F7_temel.py DEGERLENDIRILMEZ). 'Küçük' (kucuk_karsiz): son 4 çeyrek gelir < 100 milyon USD (F7_AYAR kucuk_gelir = 100e6, SEC gelir) YA DA gelir yok, VE son 4 çeyrek OCF < 0; fiyat ya da piyasa değeri değil. nakit_log, gelir_ttm_log mutlak USD ama SEC kaynaklı (fiyat matrisi değil). Değerlendirilen 22 özellikte fiyat düzeyi yok.
- F8, F9, F10: mutlak fiyat düzeyi kullanan özellik yok (getiri, oran, boşluk karşılaştırması, fitil / bant oranları, C x V, sayımlar).

## Madde 5
Aile kodunda (F6_sektorici.py, F7_temel.py, F8_bildirim.py, F9_rejim.py, F10_yapi.py) muhur dizini, kasa_acilis, guclu, /tmp/veri, /tmp/veri2, /tmp/iv, rb_satir yolu geçmiyor. Geçen eşleşmeler yalnız yorum / docstring: 'Yasak: ... mühür dizini' (F6:17, F7:32, F8:11, F9:16, F10:12) ve 'sec_temel' (veri['yan'] anahtar adı; F7:6, 144, 151, 249, 254, 517). Veri yalnız BK.bk_veri_yukle() (keşif).

## Madde 6 (bağımsız yeniden hesap; 5 rastgele rüzgâr olayı, tohum 777, kesif/ matrisleri ve yan/)
F6 ilk3_r120: APP 20221221 (0), SNDX 20231214 (0), EPRT 20240926 (1), MDT 20200429 (0), FCX 20160812 (1): hepsi pkl ile eşit. F8 n8k_90: CDNS 1, EOLS 2, DPRO 0, LDOS 1, ELF 2: eşit. F9 gen_sma50: MET 0,306517; GDRX 0,667954; ALGM 0,289256; TEAM 0,444588; AIOT 0,549558: eşit. F10 ust_fitil_20: FTRE 0,387556; NWBI 0,340692; ISRG 0,201529; ARIS 0,168912; NNN 0,232276: eşit. F7 seyrelme_12a (ham SEC satırlarından, aynı başvuru içi pay oranı): SFNC 20201110 0,128468; MRVL 20211104 0,229919; DVN 20180706 0,001927: eşit. Fark 0,0. Kod: scratchpad/denetim_b/m6.py (formül ön listeden; kod kopyalanmadı; F7 tek varsayım: karşılaştırmada çeyrek süreli döneme öncelik, ön liste formülünde değil kodda yazılı).

## Madde 7
git status --short: yalnız izlenmeyen BK_DENETIM_A.md, bk_birlestir.py (bu denetimin dışında). git diff --stat boş. IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, bk_ortak.py, test_bk.py, BK_ON_KAYIT.md değişmemiş.

## HATA
1. F6 sic_fiyat (F6_sektorici.py:84 ve 262; F6_rapor.md:10, 62-63). Mutlak (bölünme düzeltmeli) fiyat düzeyi sektör içi sıraya sokulmuş ve değerlendirilmiş: düşük yön KAT 2,61, NET +0,0227, S1-S4 (S2, S3, S4 dahil) geçiyor; rapor onu 'NET'e göre en güçlü' ve 'S2+S3+S4 birlikte' listesinde ilk sırada yazıyor. Fiyat düzeyi t sonrası bölünmeleri taşır, gelecek testi yakalamaz; ön kayıt §14 Değişiklik 2'ye göre havuza girmez. Etki: F6 en güçlü sonucu geçersiz sayılmalı; birleştirme / BH (bk_kapilar) ve aday seçiminden çıkarılmalı. Ön liste (F6:84) 'fiyat düzeyi' diye açıkça yazıyor, yani kural §14'ten önce yazıldı; yine de değerlendirme günlüğünde duruyor.
2. F7 nakit_pd ve fiyat_satis: değerlendirilmemiş (HATA 1 olarak aile raporunda); sorun yok, ama F7.pkl (23108 x 24) bu iki sütunu da taşıyor; birleştirme kodu sütunu atlamalı (ya da pkl'den çıkarılmalı).
3. Bildirim zamanı sınırı (HATA değil): F7 / F8 yayin <= t, t akşamı başvuru girer (saat yok; §13 onaylı). F8 bilanco_tepki, bosluk özelliklerinde e + 1 <= t_i koşulu var; sorun yok.
Bulunan başka sorun yok.
