# İZ ARAMA DEVRİ 1f — HAFTALIKTA BOLLINGER SIKIŞMASI + ÜST-ORTA BANT ARASI KONUM: RAPOR (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md (8f7e104) + IZ_ARA_IS_TANIMI_2026-12-07.md; uygulama ayrıntıları IZ_ARA_SIKISMA_KONTROL.md (U1-U22). Kod: iz_ara_sikisma.py (koşudan önce depoda 8c085c4, 05:41:53; gerçek koşu 05:45-05:50; kod koşudan sonra değişmedi). Sonuç: iz_ara_sikisma_sonuc.json. Satırlar: IA_SCR/sikisma/ (satir_H1.csv, satir_H2.csv, olay_S_kimlik.csv, pl2_olay_H*.csv; repoya girmez).

Sıra: kontrol kapısı -> ASPN kapısı (10 / 10) -> sentetik test + kesme testi (geçti) -> olay tablosu (getiri okunmadan) + kimlik kopyası -> PL1 + kalibrasyon -> PL2 -> sonuç matrisleri sentetik rastgele değerlerle değiştirilmiş KURU koşu (yalnız hata / süre denetimi; gerçek getiri okunmadı) -> gerçek ölçüm BİR KEZ -> olasılık tablosu, portföy, bilgi kolları.

## BULGU TABLOSU

### Olay sayıları (pazar x hücre; giriş yılına göre)

| | ABD 2014-17 | ABD 2018-22 | ABD 2023-26 | AVR 2016-19 | AVR 2020-22 | AVR 2023-26 | toplam |
|---|---|---|---|---|---|---|---|
| H1 (15 hafta) | 3.326 | 4.949 | 4.719 | 1.019 | 765 | 1.157 | 15.935 |
| H2 (26 hafta) | 3.326 | 4.949 | 4.524 | 1.019 | 765 | 1.125 | 15.708 |

Atılanlar: ABD tekil ham olay 17.887 -> likit değil 4.570, ASPN 4, ölçülemez (giriş / çıkış haftası yok ya da kesik) H1 317 / H2 512, sahte hareket penceresi 2, eşsiz 0. AVR 3.689 -> likit değil 665, ölçülemez H1 81 / H2 113, sahte hareket 2. Eş sayısı ortancası 65; komşu dilime düşen 87 olay. Kimlik kopyası (ölçülebilirlikten bağımsız ana olaylar): 16.337 satır.

### H1 — 15 haftalık M2r (yön yukarı; anlamlı etki +0,10)

