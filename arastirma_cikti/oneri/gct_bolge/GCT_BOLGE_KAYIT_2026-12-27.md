# GCT üç bölge, kural taslağı ve altı hisse (26 - 27 Aralık 2026)

ÇALIŞMA KAYDIDIR: ön kayıtsız BİLGİ sayımı; onay seti değil, ölçülmüş işaret değil, öneri değil.
Tek hissede (GCT) Cemal'in geriye bakışla çizdiği üç bölge; ad ve sonrası görünürken çizildi.

## Cemal'in sözleri
- 26 Aralık 2026 (GCT 1 yıllık, haftalık mumlu ekran, üç daire): "Sırada bir hisede bile seçili bölgelerdeki dip savunması ve küçük mumlar var ama bütün testlerde bir üstünlük u k diyor acaba bu bölge benim göz ölçeğim M vsrn koda yapıştır bakayım haftalikda bu bölgelerden sonra ne nolmus"
- "Bence fiyat versi yap ana mumların oluşturduğu şekile yoğunlaş"
- (GCT + YEOTK gün içi ve haftalık ekranlarıyla) "O zaman bu bölgelerin ortak farklı bölümleri kural yap"
- "Bekleme Sana büyük bir görev vereyim aşağdaki hisselerden hsngisilerinde bunlara benziyen bir dip var": Freeport-McMoRan (FCX), Schneider Electric (SU.PA), ABB (ABBN) veya Siemens Energy (ENR), Dürr AG (DUE), (alternatif: Lead Intelligent)
- 27 Aralık 2026, deftere ve main'e yazma sorusuna: "yaz"

