# İZ ARAMA DEVRİ 2 — T7 RAPORU: V1 NET NAKİT > PİYASA DEĞERİ (2026-12-08)

Ön kayıt: IZ_ARA2_IS_TANIMI_2026-12-08.md (0abdd56) bölüm 3 'T7' + IZ_ARA2_EK1_T7_ON_KAYIT_2026-12-08.md (cf7e9c0); uygulama ayrıntıları IZ_ARA2_T7_KONTROL.md (U1 - U21). Kod iz_ara2_t7.py (cetvel iz_ara_cetvel 1.1, değiştirilmeden; eşik 200 bin $). Test test_iz_ara2_t7.py (13 / 13 geçti) ve `python -I iz_ara2_t7.py test` (geçti). Gerçek ölçüm (`kos`) bir kez koştu: 2026-12-08 13:02 (işaret dosyası `$IA_SCR/t7/kos_yapildi.txt`); `dogrula` geçti. Sonuç iz_ara2_t7_sonuc.json; olay satırları `$SCR/iz_ara/t7/olay_V1.csv`, denetçi kopyası `$SCR/iz_ara/t7/kimlik_V1.csv` (yalnız sembol, t).

SIRA (gerçekleşen): kontrol kapısı -> olay tablosu (12:54, getiri okunmadan) -> test (12:56) -> kendi kalibrasyonu (12:59) -> plasebo PL1 + PL2 (13:00) -> kos bir kez (13:02) -> dogrula (13:02).

**ÖNERİLEN KARAR: ÖLÇÜLEMEDİ (CETVEL KUSURLU: PL1).** Ön kayıtlı karar tavanı EMARE (ADAY yazılmaz). PL1'in yanlılık şartı (|yanlılık| <= 0,5 puan) sağlanmadı (0,735 puan); iş tanımı SIRA (5) gereği gerçek sonuç aşağıda yazılıdır ama karar verilmez. Bilgi: PL1 dışarıda bırakılsa da mekanik karar yine ÖLÇÜLEMEDİ olurdu (aralık geniş: üst uç +0,441 >= anlamlı etki 0,10; ayrıca en büyük 10 olay çıkınca işaret değişiyor ve ortalama SIRA ters yönde). Kullanılabilirlik şartlarının üçü de HAYIR.

Düz dille: fiyatı net nakdinin altına düşen ABD şirketleri 250 işlem gününde benzer hisselerden ortalamada +17 puan iyi, ama ortanca olay benzerinden 24 puan kötü; ortalamayı en büyük 10 olay taşıyor (onlar çıkınca -11 puan). Bu şirketlerde iki kuyruk birlikte büyük: ikiye katlama olasılığı benzerinin 1,40 katı, yarıya inme olasılığı 1,26 katı. 10 yuvalı portföy rastgele portföylerin ortasında (yüzdelik 0,43).

## BULGU TABLOSU

V1 (yön yukarı, ufuk 250 geçerli gün, anlamlı etki 10 puan; birim: getiri oranı, 0,10 = 10 puan)

