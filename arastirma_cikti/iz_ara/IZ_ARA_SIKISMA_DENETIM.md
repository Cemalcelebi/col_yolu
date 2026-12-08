# İZ ARAMA DEVRİ 1f — HAFTALIK BOLLINGER SIKIŞMASI + ÜST-ORTA BANT KONUMU: BAĞIMSIZ DENETİM (8 Aralık 2026)

Ön kayıt: `IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md` (+ iş tanımı `IZ_ARA_IS_TANIMI_2026-12-07.md`). Kod: `iz_ara_sikisma_denetim.py` (önek `dsk_`; komutlar `aspn`, `hafta`, `olay`, `kesme`, `olc A|K`). Ara dosyalar: scratchpad `iz_ara/sikisma_denetim/`. Ölçüm ajanının raporu, kontrol dosyası, kodu ve satır / plasebo dosyaları AÇILMADI; yalnız `olay_S_kimlik.csv` ve `aspn.csv` açıldı; `iz_ara_sikisma_sonuc.json` en son, karşılaştırmada açıldı.

**SONUÇ: H1 ve H2 yeniden üretildi; ikisi de TUTMADI (o büyüklükte üstünlük yok). Geleceğe bakma bulunmadı. Şartların EVET / HAYIR dizisi ölçüm ajanınınkiyle birebir aynı.**

