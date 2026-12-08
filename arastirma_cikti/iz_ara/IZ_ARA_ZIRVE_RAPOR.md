# İZ ARAMA DEVRİ 2 / K4 — YENİ 52 HAFTA ZİRVESİ KIRILIMI: RAPOR (8 Aralık 2026)

Ön kayıt `IZ_ARA_EK9_ZIRVE_KIRILIMI_ON_KAYIT_2026-12-08.md` (f27a542, 07:07 UTC); EK4 cetveli aynen; uygulama ayrıntıları ölçümden önce `IZ_ARA_ZIRVE_KONTROL.md` (Z1 - Z13). Kod `iz_ara_zirve.py` (komutlar `olay`, `test`, `plasebo`, `kos`; `iz_ara_gap.py` içe aktarıldı, değiştirilmedi); sonuç `iz_ara_zirve_sonuc.json`; satırlar `IA_SCR/zirve/satir_Z.csv`, `satir_ZH.csv`, kimlik kopyası `IA_SCR/zirve/olay_kimlik.csv` (repoda değil). Sıra uygulandı: kontrol kapısı -> olay tablosu (getirisiz) + kimlik -> sentetik + kesme + elle doğrulama -> PL1 -> kalibrasyon -> PL2 -> gerçek ölçüm (bir kez; 07:16 - 07:17 UTC) -> olasılık tablosu, portföy, bilgi kolları.

## ÖZET

Önerilen etiket (ana model verir): **Z TUTMADI; ZH TUTMADI** (ön kayıt tablosu: (a) HAYIR, birleşik üst uç 0 ile +0,10 arasında). Yeni 52 hafta zirvesini 60 günlük aradan sonra ilk kez kıran hisseler, sonraki 15 mumda aynı gün, aynı oynaklıktaki "zirveye yakın ama kırmamış" ikizlerinden iyi gitmedi. Hacimli kırılım da öyle. +0,10 büyüklüğünde üstünlük aralığın dışında kalıyor.

## BULGU TABLOSU (karar ölçüsü M2r, EŞ A; ay kümeli bootstrap 2.000, %95)

| olay | n (ABD / AVR) | birleşik M2r | %95 aralık | p | ham 15 mum olay ort / ortanca | EŞ A ort | ham fark [%95] |
|---|---|---|---|---|---|---|---|
| Z | 19.427 (15.919 / 3.508) | -0,0040 | [-0,0108; +0,0026] | 0,25 | +%0,63 / +%0,41 | +%0,56 | +0,08 puan [-0,15; +0,31] |
| ZH | 6.240 (5.361 / 879) | -0,0078 | [-0,0184; +0,0029] | 0,13 | +%0,88 / +%0,33 | +%0,71 | +0,17 puan [-0,35; +0,66] |

Pazar başına M2r: Z ABD -0,0029 [-0,0104; +0,0042], AVR -0,0088 [-0,0207; +0,0025]; ZH ABD -0,0064 [-0,0178; +0,0050], AVR -0,0166 [-0,0389; +0,0049].

Hücreler (M2r [%95]; n):

| hücre | Z | ZH |
|---|---|---|
| ABD 2014-17 | +0,0057 [-0,0082; +0,0201] (3.962) | +0,0180 [-0,0002; +0,0363] (1.224) |
| ABD 2018-22 | -0,0087 [-0,0224; +0,0049] (6.058) | -0,0163 [-0,0369; +0,0019] (1.930) |
| ABD 2023-26 | -0,0028 [-0,0127; +0,0081] (5.899) | -0,0111 [-0,0293; +0,0070] (2.207) |
| AVR 2016-19 | -0,0211 [-0,0388; -0,0042] (1.273) | -0,0083 [-0,0325; +0,0141] (315) |
| AVR 2020-22 | +0,0146 [-0,0109; +0,0418] (829) | +0,0153 [-0,0563; +0,0743] (159) |
| AVR 2023-26 | -0,0114 [-0,0300; +0,0066] (1.406) | -0,0356 [-0,0705; -0,0006] (405) |

