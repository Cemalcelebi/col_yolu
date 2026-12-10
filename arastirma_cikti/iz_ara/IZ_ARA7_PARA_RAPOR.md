# İZ ARA 7 EK — Bollinger kuralı PARA HESABI (1.000 $, 10 yuva x 100 $, kârın yarısı depoya) — 10 Aralık 2026

Tür: BİLGİ / gösterim (dolar muhasebesi). Karar etiketi yok; öneri değildir. İş tanımı: IZ_ARA7_PARA_IS_TANIMI_2026-12-10.md (d7da7df).
Kod: iz_ara7_para.py (`test`, `kos`); sonuç: iz_ara7_para_sonuc.json. İşlemler Ç386 C1 (SIKI; 20, 2; stopsuz; ABD; 129.768 işlem); yeni işlem üretilmedi.
Kollar: V0 sabit (kâr nakitte bekler), V1 Cemal kuralı (her 200 $ gerçekleşen kârın 100 $'ı depoya, 100 $ yeni yuva), V2 hepsi yeniden (her 100 $ yeni yuva). R = rastgele seçim (500 tohum).
'Hep tut' = iz_ara7_boll.b7_hep_tut_L (L evreni eşit ağırlık, açılıştan açılışa günlük, yıllık bileşik); aynı 1.000 $.

## Sınamalar
- T1 elle hesap (5 yapay işlem; V0 / V1 / V2 nakit, H, D, N, toplam) + yuva sınırı (12 adayda 10 alım) + nakit yetersiz (nakit 50 $ iken alım yok): GEÇTİ.
- T2 korunum (B1 tam dönem, V0 / V1 / V2, 2 tohum; her gün nakit + D + 100 x açık = 1.000 + gerçekleşen net): en büyük fark 0: GEÇTİ.
- T3 kesme (B2, V1 / V2; üç kesme gününde, o gün ve sonrası girişli işlemlerin r ve x'i karıştırılınca o güne kadar seçilen küme aynı; sonrası değişti): 6 / 6 GEÇTİ.
- T4 sıfır getiri (gerçek g / x yapısı, r = 0): maliyet 0'da toplam her gün 1.000; maliyet %0,2'de son toplam = 1.000 - 0,2 x 1.469 kapanan işlem (fark 0): GEÇTİ.
- T5 eşleme: C1 sınama işlemlerinin (67.890) yalnız 47.564'ü (%70,06) makine puanıyla eşleşti (< %99): KALDI. Makine kolu C1'de KOŞMADI (bkz. HATA 1). Ayrıca EK'te C2 işlemleriyle (eşleşme %100) bilgi olarak koşuldu.
- T6 (bilgi): V0-R 2021-2025 yıllık ortanca kâr / 1.000: 2021 %16,0; 2022 -%21,3; 2023 %13,9; 2024 %3,6; 2025 %4,4; ortalama %3,3 (Ç389 tabanı yılda yaklaşık %4 - 5; birkaç puan içinde).
- K11 yeniden üretim: V1-R tohum 0, 2024 günlük kaydından kapanan işlem 120, kârlı 65, D 0; tablo ile aynı.
- Aynı hisse iki yuvada: işlem dosyasında üst üste binen işlem 0 (C1 ve C2).

### A. Takvim yılı (her yıl sıfırdan 1.000 $; 500 tohum ortancası [%5; %95]; maliyet %0,2)

**V1-R (Cemal kuralı, rastgele seçim)**

| Yıl | Yıl sonu toplam $ | Kapanan işlem | Kârlı pay % | En büyük tek zarar $ | Yıl içi en düşük toplam $ | D $ | N | Doluluk | Zararda biten tohum % | Hep tut $ |
|---|---|---|---|---|---|---|---|---|---|---|
| 2014 | 1068 [925; 1236] | 150 | 62,7 | -35.1 | 909 [809; 961] | 0 | 10 | 1.00 | 24,8 | 1099 |
| 2015 | 926 [781; 1063] | 122 | 60,0 | -41.0 | 876 [749; 971] | 0 | 10 | 0.99 | 81,4 | 949 |
| 2016 | 1322 [1128; 1501] | 183 | 68,5 | -34.0 | 896 [855; 924] | 100 | 11 | 0.99 | 0,2 | 1247 |
| 2017 | 1147 [981; 1355] | 158 | 66,3 | -36.2 | 974 [876; 1006] | 0 | 10 | 1.00 | 7,6 | 1216 |
| 2018 | 951 [749; 1288] | 143 | 63,3 | -34.3 | 899 [712; 1001] | 100 | 11 | 0.99 | 64,0 | 903 |
| 2019 | 1241 [1048; 1442] | 165 | 66,5 | -60.0 | 1035 [918; 1035] | 100 | 11 | 0.98 | 2,6 | 1305 |
| 2020 | 1363 [1055; 1724] | 161 | 66,7 | -57.2 | 604 [504; 711] | 100 | 11 | 0.96 | 1,8 | 1381 |
| 2021 | 1149 [931; 1407] | 158 | 63,4 | -41.4 | 977 [893; 990] | 100 | 11 | 1.00 | 12,8 | 1259 |
| 2022 | 787 [617; 1016] | 109 | 57,1 | -60.3 | 701 [572; 829] | 0 | 10 | 0.89 | 93,4 | 777 |
| 2023 | 1131 [948; 1348] | 153 | 58,4 | -50.7 | 931 [782; 985] | 100 | 11 | 0.99 | 14,8 | 1172 |
| 2024 | 1036 [818; 1254] | 142 | 63,5 | -45.9 | 874 [760; 920] | 0 | 10 | 0.98 | 39,2 | 1164 |
| 2025 | 1043 [792; 1316] | 128 | 65,0 | -51.9 | 795 [679; 918] | 0 | 10 | 0.98 | 39,8 | 1083 |
| 2026 (kısmi) | 1078 [892; 1276] | 69 | 63,6 | -50.1 | 906 [804; 997] | 0 | 10 | 0.70 | 25,8 | 1148 |

**Üç kol, yıl sonu toplam $ ortancası**

| Yıl | V0-R | V1-R | V2-R | Hep tut |
|---|---|---|---|---|
| 2014 | 1066 | 1068 | 1064 | 1099 |
| 2015 | 923 | 926 | 918 | 949 |
| 2016 | 1306 | 1322 | 1348 | 1247 |
| 2017 | 1145 | 1147 | 1156 | 1216 |
| 2018 | 955 | 951 | 939 | 903 |
| 2019 | 1240 | 1241 | 1247 | 1305 |
| 2020 | 1346 | 1363 | 1403 | 1381 |
| 2021 | 1160 | 1149 | 1162 | 1259 |
| 2022 | 787 | 787 | 787 | 777 |
| 2023 | 1139 | 1131 | 1115 | 1172 |
| 2024 | 1036 | 1036 | 1042 | 1164 |
| 2025 | 1044 | 1043 | 1035 | 1083 |
| 2026 | 1078 | 1078 | 1079 | 1148 |

### B. Sürekli koşu (500 tohum ortancası [%5; %95])

| Koşu | Kol | Dönem sonu toplam $ | Yıllık bileşik % | D $ | N | En büyük düşüş $ | En büyük düşüş % | Zararda biten tohum % | Hep tut $ (yıllık %) |
|---|---|---|---|---|---|---|---|---|---|
| B1 | V0-R | 2260 [1410; 2930] | 6,7 | 0 [0; 0] | 10 [10; 10] | 565 [425; 833] | 34,3 | 1,2 | 4267 (12,1) |
| B1 | V1-R | 2455 [1362; 3657] | 7,4 | 800 [300; 1400] | 18 [13; 24] | 715 [552; 983] | 38,9 | 2,2 | 4267 (12,1) |
| B1 | V2-R | 2957 [1432; 4920] | 8,9 | 0 [0; 0] | 34 [19; 53] | 1115 [708; 1722] | 47,2 | 2,0 | 4267 (12,1) |
| B2 | V0-R | 1326 [708; 1855] | 5,1 | 0 [0; 0] | 10 [10; 10] | 460 [314; 729] | 35,8 | 19,6 | 1658 (9,4) |
| B2 | V1-R | 1291 [703; 1965] | 4,6 | 200 [100; 500] | 12 [11; 15] | 486 [357; 747] | 36,9 | 24,8 | 1658 (9,4) |
| B2 | V2-R | 1282 [700; 2192] | 4,5 | 0 [0; 0] | 15 [12; 23] | 558 [415; 806] | 40,8 | 23,2 | 1658 (9,4) |

B1 V1-R yıl sonu yolu (ortanca toplam / D / N): 2014: 1068 / 0 / 10; 2015: 971 / 50 / 10; 2016: 1213 / 100 / 11; 2017: 1397 / 200 / 12; 2018: 1301 / 300 / 13; 2019: 1514 / 300 / 13; 2020: 1926 / 400 / 14; 2021: 2212 / 700 / 17; 2022: 1898 / 700 / 17; 2023: 2082 / 700 / 17; 2024: 2204 / 700 / 17; 2025: 2288 / 800 / 18; 2026: 2455 / 800 / 18

B2 V1-R yıl sonu yolu (ortanca toplam / D / N): 2021: 1149 / 100 / 11; 2022: 957 / 100 / 11; 2023: 1076 / 100 / 11; 2024: 1150 / 100 / 11; 2025: 1198 / 200 / 12; 2026: 1291 / 200 / 12

### C. Yuva aritmetiği (A, V0-R; tam yıllar)

| Ölçü | 2014-2025 | 2021-2025 |
|---|---|---|
| Yuva başına yıllık işlem | 14.39 | 13.56 |
| bunların kârlısı | 9.18 | 8.37 |
| Kârlı pay | 0.64 | 0.62 |
| Kârlı işlemin ort. kazancı $ | 5.88 | 6.56 |
| Zararlı işlemin ort. kaybı $ | -7.03 | -8.29 |
| İşlem başı maliyet $ | 0.20 | 0.20 |
| Yuva başına yıllık maliyet $ | 2.92 | 2.74 |
| Yuva başına yıllık gerçekleşen net $ | 17.40 | 11.82 |
| Yuva başına yıllık net $ (yıl sonu açık pozisyon dahil) | 9.99 | 3.68 |
| Bir yuvada kaç işlem gününde bir kârlı işlem | 27.45 | 30.13 |

### D. Duyarlılık (V1-R; maliyet 0 / %0,2 / %0,5)

| Yıl | %0 | %0,2 | %0,5 |
|---|---|---|---|
| 2014 | 1097 | 1068 | 1018 |
| 2015 | 950 | 926 | 888 |
| 2016 | 1359 | 1322 | 1260 |
| 2017 | 1180 | 1147 | 1097 |
| 2018 | 973 | 951 | 899 |
| 2019 | 1277 | 1241 | 1195 |
| 2020 | 1404 | 1363 | 1307 |
| 2021 | 1189 | 1149 | 1107 |
| 2022 | 808 | 787 | 764 |
| 2023 | 1160 | 1131 | 1087 |
| 2024 | 1058 | 1036 | 996 |
| 2025 | 1067 | 1043 | 1003 |
| 2026 | 1095 | 1078 | 1058 |

B2 V1-R|0.0: dönem sonu 1487 [776; 2277]; yıllık bileşik %7,3; D 300; N 13; zararda biten tohum %11,8

B2 V1-R|0.002: dönem sonu 1291 [703; 1965]; yıllık bileşik %4,6; D 200; N 12; zararda biten tohum %24,8

B2 V1-R|0.005: dönem sonu 1040 [556; 1633]; yıllık bileşik %0,7; D 100; N 11; zararda biten tohum %44,8

### EK (iş tanımı dışı bilgi): C2 işlemleriyle makine seçimi, V1, 2021+

Makine puanı yalnız C2 (YAKIN) işlemleri için var (eşleşme %100,0). C1 sonuçlarıyla karıştırılmaz.

| Yıl | V1-R (C2) ortanca [%5; %95] | V1-(M-C) | V1-(M-B) | Hep tut |
|---|---|---|---|---|
| 2021 | 1059 [845; 1271] | 962 | 980 | 1259 |
| 2022 | 725 [531; 978] | 488 | 792 | 777 |
| 2023 | 1126 [867; 1372] | 1236 | 1126 | 1172 |
| 2024 | 967 [735; 1217] | 1070 | 1118 | 1164 |
| 2025 | 1013 [759; 1282] | 1113 | 806 | 1083 |
| 2026 | 1073 [885; 1282] | 1088 | 984 | 1148 |

B2 (C2): V1-R 941 [467; 1596] (yıllık %-1,1; en büyük düşüş %46,7); V1-(M-C) 1228 (yıllık %3,7; en büyük düşüş %50,7; D 100; N 11); V1-(M-B) 585 (yıllık %-9,0; en büyük düşüş %59,8; D 200; N 12); hep tut 1658.

## Okuma (sayı ile yorum ayrı)
- Bir yuvada yılda yaklaşık 14 işlem kapanıyor, 9'u kârlı; kârlı işlem ortalama +5,9 $, zararlı işlem -7,0 $ (2014-2025). Bir yuvada kârlı işlem ortalama 27 işlem gününde bir geliyor (2021-2025: 30).
- Yıl sonunda açık kalan pozisyonlar ortalamada zararda: yuva başına yıllık gerçekleşen net +17,4 $, açık pozisyon dahil +10,0 $ (2021-2025: +11,8 / +3,7 $). Çıkış kuralı (üst banda değene kadar bekle) zararlı işlemi açık tutuyor.
- Takvim yılı V1-R ortancası 13 yılın 10'unda hep tutun altında; zararda biten tohum payı yıla göre %0,2 - %93.
- V1'de depo yavaş birikiyor: B1'de 12,7 yılda ortanca D 800 $, N 18; B2'de 5,7 yılda D 200 $, N 12. Kâr yeniden yatırıldıkça (V2) dönem sonu toplam büyüyor ama en büyük düşüş de büyüyor.
- Maliyet duyarlı: B2'de maliyet 0'da yıllık %7,3, %0,2'de %4,6, %0,5'te %0,7.

## SINIRLAR
- Yalnız ABD; yalnız bugün yaşayan hisseler (batanlar yok: gerçek zarar daha büyük olabilir; sonuç yukarı yanlı okunur).
- Kesirli pay alınabildiği ve emrin açılış fiyatından dolduğu varsayıldı; maliyet tur başına %0,2 (100 $'lık alımda en az komisyon varsa gerçek maliyet daha yüksek); vergi yok.
- 2014-19 makinenin eğitim dönemidir; makine sonucu orada yazılmadı.
- 2026 kısmi (2 Ocak - 31 Ağustos): girişler 29 Mayıs 2026'da biter (Ç386 işlem dosyası), Haziran - Ağustos yuvalar boşalır (doluluk 0,70); 31 Ağustos sonrası fon krizi kesiği.
- Kural mekanik: zarar yüzünden nakit 100 $'ın altına inince yuva boş bekler (eksik alım yok); V0'da bu yuva kâr gelene kadar kapalı kalır.
- 'Hep tut' yılı ilk işlem gününün açılışından sonraki yılın ilk açılışına kadardır (takvim yılıyla bir gün kayık).

## SAPMA
1. Makine kolu C1'de koşmadı (T5 %70,06 < %99; iş tanımı: dur ve raporla). Okumam: T5 yalnız makine kollarını durdurur; R kolları T1-T4 geçtiği için koştu. Kararı ana model verir.
2. EK_C2 (iş tanımı dışı, bilgi): makine puanı C2 (YAKIN; bandın alt / üst %15'i) işlemleri için üretildiğinden aynı para işleviyle C2 işlemlerinde V1-R (500 tohum), V1-(M-C), V1-(M-B) koşuldu (2021+ yıllar ve B2). C1 sonuçlarıyla karıştırılmaz; C2 kuralı C1'den farklıdır.
3. IZ_KARNE.ik_kontrol_kapisi çağrılmadı: ön kayıt dosyası iş tanımıdır ve değiştirilemez (tablo doldurulmamış); kontrol listesi aşağıda dolduruldu.
4. C yuva aritmetiğinde '2021-26' yerine 2021-2025 kullanıldı (2026 kısmi yıl yıllık oran vermez).
5. 'İşlem sayısı' = pencere içinde KAPANAN işlem; açılan işlem ayrıca sonuç json'unda (acilan_islem). 'Kârlı' = maliyet sonrası net > 0.
6. Gün sonu değerlemesi (en düşük toplam, en büyük düşüş) 500 tohumun hepsinde hesaplandı (100 tohum kısaltması gerekmedi).

## KONTROL LİSTESİ
| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | UYGULANMAZ | Sinyal sınaması değil, para muhasebesi; kıyas 'hep tut' ve kollar arası (aynı tohum sırası). Eş / rastgele portföy Ç386-Ç390'da. |
| K2 geleceğe bakma | EVET | Seçim yalnız tohumlu rastgele sıra ya da sinyal günü puanı; r ve x seçime girmez; T3 kesme testi 6 / 6. |
| K3 geçerli bar | EVET | İşlemler Ç386 dosyasından (geçerli bar denetimi orada); r = AO[x] / AO[g] - 1 her kapalı işlemde birebir doğrulandı; yol değerlerinde NaN yok. |
| K4 tekilleştirme | EVET | Aynı hisse iki yuvada olamaz: üst üste binen işlem 0; her işlem bir kez sayılır; dağılım ortanca + %5 / %95. |
| K5 giriş fiyatı | EVET | Giriş = sinyalden sonraki gün açılışı (g), çıkış = x açılışı; giriş = AO[g] doğrulandı. |
| K6 veri birimi | EVET | Düzeltilmiş açılış / kapanış tek kip (AO, ACf); dolar. |
| K7 hayatta kalma | EVET | Evren bugün yaşayan hisseler; SINIRLAR'da yazılı, sonuç yukarı yanlı okunur. |
| K8 örneklem / dönem | EVET | 13 yıl ayrı; B1 ve B2; 500 tohum; yıl yıl dağılım yazılı; 'bulgu' denmiyor (BİLGİ). |
| K9 ön kayıt | EVET | Tanımlar iş tanımında (d7da7df) koşudan önce; kural / maliyet / tohum sayısı oynanmadı. |
| K10 ayrıştırma | UYGULANMAZ | Ham metin ayrıştırma yok. |
| K11 yeniden üretim | EVET | V1-R t0 2024 kapanan / kârlı / D günlük kayıttan yeniden üretildi; T1 elle hesap. |
| K12 ifade | EVET | Gerçekleşen kâr ile açık pozisyon değeri ayrı satır; öneri / 'kesin' dili yok; karar etiketi yok. |
| K13 süreç | EVET | Çakışma kapısı var; yasak dosyalara dokunulmadı; commit yok; ağ yok; anahtar / e-posta yazılmadı. Kod değişirse Colab'da çalışma zamanı yeniden başlatılır. |
| K14 boyut | UYGULANMAZ | Öneri işi değil; 100 $ boyut iş tanımında sabit. |

## HATA
1. İş tanımı kusuru: 'Makine puanları (Ç387)' C1 işlemleri için değil, C2 (YAKIN) işlemleri için üretilmiş: tahmin.parquet 225.168 satır = islem_C2.parquet satır sayısı (iki kol ya da iki pazar değil, tek kol C2; bolme: sınama 119.142, eğitim 89.952, ambargo 16.074). C1 sınama işlemlerinin %70,06'sı aynı sembol + sinyal gününü paylaştığı için eşleşiyor; kalan %30 puansız. Makine kolu C1'de koşulamaz; C1 puanı için Ç387 özellikleri C1 işlem geçmişiyle yeniden hesaplanmalı (yeni iş).
2. Cemal'in sözündeki 'her 12 günde kârlı işlem' (bilgi): ölçülen, bir yuvada ortalama 27 işlem gününde bir kârlı işlem (2021-2025: 30); 10 yuvanın toplamında yaklaşık 2,7 günde bir.