## Veri
- GCT: günlük, 24 Aralık 2025 - 24 Aralık 2026 (251 gün; Quiver Quantitative). FCX: 1 Mayıs - 24 Aralık 2026 (Quiver).
- Dürr (Xetra), Siemens Energy (Xetra; 11 Aralık'ta bitiyor), Schneider (Viyana hattı, ince işlem; 12 - 13 ve 26 Ekim yok), ABB (Zürih): stockanalysis.com geçmiş fiyat sayfaları, Ağustos / Eylül 2026'dan beri.
- Lead Intelligent: yalnız 30 Eylül 2026'ya kadar eski kopya bulundu; değerlendirilmedi.
- Yahoo bu ortamdan kapalıydı; fiyatlar web sayfalarından okundu. Paket: fiyat_gunluk.csv.gz (772 satır). YEOTK ekranları yalnız gözle okundu (BIST verisi bu oturumda yoktu).

## Yeniden üretim
    python3 -I ac.py <klasör>
    python3 -I gct_hafta.py <klasör>/gct/gct_gunluk.csv <klasör>/gct/gct_hafta.csv
    python3 -I gct_sekil.py <klasör>/gct/gct_hafta.csv <klasör>/gct/sekil.png
    python3 -I gct_kural.py <klasör>/gct/gct_hafta.csv
    python3 -I alti.py <klasör> ; python3 -I alti2.py <klasör> ; python3 -I alti_ciz.py <klasör>
Grafikler (png) depoda tutulmaz; gct_sekil.py ve alti_ciz.py yeniden üretir.
27 Aralık'ta paketten yeniden koşuldu: haftalık dosya ve altı hisse çıktısı ilk koşuyla birebir aynı.

## Bölgeler (ana modelin ekrandan okuması; uçlar Cemal'in onayını bekler)
- 1: 6 Mart - 10 Nisan 2026 (6 hafta): sıçrama sonrası düz raf. TÜR: RAF.
- 2: 15 Mayıs - 24 Temmuz 2026 (11 hafta): %40 düşüş sonrası çanak; en dip dört hafta 31,1 - 31,5. TÜR: DİP.
- 3: 14 Ağustos - 6 Kasım 2026 (13 hafta): sıçrama sonrası basamak basamak yükselen raf. TÜR: RAF.

## Ortak ve farklı kısımlar (sayıyla)
ORTAK (üçünde de): taban tutuluyor (ikinci yarının en dibi / ilk yarının en dibi 1,021; 1,002; 1,072); gövdelerden kutu hissenin normal haftalık mumunun 2,5 katını aşmıyor; bölge büyük yeşil haftayla bitiyor (+%16, +%21, +%14).
FARKLI: gövde küçüklüğü (1. ve 3. bölgede gövde ortancası yılın 0,46 ve 0,25 katı; 2. bölgede 1,36 katı, küçük gövdeli hafta 0 / 11); yer (2. bölge düşüş sonrası dipte, 1. ve 3. sıçrama sonrası rafta); yön (1. düz, 2. çanak, 3. yukarı eğimli); sonrası (1. bölge 8 haftada -%29 ve raf dibinin altına indi; 2. bölge +%46; 3. bölge 4 haftada +%23).

## Kural taslağı (KURAL DEĞİL; ana modelin yazımı)
Her hafta, 6 - 20 haftalık en uzun pencere: (a) gövdelerden kutu yüksekliği <= 2,50 x pencereden önceki haftalık mum boyu ortancası; (b) ikinci yarının en dibi >= 0,99 x ilk yarının en dibi; (c) son kapanış kutunun üst yarısında.
Tür: öncesinde düşüş varsa DİP, sıçrama varsa RAF.
GCT'de: karar verilebilen 44 haftanın 27'sinde açık (%61): ÇOK GEVŞEK. Cemal'in bölgeleri içinde 6 / 3 / 9 hafta, dışında 9 hafta (dışarıdakiler büyük yeşil mumun kendisi ya da sonrası). 4 hafta sonrası ortanca: bölgeler +6,8 / +37,6 / +8,6; dışarısı -1,5.
ADI KONAN KUSUR: bölgenin son mumu büyük mumsa taslak yine açık kalıyor; eklenecek tek düzeltme 'son mum büyük olmamalı'. Düzeltme henüz koda girmedi ve sınanmadı.
SINIR: tek hisse, geriye bakışlı üç bölge; taslağın eşikleri bu bölgelere bakılarak yazıldı: GCT sınav değildir. 25 - 26 Aralık ölçümlerinde (şablon, şekil öğrenme, hacim ekli, yükseliş şeması) bu tür şekil ABD'de tek başına yükselişi ayırmadı.

## Altı hisse (27 Aralık 2026; soru: GCT 2. bölgeye benzeyen dip var mı)
| Hisse | Tepeden dibe | Taban | Haftalık dipler | Taslak | Ana modelin okuması |
|---|---|---|---|---|---|
| GCT 2. bölge (örnek) | -%40 | 11 hafta | 35,3 35,4 35,5 31,5 31,1 32,4 31,3 31,2 32,7 33,8 35,4 | — | — |
| FCX | -%43 | 6 hafta (20 Kas -) | 45,60 45,38 50,35 49,97 47,10 50,21 | kapalı (son kapanış kutunun 0,47'sinde) | VAR, kısa |
| Schneider | -%30 | 10 hafta (23 Eki -) | 227,75 237,95 225,05 228,15 225,30 218,65 223,70 221,15 220,35 230,35 | açık (8 hafta) | VAR |
| ABB | -%24 | 10 hafta (23 Eki -) | 67,32 67,96 66,08 66,98 64,98 63,34 66,92 66,94 66,50 68,44 | açık (8 hafta) | VAR |
| Siemens Energy | -%27 | 8 hafta (23 Eki - 11 Ara) | 116,84 119,20 110,92 117,42 118,32 111,38 121,22 117,80 | kapalı | YOK (mum boyu normalinin 2 katı) |
| Dürr | -%29 | 3 hafta (8 Ara boşluk) | 13,54 13,30 13,78 | kapalı | YOK (taban henüz yok) |
| Lead Intelligent | — | — | — | — | ÖLÇÜLEMEDİ |

Düşüş nedenleri (haber okuması; kaynak adresleri görev günlüğünde): FCX bakır fiyatıyla (30 Ekim 6,48 $ -> 27 Kasım 5,52 $; öteki bakır hisseleri de düştü; ayrıca Grasberg ve birim maliyet 1,40 -> 2,07 $); Siemens Energy sektör satışıyla (veri merkezi yatırım kaygısı, ABD seçimi; şirket beklentisini teyit etti); Schneider ve ABB aynı haftalarda düştü ama okunan haberlerde adları geçmiyor (doğrulanmadı); Dürr şirkete özgü (8 Aralık: 2026 marj hedefi %5 - 6,5 -> %4 - 5; 2030 satış hedefi ~6 -> 4,5 - 5 milyar €; yatırımcı günü iptal; 2012'den beri en düşük).

Başlangıç fiyatları (ileri izleme; son kapanış): FCX 51,18 $ (24 Ara); Schneider 234,95 € (23 Ara; Viyana hattı); ABB 70,10 CHF (23 Ara).

## Ek 1: gct_sekil.py çıktısı
    mum 52 | yil govde ortanca %4.37 | yil boy ortanca %11.70
    
    BOLGE 1 2026-03-06 .. 2026-04-10 | hafta 6
      govde ortanca %2.03 (yilin 0.46 kati) | boy ortanca %13.96 (yilin 1.19 kati) | kucuk govde (<= yil ortancasinin yarisi 2.19) sayisi 3/6
      kapanistan kapanisa degisim ortanca %3.18 | govde kutusu yuksekligi %11.6 | net kayma %+4.8 | egim haftada %+1.19 | canak (orta / uclar) %-4.3 | cizgiden sapma %0.68
      dipler: [39.51, 40.27, 39.44, 40.92, 40.93, 40.27] | en dip 39.44 | dibe %4 yakin hafta 6/6 | en dibin yeri 0.40 | 2.yari dip / 1.yari dip 1.021 | alt fitil / ust fitil 0.60
      oncesi 13 hafta: en yuksek 48.00, en dusuk 33.47; bolge basi acilis 42.51 (tepeden %-11.4, dipten %+27.0)
      SONRASI (bolge son kapanis 44.55): 1h %+16.3; 2h %+4.9; 4h %-9.8; 8h %-29.2; 13h %-22.8; | 8 haftada en yuksek %+16.4, en dusuk %-29.4 | bugune dek en yuksek %+64.6, en dusuk %-30.2 | bolge dibinin altina indi mi: EVET, 2026-05-15 haftasinda
    
    BOLGE 2 2026-05-15 .. 2026-07-24 | hafta 11
      govde ortanca %5.94 (yilin 1.36 kati) | boy ortanca %10.86 (yilin 0.93 kati) | kucuk govde (<= yil ortancasinin yarisi 2.19) sayisi 0/11
      kapanistan kapanisa degisim ortanca %5.68 | govde kutusu yuksekligi %23.7 | net kayma %-9.1 | egim haftada %-0.55 | canak (orta / uclar) %-10.8 | cizgiden sapma %2.97
      dipler: [35.33, 35.36, 35.5, 31.47, 31.08, 32.43, 31.25, 31.15, 32.7, 33.82, 35.4] | en dip 31.08 | dibe %4 yakin hafta 4/11 | en dibin yeri 0.40 | 2.yari dip / 1.yari dip 1.002 | alt fitil / ust fitil 0.82
      oncesi 13 hafta: en yuksek 51.86, en dusuk 33.47; bolge basi acilis 39.69 (tepeden %-23.5, dipten %+18.6)
      SONRASI (bolge son kapanis 36.09): 1h %+21.2; 2h %+47.5; 4h %+37.6; 8h %+46.5; 13h %+61.4; | 8 haftada en yuksek %+55.9, en dusuk %+0.5 | bugune dek en yuksek %+103.1, en dusuk %+0.5 | bolge dibinin altina indi mi: HAYIR
    
    BOLGE 3 2026-08-14 .. 2026-11-06 | hafta 13
      govde ortanca %1.09 (yilin 0.25 kati) | boy ortanca %8.86 (yilin 0.76 kati) | kucuk govde (<= yil ortancasinin yarisi 2.19) sayisi 9/13
      kapanistan kapanisa degisim ortanca %1.73 | govde kutusu yuksekligi %18.0 | net kayma %+11.9 | egim haftada %+1.35 | canak (orta / uclar) %-2.7 | cizgiden sapma %1.35
      dipler: [49.37, 48.54, 48.57, 46.01, 50.11, 50.5, 49.34, 49.43, 53.19, 55.01, 57.16, 56.61, 53.87] | en dip 46.01 | dibe %4 yakin hafta 1/13 | en dibin yeri 0.25 | 2.yari dip / 1.yari dip 1.072 | alt fitil / ust fitil 1.24
      oncesi 13 hafta: en yuksek 56.27, en dusuk 31.08; bolge basi acilis 52.18 (tepeden %-7.3, dipten %+67.9)
      SONRASI (bolge son kapanis 58.37): 1h %+14.2; 2h %-0.9; 4h %+22.9; | 8 haftada en yuksek %+25.6, en dusuk %-1.9 | bugune dek en yuksek %+25.6, en dusuk %-1.9 | bolge dibinin altina indi mi: HAYIR
    
    yilda kucuk govdeli hafta: 14 | bolgelerin icinde: 12
      bolge disindakiler: ['2026-02-20', '2026-12-11']
    en buyuk 6 haftalik yukselis: [('2026-02-27', 26.6), ('2026-08-07', 21.7), ('2026-07-31', 21.2), ('2026-04-17', 16.3), ('2026-11-27', 14.6), ('2026-11-13', 14.2)]
    

## Ek 2: gct_kural.py çıktısı
         hafta cemal   tur  boy  yuk_S   dip  yer kucuk_govde    s1    s4    s8 sonraki_hafta_cikis
    2026-03-06     1 DIGER    6   2.23 1.004 0.83         2/6  -4.2   4.7   5.5                    
    2026-03-13     1 DIGER    7   2.22 1.004 0.64         2/7  -1.6   8.8  -1.9                    
    2026-03-20     1 DIGER    8   2.22 1.004 0.57         2/8   3.2  28.5 -10.5                    
    2026-03-27     1 DIGER    9   2.22 1.004 0.71         3/9   7.7  12.4  -8.2                EVET
    2026-04-02     1 DIGER   10   2.31 1.178 1.00        3/10  -0.5   0.7 -19.5                    
    2026-04-10     1 DIGER   11   2.39 1.178 0.94        4/11  16.3  -9.8 -29.2                EVET
    2026-04-17     -   RAF    7   2.10 1.021 1.00         3/7  -9.8 -30.4 -34.2                    
    2026-04-24     -   RAF    8   2.06 1.021 0.56         3/8  -3.5 -18.3 -27.3                    
    2026-07-10     2   DIP    6   0.91 1.002 0.69         1/6  10.5  54.8  50.4                EVET
    2026-07-17     2 DIGER   10   1.79 1.002 0.79        0/10  -5.1  36.5  36.5                    
    2026-07-24     2 DIGER   11   1.78 1.002 0.56        0/11  21.2  37.6  46.5                EVET
    2026-07-31     -   DIP    6   2.50 1.086 1.00         2/6  21.7  21.1  23.4                EVET
    2026-09-11     3   RAF    6   1.45 1.066 0.85         3/6   1.9  10.4  12.5                    
    2026-09-18     3   RAF    7   1.45 1.066 0.96         3/7   2.1   8.5  26.0                EVET
    2026-09-25     3   RAF    8   1.55 1.066 1.00         4/8  -0.4   7.9   7.1                    
    2026-10-02     3   RAF    9   1.53 1.066 0.98         5/9   6.5   8.6  23.3                EVET
    2026-10-09     3   RAF   10   2.03 1.143 1.00        5/10   0.2   1.9  25.2                EVET
    2026-10-16     3   RAF   11   2.05 1.143 0.99        6/11   1.6  16.2  24.1                EVET
    2026-10-23     3   RAF   12   2.17 1.143 1.00        7/12   0.2  -0.7  15.2                EVET
    2026-10-30     3   RAF   13   2.24 1.143 0.98        8/13  -0.0  13.5  11.9                    
    2026-11-06     3   RAF   14   2.32 1.143 0.94        9/14  14.2  22.9   NaN                EVET
    2026-11-13     -   RAF   14   2.42 1.074 1.00        9/14 -13.2   6.9   NaN                    
    2026-11-27     -   RAF   16   2.35 1.156 0.98        9/16   8.2  -1.5   NaN                EVET
    2026-12-04     - DIGER    9   2.47 1.013 1.00         4/9  -0.7   NaN   NaN                    
    2026-12-11     - DIGER   10   2.48 1.077 0.97        5/10  -5.7   NaN   NaN                    
    2026-12-18     - DIGER   10   2.01 1.063 0.67        5/10  -2.7   NaN   NaN                    
    2026-12-24     - DIGER   12   2.37 1.077 0.61        5/12   NaN   NaN   NaN                    
    
    karar verilebilen hafta: 44 | kural acik hafta: 27 (%61)
      Cemal bolgesi 1 : acik hafta 6 | sonraki hafta ortanca +1.4 | 4 hafta ortanca +6.8
      Cemal bolgesi 2 : acik hafta 3 | sonraki hafta ortanca +10.5 | 4 hafta ortanca +37.6
      Cemal bolgesi 3 : acik hafta 9 | sonraki hafta ortanca +1.6 | 4 hafta ortanca +8.6
      Cemal bolgesi - : acik hafta 9 | sonraki hafta ortanca -3.1 | 4 hafta ortanca -1.5
    cikis haftasi gelen: 12 ['2026-03-27', '2026-04-10', '2026-07-10', '2026-07-24', '2026-07-31', '2026-09-18', '2026-10-02', '2026-10-09', '2026-10-16', '2026-10-23', '2026-11-06', '2026-11-27']
      cikis 2026-04-02 kapanis 44.78 | sonra 1h -0.5 4h 0.7 8h -19.5 | Cemal bolgesi sonu mu: 1
      cikis 2026-04-17 kapanis 51.8 | sonra 1h -9.8 4h -30.4 8h -34.2 | Cemal bolgesi sonu mu: 1
      cikis 2026-07-17 kapanis 38.01 | sonra 1h -5.1 4h 36.5 8h 36.5 | Cemal bolgesi sonu mu: 2
      cikis 2026-07-31 kapanis 43.74 | sonra 1h 21.7 4h 21.1 8h 23.4 | Cemal bolgesi sonu mu: 2
      cikis 2026-08-07 kapanis 53.25 | sonra 1h -2.6 4h -2.8 8h 0.9 | Cemal bolgesi sonu mu: -
      cikis 2026-09-25 kapanis 53.98 | sonra 1h -0.4 4h 7.9 8h 7.1 | Cemal bolgesi sonu mu: 3
      cikis 2026-10-09 kapanis 57.26 | sonra 1h 0.2 4h 1.9 8h 25.2 | Cemal bolgesi sonu mu: 3
      cikis 2026-10-16 kapanis 57.35 | sonra 1h 1.6 4h 16.2 8h 24.1 | Cemal bolgesi sonu mu: 3
      cikis 2026-10-23 kapanis 58.24 | sonra 1h 0.2 4h -0.7 8h 15.2 | Cemal bolgesi sonu mu: 3
      cikis 2026-10-30 kapanis 58.38 | sonra 1h -0.0 4h 13.5 8h 11.9 | Cemal bolgesi sonu mu: 3
      cikis 2026-11-13 kapanis 66.63 | sonra 1h -13.2 4h 6.9 8h None | Cemal bolgesi sonu mu: 3
      cikis 2026-12-04 kapanis 71.71 | sonra 1h -0.7 4h None 8h None | Cemal bolgesi sonu mu: -

## Ek 3: alti2.py çıktısı (taban ölçüleri ve son 11 hafta)
    FCX {"hafta": 6, "ilk": "2026-11-20", "son": "2026-12-25", "kutu_yuk": 21.6, "kutu_S": 2.48, "S_once": 8.7, "dip_oran": 1.038, "dipler": [45.6, 45.38, 50.35, 49.97, 47.1, 50.21], "gov_ort": 2.81, "gov_once": 4.25, "boy_ort": 8.47, "boy_oran": 0.97, "yer": 0.47, "son_gov": 1.21, "son_boy": 3.48, "net": -10.2, "kirmizi": 3, "altfitil": 1.59, "ustfitil": 1.31, "son4_dip_bant": 6.9, "en_dip_sirasi": 2, "kural": null}
                    o      h      l      c  n
    t                                        
    2026-10-16  73.49  73.85  66.13  69.54  5
    2026-10-23  69.87  70.08  64.00  65.18  5
    2026-10-30  65.25  66.66  61.42  62.47  5
    2026-11-06  63.77  65.44  56.75  59.42  5
    2026-11-13  61.81  63.37  58.88  59.24  5
    2026-11-20  57.00  57.62  45.60  45.99  5
    2026-11-27  51.76  51.88  45.38  50.77  4
    2026-12-04  50.94  54.75  50.35  54.06  5
    2026-12-11  52.71  54.46  49.97  51.04  5
    2026-12-18  49.67  51.06  47.10  50.89  5
    2026-12-25  50.57  51.99  50.21  51.18  4
    SU {"hafta": 10, "ilk": "2026-10-23", "son": "2026-12-25", "kutu_yuk": 13.6, "kutu_S": 2.57, "S_once": 5.3, "dip_oran": 0.972, "dipler": [227.75, 237.95, 225.05, 228.15, 225.3, 218.65, 223.7, 221.15, 220.35, 230.35], "gov_ort": 3.53, "gov_once": 3.34, "boy_ort": 6.43, "boy_oran": 1.22, "yer": 0.47, "son_gov": 0.17, "son_boy": 2.11, "net": -6.6, "kirmizi": 6, "altfitil": 0.78, "ustfitil": 0.64, "son4_dip_bant": 4.5, "en_dip_sirasi": 6, "kural": {"m": 8, "ilk": "2026-11-06", "kutu_S": 1.95, "dip": 1.008, "yer": 0.62, "son_boy_S": 0.4}}
                     o       h       l       c  n
    t                                            
    2026-10-16  265.60  266.30  252.90  253.85  3
    2026-10-23  251.45  252.20  227.75  229.45  5
    2026-10-30  239.95  249.10  237.95  237.95  4
    2026-11-06  243.15  243.20  225.05  227.75  5
    2026-11-13  229.05  245.60  228.15  243.85  5
    2026-11-20  241.85  243.15  225.30  227.15  5
    2026-11-27  229.90  236.30  218.65  220.25  5
    2026-12-04  225.30  236.90  223.70  231.75  5
    2026-12-11  229.70  233.75  221.15  223.60  5
    2026-12-18  227.15  230.45  220.35  230.30  5
    2026-12-25  234.55  235.30  230.35  234.95  3
    ABBN {"hafta": 10, "ilk": "2026-10-23", "son": "2026-12-25", "kutu_yuk": 14.3, "kutu_S": 2.96, "S_once": 4.8, "dip_oran": 0.975, "dipler": [67.32, 67.96, 66.08, 66.98, 64.98, 63.34, 66.92, 66.94, 66.5, 68.44], "gov_ort": 3.99, "gov_once": 2.58, "boy_ort": 7.37, "boy_oran": 1.52, "yer": 0.48, "son_gov": 0.17, "son_boy": 2.88, "net": -6.7, "kirmizi": 5, "altfitil": 1.01, "ustfitil": 1.31, "son4_dip_bant": 2.9, "en_dip_sirasi": 6, "kural": {"m": 8, "ilk": "2026-11-06", "kutu_S": 1.69, "dip": 1.05, "yer": 0.81, "son_boy_S": 0.57}}
                    o      h      l      c  n
    t                                        
    2026-10-16  79.78  81.20  74.64  75.68  5
    2026-10-23  75.16  75.70  67.32  67.78  5
    2026-10-30  67.96  74.10  67.96  70.68  5
    2026-11-06  71.22  72.98  66.08  66.98  5
    2026-11-13  67.28  71.24  66.98  69.96  5
    2026-11-20  69.68  69.96  64.98  65.34  5
    2026-11-27  66.30  68.66  63.34  65.74  5
    2026-12-04  67.36  71.94  66.92  70.52  5
    2026-12-11  70.28  70.64  66.94  68.24  5
    2026-12-18  68.34  69.40  66.50  69.20  5
    2026-12-25  69.98  70.46  68.44  70.10  3
    ENR {"hafta": 8, "ilk": "2026-10-23", "son": "2026-12-11", "kutu_yuk": 13.4, "kutu_S": 1.97, "S_once": 6.8, "dip_oran": 1.004, "dipler": [116.84, 119.2, 110.92, 117.42, 118.32, 111.38, 121.22, 117.8], "gov_ort": 7.3, "gov_once": 0.69, "boy_ort": 13.66, "boy_oran": 2.01, "yer": 0.3, "son_gov": 4.26, "son_boy": 10.81, "net": -8.4, "kirmizi": 5, "altfitil": 1.72, "ustfitil": 2.64, "son4_dip_bant": 8.8, "en_dip_sirasi": 3, "kural": null}
                     o       h       l       c  n
    t                                            
    2026-10-02  141.90  148.06  139.16  145.42  5
    2026-10-09  145.46  151.00  140.18  145.36  5
    2026-10-16  145.00  148.40  124.46  134.98  5
    2026-10-23  134.30  135.78  116.84  118.68  5
    2026-10-30  119.60  137.76  119.20  126.92  5
    2026-11-06  128.98  131.78  110.92  118.10  5
    2026-11-13  119.90  135.10  117.42  131.28  5
    2026-11-20  129.82  131.22  118.32  118.32  5
    2026-11-27  121.70  127.90  111.38  119.18  5
    2026-12-04  122.48  134.38  121.22  130.04  5
    2026-12-11  128.50  131.10  117.80  123.02  5
    DUE {"hafta": 3, "ilk": "2026-12-11", "son": "2026-12-25", "kutu_yuk": 19.7, "kutu_S": 3.28, "S_once": 6.0, "dip_oran": 0.982, "dipler": [13.54, 13.3, 13.78], "gov_ort": 2.57, "gov_once": 2.5, "boy_ort": 6.58, "boy_oran": 1.09, "yer": 0.19, "son_gov": 2.57, "son_boy": 5.71, "net": -13.5, "kirmizi": 1, "altfitil": 2.17, "ustfitil": 1.67, "son4_dip_bant": 3.6, "en_dip_sirasi": 2, "kural": null}
                    o      h      l      c  n
    t                                        
    2026-10-16  16.56  16.82  15.74  16.14  5
    2026-10-23  16.32  16.64  15.72  15.86  5
    2026-10-30  15.84  16.78  15.84  16.16  5
    2026-11-06  16.16  17.06  15.94  16.10  5
    2026-11-13  16.00  16.70  15.98  16.40  5
    2026-11-20  16.44  16.48  15.22  15.28  5
    2026-11-27  15.40  17.04  15.36  16.88  5
    2026-12-04  16.96  17.10  16.36  16.72  5
    2026-12-11  16.60  16.78  13.54  13.84  5
    2026-12-18  13.98  14.22  13.30  13.98  5
    2026-12-25  14.00  14.60  13.78  14.36  3
