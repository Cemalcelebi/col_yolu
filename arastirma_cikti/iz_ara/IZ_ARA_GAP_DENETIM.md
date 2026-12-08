# İZ ARAMA DEVRİ 1e — "SMA ÜSTÜNE BOŞLUKLU AÇILIŞ" BAĞIMSIZ DENETİMİ (8 Aralık 2026)

Ön kayıt: `IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md` (commit e8c356c, 05:18 UTC; ölçüm teslimi 33dfe66, 05:41; ölçüm koşusu 05:30-05:38: ön kayıt ölçümden önce). Denetim kodu: `iz_ara_gap_denetim.py` (komutlar `bbio`, `panel`, `kos`, `kimlik`, `kural`, `kesme`); ara dosyalar `<scratchpad>/iz_ara/gap_denetim/`. Ölçüm ajanının raporu, kontrol dosyası, kodu ve ortak cetvel AÇILMADI; scratchpad'de yalnız `olay_A*_kimlik.csv` ve `bbio.csv` açıldı; `iz_ara_gap_sonuc.json` en son, kıyas adımında açıldı.

## SONUÇ

Ölçüm yeniden üretildi. Üç ailede de ortalamanın üstüne boşlukla açılan hisse, sonraki 15 mumda aynı bağlamdaki eşlerinden biraz KÖTÜ gitti. Önerilen etiket üçünde de **TERS**: birleşik aralığın üst ucu sıfırın altında. Bu yeni bir iddiadır, ayrı ön kayıt ister. Yukarı yönde üstünlük yok.

| aile | n (ben / o) | M2r ben [%95] | M2r o [%95] | ham 15 mum farkı ben [%95] | o | etiket ben / o |
|---|---|---|---|---|---|---|
| A200 | 24.443 / 24.433 | -0,0063 [-0,0117; -0,0012] | -0,0061 [-0,0115; -0,0010] | -0,20 puan [-0,41; +0,01] | -0,19 [-0,40; +0,01] | TERS / TERS |
| A50 | 49.556 / 49.535 | -0,0058 [-0,0107; -0,0007] | -0,0058 [-0,0107; -0,0007] | -0,13 [-0,34; +0,07] | -0,14 [-0,34; +0,08] | TERS / TERS |
| A20 | 77.572 / 77.547 | -0,0075 [-0,0124; -0,0024] | -0,0074 [-0,0124; -0,0024] | -0,22 [-0,42; -0,01] | -0,22 [-0,43; -0,01] | TERS / TERS |

Mutlak (A200): olayın 15 mum getirisi ortalama +%0,64, ortanca +%0,44, artıda biten %52,2; eşlerin ortalaması +%0,84.

## 1. BBIO BİLİNEN CEVAP KAPISI: GEÇTİ (5 / 5)
2026-10-30: önceki kapanış 70,73; açılış 72,85 (+%3,00); SMA200 72,758; SMA50 70,433; SMA20 67,187: A200 ateşler, A50 ve A20 ateşlemez. 2026-10-15: açılış 65,67 (+%1,12); SMA20 66,191; kapanış 67,13: K20 ateşler, A20 ateşlemez. Ön kayıttaki sayılarla aynı.

## 2. OLAY LİSTESİ (ham veriden kendi kodumla; sonra kimlik kopyasıyla)
Kendi kurulumum (ön kayıt aynen; ayıklama YOK): A200 ham likit dönem olayı 31.322, tekilleştirmede atılan 6.703, t+16 yok 174, eşsiz 2, ölçülen 24.443. A50: 63.672 / 13.791 / 310 / 15 / 49.556. A20: 103.450 / 25.326 / 529 / 23 / 77.572. Gevşetme (A200): tam eş 21.319, uzaklık dilimi düşen 3.079, komşu oynaklık 45.

Kimlik kıyası (kuralsız):

| aile | onun | benim | ortak | onda fazla | bende fazla |
|---|---|---|---|---|---|
| A200 | 24.433 | 24.443 | 24.431 | 2 | 12 |
| A50 | 49.535 | 49.556 | 49.531 | 4 | 25 |
| A20 | 77.547 | 77.572 | 77.537 | 10 | 35 |