- Birleşik: n 15.935, M2r -0,0016 [-0,0096; +0,0061], p 0,68, medyan 0,000; ay kümesi 145.
- Pazar: ABD n 12.994, +0,0004 [-0,0085; +0,0088]; AVR n 2.941, -0,0105 [-0,0245; +0,0036].
- Hücreler: ABD 2014-17 -0,0020 [-0,0178; +0,0145]; ABD 2018-22 +0,0044 [-0,0124; +0,0197]; ABD 2023-26 -0,0021 [-0,0118; +0,0094]; AVR 2016-19 -0,0186 [-0,0383; +0,0016]; AVR 2020-22 +0,0115 [-0,0193; +0,0470]; AVR 2023-26 -0,0179 [-0,0424; +0,0065]. Anlamlı ters hücre yok.
- PL1 (200): ortalama M2r +0,0002; "alt uç > 0" payı %4,5: TEMİZ.
- Kalibrasyon (PL1 olaylarına gömülü): etkisiz yanlış alarm %4; +%5 (15 hafta) yakalama %100 (gömülü ortalama M2r +0,101); +%10 yakalama %100 (+0,187).
- PL2 (aynı hisse, KONUM tutan olaysız hafta, 200): PL2 ortalama M2r -0,0239; gerçek - PL2 +0,0229 [+0,0144; +0,0312] (n 15.801; 134 olayda uygun hafta yok).
- Ham 15 hafta getiri: olay ortalaması +%2,12, ortancası +%1,34, artıda biten %53,3; eş ortalaması +%2,08; fark +0,04 puan [-0,41; +0,52].
- Portföy (10 yuva, 15 hafta tut): +%133,9 (420 işlem); 200 rastgele eş portföyü ortalama +%253,7, %90'lık +%502,0; olay portföyü rastgelelerin %34'ünden büyük; sıra karıştırmalı aralık [+%31,2; +%920,5]. Pazar ayrı: ABD +%158,7 (rastgele %90'lık +%364,4), AVR +%103,4 (+%184,0).
- (f): en kalabalık ay (2023-07, 314 olay) çıkınca M2r -0,0012 (işaret aynı); ham farkı en büyük 10 olay çıkınca ham fark -0,16 puan (işaret DEĞİŞTİ: +0,04 -> -0,16).

| Şart | H1 |
|---|---|
| (a) birleşik alt uç > 0 | HAYIR (-0,0096) |
| (b) n >= 30 hücrede üst uç < 0 yok | EVET |
| (c) PL1 temiz | EVET |
| (d) gerçek - PL2 alt uç > 0 | EVET (+0,0144) |
| (e) kullanılabilirlik (ham fark alt uç > 0; ortanca > 0; portföy > rastgele %90) | HAYIR (alt uç -0,41 puan; ortanca +%1,34; portföy %34'lük) |
| (f) ay hariç ve ilk 10 hariç işaret | HAYIR (ilk 10 hariç ham fark işareti değişti) |

Önerilen etiket H1: **TUTMADI (o büyüklükte üstünlük yok)** — (a) HAYIR ve birleşik üst uç +0,0061 < +0,10.

### H2 — 26 haftada ikiye katlama (D2X) ve yarıya inme (D05)

- Birleşik D2X: n 15.708, -0,08 puan [-0,35; +0,17], p 0,55. ABD n 12.799, -0,06 [-0,37; +0,27]; AVR n 2.909, -0,16 [-0,36; +0,03].
- Hücreler (puan): ABD 2014-17 +0,06 [-0,21; +0,38]; ABD 2018-22 +0,16 [-0,36; +0,75]; ABD 2023-26 -0,39 [-1,00; +0,25]; AVR 2016-19 -0,17 [-0,45; +0,12]; AVR 2020-22 -0,04 [-0,51; +0,47]; AVR 2023-26 -0,22 [-0,57; +0,07]. Anlamlı ters hücre yok.
- D05: +0,07 puan [-0,24; +0,42]; hücrelerde ABD 2023-26 +0,87 [+0,22; +1,57] (bu hücrede yarıya inme eşlerden sık); öteki hücreler sıfırı kesiyor.
- Mutlak (26 hafta içinde en yüksek kapanış >= 2 x giriş): olay %1,77, eş %1,85 (ABD %2,13 / %2,19; AVR %0,17 / %0,33). Yarıya inme: olay %4,38, eş %4,31 (ABD %5,08 / %4,93; AVR %1,31 / %1,59).
- PL1 (200): ortalama D2X -0,006 puan; "alt uç > 0" payı %2,5: TEMİZ. D05 plasebosu -0,001 puan.
- Kalibrasyon: etkisiz yanlış alarm %1,5; +3 puan yakalama %100; +5 puan %100.
- PL2: PL2 ortalama D2X +0,80 puan; gerçek - PL2 -0,86 puan [-1,17; -0,53] (n 15.574).
- Ham 26 hafta getiri: olay ortalaması +%4,55, ortancası +%2,65, artıda biten %54,6; eş +%4,45; fark +0,11 puan [-0,59; +0,89].
- Portföy (26 hafta tut): +%73,9 (240 işlem); rastgele ortalama +%280,9, %90'lık +%462,9; olay portföyü rastgelelerin %9'undan büyük; karıştırmalı aralık [-%3,8; +%418,0]. ABD +%152,1 (rastgele %90'lık +%552,9), AVR +%57,9 (+%140,0).
- (f): en kalabalık ay çıkınca D2X -0,06 puan (işaret aynı); ham farkı en büyük 10 olay çıkınca -0,23 puan (işaret DEĞİŞTİ).

| Şart | H2 |
|---|---|
| (a) birleşik alt uç > 0 | HAYIR (-0,35 puan) |
| (b) n >= 30 hücrede üst uç < 0 yok | EVET |
| (c) PL1 temiz | EVET |
| (d) gerçek - PL2 alt uç > 0 | HAYIR (-1,17 puan) |
| (e) kullanılabilirlik | HAYIR (ham fark alt uç -0,59 puan; portföy %9'luk) |
| (f) ay hariç ve ilk 10 hariç işaret | HAYIR (ilk 10 hariç ham işaret değişti) |
| (g) D05 üst uç <= +2 puan | EVET (+0,42) |

Önerilen etiket H2: **TUTMADI (o büyüklükte üstünlük yok)** — (a) HAYIR ve birleşik üst uç +0,17 puan < +5 puan.

Avrupa ölçüldü (n 2.941 / 2.909); ABD-ADAY yolu gerekmedi.

## OLASILIK TABLOSU (olay / eş; mutlak paylar)

| Satır | n | Olay | Eş |
|---|---|---|---|
| 15 hafta: önce +%20 gören (haftalık kapanış) | 15.935 | %21,0 | %21,4 |
| 15 hafta: önce -%20 gören | 15.935 | %17,7 | %17,5 |
| 15 hafta: hiçbiri | 15.935 | %61,3 | %61,1 |
| 15. hafta getirisi ortalama | 15.935 | +%2,12 | +%2,08 |
| 15. hafta getirisi ortanca (eş: olay başına eş ortancalarının ortalaması) | 15.935 | +%1,34 | +%0,56 |
| 15. haftada artıda biten | 15.935 | %53,3 | %53,7 |
| 26 hafta: +%50 gören | 15.708 | %7,9 | %8,4 |
| 26 hafta: +%100 gören | 15.708 | %1,8 | %1,8 |
| 26 hafta: -%30 gören | 15.708 | %15,1 | %15,6 |
| 26 hafta: -%50 gören | 15.708 | %4,4 | %4,3 |
| 26. hafta kapanışında ikiye katlamış | 15.708 | %1,0 | %1,0 |
| 26. hafta kapanışında yarıda | 15.708 | %2,2 | %2,3 |
| 52 hafta: +%100 gören (verisi yeten) | 14.620 | %4,8 | %5,3 |
| 52 hafta: -%50 gören | 14.620 | %10,0 | %9,9 |
| 8 hafta içinde ilk kırılım: üst bandın üstünde kapanış | 15.935 | %46,6 | %29,7 |
| 8 hafta: alt bandın altında kapanış | 15.935 | %19,4 | %8,6 |
| 8 hafta: kırılım yok | 15.935 | %34,0 | %61,7 |
| Yönsüz hareket: ortalama |z| | 15.935 | 0,786 | 0,786 |

Okuma (sayıdan ayrı): sıkışmış bant, dar olduğu için 8 hafta içinde iki yöne de daha sık delinir (üst %46,6 / %29,7; alt %19,4 / %8,6); ama 15 haftalık hareketin büyüklüğü (|z|) ve yönü eşlerle aynıdır.

## BİLGİ KOLLARI (karar değil; seçilen sayı sonuç değildir)

| Kol | n (H1) | M2r [%95] | ham 15h olay / eş | n (H2) | D2X puan [%95] |
|---|---|---|---|---|---|
| B1 konum 1 hafta | 22.578 | -0,0012 [-0,0083; +0,0059] | +%2,20 / +%2,20 | 22.223 | -0,12 [-0,32; +0,06] |
| B1 konum 5 hafta | 10.527 | +0,0004 [-0,0077; +0,0080] | +%2,46 / +%2,22 | 10.395 | -0,14 [-0,42; +0,18] |
| B2 pay <= 0,05 | 11.430 | +0,0008 [-0,0069; +0,0085] | +%2,08 / +%1,94 | 11.297 | -0,07 [-0,40; +0,25] |
| B2 104 hafta pay <= 0,10 | 11.045 | -0,0044 [-0,0130; +0,0039] | +%1,64 / +%1,81 | 10.901 | +0,02 [-0,26; +0,32] |
| B2 mutlak BW < 0,15 | 5.688 | -0,0010 [-0,0134; +0,0119] | +%1,62 / +%1,66 | 5.651 | -0,08 [-0,19; +0,03] |
| B2 mutlak BW 0,15-0,30 | 7.342 | +0,0012 [-0,0078; +0,0107] | +%2,24 / +%2,14 | 7.250 | -0,11 [-0,38; +0,17] |
| B2 mutlak BW > 0,30 | 2.905 | -0,0100 [-0,0226; +0,0021] | +%2,80 / +%2,77 | 2.807 | +0,03 [-1,01; +1,14] |
| B3 yalnız sıkışma (son üç kapanış ORTA altı; eş sıradan) | 15.004 | +0,0063 [-0,0018; +0,0140] | +%3,22 / +%2,79 | 14.727 | -0,34 [-0,56; -0,12] |
| B3 yalnız konum (sıkışma yok; eş sıradan) | 50.561 | +0,0141 [+0,0064; +0,0211] | +%3,12 / +%2,38 | 49.466 | -0,13 [-0,35; +0,11] |
| B3 S olayları, eş sıradan hisse | 15.935 | +0,0044 [-0,0009; +0,0099] | +%2,12 / +%1,85 | 15.708 | -0,21 [-0,43; +0,00] |
| B4 düşüş sonrası dip (kapanış / 104h tepe <= 0,5) | 1.141 | -0,0222 [-0,0383; -0,0063] | +%1,70 / +%1,46 | 1.105 | +0,91 [-0,40; +2,50] |
| B4 dip değil | 13.587 | -0,0006 [-0,0091; +0,0082] | +%2,05 / +%2,11 | 13.401 | -0,20 [-0,46; +0,06] |
| B5 kırılım onayı (SK; eş: o hafta ÜST üstü kapatan sıkışmasız) | 7.271 | +0,0009 [-0,0079; +0,0094] | +%1,91 / +%1,89 | 7.153 | -0,40 [-0,73; -0,06] |
| B6 hacim oranı < 0,75 | 4.466 | -0,0021 [-0,0140; +0,0093] | +%1,89 / +%1,77 | 4.407 | -0,15 [-0,71; +0,36] |
| B6 hacim oranı 0,75-1,25 | 9.837 | -0,0019 [-0,0103; +0,0063] | +%2,14 / +%2,14 | 9.710 | -0,09 [-0,33; +0,16] |
| B6 hacim oranı > 1,25 | 1.632 | +0,0017 [-0,0155; +0,0182] | +%2,65 / +%2,57 | 1.591 | +0,22 [-0,57; +1,04] |
| B7 kapanış 50h ortalama üstü | 12.675 | +0,0025 [-0,0064; +0,0112] | +%2,49 / +%2,31 | 12.497 | -0,23 [-0,51; +0,03] |
| B7 kapanış 50h ortalama altı | 3.260 | -0,0175 [-0,0309; -0,0034] | +%0,71 / +%1,20 | 3.211 | +0,52 [-0,00; +1,08] |
| B7 kapanış 200h ortalama altı | 3.012 | -0,0241 [-0,0384; -0,0092] | +%0,86 / +%2,09 | 2.945 | -0,36 [-0,94; +0,23] |
| B8 işlem değeri >= 5 M (olay ve eş) | 12.468 | -0,0011 [-0,0097; +0,0072] | +%2,13 / +%2,20 | 12.299 | -0,06 [-0,33; +0,19] |
| B9 ABD kaçınma işareti var | 525 | -0,0211 [-0,0453; +0,0030] | +%3,18 / +%2,90 | 508 | -0,16 [-2,01; +1,91] |
| B9 ABD kaçınma işareti yok | 12.469 | +0,0013 [-0,0073; +0,0095] | +%2,14 / +%2,03 | 12.291 | -0,05 [-0,35; +0,24] |

Not: Cemal'in ASPN türü (sert düşüşten sonra dipte sıkışma; B4) H1'de eşlerinden ZAYIF (-0,022), H2'de aralık geniş (+0,91 puan [-0,40; +2,50]; n 1.105).

## ASPN KAPISI ve ASPN'NİN KENDİ SAYILARI

Kapı (ayrı indirilen Yahoo serisi 2022-06-01 .. 2026-12-07, düzeltilmemiş; 10 / 10 tuttu): 2026-04-10 orta 3,334, üst 3,845, alt 2,823, BW 0,306, pay 0,038 (2 / 52), kapanış 3,34, S ilk kez bu hafta; 2026-04-03 ateşlemez (03-20 kapanışı 3,06 < orta 3,32); 2026-03-13 ateşlemez (BW 1,212; pay 0,635); 2026-05-01 kapanış 4,27 > üst 4,04.

ASPN panelde 5 tekil olay (örneklem dışı): 2017-07-07 (likit değil); 2022-11-18 H1 M2r -0,31, 15h getiri -%18,1 / eş +%5,0, 26 haftada ikiye katlamadı (eş payı %3,8); 2023-07-21 H1 M2r +0,42, +%14,0 / eş -%20,6, 26h +%50,9, ikiye katlamadı; 2025-07-18 H1 M2r -0,03, +%9,7 / eş +%24,0, 26h -%53,2; 2026-04-10 (Cemal'in imleci) H1 M2r +0,39, 15h +%41,1 / eş -%6,9 (47 eş); H2 ölçülemez (26. hafta kesikten sonra).

## PLASEBO

PL1 H1 temiz (ortalama +0,0002; pay %4,5); PL1 H2 temiz (-0,006 puan; pay %2,5). Kalibrasyon yanlış alarm %4 / %1,5; gömülü +%5 / +3 puan %100 yakalandı (n büyük). PL2: aynı hisseler KONUM tutan olaysız haftalarda eşlerinden H1'de geride (-0,024), H2'de biraz önde (+0,80 puan); bu yüzden "gerçek - PL2" H1'de artı (+0,023), H2'de eksi (-0,86 puan). İkisi de birleşik ölçüyü (a) değiştirmez.

## SINIRLAR

ABD evreni yalnız yaşayan hisselerdir (batanlar yok: yarıya inme ve sıfırlanma payı eksik ölçülür; 26 ve 52 haftalık satırlarda etkisi daha büyük). Avrupa yalnız bugünün endeks üyeleri. Sıkışma payı hissenin kendi geçmişine göredir: sert düşüşten 20 hafta sonra bant kendiliğinden daralır (ASPN böyle); bu yüzden B4 ayrı yazılır. Eşikler (0,10; 3 hafta; 52 hafta) ana modelce ASPN'ye bakılarak yazıldı; Cemal itiraz ederse değişir. Maliyet düşülmedi. Sonuç bir olasılık tablosudur; öneri değildir.

Ek (uygulama): fiyat 2026-08-31'de kesik; 31 Ağustos'u içeren kısmi hafta ızgaradan atıldı (son hafta 2026-08-28). ABD'de günlük x3 sıçrama günü 959 (bilgi; atılmadı; ön kayıtta böyle bir kural yok); Yahoo eylemine göre düzeltilmemiş bölünme yalnız 3 gün (ABD), AVR'de kural 5 gün işaretledi; penceresi bunlara değen 2 + 2 olay atıldı. AVR fiyat eşiği Close x Kur >= 1 EUR. Portföy getirileri bileşik ve tek sıraya çok duyarlı (karıştırmalı aralık çok geniş). Olasılık tablosu haftalık kapanışla.

## KONTROL LİSTESİ

IZ_ARA_SIKISMA_KONTROL.md (14 satır; K14 UYGULANMAZ, kalanı EVET; her komut başında ik_kontrol_kapisi geçti). Denetim karşılığı: K2 kesme testi 200 olayda fark 0; K10 3 olayın haftalık mumu günlük ham satırlardan elle kuruldu (3 / 3 aynı); K11 iki pazar x hücrenin (ABD 2018-22, AVR 2023-26) H1 ve H2 ortalaması satır dosyasından bağımsız kodla yeniden üretildi (aynı) ve 6 rastgele satırın 15 haftalık getirisi ham fiyat dosyalarından ayrı kodla yeniden hesaplandı (6 / 6 aynı); K13 e-posta / anahtar taraması temiz, defter ve cetvel dosyalarına dokunulmadı.

## HATA

1. (test kurgusu; kendi) Sentetik günlük seri ilk yazımda Cuma'dan başlıyordu; 5 günlük paketler Cuma-Perşembe haftalarına bölündüğü için pozitif örnek yakalanmadı. Başlangıç Pazartesi'ye alındı. Tanım değişmedi.
2. (test kurgusu; kendi) İkinci yazımda "dar evre" sabit genişlikteydi; BW(t) son 52 haftanın en darında değildi (pay 0,15). Dar evre giderek daralan yapıldı; pozitif yakalandı, üç negatif (orta altı; geniş bant; konum 2 hafta) yakalanmadı. Tanım değişmedi.
3. (uygulama ayrıntısı; ölçümden önce) U8 ABD sahte hareket kuralına "yalnız |ln R| >= ln 1,25" eklendi (pay temettüleri %5 gibi oranlarda gerçek günlük hareketten ayrılamaz); olay tablosundan önce KONTROL'e yazıldı.
4. (süreç notu) Gerçek koşu tek seferlik olduğu için çökme riskine karşı önce sonuç matrisleri SENTETİK rastgele değerlerle değiştirilmiş kuru koşu yapıldı (IA_SCR/sikisma/kuru/; çıktı basılmadı, gerçek getiri okunmadı). Kuru koşuda bir kod hatası çıkmadı.
5. (gösterim) Olasılık tablosunda eş ortancası, olay başına eş ortancalarının ortalamasıdır (havuzlanmış ortanca değil); 52 haftalık satırlarda eşler de 52 haftası ölçülebilenlerle sınırlıdır.
6. (yorum riski) PL2 H1'de "gerçek - PL2" anlamlı artı çıktı; bu, olayın kendisinin değil aynı hisselerin olaysız KONUM haftalarında eşlerinden geride kalmasının sonucudur; (a) tutmadığı için karara etkisi yok, ADAY dili kullanılmadı.
Bulunan veri hatası: yok (ASPN kapısı, kesme, elle mum ve 6 satır yeniden hesap tuttu).