| Ölçü | Değer |
|---|---|
| Olay (tekil / ölçülebilir / ölçülen) | 316 / 263 / 255 (52 kesiği (2026-08-31) aşan; 1 giriş barı geçersiz; 8 cetvelin yukarı sıçrama kuralıyla atıldı) |
| Hücre sayıları (ölçülen) | 2013-17: 20; 2018-22: 123; 2023-26: 112 |
| Sembol | 192 |
| Birleşik FARK (olay ağırlıklı ortalama) | **+0,172** |
| %95 aralık (ay kümeli bootstrap; 86 küme) | **[-0,058; +0,441]**, p 0,156 |
| FARK ortanca | **-0,238** |
| Ortalama SIRA - 0,50 | **-0,011** |
| En büyük 10 olayın payı (toplam farka oranı) | 1,62 |
| En büyük 10 hariç ortalama | **-0,110** (işaret değişiyor) |
| Anlamlı ters hücre (n >= 30, üst uç < 0) | yok |
| Sıçrama işaretli 3 olay hariç (n 252; bilgi) | +0,186 [-0,047; +0,436] |
| Doz (Spearman, NN / PD ile FARK) | rho -0,117 (p 0,061; beklenen yönün tersi) |
| PL1 | pay 0,015; yanlılık +0,735 puan (tekrar ortalamalarının SD'si 6,56 puan) -> TEMİZ DEĞİL |
| PL2 (aynı şirket, olaylardan >= 250 geçerli bar uzak gün) | PL2 ortalaması -0,348; gerçek - PL2 = +0,547 [+0,291; +0,820], p 0,001 (22 olayda aday gün yok) |

Hücreler (ay kümeli %95 aralık):

| Hücre | n | FARK | %95 aralık |
|---|---|---|---|
| 2013-17 | 20 | +0,248 | [-0,242; +0,822] |
| 2018-22 | 123 | +0,121 | [-0,174; +0,535] |
| 2023-26 | 112 | +0,214 | [-0,141; +0,604] |

Mutlak (250 gün; giriş t+1 açılış): olay getirisi ortalama +%34,5, ortanca **-%22,2**; eşlerin ortalaması +%17,3, ortanca +%10,5; olayların %37,6'sı artıda. Olayların %32'si -%50'nin altında, %17'si +%100'ün üstünde bitiyor.

Bilgi kolları (karar yok; ölçümden önce yazıldı, U15 / U20):

| Kol | n | FARK | %95 aralık | ortanca | SIRA - 0,50 | ilk 10 hariç işaret |
|---|---|---|---|---|---|---|
| B1 ufuk 60 gün | 298 | +0,124 | [+0,013; +0,285], p 0,021 | -0,054 | +0,011 | değişiyor (-0,016) |
| B2 PAY tarihinden sonra bölünme olan hariç | 253 | +0,164 | [-0,065; +0,429] | -0,245 | -0,015 | değişiyor |
| B3 evren DV20 >= 5 M$ | 22 | -0,040 | [-0,247; +0,190] | -0,195 | -0,003 | eksi |
| B4 PAY yedek kaynaklı hariç | 255 | birincille aynı (2 yedek olay ölçülen kümede yok) | | | | |
| B5 PF / PD > 3 (PD kuşkulu) hariç | 249 | +0,126 | [-0,080; +0,348] | -0,227 | -0,010 | değişiyor |
| B6 veri düzeltmesiz ham (U18, U19 yok) | 270 | +0,141 | [-0,059; +0,384] | -0,255 | -0,024 | değişiyor |

B1 (60 gün) mutlak: olay ortalaması +%16,4, ortanca -%3,8; eş ortalaması +%4,0. 60 günde aralık sıfırın üstünde ama ortanca eksi ve en büyük 10 çıkınca işaret değişiyor (çok az sayıda büyük kazanan).

## OLAY TABLOSU (getiri okunmadan kuruldu)

Bildirim tablosu kapsamı (companyfacts ilk 10-Q / 10-K bildirimi; filed - end <= 120 gün; /A hariç):
- Bilanço kavramlı 10-Q / 10-K satırı 2.237.032; gecikmesi 120 günü aşan 1.421.206 (yeniden bildirimler); ilk bildirim satırı 781.767.
- Bildirim adayı 168.045; NAKİT yok 7.322, BORÇ yok 1.094; geçerli 159.160; PAY yok ya da 0 17.980; PAY aynı accn 141.261, yedek 88; bildirim 141.084; U19 PAY kuşkulu 211 -> birincil 140.873.
- accn 176.171; sec_tum kabul saatinde bulunmayan 7.634 (2013 sonrası yalnız 2) -> karar günü yedeği filed günü 6.638 bildirimde.
- Karışık accn (değerler farklı accn'lerden) 469 bildirim (U3 kuralıyla işlendi).

Olay kurulumu: SIC 6000-6799 hariç 20.384 bildirim; NAKİT < 5 M$ ya da NN <= 0 86.905; kaynak bildirim 18.174; aday gün 672; tekilleştirmede atılan 356 -> 316 olay (192 sembol).
- Yıl (ölçülebilir): 2013 6, 2014 3, 2015 1, 2016 8, 2017 2, 2018 13, 2019 18, 2020 16, 2021 23, 2022 57, 2023 40, 2024 36, 2025 40.
- NN / PD dağılımı (ölçülebilir): p10 1,007; ortanca 1,060; p90 1,749; en büyük 10,65 (TWAV 2023-10-20).
- Olay günü, pencerenin ilk günü (gun_no 0): %17,4; gun_no ortancası 26 işlem günü.
- PAY kaynağı: aynı accn 314, yedek 2. BORÇ yolu: Liabilities 289, LSE - SE 20, LSE - SEINCI 7. NAKİT kavramı: CashAndCashEquivalentsAtCarryingValue 296, CashCashEquivalentsRestricted... 20.

Veri düzeltmeleri (getiri okunmadan; KONTROL U18 - U20):
- U18 (Yahoo bölünme işlenmemiş): kesik sonrası önemli bölünmesi olan 88 sembol incelendi; 8'inde bölünme fiyata işlenmemiş bulundu ve tablodan çıkarıldı (CAPS, HLSQ, MBRX, NFE, OMEX, OPTT, SKIN, SPWR; varsayılan PF / PD ortancası 7,5 - 22,4, düzeltme sonrası 0,37 - 0,90; ör. OPTT 15,0 -> 0,50).
- U19 (dei PAY yazım / birim hatası): 211 bildirim kuşkulu (ör. IOVA 15 pay, FTCO 24, SNDX 68.442).
- B6 ham uygulama: 333 olay / 279 ölçülebilir; yalnız hamda olan 20 olay (OPTT 8, MBRX 6, HLSQ 2, IOVA, FTCO, SNDX, NXTT), yalnız düzeltilmişte olan 3 olay.

## SAĞLAMALAR

- K10 (ham companyfacts JSON + sec_tum kabul saati + ham fiyat, elle): 4 olay (SLDP 2025-05-07, XBIO 2021-12-01, DCOY 2021-11-22, CRDF 2022-01-27); NAKİT, KVY, BORÇ, NN, PAY, düzeltilmemiş kapanış, PD, oran ve karar günü tabloyla birebir aynı.
- PD sağlaması (modülün PD'si = ham fiyat x bölünme çarpanı x ham JSON PAY, elle): 9 şirket x 3 bildirim (AAPL, NVDA, TSLA, GME, AMC, EMPD, YARW, BOLT, MBOT), 27 / 27 eşit. 10-K public float / PD: AAPL 1,01; NVDA 0,94 - 0,98; TSLA 0,75 - 0,87; GME 0,87 - 0,91. EMPD SIC 6199 (V1 dışı); 2023 bildiriminde PAY 123.456 (yazım hatası; PF / PD 0,018).
- Geniş PF / PD (374 şirket, 3.260 10-K): ortanca 0,87; %92,5'i [0,2; 1,2] aralığında; %2,0'si 3'ün üstünde, %2,1'i 0,1'in altında (çoğu PF yazım hatası, ör. EEFT 4,7 $).
- frames sağlaması: 25 örnekte 23 eşit (2 farklı: yeniden bildirim); eşleşen bütün 703.095 satırın %95,5'i ilk bildirimle eşit.
- Kesme testi (3 kesim: 2016-06-30, 2020-03-16, 2024-11-29): kesimden sonraki bildirimler silinip fiyat / evren bozulunca kesime kadarki olaylar (14, 53, 220) ve bildirimler birebir aynı; cetvel kesmesi fark 0; gömülü +0,20 etki yakalandı (+0,191 [+0,153; +0,231]); etki 0 satırı -0,009 [-0,047; +0,031].
- `dogrula`: 3 hücre, 5 olayın r'si, 2 olayın eş ortalaması ham fiyattan yeniden hesaplandı; ortalama ve ortanca json'la birebir.
- Panel dışı CIK (frames, SIC süzgeçsiz, herhangi bir dönemde NAKİT >= 5 M$ ve NN > 0): 4.053 CIK'in 1.591'i panelde, **2.462'si (%60,7) panelde fiyatı yok** (batan, satın alınan, kottan çıkan, hiç kote olmayan, yabancı / fon filer'lar birlikte).

## OLASILIK TABLOSU

250 gün (giriş t+1 açılış; eş = aynı gün, aynı oynaklık beşte birindeki eşler; KAT aralığı bootstrap):

| Olay | V1 | Eş | KAT | %95 aralık |
|---|---|---|---|---|
| Pencerede en az bir kez ikiye katlama (kapanış >= 2 x giriş) | %33,7 | %24,0 | **1,40** | [1,16; 1,70] |
| Pencerede en az bir kez yarıya inme (kapanış <= 0,5 x giriş) | %48,2 | %38,4 | **1,26** | [1,08; 1,42] |
| 250. gün kapanışı ikiye katlamış | %16,9 | %12,1 | 1,39 | [1,02; 1,81] |
| 250. gün kapanışı yarıya inmiş | %32,2 | %23,2 | 1,38 | [1,15; 1,61] |

Okuma: iki kuyruk birlikte büyüyor (oynak, ucuz, nakit yakan şirket profili); ikiye katlama KAT'ı yarıya inme KAT'ından büyük değil (son günde 1,39 / 1,38). Bu tablo olasılık etkisi değil, oynaklık profilidir; aynı oynaklık beşte biri içinde bile iki kuyruk büyük.

## PORTFÖY

10 eşit yuva, 250 gün tut, olay sırası giriş gününe göre:
- Olay portföyü: **-%14,7** (toplam).
- 200 rastgele portföy (her olay yerine aynı gün aynı kovadan rastgele hisse): ortanca +%0,7, ortalama +%178,6, p90 +%343,6; olay portföyünün yüzdeliği **0,425** (şart %90: HAYIR).
- Olay sırası 200 kez karıştırılınca: ortalama +%40,0, aralık [-%25,5; +%146,5] (sonuç hangi olayların yuvaya girdiğine çok bağlı).

Kullanılabilirlik: olay ortanca r > 0 HAYIR (-%22,2); olay ortanca r > eş ortanca r HAYIR (-%22,2 / +%10,5); portföy > rastgelenin %90'ı HAYIR.

## PLASEBO

PL1 (aynı gün, aynı evrenden olaysız rastgele hisse, 200 tekrar; gerçek sonuçtan önce koştu): 'alt uç > 0' payı 0,015 (şart <= 0,10: geçti); ters yön payı 0,055; ortalama yanlılık **+0,735 puan** (şart |yanlılık| <= 0,5: geçmedi) -> **TEMİZ DEĞİL** -> karar ÖLÇÜLEMEDİ (CETVEL KUSURLU: PL1).

Not (karar değiştirmez): tek tekrarın ortalamasının SD'si 6,56 puan; 200 tekrar ortalamasının standart hatası yaklaşık 0,46 puan; 0,735 sıfırdan istatistiksel olarak ayrılmıyor (z yaklaşık 1,6). Ufuk 250'de 0,5 puanlık yanlılık eşiği plasebonun kendi gürültüsüyle aynı büyüklükte; temiz bir cetvel de bu eşiği sık aşabilir (T5 raporu da aynı noktayı yazdı). Eşik ön kayıttır, değiştirilmedi; h = 250 için yeniden yazılması ana modelin kararıdır (ayrı ön kayıtla).

PL2 (aynı şirket, şirketin bütün V1 olaylarından >= 250 geçerli bar uzak rastgele gün; 200 tekrar): PL2 ortalaması **-0,348** (bu şirketler olaysız günlerinde eşlerinden 35 puan geride); gerçek - PL2 = +0,547 [+0,291; +0,820], p 0,001; 22 olayda aday gün yok; aday gün ortancası 420.
- BİLGİ (ön kayıtsız tanı; `$SCR/t7_tani/pl2_yon.py`; karar değil): PL2 aday günlerinin ortalama %49'u şirketin ilk V1 olayından ÖNCE (fiyatın net nakde doğru düştüğü dönem). Olay başına ortalama eşli fark: olay öncesi günlerde -0,427 (165 olay), olay sonrası günlerde -0,268 (177 olay). Yani 'gerçek - PL2 > 0' büyük ölçüde 'bu şirketler her zaman eşlerinden kötü; olay günü daha az kötü' demektir. Devir 1 kuralı (1) (kötü dönemle tetiklenen olayda aynı şirket plasebosu olay öncesi günleri örnekler) burada da geçerli; PL2 farkı yükseliş izi kanıtı sayılmaz.

## KALİBRASYON

- İş tanımı gereği T5'in iz_ara2_kalibrasyon250.json'u kullanıldı (eşik 500 bin $, N1 olay ayları): yukarı yönde yanlış ADAY payı n 100: 0,005; n 300: 0,0 (<= %5: geçti). Yakalama (T5): +10 puan n 100 %38,5 ADAY / %54,5 aralık, n 300 %91 / %92,5.
- T7 kendi sınaması (U21; eşik 200 bin $, V1 ölçülebilir olay ayları; 200 tekrar; iz_ara2_t7_kalibrasyon250.json): yanlış ADAY n 100: 0,0; n 300: 0,0 (geçti). Yakalama: +5 puan n 300 %3,5 ADAY / %15,5 aralık; **+10 puan n 300 %60,5 ADAY / %72,5 aralık, n 100 %11 / %29,5**; +20 puan n 300 %100.
- Okuma: 200 bin $ evreninde (küçük, oynak hisseler) güç T5'tekinden düşük; n 255 ile gerçek +10 puanlık üstünlüğün yakalanma olasılığı yaklaşık %50 - 60. Sıfırı kesen aralık 'etki yok' demek değildir: üst uç +0,44.
- Kalibrasyon kusuru yok (iki dosyada da yanlış alarm <= %5).

## SINIRLAR

1. Yaşayan evren: panel yalnız bugün fiyatı olan hisseler; şartı sağlayan CIK'lerin %60,7'si panel dışında. Net-net şirketlerde batma / kottan çıkma payı yüksek: sonuç YUKARI yanlı (ön kayıtlı karar tavanı EMARE bu yüzden).
2. PL1 yanlılık eşiği ufuk 250'de plasebonun kendi gürültüsüyle aynı büyüklükte (PLASEBO notu).
3. Güç: +10 puanlık üstünlük n 255'te yaklaşık yarı yarıya yakalanır; 2013-17 hücresi n 20 (tek başına ölçülemez).
4. Ortalama birkaç büyük kazanana bağlı (en büyük 10: TNGX, CRDF, VKTX, STTK, OVID, ANIP, LXRX, BIOA, RYTM, CLDX; çoğu biyoteknoloji); ortanca ve SIRA eksi.
5. PD = düzeltilmemiş kapanış x dei PAY: PAY bildirim kapağının günündedir (olay gününde değil); ihraç / geri alım aradaysa PD kayar (B2 yalnız bölünmeyi ayırır). PF / PD > 3 olan 7 olayın 5'i PF yazım hatası (BGMS, FATE, LFWD, SCYX, TNXP), 2'si (CRDF 4,27; PHUN 4,21) gerçek PD kuşkusu olabilir; B5 sonucu değiştirmiyor. PF / PD'nin çok küçük olduğu olaylar (ör. ACON 0,0015) ön kayıt gereği tek yönlü (yalnız > 3) işaretlendi.
6. U18 kararı sembolün kesik öncesi bütün 10-K public float'larını kullanır (olay sonrasındaki 10-K'lar dahil). Bu, fiyat dosyasının birim onarımıdır (olay günündeki gerçek ekran fiyatını geri kurar), olayın sonrasındaki getiriyi kullanmaz; yine de kesin 'yalnız geçmiş bilgi' değildir (K2'de yazılı).
7. Bölünme tablosunda olmayan gerçek ters bölünme U19'a takılabilir (NXTT 2023-08-22; ihtiyatlı yön: o bildirim olay doğurmadı).
8. SIC bugünkü değer; finans şirketi süzgeci (6000-6799) tarihsel SIC değişimini görmez.
9. Evren DV20 >= 200 bin $: işlem maliyeti ve yayılma bu hisselerde yüksek; 5 M$ evreninde yalnız 22 olay var (B3: -0,040).
10. Fon krizi kesiği (2026-08-31) yüzünden 250 günlük penceresi bu tarihi aşan (yaklaşık Eylül 2025 sonrası) 52 olay ölçülemedi.
11. ABD dışı ölçülmedi (iş tanımı: Avrupa'da bildirim verisi yok); bu sonuç tek pazardır.

## KONTROL LİSTESİ

IZ_ARA2_T7_KONTROL.md (IZ_KARNE.IK_KONTROL, K1 - K14; her satır EVET / UYGULANMAZ + kanıt); `IZ_KARNE.ik_kontrol_kapisi` her komutun başında çağrıldı ve geçti (test_iz_ara2_t7.py `test_kontrol_kapisi`: HAYIR satırıyla kapı kapanıyor). Öne çıkanlar:
- K1 kontrol grubu: eşler cetvelden (aynı t, OYN x MOM x LİK kovası); PL1, PL2 (200 tekrar), portföy 200 rastgele.
- K2 geleceğe bakma: ilk bildirim değeri; karar günü NY 16:00 kuralı; kesme testi 3 kesimde birebir; U18 sınırı yukarıda (SINIRLAR 6).
- K4 tekilleştirme: şirket başına 250 geçerli barda bir olay (testte satır farkı >= 250 denetlendi).
- K6 veri birimi: U18, U19, B5, B6 (bu rapordaki HATA 1 - 2).
- K7 hayatta kalma: panel dışı %60,7 yazıldı; karar tavanı EMARE.
- K9 ön kayıt: iş tanımı ve EK 1 commit'li; U18 - U21 olay tablosu denetiminde, getiri okunmadan yazıldı (dosya zamanları: KONTROL 12:55:58, test 12:56, plasebo 13:00, kos 13:02); bu eklemeler commit'siz (ana modelin ara teslim commit'i 849a5ef 12:39'da U18 - U21'den önceki sürümü içeriyor), kanıt dosya zamanlarıdır.
- K12 ifade: 'iz / emare' sözü yok; karar ÖLÇÜLEMEDİ.

## HATA

1. VERİ (Yahoo): VERI_RAPOR HATA 1'in 'Close kesik sonrası bütün bölünmelerle düzeltilmiş' varsayımı 8 sembolde tutmuyor (CAPS, HLSQ, MBRX, NFE, OMEX, OPTT, SKIN, SPWR; 10-K public float / PD ortancası 7,5 - 22,4 kat). Bulan: ölçüm ajanı (olay tablosu denetimi). Etki: 16 olay (OPTT 8, MBRX 6, HLSQ 2) yalnız ham uygulamada vardı. Düzeltme: U18 (88 sembol incelendi, 8 çıkarıldı); ham sonuç B6 olarak yazıldı. Ders: düzeltilmemiş fiyat geri kurulurken bölünmenin fiyata işlenip işlenmediği public float ile sağlanır; VERI_RAPOR HATA 1 kesin değildir.
2. VERİ (SEC dei): EntityCommonStockSharesOutstanding yazım / birim hataları (IOVA 15 pay, FTCO 24, SNDX 68.442, EMPD 123.456, EEFT art arda bin kat); NN / PD 262 - 1,55 milyon sahte olay doğuruyordu. Düzeltme: U19 (211 bildirim kuşkulu).
3. KOD (ölçüm ajanı): U19'un ilk yazımı yalnız bir önceki bildirime bakıyordu; yukarı yazım hatasından SONRAKİ doğru satırı kuşkulu sayıyordu (EEFT) ve art arda iki bin kat hatada da yanılıyordu. Getiri okunmadan düzeltildi (önceki en çok 3 satırın ortancası; yukarı sıçrayan satır karşılaştırma olmaz); yapay test a4 bu durumları kapsıyor.
4. KOD (ölçüm ajanı): PF / PD sağlamasında 10-K kapağının PAY günü ile public float günü arasındaki bölünme yok sayılıyordu (CYN'de 1:150 ters bölünme; PF / PD 101). `_pay_gune` ile düzeltildi (U18, U20, geniş PF, PD sağlaması); olay tanımını etkilemez. KONTROL U18 satırındaki kanıt sayıları (13 sembolde 4 - 39 kat; OPTT 18,8; MBRX 17,2) bu düzeltmeden ÖNCE hesaplanmıştı; son değerler sonuç json'unda `veri_duzeltme` (8 sembol; OPTT 15,0; MBRX 13,4).
5. KOD (ölçüm ajanı; ilk koşudan önce): kabul anahtarı (kkey) kayan nokta ile tutuluyordu (büyük tam sayıda kesinlik kaybı); tam sayıya çevrildi. Kendi kalibrasyonunda SIRA cetvelden farklı hesaplanıyordu; cetvelle aynı yapıldı. İkisi de hiçbir ölçüm koşmadan düzeltildi.
6. SÜREÇ (ölçüm ajanı): `t7_kos`'ta iş tanımı SIRA (5)'in PL1 dalı ('plasebo kusurluysa ÖLÇÜLEMEDİ (CETVEL KUSURLU)') ilk yazımda yoktu (yalnız kalibrasyon kusuru vardı). Plasebo sonucu görüldükten SONRA (13:00:21), gerçek sonuçtan ÖNCE (kos 13:02:09) koda eklendi (13:00:56). Kural ve eşik iş tanımından aynen alındı, değiştirilmedi; denetçi eklenme anını bilsin.
7. SÜREÇ (ölçüm ajanı): kuru koşunun ilk denemesi IA_SCR dışında dizin kullandığı için cetvelin `ia_csv_yaz` kapısı durdurdu; kuru dizin IA_SCR/t7_kuru'ya taşındı, koşudan sonra silindi; gerçek koşuya etkisi yok (kuru koşu gerçek olay satırı ve gizli PL2 okumadı).
8. VERİ: bölünme tablosunda olmayan gerçek ters bölünme (NXTT 2023-08-22) U19'a takıldı; ihtiyatlı yön (o bildirim olay doğurmadı); etkisi bir olay.
9. VERİ: companyfacts'te 91 bilanço satırında filed, end'den önce (imkânsız tarih); satırlar atılmadı (geleceğe bakma doğurmaz: değer kabul gününde bilinir); etkisi ölçülmedi, küçük (2,2 milyon satırda 91).
10. VERİ: 7.634 accn sec_tum kabul saatinde yok (2013 sonrası 2); 6.638 bildirimde karar günü yedeği filed günü kullanıldı (U5).
11. VERİ: dei EntityPublicFloat yazım hataları (BGMS 620 kat, FATE 978, LFWD 465, SCYX 961.330, TNXP 323; EEFT 4,7 $); yalnız bilgi kolu B5'i etkiler.
12. ÖLÇÜT (ön kayıt; değiştirilmedi): PL1 |yanlılık| <= 0,5 puan eşiği h = 250'de plasebonun gürültüsüyle aynı büyüklükte (SE yaklaşık 0,46 puan); bu koşuda karar bu eşikten ÖLÇÜLEMEDİ oldu. Önerilen: ana model eşiği ufka göre (ör. yanlılığın kendi standart hatasıyla) ayrı ön kayıtla yeniden yazsın; bu sonuç için değişmez.
13. YORUM RİSKİ: PL2 'gerçek - PL2' farkı (+0,55, p 0,001) olay öncesi düşüş günlerini de örnekliyor (aday günlerin %49'u); 'aynı şirkete göre üstünlük' diye okunmamalı (PLASEBO bilgi tanısı).
14. frames sağlamasında 25'te 2 fark (822370 StockholdersEquity 3,8 M$ / -43,2 M$; 1175151 Liabilities küçük fark): hata değil, frames'in yeniden bildirilmiş değeri; ilk bildirim kuralının nedeni budur.

Yasak dosyalar: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/, cetvel, veri kodu, T5 / T6 dosyaları değişmedi. Yeni / değişen dosyalar yalnız iz_ara2_t7.py, IZ_ARA2_T7_KONTROL.md, IZ_ARA2_T7_RAPOR.md, iz_ara2_t7_sonuc.json, iz_ara2_t7_kalibrasyon250.json, test_iz_ara2_t7.py. Commit / push yapılmadı.