Farkın nedeni (örnek satırlarla bulundu): ölçüm ajanı ÖN KAYITTA OLMAYAN üç şey uygulamış:
1. Yahoo eylem kaydında aynı gün bölünme / ayrılma oranı olan olay günlerini atmış. Örnekler (bende var, onda yok): TSLA 2022-08-25 (3:1), UAA 2016-04-08 (2:1), T 2022-04-11 (WBD ayrılması, 1,324), MDU 2023-06-01 (ayrılma 1,457), XRX 2017-01-03 (ayrılma + 2,98 temettü; düzeltilmiş boşluk +%30,4, ham +%13,5), BKE 2014-01-13 (özel temettü; düzeltilmiş +%2,7, ham -%0,2), PGY 2024-03-08 (ters 1:12). Bu olaylardan "bende fazla"nın tamamı geliyor; "onda fazla"ların çoğu bu atmanın tekilleştirme zincirini kaydırmasından (UAA 2016-04-21, UHAL 2022-11-11, VRNO 2026-06-12).
2. NFE 2026-01-02'yi atmış (düzeltilmiş boşluk +%4.900; hacim önceki 20 günün %1,2'si; düzeltilmemiş ters bölünme: VERİ HATASI). Onun sonuç dosyası bunu "bolunme_gunu_tamsayi" diye adlandırıyor.
3. Dönemi olay günü t yerine giriş günü (t+1) ile seçmiş: AVR 2015-12-31 (SAGA.L, MGAM.L, HTG.L), 2015-12-30 (BAER.SW), ABD 2013-12-31 (AVAV) onun listesinde.

Bu üç kuralı kendi koduma koyunca: A200 24.433 / 24.433 ortak (fark 0), A50 49.535 / 49.535 (fark 0), A20 77.548 / 77.547 (bende 1 fazla: DGE.L 2020-06-01; önceki kapanış 2.785,38 < SMA20 2.804,30, açılış 2.830,30, boşluk +%1,61: tanıma uyan olay; onda neden yok, açıklanamadı).

Ayıklamanın sonuca etkisi: A200 M2r kuralsız -0,00635 [-0,01166; -0,00122], kurallı -0,00632 [-0,01162; -0,00120]; A50 -0,00578 / -0,00575; A20 -0,00750 / -0,00750. Etki yok; etiket değişmez.

### |boşluk| > %40 günleri (ham veri, likiditesiz bütün geçerli barlar)
16.131 gün (ABD 16.104, AVR 27); çoğu tezgâh üstü kuruş hisselerinde (HCMC 273, RMTG 260, HGYN 252 ...). Likit olanlar 972: hacim patlamalı (>= 3 kat; gerçek haber boşluğu) 897, hacim 1-3 kat 59, hacim düşük (veri kuşkusu) 11, aynı gün bölünme kaydı 5. Olay listelerinde: A200'de 149 olay (hepsi yukarı): 146 hacim patlamalı, 2 belirsiz (AAOI 2025-03-14, NFE 2024-09-13), 1 veri hatası (NFE 2026-01-02). A50'de 154 (ek veri kuşkusu MMEX 2021-03-09), A20'de 185. Bölünme gününde SAHTE boşluk üreten tek olay NFE 2026-01-02; Yahoo'nun bölünme / ayrılma kayıtlı günleri düzeltilmiş seride boşluk üretmiyor (ayrılma + özel temettü günü XRX hariç). Liste: `gap_denetim/A200_g40_olaylar.csv`, `buyuk_bosluk_neden.csv`.

## 3. YENİDEN HESAP (hücreler; M2r ben / o)

| hücre | A200 n | A200 M2r ben [%95] | o | A50 ben | o | A20 ben | o |
|---|---|---|---|---|---|---|---|
| ABD 2014-17 | 3.374 | -0,0042 [-0,0174; +0,0081] | -0,0045 | -0,0116 [-0,0211; -0,0014] | -0,0116 | -0,0044 | -0,0043 |
| ABD 2018-22 | 8.420 | -0,0005 [-0,0098; +0,0091] | -0,0002 | -0,0018 | -0,0016 | -0,0095 [-0,0192; -0,0003] | -0,0095 |
| ABD 2023-26 | 8.086 | -0,0095 [-0,0178; -0,0013] | -0,0093 | -0,0038 | -0,0038 | -0,0038 | -0,0038 |
| AVR 2016-19 | 1.160 | -0,0231 [-0,0463; -0,0042] | -0,0217 | -0,0129 [-0,0244; -0,0013] | -0,0121 | -0,0181 [-0,0317; -0,0051] | -0,0174 |
| AVR 2020-22 | 1.388 | -0,0103 | -0,0098 | -0,0124 | -0,0124 | -0,0205 [-0,0314; -0,0095] | -0,0201 |
| AVR 2023-26 | 2.015 | -0,0094 | -0,0099 | -0,0116 | -0,0131 | -0,0029 | -0,0024 |