## 1. ASPN bilinen cevap kapısı (GEÇTİ, 10 / 10)
2026-04-10 haftası: orta 3,334; üst 3,845; alt 2,823; BW 0,306; pay 0,038 (52 haftanın en dar %4'ü); kapanış 3,34; S ilk kez bu hafta. 04-03 ateşlemez (20 Mart kapanışı 3,06 < orta 3,32); 03-13 ateşlemez (BW 1,212; pay 0,635). 05-01 kapanış 4,27 > üst 4,042. ASPN örneklemden çıkarıldı (eş havuzundan da).

## 2. Olay listesi (kendi kurulumum) ve kimlik kopyasıyla karşılaştırma
Kendi tasarım seçimlerim (ön kayıtta açık olmayanlar): haftalık mum Cuma etiketli, yalnız geçerli günlerden (hacim > 0, en yüksek > en düşük); ABD'de O/H/L/C x (Adj Close / Close); AVR'de verilen fiyatlar (Adj Close yok); fiyatı ya da düzeltilmiş kapanışı <= 0 olan gün geçersiz (veri hatası: CBIO, NFE, VATE'de negatif Adj Close); 2026-08-31 haftası (yarım hafta) atıldı; DV = kapanış x hacim (AVR x Kur), son 20 geçerli günün ortancası; kapanış >= 1 yerel para; "t-2, t-1, t" hissenin kendi geçerli haftaları; s52 = son 52 haftalık log getirinin örneklem sapması; tekilleştirme likit olaylar arasında, 15 takvim haftası (aralık >= 16 hafta).

| | benim | onun | ortak | fazla | eksik |
|---|---|---|---|---|---|
| ABD (benim kuralım A) | 13.454 | 13.313 | 13.303 | 151 | 10 |
| ABD (tekilleştirme likiditeden önce, B) | 13.328 | 13.313 | **13.313** | 15 | 0 |
| AVR (A) | 3.121 | 3.024 | 3.015 | 106 | 9 |
| AVR (B) | 3.083 | 3.024 | 3.019 | 64 | 5 |
| AVR (B + kapanış >= 1 EUR) | 3.030 | 3.024 | 3.019 | 11 | 5 |

Farkın nedeni (örneklerle): (1) ölçüm ajanı tekilleştirmeyi likidite süzgecinden ÖNCE ham S olaylarına göre yapmış (ör. LOGC 2026-01-23: 17 hafta önceki likit olmayan S sayılınca blok kalkıyor); (2) AVR'de kapanış >= 1'i EUR cinsinden uygulamış (pens hisseleri: LLOY.L, VOD.L, ITV.L, CNA.L 2022-07-08 kapanış 79,98 p = 0,95 EUR); (3) kalan 15 ABD + 16 AVR olay (ör. AGL 2026-01-23, CRVO 2020-05-01; BOL.ST, CLN.SW 2020-01-10 kümesi; ATT.L 2020-01-03 likiditesi bende 0,986 M, onda >= 1 M) nedeni bulunamadı; ayrıca 2 + 2 olayı "kirli" diye atmış (tanımı bende yok). İkisi de ön kayıtta yazılı değil ama tanımı değiştirmeyen uygulama seçimleri. Sonuca etkisi: aşağıdaki tabloda iki olay listesi (benim A / onun K) yan yana; etiket değişmiyor.

## 3. H1 ve H2 yeniden üretim (benim kodum; eş = aynı hafta, likit, aynı s52 beşte biri, KONUM, pay > 0,25, önceki 15 haftada ham S yok; en az 5 eş, yoksa komşu dilim: 107 olay)

| ölçü | benim (kendi olaylarım) | benim (onun olayları) | ölçüm ajanı |
|---|---|---|---|
| H1 n | 16.165 | 15.934 | 15.935 |
| H1 M2r birleşik | -0,0007 [-0,0085; +0,0069] | -0,0013 [-0,0090; +0,0062] | -0,0016 [-0,0096; +0,0061] |
| H1 ham 15 hafta fark | +0,22 puan [-0,30; +0,73] | +0,04 [-0,45; +0,50] | +0,04 [-0,41; +0,52] |
| H1 olay ort / ortanca / eş ort | %2,32 / %1,37 / %2,10 | %2,12 / %1,34 / %2,07 | %2,12 / %1,34 / %2,08 |
| H1 PL1 yanlılık / alt>0 payı | -0,0004 / %1 (TEMİZ) | -0,0004 / %1 | +0,0002 / %4,5 (TEMİZ) |
| H1 gerçek - PL2 | +0,022 [+0,014; +0,031] | +0,021 [+0,012; +0,029] | +0,023 [+0,014; +0,031] |
| H1 portföy / rastgele %90 | 2,18 / 5,65 (rastgelenin %52'sinden büyük) | 1,75 / 6,44 | 1,34 / 5,02 |
| H2 n | 15.933 | 15.708 | 15.708 |
| H2 D2X birleşik | -0,06 puan [-0,33; +0,21] | -0,11 [-0,37; +0,16] | -0,08 [-0,35; +0,17] |
| H2 2x payı olay / eş | %1,83 / %1,90 | %1,77 / %1,88 | %1,77 / %1,85 |
| H2 D05 | +0,04 puan [-0,29; +0,39] | +0,03 [-0,30; +0,37] | +0,07 [-0,24; +0,42] |
| H2 ham 26 hafta fark | +0,28 [-0,51; +1,04] | +0,13 [-0,66; +0,86] | +0,11 [-0,59; +0,89] |
| H2 PL1 | -0,0001 puan / %2 (TEMİZ) | -0,005 / %3,5 | -0,006 / %2,5 (TEMİZ) |
| H2 gerçek - PL2 | -0,81 [-1,13; -0,49] | -0,91 [-1,22; -0,58] | -0,86 [-1,17; -0,53] |
| H2 portföy / rastgele %90 | 0,73 / 5,75 (%7) | 0,36 / 5,53 | 0,74 / 4,63 |

Hücreler (benim, onun olayları; M2r): ABD 2014-17 -0,003 (n 3.327; onun -0,002, n 3.326), ABD 2018-22 +0,005 (4.950; +0,004), ABD 2023-26 -0,001 (4.719; -0,002), AVR 2016-19 -0,016 (1.017; -0,019), AVR 2020-22 +0,009 (763; +0,011), AVR 2023-26 -0,018 (1.158; -0,018). Hiçbir hücrede üst uç < 0 yok (iki koşuda da).

Şartlar (iki olay listesinde de, ölçüm ajanıyla aynı):
- H1: (a) HAYIR, (b) EVET, (c) EVET, (d) EVET, (e) HAYIR (ham alt uç < 0; portföy rastgele %90'ın altında; olay ortancası > 0), (f) HAYIR (en büyük 10 olay çıkınca ham fark eksiye dönüyor: -0,06 puan). Üst uç +0,007 < +0,10 -> **TUTMADI (o büyüklükte üstünlük yok)**.
- H2: (a) HAYIR, (b) EVET, (c) EVET, (d) HAYIR (gerçek - PL2 ters: aynı hisseler olaysız konum haftalarında eşlerinden daha sık ikiye katlıyor), (e) HAYIR, (f) HAYIR, (g) EVET (D05 üst uç +0,39 <= +2). Üst uç +0,21 puan < +5 -> **TUTMADI (o büyüklükte üstünlük yok)**.

Not (H1 (d)): gerçek - PL2 anlamlı artı, ama nedeni olay değil PL2: aynı hisselerin olaysız konum haftaları eşlerinin altında kalıyor (PL2 ort -0,023); olayın kendisi eşinden farksız.

## 4. Geleceğe bakma
- Kesme testi (ölçüm ajanının 200 rastgele olayı, tohum 7): t'den sonrası silinince S, pay, s52, DV20 200 / 200 aynı.
- Bant, pay (52 BW), s52, DV20 yalnız t'ye kadarki geçerli haftalardan; giriş t+1 haftasının ilk geçerli gün açılışı (düzeltilmiş).
- Yapısal sınır (iki kodda ortak): Yahoo kapanışı sonradan bölünme düzeltmeli; "kapanış >= 1" ve DV bugünkü düzeltmeyle hesaplanıyor (ters bölünme yapan hissede geçmiş fiyat yüksek görünür). Etkisi küçük; ölçüme sızıntı sayılmadı.

## 5. Çürütme (benim kendi olaylarım; parantezde onun olayları)
| kol | H1 M2r | H2 D2X (puan) |
|---|---|---|
| en kalabalık ay (2023-07, 314 olay) hariç | -0,0004 [-0,008; +0,008] | -0,05 [-0,32; +0,23] |
| en büyük 10 olay hariç (ham) | -0,06 puan [-0,54; +0,39] | -0,11 [-0,84; +0,58] |
| yalnız >= 5 M$ / 5 M EUR (olay + eş) | -0,0009 [-0,010; +0,008], n 12.497 (-0,0010; onun B8 -0,0011) | -0,08 [-0,33; +0,20] (onun -0,06) |
| eş = aynı hafta, aynı oynaklık dilimi, koşulsuz sıradan hisse | +0,0029 [-0,0026; +0,0079] (+0,0025; onun +0,0044) | -0,13 [-0,33; +0,07] (-0,17; onun -0,21); ham fark +0,75 puan [+0,20; +1,30] |
| bölünme (eylem.parquet) ya da günlük |ln| > 0,7 sıçrama içeren pencere hariç (544 + 211 olay) | +0,0008 [-0,007; +0,008] | -0,10 [-0,37; +0,16] |
| yalnız sıçramalı pencereler (211) | -0,069 [-0,116; -0,021] | +0,76 [-2,9; +4,6] |
| tek hücre hariç (6 kol) | hepsinde aralık sıfırı kesiyor | hepsinde aralık sıfırı kesiyor |

Düşüş sonrası dip alt kümesi (kapanış / son 104 haftanın en yüksek kapanışı <= 0,5; eşler ana eşler, dipte olmaları şart değil):
- H1: n 1.270, M2r -0,015 [-0,032; +0,002] (onun olaylarıyla -0,019 [-0,035; -0,003]; ölçüm ajanı B4 -0,022 [-0,038; -0,006], n 1.141): eşlerinden iyi değil, hafif kötü.
- H2: D2X +1,35 puan [+0,04; +2,94] (onun olaylarıyla +0,92 [-0,36; +2,33]; ajan +0,91 [-0,40; +2,50]).
- Mutlak (26 hafta): ikiye katlayan olay %7,9, eş %6,6; yarıya inen olay %16,4, eş %12,0 (onun olaylarıyla %7,5 / %6,6 ve %16,0 / %11,9). Dipte iki kuyruk birlikte büyüyor; yarıya inme farkı ikiye katlama farkından büyük. Bilgi kolu; karar değil.
- Dip olmayan: H1 +0,0004, H2 -0,18 puan (aralıklar sıfırı kesiyor).

## 6. Denetçi kararı
- H1: yeniden üretildi (M2r -0,0007 / -0,0013 karşı -0,0016; aralıklar örtüşüyor), sızıntı yok, şartlar aynı, çürütmede de sıfır: **TUTMADI (o büyüklükte üstünlük yok)**.
- H2: yeniden üretildi (D2X -0,06 / -0,11 puan karşı -0,08), sızıntı yok, şartlar aynı: **TUTMADI (o büyüklükte üstünlük yok)**.
- ASPN türü sonucu (sıkışma + üst-orta konumdan sonra %100) bu nüfusta genel değil: 26 haftada ikiye katlama payı olayda %1,8, benzer konumlu eşte %1,9.

## SINIRLAR
ABD evreni yalnız yaşayan hisselerdir (batanlar yok: yarıya inme ve sıfırlanma payı eksik ölçülür; 26 ve 52 haftalık satırlarda etkisi daha büyük). Avrupa yalnız bugünün endeks üyeleri. Sıkışma payı hissenin kendi geçmişine göredir: sert düşüşten 20 hafta sonra bant kendiliğinden daralır (ASPN böyle); bu yüzden B4 ayrı yazılır. Eşikler (0,10; 3 hafta; 52 hafta) ana modelce ASPN'ye bakılarak yazıldı; Cemal itiraz ederse değişir. Maliyet düşülmedi. Sonuç bir olasılık tablosudur; öneri değildir. Denetçi kalibrasyonu ve olasılık tablosunun tamamını yeniden koşmadı (altı denetim adımında yok); PL1 ve PL2 200'er tekrar.

## KONTROL LİSTESİ (denetime uyan maddeler)
| kod | yanıt | kanıt |
|---|---|---|
| K1 | EVET | eşler aynı hafta, aynı s52 beşte biri, KONUM, sıkışmasız; PL1 temiz (H1 -0,0004 / %1; H2 %2); sıradan hisse eşi ayrıca |
| K2 | EVET | kesme testi 200 / 200; bütün göstergeler geriye dönük pencere |
| K3 | EVET | geçerli gün hacim > 0 ve en yüksek > en düşük; ek olarak fiyat <= 0 gün atıldı |
| K4 | EVET | 15 hafta tekilleştirme; medyan yazıldı |
| K5 | EVET | giriş t+1 haftasının ilk geçerli gün açılışı |
| K6 | EVET | ABD tek kip (düzeltilmiş); AVR verilen fiyat; bölünme / sıçrama pencereleri çürütmede ayrıldı |
| K7 | EVET | yaşayan hisse sınırı yazıldı |
| K8 | EVET | n büyük; hücreler yazıldı |
| K9 | EVET | ön kayıt tanımı uygulandı; uygulama seçimleri yazıldı |
| K10 | EVET | ASPN bilinen cevap 10 / 10; kimlik kopyasıyla olay olay karşılaştırma |
| K11 | EVET | birleşik, hücre, ham, PL1, PL2, portföy bağımsız kodla |
| K12 | EVET | sayı ve yorum ayrı |
| K13 | EVET | yasak dosyalara dokunulmadı; commit yok; e-posta / anahtar yok |
| K14 | UYGULANMAZ | öneri işi değil |

## HATA
1. (kendi hatam, düzeltildi) İlk `olc` koşusu PL1, PL2, portföy ve çürütme adımlarından sonra çöktü: satır tablosunda sembol sütununun adı `sem` pandas'ın `DataFrame.sem` yöntemiyle çakıştı. Sütun `sembol` yapıldı, iki koşu baştan yeniden koşuldu; sabit tohumlarla bütün sayılar ilk koşuyla aynı çıktı.
2. (kendi tasarım değişikliğim) Fiyatı / düzeltilmiş kapanışı <= 0 olan günleri geçersiz sayma kuralı, kimlik karşılaştırmasında CBIO / NFE / VATE'de negatif Adj Close görüldükten sonra, ölçümden ÖNCE eklendi (5 olay değişti).
3. (ölçüm ajanı, ön kayıtta yazılı olmayan seçim) Tekilleştirme likiditeden önce ham S'ye göre: ABD'de 141 olay farkı (benim 13.454, onun 13.313). Etiket değişmiyor.
4. (ölçüm ajanı, ön kayıtta yazılı olmayan seçim) AVR'de "kapanış >= 1" EUR cinsinden (pens hisseleri çıkıyor; yaklaşık 50 olay). Ön kayıt "kapanış >= 1" diyor, birim yazmıyor; iki okuma da savunulabilir. Etiket değişmiyor.
5. (açıklanamayan fark) 15 ABD + 16 AVR olay ve onun 2 + 2 "kirli" olayı.
6. (sayı ayrışmaları; hiçbiri şart / etiket değiştirmiyor) H1 M2r -0,0007 (benim olaylar) / -0,0013 (onun olayları) karşı -0,0016; H2 D2X -0,06 / -0,11 karşı -0,08 puan; H1 gerçek - PL2 +0,021 karşı +0,023; H1 portföy 2,18 / 1,75 karşı 1,34 ve rastgele %90 5,65 / 6,44 karşı 5,02; H2 portföy 0,73 / 0,36 karşı 0,74 (portföy yuva boşalma günü ve eşit giriş günündeki sıra kuralı farklı; sıra karıştırmalı aralık iki kodda da çok geniş: H1 0,3 - 9,2); B4 dip n 1.227 (onun olayları) karşı 1.141 (104 hafta tepe tanımı: bende 104 haftadan kısa geçmişte eldeki en yüksek; onda büyük olasılıkla tam 104 hafta şartı); dip H2 kendi olaylarımla alt uç +0,04 puan (sıfırın hemen üstü), onun olaylarıyla -0,36: bu alt küme bulgusu olay listesine duyarlı, kırılgan.
7. Ölçüm ajanının json'unda ASPN için t = 2017-07-07 (likit değil) ve 2022-11-18, 2023-07-21, 2025-07-18, 2026-04-10 olayları sayılıyor (sayaç "aspn": 4); ölçümden çıkarılmış. Uyumlu.
