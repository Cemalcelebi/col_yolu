# İZ ARAMA DEVRİ 4 — B AJANI RAPORU: KAÇINMA DURUM TESTİ (D1 = DD denetçi değişikliği, D2 = VB varlık büyümesi)

Ön kayıt: IZ_ARA5_IS_TANIMI_2026-12-09.md (872d930), B bölümü + ORTAK. Uygulama ayrıntıları: IZ_ARA5_DURUM_KONTROL.md (U1 - U15; koddan önce yazıldı). Kod: iz_ara5_durum.py (sürüm 1.0), test_iz_ara5_durum.py. Sonuç: iz_ara5_durum_sonuc.json. Satırlar: $SCR/iz_ara/t5b/satir_D.parquet (208.199 satır), kimlik_D.parquet (sembol, karar günü, DD, VB).
Sıra uygulandı: kontrol kapısı -> isaret (getirisiz) -> test (sentetik 6 / 6 + gerçek veride 3 kesim, fark 0) -> kalibrasyon (300) -> plasebo (PL1 2.000, PL-ŞİRKET 200) -> kos (BİR KEZ, 2026-12-09 10:22 UTC).
Evren: ABD, cetvel L evreni, SIC 6000 - 6799 hariç (SIC'i olmayan satır 0), karar günleri 2015-01 .. 2025-08 (128 ay). Ölçülen satır 207.768; 250. barı olmayan 11; x3 ile atılan 420.

ÖNERİLEN ETİKET (ön kayıtlı kurala göre; karar ana modelin): D1 = AYRI ADAY (kırılgan, bkz. BELİRSİZLİK 1); D2 = AYRI ADAY. İkisi de yalnız KAÇINMA tarafıdır: ikiye katlama (K) farkı sıfır.

## BULGU TABLOSU

FARK_Z = Z - kontrol Z ortalaması (Z = 250 barda yarıda ya da aşağıda). Aralıklar %95; ay kümeli ve şirket kümeli çok terimli bootstrap, B = 20.000, tohum 1, sıra (giriş günü, sembol). p iki yönlü.

| | D1 (DD) | D2 (VB) |
|---|---|---|
| işaretli satır / şirket | 9.211 / 899 | 15.692 / 1.075 |
| FARK_Z ortalama | +4,31 puan | +6,18 puan |
| ay kümeli %95 | [+3,15; +5,45], p 0,0001 | [+4,51; +7,86], p 0,0001 |
| şirket kümeli %95 | [+2,59; +6,09], p 0,0001 | [+4,81; +7,57], p 0,0001 |
| medyan satır farkı | -4,68 puan (Z ikili; çoğu satır 0 - kontrol payı) | -3,97 puan |
| en büyük 10 satır hariç ortalama | +4,21 (işaret aynı) | +6,12 (işaret aynı) |
| hücre 2015-17 | n 1.671; +0,62 [-0,48; +1,71] | n 2.684; +3,40 [+2,07; +4,79] |
| hücre 2018-22 | n 4.509; +6,78 [+5,02; +8,37] | n 9.830; +7,95 [+5,50; +10,34] |
| hücre 2023-25 | n 3.031; +2,69 [+0,96; +4,27] | n 3.178; +3,06 [+1,68; +4,41] |
| yıl yıl (n >= 30 olan 11 yıl) artı olan | 9 / 11 (2016 -0,4; 2024 -0,8) | 10 / 11 (2019 -1,0) |
| şirket başına tek satır (ilk işaretli ay) | n 899; +10,01; ay [+7,39; +12,83]; bağımsız [+7,48; +12,57] | n 1.075; +7,78; ay [+3,69; +12,46]; bağımsız [+5,54; +10,06] |
| FARK_K (kazanan tarafı) | -0,51 [-1,12; +0,15] ay; p 0,127 | -0,36 [-0,91; +0,24] ay; p 0,241 |
| MUTLAK: Z payı işaretli / kontrol | %20,3 / %15,9 | %20,3 / %14,1 |
| MUTLAK: K payı işaretli / kontrol | %7,3 / %7,8 | %7,4 / %7,8 |
| MUTLAK: r250 ortancası işaretli / kontrol (ağırlıklı) | -%6,6 / -%2,3 | -%7,3 / -%0,2 |
| kontrol düzeyi | hepsi OYN x LİK hücresi (ortanca 198 kontrol) | hepsi OYN x LİK (ortanca 175) |

KARAR ŞARTLARI: D1 ve D2'de (1) EVET, (2) EVET, (3) EVET, (4) EVET, (5) EVET, (6) EVET.

EKLEDİĞİ (TB yok, GB yok, piyasa değeri bilinen ve >= 50 M$; işaretli ve kontrol birlikte süzüldü, kontrol alt kümede yeniden kuruldu):
- D1: n 5.561 / 607 şirket; +1,81 puan; ay [+0,90; +2,72] (p 0,0002); şirket [-0,01; +3,68]. Ay alt ucu > 0 olduğu için ön kayıt metnine göre "AYRI ADAY". Ama bu alt kümede (1) ve (3) KALIYOR (şirket kümeli alt uç sıfırda; yıl şartı tutmuyor). Bkz. BELİRSİZLİK 1.
- D2: n 12.080 / 829 şirket; +5,21; ay [+3,61; +6,86]; şirket [+3,80; +6,69]; dört şart da tutuyor -> AYRI ADAY.

BİLGİ satırları (karar değil):
- 60 gün getiri farkı: D1 -1,63 puan [-2,68; -0,50]; D2 -1,92 [-2,87; -0,95].
- Pencere içinde -%50'yi görme: D1 +4,02 [+2,81; +5,20] (%31,2 / %27,2); D2 +7,39 [+5,35; +9,45] (%32,4 / %25,0).
- Doz: DD + aynı 250 günde 8-K 4.02 ya da NT: n 2.286 / 339; +12,25 [+9,45; +14,73]. VB >= +1,00: n 7.088 / 608; +9,91 [+7,60; +12,12]. İkisinde de etki doz büyüyünce artıyor.
- OYN x MOM x LİK kovası: D1 +4,08 [+2,95; +5,18]; D2 +5,66 [+4,16; +7,17].
- Oynak havuz (oyn60 >= 0,030): D1 n 5.520, +6,85 [+5,12; +8,49] (yıl şartı kalıyor); D2 n 9.679, +7,76 [+5,88; +9,64].
- B evreni (DV20 >= 5 M$): D1 n 4.506, +3,52 [+2,35; +4,69] (yıl şartı kalıyor); D2 n 11.042, +5,15 [+3,35; +6,97].
- x3 atılmadan: D1 +4,40; D2 +6,22 (değişmiyor).
- EKLEDİĞİ, piyasa değeri bilinmeyenler dahil: D1 n 6.734, +2,32 [+1,47; +3,19]; D2 n 13.644, +5,07 [+3,48; +6,71].
- DD ve VB birlikte (kontrol: ikisini de taşımayan): n 1.254 / 229; +12,46 [+8,94; +15,79].
- Yaygınlık (ölçülen evrende, yıl yıl): DD %3,3 - %6,0 (2021 %5,9; 2025 %6,0); VB %4,1 - %12,1 (2021 %11,6; 2022 %12,1; 2024 %4,1).

## OLASILIK TABLOSU (250 bar; kat = işaretli pay / kontrol payı; ay kümeli %95)

| olay | D1 işaretli | D1 kontrol | D1 kat | D2 işaretli | D2 kontrol | D2 kat |
|---|---|---|---|---|---|---|
| yıl sonunda yarıda (Z) | %20,3 | %15,9 | 1,27 [1,21; 1,32] | %20,3 | %14,1 | 1,44 [1,36; 1,51] |
| yıl sonunda ikiye katlamış (K) | %7,3 | %7,8 | 0,94 [0,85; 1,02] | %7,4 | %7,8 | 0,95 [0,87; 1,03] |
| pencere içinde -%50 görme | %31,2 | %27,2 | 1,15 [1,11; 1,19] | %32,4 | %25,0 | 1,30 [1,22; 1,37] |

## PLASEBO (gerçek sonuçtan önce koşuldu; işaretli satırların sonucu bellekte gizliydi)

| | yanlılık (puan) | SE (puan) | "ay alt > 0" payı | "şirket alt > 0" payı | sonuç |
|---|---|---|---|---|---|
| D1 PL1 (2.000) | -0,011 | 0,008 | %2,7 | %0,35 | temiz |
| D1 PL-ŞİRKET (200) | -0,371 | 0,043 | %6,5 | %0,0 | temiz (eşik 0,5) |
| D2 PL1 (2.000) | +0,011 | 0,006 | %2,65 | %0,1 | temiz |
| D2 PL-ŞİRKET (200) | -0,210 | 0,033 | %7,0 | %0,0 | temiz |

SE'ler eşiğin (0,5 puan) üçte birinin altında; tekrar artırılmadı. PL-ŞİRKET'te taşınan satırların ortalama %69 (D1) / %62 (D2)'si hedef şirkette o ay ölçülebildi.

## KALİBRASYON (300 tekrar; sahte işaret = işaret takviminin hiç işaretlenmemiş şirketlere taşınması)

| | D1 | D2 |
|---|---|---|
| etki 0: yanlış ADAY (şart 1 - 4 birlikte) | 0 / 300 (%0) | 0 / 300 (%0) |
| +5 puan gömülü (satır düzeyi): yakalama | %99,3 | %100 |
| +5 puan gömülü (şirket düzeyi, bilgi): yakalama | %93,7 | %99,3 |
| boşta ortalama fark | -0,27 puan | -0,23 puan |

Şart (6) sağlandı; yakalama >= %80.

## SINIRLAR
- Yalnız bugün yaşayan hisseler: batan şirketler yok, Z eksik ölçülür (tutucu yön değil, iki tarafta da eksik; işaretlide daha çok eksik olması beklenir).
- Aynı veri: Devir 3'te (Ç377) aynı iki konu bilgi satırı olarak görülmüştü (1,50 / 1,35 kat); bu ölçüm o konularda 2. YÖNTEMDİR. Sonuç en çok ADAY'dır; İZ için ileri test ve kasa kuralı gerekir.
- Etki dönemsel: D1 2015-17 hücresinde sıfır ( +0,62 [-0,48; +1,71] ); iki işaretin de en büyük etkisi 2021-22'de (D2 2021 +19,2 puan). 2021-22 SPAC / yeni kote döneminin payı ayrıca ölçülmedi.
- Kazanan tarafı yok: işaretli hissede ikiye katlama payı kontrolden farksız (biraz düşük). Kaçınma işaretidir, yükseliş göstermez, öneri değildir.
- Medyan satır farkı eksi: Z ikili, satırların çoğu 0 - kontrol payı; etki az sayıda çöken satırdan gelir (ilk 10 hariç işaret aynı).
- Yalnız ABD.

## KONTROL LİSTESİ
IZ_ARA5_DURUM_KONTROL.md'deki tablo (K1 - K13 EVET, K14 UYGULANMAZ); ölçüm komutları IZ_KARNE.ik_kontrol_kapisi ile başladı. Ek kanıtlar:
- K2 geleceğe bakma: gerçek veride 3 kesim (2016-06-30, 2020-03-16, 2024-11-29; fiyat fiziksel kesik, SEC filingDate <= kesim, olgular filed <= kesim): 18 / 63 / 119 karar günü x 2.304 / 2.728 / 3.496 sembol; evren, hücre, DD, VB, büyüme, TB, GB, PD farkı 0.
- K10 ayrıştırma (elle doğrulama): DD 12 işaretli + 6 işaretsiz hisse-ay sec_tum ve ham sec_ham json'dan: 18 / 18 aynı; VB 12 işaretli + 6 işaretsiz ham companyfacts json'dan ayrı kodla: 18 / 18 aynı (büyüme değeri birebir). VB okuyucusu E3 buyume_tum ile: 28.169 ortak kayıtta değer farkı 0; yalnız E3'te 4 kayıt (bkz. BELİRSİZLİK 7).
- K11 yeniden üretim: satır dosyasından bağımsız kısa kodla (groupby) birleşik FARK_Z (D1 +4,31; D2 +6,18), üç hücre ve mutlak paylar birebir; 4 satırın r250'si ham fiyat dosyasından birebir.

## HATA
1. Kalibrasyon ilk koşusu çöktü (sonuç okunmadan): plasebo / kalibrasyon havuzu gizli tabloda d5_uyg (r250 sonlu) ile kuruluyordu; işaretli satırların r250'si gizli (NaN) olduğu için işaretli satır kümesi boştu. Düzeltme: ölçülebilirlik olc & ~x3 bayraklarından okunur (DÜZELTME notu kodda). satir_D.parquet o çöken koşuda kuruldu; içeriği kos'tan önce okunmadı (kos öncesi tek kuru deneme sonuç sütunları rastgele sayılarla değiştirilmiş kopyada yapıldı).
2. İlk isaret başlatması /usr/bin/time olmadığı için hiç başlamadı (etkisiz).
Sıradan sapma yok; kos bir kez koşuldu.

### BELİRSİZLİK
1. D1 EKLEDİĞİ: ön kayıt "ay kümeli alt uç > 0 ise AYRI ADAY" diyor; D1'de ay alt ucu +0,90 (geçer) ama şirket kümeli alt uç -0,01 ve yıl şartı bu alt kümede tutmuyor. Metin açık olduğu için metin uygulandı (AYRI ADAY); tutucu okumayla (ana şartların aynısı) etiket "ADAY (Ç366 ailesiyle örtüşüyor; eklediği gösterilemedi)" olurdu. Karar ana modelin.
2. Plasebo ve kalibrasyon tekrarlarında küme bootstrap'ı Poisson(1) ağırlıklı (B 20.000, sabit matris, tohum 99); kos'ta çok terimli (cetvel). U9.
3. Kalibrasyonda +5 puan gömme satır başına bağımsız (iyimser); şirket düzeyi gömme de yazıldı (%93,7 / %99,3).
4. PL-ŞİRKET ve kalibrasyonda alıcı şirketler hiç işaretlenmemiş şirketler (tanım gereği daha sağlıklı): boşta yanlılık -0,2 .. -0,4 puan (tutucu yönde); yanlış ADAY %0 bu yüzden biraz iyimser olabilir.
5. Gizli tabloda işaretli satırın x3 bayrağı (gelecek fiyattan; sonuç değil, cetvel dışlama kuralı) havuz kurmak için kullanıldı.
6. Karar günü t'nin hissenin geçerli barı olması şart değil (cetvel evreni ACf ileri dolu); giriş barının (t+1) geçerli olması şart. r250 hissenin geçerli bar dizisinde, bar 1 = giriş.
7. E3 karşılaştırmasında yalnız E3'te olan 4 kayıt incelenmedi (bilgi; VB'yi elle doğrulama ve kesme testi ayrıca tuttu).
8. EKLEDİĞİ'de piyasa değeri bilinmeyen satır dışarıda (PD >= 50 M$ "bilinen" diye okundu); bilinmeyenler dahil kolu da yazıldı.
9. Doz NT = NT 10-K ve NT 10-Q.
10. Kesme testinde bölünme listesi tam tutuldu (Yahoo düzeltmeli fiyat zaten sonraki bölünmeleri taşıyor; gerçek kapanış çarpanı aynı kalır).
11. Kontrol satırı kontrolsüz kalan yok (hepsi OYN x LİK düzeyinde >= 15); "LİK düşer" ve "satır atılır" yolları kullanılmadı (0 satır).