Anlamlı ters hücreler (üst uç < 0) iki kodda aynı: A200 ABD 2023-26 ve AVR 2016-19; A50 ABD 2014-17 ve AVR 2016-19; A20 ABD 2018-22, AVR 2016-19, AVR 2020-22.

## 4. GELECEĞE BAKMA: YOK
SMA_N(t-1) = t-1 dahil son N geçerli kapanış (kodda `cs[i]-cs[i-N]`, i = t); s60 ve 20 günlük işlem değeri ortancası `shift(1)` ile t-1'e kadar; giriş t+1 açılışı (AO = Open x AdjClose / Close); çıkış t+15 kapanışı; olay yalnız t'nin açılışını kullanır. Kesme testi: her aileden rastgele 200 olay (600 karar), veri t'den sonra silinince olay bayrağı, SMA, s60, likidite aynı: fark 0.

## 5. ÇÜRÜTME (M2r; ayakta mı)

| sınama | A200 | A50 | A20 |
|---|---|---|---|
| en kalabalık giriş ayı hariç | 2020-06 (432) hariç -0,0074 [-0,0129; -0,0025]: ayakta | 2026-04 (916) hariç -0,0068: ayakta | 2020-04 (1.264) hariç -0,0069: ayakta |
| en büyük 10 olay hariç (ham fark) | -0,27 puan [-0,47; -0,09]: ayakta (ilk 10'un toplam farka payı -%38) | -0,19 [-0,39; +0,00] | -0,28 [-0,47; -0,08] |
| yalnız işlem değeri >= 5 M$ | n 18.145; +0,0003 [-0,0059; +0,0062]: SIFIR | n 36.410; -0,0010 [-0,0071; +0,0049]: sıfır | n 57.197; -0,0037 [-0,0092; +0,0022]: sıfır |
| |boşluk| > %40 hariç | -0,0060 [-0,0114; -0,0009]: ayakta | -0,0054 [-0,0103; -0,0004] | -0,0073 [-0,0122; -0,0023] |

Okuma: TERS sonucu 1 - 5 M$ işlem değerli hisselerden geliyor; büyük hisselerde fark sıfır. Etkinin büyüklüğü her durumda anlamlı etkinin (+0,10) yirmide biri.

## 6. ŞARTLAR VE ETİKET (ben / o)

| şart | A200 | A50 | A20 |
|---|---|---|---|
| (a) birleşik alt uç > 0 | HAYIR / HAYIR | HAYIR / HAYIR | HAYIR / HAYIR |
| (b) hiçbir hücre anlamlı ters değil | HAYIR / HAYIR | HAYIR / HAYIR | HAYIR / HAYIR |
| (c) PL1 temiz | EVET / EVET (benim: 200 tekrar, ortalama -0,0002, alt uç > 0 payı %2,0) | EVET / EVET (%3,0) | EVET / EVET (%3,5) |
| (d) gerçek - PL2 alt uç > 0 | EVET (+0,0063 [+0,0010; +0,0113]; 50 tekrar) / HAYIR (+0,0052 [-0,0002; +0,0108]) | EVET / EVET | HAYIR / HAYIR |
| (e) kullanılabilirlik | HAYIR / HAYIR (ham fark alt uç < 0; portföy rastgelelerin %13,5'ini geçiyor, o %13) | HAYIR / HAYIR (%3 / %1) | HAYIR / HAYIR (%49 / %11) |
| (f) en kalabalık ay ve ilk 10 hariç işaret aynı | EVET / EVET | EVET / EVET | EVET / EVET |
| ETİKET | TERS / TERS | TERS / TERS | TERS / TERS |

Etiket kuralı: (c) EVET, (a) HAYIR ve birleşik üst uç < 0 -> TERS (yeni iddia; ayrı ön kayıt ister). (d)'deki A200 ayrışması sınırda ve etiketi değiştirmez. Not: PL2 günleri olay günlerinden de kötü (A200 PL2 ortalaması -0,0125): aynı hisseler ortalamanın altındaki sıradan günlerinde de eşlerinin gerisinde.

## KONTROL LİSTESİ (denetim açısından)
K1 eşler aynı gün, aynı pazar, aynı s60 beşte biri, aynı uzaklık dilimi, olaysız (kendi kodumla yeniden kuruldu): EVET. K2 kesme testi 600 / 0: EVET. K3 geçerli bar V > 0 ve H > L: EVET. K4 15 günlük tekilleştirme + medyan yazılı: EVET. K5 giriş t+1 açılışı: EVET. K6 tek kip (düzeltilmiş); AVR Yahoo düzeltilmiş OHLC, EUR işlem değeri: EVET. K7 yalnız yaşayan hisseler (sınır): EVET (yazıldı). K8 hücre n >= 1.160: EVET. K9 ön kayıt koşudan önce: EVET. K10 kimlik ve ham satır örnekleri elle (BBIO, DGE.L, XRX, BKE, NFE): EVET. K11 bağımsız kodla bütün hücreler: EVET. K12 'ters' sözü yalnız etiket kuralıyla: EVET. K13 yasak dosyalara dokunulmadı, commit yok: EVET. K14 UYGULANMAZ.

## SINIRLAR
ABD evreni yalnız yaşayan hisselerdir; Avrupa yalnız bugünün endeks üyeleri. Açılış fiyatı tek baskıdır, maliyet düşülmedi. Düzeltilmiş seride ortalama, ekranda görülen düzeltilmemiş ortalamadan temettü kadar farklı olabilir. Ön kayıtta belirsiz kalan ve benim seçtiğim yorumlar: s60 beşte biri aynı gün aynı pazarın likit hisseleri içinde; eşin "hiçbir A olayı yok" şartı üç ailenin ham (likiditesiz) bayraklarıyla; tekilleştirme son TUTULAN olaya göre; fiyat >= 1 şartı düzeltilmemiş (bölünme düzeltmeli) kapanışla; portföy ABD + AVR tek portföy, getiri = alınan işlemlerin r toplamı / 10 (bileşiksiz).

## HATA
1. (ölçüm ajanı; süreç / ön kayıt dışı ayıklama) Ön kayıtta olmayan iki ayıklama uygulanmış: Yahoo eylem kaydında aynı gün bölünme / ayrılma olan olay günleri (A200 12, A50 31, A20 36 gün) ve "tamsayı oranlı" boşluk (NFE 2026-01-02). İkisi de savunulabilir veri temizliği (XRX ve BKE'de düzeltilmiş seri sahte boşluk üretiyor; NFE düzeltilmemiş ters bölünme) ama ön kayıtta yok; raporunda SAPMA olarak yazılı mı, raporu okumadığım için bilmiyorum. Sonuca etkisi: yok (M2r farkı 0,00003).
2. (ölçüm ajanı; yorum) Hücre / dönem üyeliği olay günü t yerine giriş günüyle (t+1) seçilmiş; ön kayıt hangisi olduğunu söylemiyor. Etki: yılbaşı sınırında birkaç olay.
3. (açıklanamayan fark) A20'de DGE.L 2020-06-01 tanıma uyuyor, onun listesinde yok. Etki: 1 / 77.548.
4. (ayrışan sayı) A200 (d): benim gerçek - PL2 alt ucum +0,0010 (EVET), onunki -0,0002 (HAYIR). PL2 rastgele gün çekimine duyarlı, sınırda; benim tekrarım 50 (ön kayıt 200). Etiketi değiştirmez.
5. (ayrışan sayı) Portföy toplamları farklı tanımla: A200 onun 0,065 / rastgele %90'lık 4,92 (bileşik olabilir), benim 1,016 / 2,06 (bileşiksiz toplam / 10). Rastgeleleri geçme payı A200 %13 / %13,5, A50 %1 / %3 ama A20 %11 / %49. Üç ailede ikimizde de şart (e) HAYIR; ön kayıt portföy getirisinin nasıl toplanacağını yazmıyor.
6. (benim) İlk kimlik kıyasında 12 / 25 / 35 fazla olay, ayıklama kurallarını bilmediğim için; kural varyantıyla giderildi (hata değil, farkın kaynağı). PL2'yi 200 yerine 50 tekrarla koştum.
7. (veri) Ham ABD panelinde 16.131 |boşluk| > %40 günü var, %96'sı likit değil; likit evrende bölünmeden kaynaklanan sahte boşluk yalnız NFE 2026-01-02 (bir olay, A200 / A50 / A20'de birer kez).