Üst ucu < 0 olan hücre: Z'de AVR 2016-19; ZH'de AVR 2023-26.

### PL1 (EŞ A havuzundan rastgele hisse, 200 tekrar)
Z ortalama +0,0001, "alt uç > 0" payı %4,0; ZH +0,0001, %3,5. İkisi TEMİZ.

### Kalibrasyon
Yanlış alarm Z %4,0, ZH %3,5. +%3 gömülünce yakalama %100 / %100 (ortalama M2r +0,153 / +0,136); +%5: %100 / %100 (+0,237 / +0,212).

### PL2 (aynı hisse, olaysız ve zirveye yakın gün; 200 tekrar)
PL2 ortalama M2r: Z -0,057, ZH -0,067. Gerçek - PL2: Z +0,053 [+0,046; +0,060]; ZH +0,061 [+0,050; +0,071]. Uygun günü olmayan olay: 190 / 157. UYARI (okuma): PL2 günleri hissenin Z olaylarından en az 30 bar uzak seçiliyor; bir kırılımdan hemen önceki (yükselen) yakın-zirve günleri böylece dışarıda kalıyor. Bu, PL2 tabanını mekanik olarak aşağı çeker; (d) satırındaki EVET bu yüzden güçlü kanıt sayılmamalı (aynı kural EK4'te de vardı; ön kayda göre uygulandı).

### Portföy (10 yuva, t+1 açılış, 15 mum; ABD + AVR)
Z: gerçek +%251; rastgele eş portföyleri ortalama +%262, %90'lık değer +%462; gerçek rastgelelerin %57'sini geçiyor; sıra karıştırmalı aralık [-%8; +%407]. ZH: gerçek +%47; rastgele ortalama +%185, %90'lık +%389; %22,5'ini geçiyor; aralık [-%57; +%190].

### Şartlar (a) - (f) ve önerilen etiket

| şart | Z | ZH |
|---|---|---|
| (a) birleşik alt uç > 0 | HAYIR (-0,0108) | HAYIR (-0,0184) |
| (b) n >= 30 hücrede üst uç < 0 yok | HAYIR (AVR 2016-19) | HAYIR (AVR 2023-26) |
| (c) PL1 temiz | EVET | EVET |
| (d) gerçek - PL2 alt uç > 0 | EVET (+0,046; yukarıdaki uyarı) | EVET (+0,050) |
| (e) ham fark alt uç > 0 / olay ortancası > 0 / portföy > %90 | HAYIR (HAYIR / EVET / HAYIR) | HAYIR (HAYIR / EVET / HAYIR) |
| (f) en kalabalık ay hariç M2r işareti / en büyük 10 hariç ham fark işareti | HAYIR (2023-12 hariç -0,0031 aynı; ilk 10 hariç ham fark -0,0003 işaret döndü) | HAYIR (2024-11 hariç -0,0086; ilk 10 hariç -0,0013 döndü) |
| önerilen etiket | **TUTMADI** (üst uç +0,0026 < +0,10) | **TUTMADI** (üst uç +0,0029) |

Okuma (ayrı cümle): ham 15 mum farkının küçük artısı (+0,08 / +0,17 puan) en büyük 10 olaydan geliyor (payları farkın %138 / %179'u); onlar çıkınca fark eksiye dönüyor.

## OLASILIK TABLOSU (düzeltilmiş kapanışlarla; olay / EŞ A / EŞ B)

| ölçü | Z | ZH |
|---|---|---|
| 15 mumda önce +%10 | %15,0 / %13,8 / %15,1 | %21,5 / %17,9 / %19,1 |
| 15 mumda önce -%10 | %13,4 / %12,5 / %14,2 | %19,0 / %15,9 / %18,1 |
| hiçbiri (olay / EŞ A) | %71,6 / %73,7 | %59,5 / %66,1 |
| 15. mum getirisi ortalama | +%0,63 / +%0,56 / +%0,45 | +%0,88 / +%0,71 / +%0,57 |
| 15. mum ortanca; artıda biten (olay) | +%0,41; %52,7 | +%0,33; %52,0 |
| 60 günde +%20 gören (n 18.953 / 6.089) | %19,5 / %18,8 / %19,6 | %25,4 / %23,4 / %24,1 |
| 60 günde -%20 gören | %15,2 / %14,0 / %16,4 | %22,0 / %18,4 / %21,3 |
| 60. gün ham fark (EŞ A) [%95] | +0,24 puan [-0,29; +0,83] | +0,39 puan [-0,78; +1,83] |
| 250 günde ikiye katlama, pencere (n 17.276 / 5.457) | %6,0 / %5,3 / %5,4; KAT A 1,14 [1,05; 1,22], B 1,12 [1,04; 1,19] | %9,5 / %7,6 / %7,8; KAT A 1,26 [1,15; 1,37], B 1,22 [1,13; 1,31] |
| 250 günde yarıya inme, pencere | %9,0 / %7,6 / %10,1; KAT A 1,18 [1,11; 1,27], B 0,89 [0,84; 0,94] | %13,9 / %10,3 / %13,8; KAT A 1,35 [1,27; 1,44], B 1,01 [0,95; 1,08] |
| 250. gün kapanışı >= 2 x giriş | %3,4 / %3,0 / %2,9; KAT A 1,14 [1,03; 1,24] | %5,0 / %4,1 / %4,2; KAT A 1,22 [1,06; 1,37] |
| 250. gün kapanışı <= 0,5 x giriş | %4,0 / %3,2 / %4,8; KAT A 1,27 [1,14; 1,41] | %7,0 / %4,8 / %7,0; KAT A 1,48 [1,33; 1,67] |

Okuma (ayrı cümle): kırılım sonrası iki kuyruk da EŞ A'dan kalın (hem ikiye katlama hem yarıya inme daha sık; "hiçbiri" payı 2 - 7 puan düşük): olay sonrası hareket daha oynak, yönsüz. EŞ B'ye göre ikiye katlama biraz fazla, yarıya inme eşit ya da az.

## BİLGİ KOLLARI (karar değil; n, M2r [%95] EŞ A'ya göre; ham 15 mum fark)

| kol | Z | ZH |
|---|---|---|
| EŞ B'ye göre M2r | +0,0013 [-0,0064; +0,0090]; fark +0,18 puan [-0,08; +0,47] | -0,0019 [-0,0132; +0,0087]; +0,30 puan |
| baz derinliği en derin 1/3 / orta / en sığ | -0,0094 / -0,0064 / +0,0039 (kesim 0,777 / 0,857) | -0,0110 / -0,0080 / -0,0044 (0,734 / 0,836) |
| baz uzunluğu 60-120 / 121-250 / 250+ | +0,0013 (6.781) / +0,0013 (4.525) / -0,0113 (8.121) | -0,0089 (2.015) / +0,0103 (1.465) / -0,0166 [-0,0300; -0,0015] (2.760) |
| kapanış günün üst / alt yarısında | -0,0024 (17.588) / -0,0189 [-0,0317; -0,0055] (1.839) | -0,0057 (5.485) / -0,0231 [-0,0457; -0,0002] (755) |
| işlem değeri >= 5 M | -0,0033 [-0,0110; +0,0040] (15.297) | -0,0067 [-0,0190; +0,0056] (4.393) |
| doz Spearman (M2r ile derinlik / uzunluk / hacim oranı) | +0,015 / -0,018 / -0,003 | +0,023 / -0,009 / -0,007 |

Hiçbir bilgi kolunda M2r alt ucu 0'ın üstünde değil. Bilgi kolundan seçilen sayı sonuç değildir.

## OLAY SAYIMI (getiri okunmadan; Z / ZH)

Ham olay (likiditeden önce): ABD 20.390 / 8.509; AVR 4.264 / 1.183. Likit: 19.582 / 6.294; hücre dışı 0 / 0; bölünme günü 7 / 4 (eylem kaydı 6 / 4: DXC 2015-11-30, MMM 2024-04-01, NC 2017-10-02, OTEX 2017-01-25, TR 2016-03-04, XRX 2017-01-03; tamsayı kuralı 1: NFE 2026-01-02); t+16 yok 114 / 30; EŞ A yok 34 / 20; komşu dilime gevşetme 364 / 167. Ölçülen 19.427 / 6.240. EŞ A havuzu 1.718.907, EŞ B 6.240.540 hisse-gün.

## TESTLER

- Sentetik: gömülü taze kırılım Z ve ZH yakalandı; 30 gün önce de zirve kapanışı olan seri Z değil (br var); kapanışı eski zirveye eşit seri Z değil (br yok); hacimsiz kırılım Z evet, ZH hayır; EŞ A en az 10 gevşetmesi bilinen cevabı verdi.
- Kesme testi: rastgele 300 olayda seri t'de kesilince Z, ZH, br, oran, zirve, hacim ortancası, s60, DV20, ham kapanış(t-1), derinlik, uzunluk aynı (fark 0 / 300).
- Elle (K10): 3 rastgele Z olayı (MMS 2015-07-20, BBVA.MC 2026-06-17, EXPN.L 2019-02-05) ham panelden düz döngüyle yeniden kuruldu: 3 / 3 kırılım, son 60 günde kırılım yok.
- Bilinen cevap: ön kayıtta bilinen-cevap örneği yazılı değil (UYGULANMADI); yerine elle doğrulama.
- Bağımsız yeniden üretim (K11): satir_Z.csv'den birleşik M2r -0,003984 ve altı hücre json ile aynı; 5 rastgele ABD olayının z ve r15 değeri ham Yahoo panelinden ayrı kodla aynı çıktı (5 / 5).

## SINIRLAR

Yalnız yaşayan hisseler (zirve kıran hissede yanlılık küçük); Avrupa evreni bugünün büyük şirketleri; tek günlük, sözle tam tanımlı olay olduğu için göz kapısı ve gösterim dosyası yok. Açılış tek baskı, maliyet düşülmedi. Zirve düzeltilmiş kapanışla ölçüldü: temettü düzeltmesi ekrandaki zirveden biraz farklı olabilir. PL2 tabanı mekanik olarak aşağı yanlı olabilir (yukarıda). Eylem kaydındaki bölünme günlerinin bazıları pay ayrılmasıdır (MMM, DXC, XRX, NC); EK4 kuralı aynen uygulandı. Sonuç bir olasılık tablosudur; öneri değildir.

## KONTROL LİSTESİ

`IZ_ARA_ZIRVE_KONTROL.md` (K1 - K13 EVET, K14 UYGULANMAZ; kanıtlı); her komutta `IZ_KARNE.ik_kontrol_kapisi` geçti. Defter dosyalarına, `iz_ara_gap.py`'ye, `.claude`'a dokunulmadı; commit yok; ağ kullanılmadı; e-posta / anahtar yok.

## HATA

1. KENDİ HATAM (denetim kodu, sonucu etkilemedi): K11 yeniden üretiminin ilk denemesinde s60'ı 59 getiriyle (61 yerine 60 kapanışla) hesapladım; z değerleri %0 - 1 farklı çıktı. Düzeltilince 5 / 5 aynı.
2. Ön kayıt uygulama belirsizlikleri (ölçümden önce Z1 - Z11'de yazıldı): "en az 310 geçerli bar" t'den önce 310 bar diye; "son 250 gün" EŞ A oranında t dahil; ZH PL2'sinde ham Z olaylarına uzaklık; t+16 şartı EK4'teki gibi harfiyen.
3. PL2 yanlılığı (yöntem notu; karar değişmez): 30 bar uzaklık kuralı kırılım öncesi yükselen günleri dışlıyor; PL2 ortalaması -0,057 / -0,067 olarak çıktı; (d) EVET'i bu yüzden zayıf kanıt.
4. Veri: eylem.parquet pay ayrılmalarını bölünme sayıyor (MMM 2024-04-01 Solventum vb.); bu günlerdeki 6 olay atıldı (EK4 kuralı). Etkisi 19.427 olayda ihmal edilebilir.