## ÖNERİLEN DEFTER KAYDI (taslak; deftere yalnız ana model yazar)
Ç3xx (9 Aralık 2026; Devir 4 B; ön kayıt 872d930; 2. YÖNTEM): KAÇINMA DURUM TESTİ, ABD, hisse-ay 2015-01 .. 2025-08, L evreni, finans hariç; işaretli hisse / aynı gün aynı OYN x LİK hücresindeki işaretsiz hisse; ölçü 250 barda yarıda olma farkı. D1 DENETÇİ DEĞİŞİKLİĞİ (son 250 günde 8-K 4.01): 9.211 satır / 899 şirket; yarıda %20,3 / %15,9 (+4,3 puan [+3,2; +5,5]; şirket kümeli [+2,6; +6,1]); şirket başına tek satır +10,0; 11 yılın 9'u artı; 2015-17 hücresi sıfır; ikiye katlama %7,3 / %7,8 (fark yok); ortanca r250 -%6,6 / -%2,3. D2 VARLIK BÜYÜMESİ (son 10-K'da Assets +%50 ve üstü, ilk açıklanan değer): 15.692 / 1.075; yarıda %20,3 / %14,1 (+6,2 [+4,5; +7,9]); tek satır +7,8; 11 yılın 10'u artı; ikiye katlama %7,4 / %7,8; ortanca -%7,3 / -%0,2. Plasebo temiz (PL1 yanlılık 0,01; PL-ŞİRKET -0,37 / -0,21), kalibrasyon yanlış ADAY %0, +5 yakalama %99 - 100; kesme 3 kesimde fark 0; elle 18 / 18 + 18 / 18. Ç366 işaretleri (ters bölünme, geç bildirim, PD < 50 M$) dışarıda: D2 +5,2 [+3,6; +6,9] (AYRI ADAY); D1 +1,8 [+0,9; +2,7] ay kümeli, şirket kümeli sıfırda (metinle AYRI ADAY, kırılgan). Doz artıyor (DD + 4.02 / NT +12,3; VB >= +%100 +9,9; ikisi birlikte +12,5). ÖNERİLEN ETİKET: D1 AYRI ADAY (kırılgan), D2 AYRI ADAY; yalnız kaçınma; aynı veride 2. yöntem: en çok ADAY; ileri test (yeni veri, aynı komut) ve kasa kuralı gerekir. Bağımsız denetçiye gider (ORTAK DENETİM).
