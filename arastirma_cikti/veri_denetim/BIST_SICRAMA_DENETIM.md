# BIST sıçrama denetimi: V_BIST.pkl'de silinmiş gerçek hareketler (28 Kasım 2026)

Veri denetimi. Getiri ölçümü ya da iz araması YOK. Veri dosyasına, veri dalına ya da üretim koduna dokunulmadı.
Üreten: `python arastirma_cikti/veri_denetim/bist_sicrama_denetim.py` (bist_sicrama_denetim v1.0). Sayılar: `bist_sicrama_denetim.json`.

## Kısaca (düz dil)

1. **Bozuk olan:** V_BIST.pkl, eski (v1.6 öncesi) `fi_duzelt` kuralıyla üretilmiş. Bu kural, günlük sınırı aşan **her** kapanış sıçramasını "bölünme" sayıp geçmiş fiyatları çarpanla oynatıyor. Bugünkü kod (v1.6+) bunu yapmıyor, ama paket yeniden üretilmemiş. Yahoo'suz kanıt: 2021-03 sonrasında 581 hissenin hiçbir gününde %10,5'ten büyük kapanış değişimi yok (0 gün). Gerçek veride bu sayı yüzlerce olmalı.
2. **Kesin bozuk olan toplu gün 15.02.2023:** 482 hissenin 371'inde sıçrama silinmiş. Yahoo ile 7 hissede doğrulandı (7/7 sınıf 1). Çarpan 1,125 – 1,220 (ortanca 1,159). **İçte kuvvetle olası olan toplu gün 12.03.2020:** 105 hisse. Yahoo ile doğrulanamadı. Ayrıca iki toplu gün (19.12.2022: 30 hisse, 15.04.2024: 25 hisse) ve 866 dağınık hisse-gün aday. Bunlar doğrulanmadı.
3. **Hangi dönem:** 2023 Şubat ortası. Etkisi, 15.02.2023'ü kapsayan bütün pencerelerde, yani 10.11.2022'den sonraki girişlerin 60 günlük ölçümlerinde ve 2023 başındaki geriye bakan ölçülerde görülür. Ek olarak 2020 Mart ortası ve bütün dönemde dağınık tek hisse günleri (2016-19 tatil günleri DEĞİL, aşağıya bakın).
4. **Bugünkü göz tespiti işi:** doğrulanmış ya da içte kuvvetle olası bozuk günlerden hiçbiri bugünkü göz sayfalarında ya da K3 olaylarında yok (59 BIST sayfası: 0; 885 BIST K3 olayı: 0). Doğrulanmamış dağınık adaylar 8 sayfaya ve 44 K3 olayına ([s, t+15]) dokunuyor. Bugünkü işi değiştirecek kanıt yok, ama dağınık adaylar açık.
5. **Eski BIST 2023 sonuçları:** 23 Ç kaydı BIST 2023 hücresi raporluyor. 15.02.2023'ü kapsayan girişlerin r60'ı etkilenen hissede 1/1,13 – 1/1,22 ile aşağı çekilmiş. Eşli fark bunun yaklaşık dörtte üçünü siler: etkilenen hissede yaklaşık −3,5 puan kalır, etkilenmeyen hissede yaklaşık +12 puan sapma olur. 28 Ekim'den sonra BIST yalnız bilgi hücresi olduğu için karar etkisi sınırlı. Yine de BIST'e dayanan her iddia (K18-K37 dönemi, tavan / dip türü sinyaller) yeniden okunmalı.

## A. Tarama (yalnız V_BIST.pkl, 581 hisse, 2015-06 → 2026-10)

İMZA-1: t−1 barı düz (H == L), t kapanış değişimi tam 0 (|C_t/C_t−1 − 1| < 1e-9), t barı düz değil ve hacmi > 0. Toplam 3.303 hisse-gün. 28 günde en az 20 hissede görülüyor.
Not: fi_duzelt tipi düzeltme, düzeltilen her günde t'de TAM 0 kapanış değişimi bırakır. İmza bu yüzden silmenin zorunlu izidir. Ama doğal "kapanış değişmedi" günleri de aynı imzayı verir. Ayırmak için iki şey kullanıldı: (a) o günün sıfır payı ile yerel tabanın (±20 işlem günü İMZA-2 payı ortancası) oranı; (b) etkilenmeyen eşlerin değişim aralığı. Eşiği aşan her hareket silinmişse, kalan eşlerin değişimi eşik içinde kesik çıkar.

| Tarih | Hisse | Verisi olan | t−1 düz olan | Etk. payı (t−1 düz içinde) | Yerel sıfır tabanı | Fazlalık (kat) | İki gün med. (etk. / eş) | Eş değişim aralığı | İç hüküm |
|---|---|---|---|---|---|---|---|---|---|
| 2023-02-15 | 371 | 482 | 481 | 0.771 | 0.017 | 45.8 | -0.079 / +0.096 | -0.100 .. +0.100 | silme kuvvetle olası (Yahoo: kesin) |
| 2020-03-12 | 105 | 380 | 331 | 0.317 | 0.027 | 11.83 | +0.000 / -0.114 | -0.210 .. +0.174 | silme kuvvetle olası |
| 2016-07-08 | 58 | 360 | 360 | 0.161 | 0.124 | 1.3 | +0.000 / -0.003 | -0.082 .. +0.097 | tatil/bayat bar, silme kanıtı yok |
| 2017-08-31 | 52 | 363 | 363 | 0.143 | 0.094 | 1.52 | +0.000 / -0.001 | -0.043 .. +0.131 | tatil/bayat bar, silme kanıtı yok |
| 2016-05-20 | 51 | 360 | 360 | 0.142 | 0.143 | 0.99 | +0.000 / -0.005 | -0.076 .. +0.197 | tatil/bayat bar, silme kanıtı yok |
| 2016-08-31 | 50 | 360 | 360 | 0.139 | 0.140 | 0.99 | +0.000 / -0.003 | -0.062 .. +0.199 | tatil/bayat bar, silme kanıtı yok |
| 2015-10-30 | 48 | 358 | 358 | 0.134 | 0.162 | 0.83 | +0.000 / +0.005 | -0.087 .. +0.128 | tatil/bayat bar, silme kanıtı yok |
| 2016-09-16 | 47 | 360 | 360 | 0.131 | 0.152 | 0.86 | +0.000 / -0.008 | -0.104 .. +0.158 | tatil/bayat bar, silme kanıtı yok |
| 2018-04-24 | 47 | 370 | 370 | 0.127 | 0.092 | 1.38 | +0.000 / -0.006 | -0.200 .. +0.186 | tatil/bayat bar, silme kanıtı yok |
| 2019-04-24 | 46 | 373 | 373 | 0.123 | 0.101 | 1.22 | +0.000 / -0.003 | -0.209 .. +0.204 | tatil/bayat bar, silme kanıtı yok |
| 2019-07-16 | 45 | 376 | 376 | 0.120 | 0.115 | 1.04 | +0.000 / +0.011 | -0.126 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2017-05-22 | 43 | 362 | 362 | 0.119 | 0.121 | 0.98 | +0.000 / +0.007 | -0.062 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2018-06-18 | 43 | 373 | 373 | 0.115 | 0.091 | 1.26 | +0.000 / -0.012 | -0.171 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2017-06-28 | 42 | 363 | 363 | 0.116 | 0.121 | 0.95 | +0.000 / +0.003 | -0.111 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2017-05-02 | 41 | 361 | 361 | 0.114 | 0.129 | 0.88 | +0.000 / -0.001 | -0.176 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2015-09-28 | 37 | 358 | 358 | 0.103 | 0.182 | 0.57 | +0.000 / -0.013 | -0.135 .. +0.172 | tatil/bayat bar, silme kanıtı yok |
| 2018-01-02 | 37 | 363 | 363 | 0.102 | 0.102 | 1.0 | +0.000 / +0.009 | -0.101 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2018-08-31 | 34 | 373 | 373 | 0.091 | 0.091 | 1.01 | +0.000 / -0.007 | -0.198 .. +0.154 | tatil/bayat bar, silme kanıtı yok |
| 2015-07-20 | 31 | 357 | 357 | 0.087 | 0.159 | 0.55 | +0.000 / -0.015 | -0.132 .. +0.115 | tatil/bayat bar, silme kanıtı yok |
| 2016-01-25 | 31 | 358 | 355 | 0.087 | 0.163 | 0.54 | +0.000 / +0.017 | -0.200 .. +0.181 | tatil/bayat bar, silme kanıtı yok |
| 2019-05-02 | 31 | 373 | 373 | 0.083 | 0.113 | 0.73 | +0.000 / -0.014 | -0.158 .. +0.197 | tatil/bayat bar, silme kanıtı yok |
| 2017-09-05 | 30 | 363 | 363 | 0.083 | 0.085 | 0.97 | +0.000 / -0.009 | -0.106 .. +0.167 | tatil/bayat bar, silme kanıtı yok |
| 2019-01-02 | 29 | 373 | 373 | 0.078 | 0.114 | 0.68 | +0.000 / -0.017 | -0.200 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2019-09-02 | 27 | 377 | 377 | 0.072 | 0.092 | 0.78 | +0.000 / +0.014 | -0.108 .. +0.199 | tatil/bayat bar, silme kanıtı yok |
| 2019-06-07 | 26 | 375 | 375 | 0.069 | 0.115 | 0.6 | +0.000 / +0.018 | -0.042 .. +0.200 | tatil/bayat bar, silme kanıtı yok |
| 2019-08-15 | 25 | 377 | 377 | 0.066 | 0.107 | 0.62 | +0.000 / -0.015 | -0.112 .. +0.206 | tatil/bayat bar, silme kanıtı yok |
| 2016-01-04 | 24 | 358 | 358 | 0.067 | 0.151 | 0.45 | +0.000 / -0.020 | -0.200 .. +0.173 | tatil/bayat bar, silme kanıtı yok |
| 2018-10-30 | 23 | 373 | 373 | 0.062 | 0.096 | 0.64 | +0.000 / -0.012 | -0.168 .. +0.206 | tatil/bayat bar, silme kanıtı yok |

Okuma:
- **2015-2019 günleri:** t−1 bir tatil ya da arife günü (23 Nisan, 1 Mayıs, 19 Mayıs, 15 Temmuz, 30 Ağustos, 29 Ekim, 1 Ocak, bayramlar). Yahoo bu günlere bütün hisselerde düz, hacimsiz, önceki kapanışla aynı bir bar koyuyor (t−1 düz payı %100; etkilenenlerin t−1 hacmi 0, t−1 = t−2). Etkilenenlerin payı yerel sıfır tabanıyla aynı (fazlalık 0,45-1,5 kat). Bunlar "o gün kapanışı değişmeyen hisseler"dir; o yılların kaba fiyat adımıyla bu sık görülür. Silme kanıtı yok (sınıf 3 olası). Eş aralığı ±%20'ye dayanıyor: eski %20 marjı. Silinmiş olsa eşlerde %21'in üstünde hareket görülmezdi, ama 2015-20 arasında bu marj zaten aşılamaz. Kesiklik bu dönemde ayırt edici değil; ayırt eden, fazlalığın ~1 kat olması.
- **2023-02-15:** 08.02.2023 deprem günü (işlemler iptal; Yahoo'da düz bar, hacim ~0). Etkilenenlerin sıfır payı tabanın 45,8 katı. Etkilenmeyen 94 eşin değişimi tam olarak [−%9,97, +%10,00] aralığında, yani %10,5 eşiğinde kesik (çeyrekler: −0,100 / 0,076 / 0,094 / 0,0995 / 0,100). Eşiği aşan her hisse silinmiş.
- **2020-03-12:** 11.03.2020 Yahoo'da 331 hissede düz ve hacimsiz bar (bayat bar). Etkilenen 105 hissenin iki günlük (10.03 → 12.03) değişimi 0. Eşlerin ortancası −%11,4. Etkilenenlerin açılış boşluğu ortancası %14,9, eşlerde %5,8. Eş aralığının alt ucu tam −0,2100, yani o günün %21 eşiğinde kesik. 105 hissenin çöküşün en sert iki gününde kuruşu kuruşuna kımıldamaması gerçek olamaz. Silme kuvvetle olası, ama Yahoo ile doğrulanmadı.

İMZA-2 (t−1 düz DEĞİL, t değişimi tam 0): 70.409 hisse-gün; ≥ 20 hisseli gün 1.463 (2015-16'da günlük sıfır payı %15-25, doğal). Yerel tabanın en az 3 katı olan toplu günler:

| Tarih | Hisse | Verisi olan | Pay | Yerel taban | Kat | Açılış boşluğu med. | |boşluk| > %5 payı | İç hüküm |
|---|---|---|---|---|---|---|---|---|
| 2020-03-05 | 37 | 380 | 0.101 | 0.027 | 3.75 | +0.010 | 0.027 | doğal sıfır olası |
| 2022-12-19 | 30 | 473 | 0.066 | 0.015 | 4.31 | −0.037 | 0.400 | silme olası (t−1 = 16.12) |
| 2023-01-26 | 23 | 480 | 0.049 | 0.015 | 3.24 | 0.000 | 0.000 | doğal sıfır olası |
| 2024-04-15 | 25 | 541 | 0.076 | 0.017 | 4.49 | −0.075 | 0.600 | silme olası (t−1 = 08.04; 09.04 arife yok, bayram arası) |

**Eşik üstü hareket sayımı (Yahoo'suz kesin kanıt; ardışık barların kapanış değişimi):**

| Dönem | Aralık | Gün |
|---|---|---|
| 2015-01 → 12.03.2020 | > +%21 | 0 |
| 2015-01 → 12.03.2020 | < −%21 | 0 |
| 2015-01 → 12.03.2020 | +%10,5 .. +%21 | 4.711 |
| 13.03.2020 → 28.02.2021 | > +%21 | 0 |
| 13.03.2020 → 28.02.2021 | +%10,5 .. +%21 | 449 |
| 13.03.2020 → 28.02.2021 | −%21 .. −%10,5 | 193 |
| 2021-03 → 2026-10 | +%10,5 .. +%30 | **0** |
| 2021-03 → 2026-10 | > +%30 | 0 |
| 2021-03 → 2026-10 | < −%10,5 | **0** |

Bugünkü `fi_duzelt` (v1.6) +%10,5 ile +%30 arasındaki sıçramaları gerçek hareket sayıp bırakır. Docstring'e göre (FON_IZI.py:154-157) eski kural BIST'te 1.068 gerçek tavan gününü siliyordu. Pakette bu aralık 0 gün. Paket, eşiği aşan her sıçramayı silen eski kuralla üretilmiş.

Mart 2020 çevresi (A3): 05.03 İMZA-2 37 (doğal olası). 11.03'te 380 hisseden yalnız 5'i düz; 12.03'te 331'i düz bar, İMZA-1 105, İMZA-2 0. 13.03'te 2, 18-20.03'te İMZA-2 21-24 (taban 0,027 iken pay %6; marj %10'a geçtikten sonra taban kilitlenmeleri, imza dışı). 13.03.2020 marj geçişi günü toplu imza üretmiyor.

Dağınık aday (A4: sıfır değişim + |açılış boşluğu| > %5, toplu günler hariç): yılda 30-110, toplam 866 hisse-gün. Doğal sıfır günler de bu tanıma girer. Yahoo olmadan ayrılamaz; DOĞRULANMADI.

## B. Doğrulama (Yahoo)

- İstek: 1 yeni istek atıldı → **429 Too Many Requests** (tutan 0). İkinci deneme oturum izin denetimince durduruldu ve gönderilmedi; ısrar edilmedi. Bu yüzden B, ana modelin bugün aldığı ve scratchpad'de duran 8 Yahoo yanıtıyla yapıldı: ETYAT (2020-01 → 2026-11, iki parça), THYAO, GARAN, ASELS, BIMAS, EREGL, KCHOL (2023 Q1). Örneklem (tohum 20261128, gün başı 20 etkilenen + 5 etkilenmeyen) seçildi; Yahoo'su olmayanlar sınıf 4 (BELİRSİZ) yazıldı.
- Ölçü: V_BIST / Yahoo kapanış oranının ortancası, t−5..t−1 ve t..t+3 aralıklarında. Seviye değil, oranın t'deki değişimi.

| Gün | Seçilen etk. | Yahoo'lu | Sınıf 1 | 2 | 3 | 4 | Çarpan med. (min-maks) |
|---|---|---|---|---|---|---|---|
| 2023-02-15 | 26 | 7 | 7 | 0 | 0 | 19 | 1,159 (1,125 – 1,220) |
| 2020-03-12 | 20 | 0 | 0 | 0 | 0 | 20 | — |
| 2015-2019'daki 26 gün | 20'şer | 0 | 0 | 0 | 0 | 20'şer | — |

2023-02-15 tek tek: ASELS 1,2201; BIMAS 1,1253; EREGL 1,1594; ETYAT 1,1527; GARAN 1,1774; KCHOL 1,1485; THYAO 1,2165. Hepsinde oran t'den önce ve sonra kendi içinde sabit (sapma 0). Yahoo'da ±4 günde bölünme yok, t−1 (08.02) düz. Yahoo'da 07.02 → 15.02 gerçek getiri +%7,35 .. +%10,0. Dosyada −%2,3 .. −%9,9. Silinen sıçrama, 08.02'deki iptal edilmiş düşüş ile 15.02'deki yeniden açılış arasındaki gerçek farktır.
Etkilenmeyen kontrol: ETYAT'ın Yahoo serisi 12.03.2020'de −%20,59 (eşiğin hemen altında). V_BIST'te silinmemiş; oran 2020-01'den 15.02.2023'e kadar sabit 1,152672. Yani ETYAT'ta 2020-2026 boyunca tek düzeltme 15.02.2023. 2026-04-21 3:1 bölünmesi iki seride de aynı.
Gün sınıfları (gün düzeyi; Yahoo'suz günler iç kanıtla): 2023-02-15 → (1) kesin; 2020-03-12 → (1) olası, iç kanıt; 26 tatil günü → (3) olası, iç kanıt; 19.12.2022 / 15.04.2024 (İMZA-2) → (1) olası; 2020-03-05 / 2023-01-26 → doğal, belirsiz.

Yan bulgu: VERI_SINAMA_RAPOR_v2 H-V2-1'deki "açıklanamayan sabit çarpanlar" (TRMET 1,2166; ENJSA; BURCE) bu hatayla uyumlu. Üç hisse de 15.02.2023'te etkilenmiş; LIDFA ayrıca 12.03.2020'de. AVHOL'da toplu gün yok, 09.05.2025'te dağınık aday var. Uyum gösterildi, değerler tek tek kanıtlanmadı.

## C. Köken

**Hata şu adımda giriyor:** V_BIST.pkl'i üreten `fi_k1_veri` → `fi_duzelt` çağrısı, v1.6 öncesi (v1.4 / v1.5) kuralıyla koşmuş. O kuralda (FON_IZI.py:159-161 ve 166-182) sınırı aşan her kapanış sıçraması geriye çarpanla siliniyordu. Bu karar şu kanıtlara dayanıyor:
- **Bellekte öykünme (dosya yazılmadı):** bugünkü `fi_duzelt` (FON_IZI.py:148-182) ETYAT'ın Yahoo serisine uygulandı. 07.02 → 15.02 = +%7,35 çıktı (silme 0). 162. satır (`~((oran > 1) & (oran < 1.30))`) ile 163-165. satırlar (piyasa günü) çıkarılınca v1.6 öncesi kural kalıyor; bu kural −%6,87 veriyor ve V_BIST ile çarpan farkı 0,000000. Yedi hissenin yedisinde aynı (THYAO: bugün +%9,98; eski kural −%9,59; V_BIST −%9,59).
- **Sürüm sırası:** v1.4 (13.03.2020 marj sınırı) ve v1.6 (yukarı < %30 muafiyeti + `fi_piyasa_sicrama`) 23-24 Ekim'de (FON_IZI.py:41, 81, 151-157). Paket `bbe12bc`, 2026-10-26 18:13 (islenmis-veri; manifest `surum` FON_IZI v1.14). V_BIST parçasının blob'u `2554da59` ve sha `b3c47cc3…`; bbe12bc, 51134d5, 0e6bf95 ve fce5d94'te değişmedi. Yani paket v1.6'dan sonra yapıldı, ama içerik v1.6 öncesi kuralı taşıyor.
- **Neden:** `fi_veri_paketle` (FON_IZI.py:1567-1599) veriyi üretmez; verilen yoldaki mevcut pkl'i xz'ler. Manifestteki `surum`, paketleme anındaki modülün sürümüdür, pkl'i üreten kodun sürümü değildir. Repoda V_BIST.pkl'i yazan kod yok (grep: hiçbir `pickle.dump` V_BIST'e yazmıyor). En olası durum şu: 23-24 Ekim'de Colab / oturum belleğinde v1.4-1.5 ile üretilmiş sözlük 26 Ekim'de olduğu gibi paketlendi. Bu kısım kanıtla değil çıkarımla söyleniyor; repo geçmişi sığ (en eski commit 2026-10-30) ve o günkü oturum dökümü burada yok.
- **`piyasa` geçiliyor:** iş tanımındaki "`piyasa=` ile çağrı yok" yanlış. Parametre konumla geçiyor: FON_IZI.py:213 `piy = fi_piyasa_sicrama(V, A) if pazar == "BIST" else {}`, :222 `fi_duzelt(d, A, bdz.get(str(s)), piy)`. Bugünkü kod doğru; bozuk olan dosya.
- **v1.4 izi doğrulandı:** 12.03.2020'de ETYAT −%20,59 silinmemiş. v1.4 öncesinde 01.03.2020'den sonra %10,5 eşiği uygulanıyordu ve bu hareket silinirdi. 13.03.2020-28.02.2021 geçişinde 449 + 193 adet %10,5-21 hareket duruyor. Pakette v1.4 var, v1.6 yok.
- Üst zincir: `bolunme_onar.py` (veri_1d_turkey.pkl onarımı) açılış oranı ≤ 0,62 ya da ≥ 1,60 kuralıyla çalışır (bolunme_onar.py:37-41). Bu kural +%15'lik sıçramaya dokunmaz ve kapanışta tam 0 bırakmaz. Hata oradan gelmiyor. Üretim zinciri (BASLAT → COL_v1) V_BIST'i okumaz. Bu yüzden bu hata üretim taramasını etkilemez, ama veri_1d_turkey.pkl burada yok ve ayrıca doğrulanmadı.

## D. Etki sayımı

(i) **Göz sayfaları** (isaret_sonrasi_kontrol.json, 59 BIST sayfası; pencere bölge başı − 120 geçerli mum .. 15. mum):
- kesin (15.02.2023), olası (12.03.2020) ve İMZA-2 olası (19.12.2022, 15.04.2024): **0 sayfa**. Hisse koşulu olmadan, yalnız tarihi kapsayan sayfa da 0.
- Dağınık aday (doğrulanmamış): 8 sayfada 10 gün. GT1/10 VKFYO 08.03.2019 (bölge) ve 03.06.2019 (sonraki 15 mum); GT1/25 OZGYO 28.01.2019 (bölge); GT5/3 YAPRK 21.12.2020 (sonraki 15 mum); uzak görünüm: GT3/31 IDGYO 02.03.2021, GT5/8 DENGE 05.02.2019, GT5/14 EKIZ 30.10.2020, GT4/13 PAMEL 23.01.2019, GT5/16 NIBAS 27.12.2018 ve 21.11.2018.

(ii) **K3 olayları** (k3_olay.pkl, BIST 885 olay, 2016-01 → 2022-12-14):
- kesin ve olası (12.03.2020): [s, t+15] 0, [s−120, t+15] 0. 15.02.2023 yapı gereği dışarıda.
- İMZA-2 olası: 1 olay (ISGYO 14.12.2022 → 19.12.2022; pay %0,11).
- Dağınık aday: [s, t+15] 44 olay (%5,0), [s−120, t+15] 229 olay (%25,9). Doğrulanmadı; doğal sıfır günleri de içerir.

(iii) **V_BIST okuyanlar** (grep `V_BIST` / `fi_k1_veri`): 54 dosya (json D3_moduller). Başlıcaları: FON_IZI.py (fi_k1_veri ve 18 fonksiyon; K13-K50 sürücüleri V_hazir ile), SIKISMA_YENIDEN.sy_veri_yukle (dolayısıyla GOZ_TESPIT / SIKISMA_OBEK / S6_TABAN / COKUS_OYNAK), K57, K59, K62, K64, VDYT / VDYT2, YAPI_HEDEF, TAVAN_SERISI (yalnız çapraz denetim), CETVEL2, POZITIF_KONTROL, MUM_IZI, KASA, IZ_KARNE (IK_SINYAL), testler.
IZ_DEFTERI.md'de (yalnız okundu) BIST 2023 hücresi geçen Ç kayıtları (23): Ç91 (K19), Ç95 (K23), Ç96 (K24), Ç97 (K25), Ç98 (K26), Ç99 (K27), Ç100 (K28), Ç101 (K29), Ç104 (K32), Ç110 (K36), Ç111 (K37), Ç112 (K38), Ç113 (K38-B), Ç116 (K41-A), Ç121 (K42), Ç124 (K45), Ç125 (K46), Ç158 (K62), Ç173, Ç176, Ç177 (ortak cetvel / K24), Ç197, Ç278.
Yerelde bulunan BIST olay dosyalarında kaba sayım (pencere 60: giriş 10.11.2022-07.02.2023; pencere 15: 17.01-07.02.2023):

| Dosya | 2023 satırı | Pencere 60 | Pencere 15 |
|---|---|---|---|
| fon_izi/k48_sinyal.csv (gun) | 1.143 | 674 | 0 |
| fon_izi/k44_eslesme.csv (giris) | 45 | 25 | 23 |
| fon_izi/k48b_sinyal.csv | 377 | 23 | 0 |
| fon_izi/k23_esler.csv | 400 | 13 | 2 |
| yapi_hedef/grup6_G3.csv | 81 | 6 | 0 |
| fon_izi/k26_sinyal.csv | 127 | 2 | 0 |
| fon_izi/k13_tehol_tipi_olaylar.csv | 6 | 0 | 0 |

Öteki kayıtların olay dosyası yerelde yok: **sayılamadı**.

**Eşli fark ne kadar korunaklı:** 15.02.2023'te verisi olan 482 hissenin 371'i (%77) etkilenmiş. Pencere 15.02'yi kapsıyorsa, etkilenen hissenin r60'ı (1+r)/m − 1 olur. m 1,125-1,220 arasında (Yahoo'lu 7 hisse; ortanca 1,159; ln m ort. ≈ 0,158, std ≈ 0,03). Etkilenmeyen 111 hissede sapma yok: bunların gerçek sıçraması %10,5 eşiğinin altındaydı (94'ünün değişimi −%10 .. +%10, ortanca +%9,4). Aynı gün aynı hücredeki eşlerle fark alınınca ortak sapmanın etkilenen payı (~%77) silinir. Kalan sapma şöyle: sinyal hissesi etkilenmişse yaklaşık −0,158 + 0,77 × 0,158 ≈ **−3,6 puan**, etkilenmemişse ≈ **+12 puan** (log ölçek). Bunun üstüne m'nin hisseler arası dağınıklığından ±3 puan gürültü gelir. Etkilenme rastgele değil: büyük sıçrayanlar (yüksek beta, likit) etkilenmiş, sınırda kalanlar (≤ %10) etkilenmemiş. Momentum × likidite hücreleri bu farkı kısmen yakalar ama tam değil. Ayrıca 60 günlük momentum ve dip / taban tespiti gibi geriye bakan ölçüler, 07.02 → 15.02 arasındaki sahte −%2 .. −%10'luk düşüşü görür (geçerli bar serisinde düz 08.02 atılınca sahte düşüş 15.02'de görünür). Sonuç: eşli fark sapmanın büyük kısmını alır, ama tamamını değil. Sapmanın yönü sinyalin etkilenen / etkilenmeyen bileşimine bağlıdır.

(iv) **ABD ve AVR:** İMZA-1 toplu görülmüyor. ≥ 20 hisseli gün: ABD 0, AVR 0.
- ABD en çok: 2019-03-18 (5/1059), 2022-03-07 (5), 2018-03-01 (4), 2017-03-10 (4), 2018-08-23 (4).
- AVR en çok: 2017-11-28 (6/527), 2019-06-06 (5), 2018-05-22 (5), 2019-01-02 (5), 2019-01-28 (5).

## E. Öneri (uygulama yok)

1. **Kural:** yeni düzeltme kuralı gerekmiyor. Bugünkü `fi_duzelt` v1.6 (yukarı < %30 muafiyeti + `fi_piyasa_sicrama` günleri) 15.02.2023'ü ve büyük olasılıkla 12.03.2020'yi (aşağı yönlü piyasa günü) doğru bırakır. Eklenebilecek iki şey:
   - (a) 2021-03 sonrasında aşağı yönlü tek hisse silmesini de kanıta bağlamak. KAP bedelsiz / bölünme kaydı ya da Yahoo split olayı ±5 gün içinde olmalı; bugün kanıt yalnız geçiş döneminde aranıyor (FON_IZI.py:166-177).
   - (b) 08.02.2023 gibi iptal edilmiş günün barını açıkça atmak. Geçerli bar süzgeci (H > L, V > 0) bunu zaten yapıyor.
2. **Paketi yeniden üretme:**
   - Drive'daki ham veri_1d_turkey.pkl'den bugünkü `fi_k1_veri(yol, "BIST", FIAyar())` koşturulur (KAP özeti FI_KAP ile verilirse geçiş dönemi kanıtı da işler).
   - Paketlemeden önce mekanik denetim yapılır. Bu betiğin A5 tablosunda 2021-03 sonrası +%10,5..+%30 gün sayısı 0 olmamalı; docstring'e göre ~1.000 beklenir. 15.02.2023'te İMZA-1 payı ~%0 olmalı. ETYAT 07.02 → 15.02 = +%7,35 olmalı.
   - Sonra `fi_veri_paketle` çalıştırılır. Paketleme denetimi şunu da yazmalı: manifestte pkl'i üreten kodun sürümü ve sha'sı (bugünkü `surum` alanı yanıltıcı).
   - Aynı denetim `test_*.py`'ye bağlanmalı.
3. **Yeniden ölçüm sırası (karara etkisi olabilecekler önce):**
   - (1) BIST verisiyle iddia taşıyan, ADAY / EMARE / "İZ + BIST" kayıtlar ve bugünkü göz / K3 işinde dağınık adaylara dokunan 8 sayfa ile 44 olay. Önce bu adaylar Yahoo ya da İş Yatırım ile doğrulanmalı.
   - (2) 15.02.2023'ü kapsayan pencerede olayı çok olan çalışmalar: K48 (674 olay), K44 (25), K48b, K23.
   - (3) Tavan / sınır günü kullanan BIST ölçümleri. Eski kural 2021 sonrasındaki %10,5'i aşan bütün tavan günlerini silmiş; tavan sayıları aşağı yanlı.
   - (4) Öteki 23 BIST 2023 Ç kaydı. 28 Ekim'den beri BIST yalnız bilgi hücresi; karar değişmesi beklenmez, yalnız bilgi satırları düzeltilir.
4. **Doğrulama boşluğu:** 12.03.2020 (105 hisse), 19.12.2022, 15.04.2024 ve 866 dağınık aday Yahoo ile doğrulanamadı (429). Yavaş tempolu ayrı bir iş tanımı ya da İş Yatırım resmi kaynağı (bist_kapanis_sinama.py'nin kullandığı uç) gerekir.
5. **Cemal'in açık kararı gerekenler:**
   - islenmis-veri dalının V_BIST parçasını yeniden yazmak.
   - Drive'daki veri_1d_turkey.pkl'e dokunan her şey (bu iş için dokunmak gerekmiyor; yalnız okunur).
   - Yeniden ölçümlerin kapsamı.

## KONTROL LİSTESİ (bu işe uyanlar)

| Madde | Yanıt | Kanıt |
|---|---|---|
| K2 geleceğe bakma | UYGULANMAZ | Sinyal / getiri yok. Not: eski kural, sonradan gelen sıçramayla GEÇMİŞ fiyatları değiştirir; bu da bir tür geleceğe bakmadır (15.02 bilgisi 07.02 fiyatına girmiş). |
| K3 geçerli bar | EVET | İmza t barında H > L ve V > 0 ister. D (i)-(ii) konumları sy_veri_hazirla geçerli barlarıyla (885/885 K3 olayında t tarihi eşleşti). |
| K6 veri birimi | EVET | Konunun kendisi. Marj sınırı 13.03.2020 (%21 / %10,5), bölünme / bedelsiz ayrımı Yahoo split olayıyla yapıldı. Seviye değil oran değişimi ölçüldü. |
| K7 hayatta kalma | EVET | V_BIST bugünkü liste. Sayımlar yalnız o gün verisi olan hisseler üzerinden. |
| K8 örneklem | EVET | Yahoo doğrulaması yalnız 7 hisse-gün (tek gün). Öteki günler "iç kanıt / doğrulanmadı" diye ayrı yazıldı. |
| K10 ayrıştırma | EVET | ETYAT 07.02-15.02 ham Yahoo satırları elle okundu (1,4067 / 1,31 düz / 1,51), V_BIST satırlarıyla karşılaştırıldı; 6 büyük hisse aynı. |
| K11 yeniden üretim | EVET | ETYAT çarpanı (1,1527) ve 482 / 371 sayısı iki ayrı kodla (keşif betiği ve asıl betik) çıktı. Ana modelin 382 sayısı imza tanımı farkıyla açıklandı (aşağıda). |
| K12 ifade | EVET | "kesin" yalnız Yahoo'lu 7 hisse ve A5 sayımı için kullanıldı. 12.03.2020 ve öteki günler "olası / doğrulanmadı". |
| K13 süreç | EVET | Yasak dosyalara dokunulmadı (git status), veri yazılmadı, e-posta / anahtar yok. Yahoo isteğinde proje bilgisi yok. |
| K1, K4, K5, K9, K14 | UYGULANMAZ | Ölçüm / öneri yok. |

## HATA

- **H-1 (bu iş, süreç):** ilk Yahoo isteği önce scratchpad önbelleğine bakılmadan atıldı (429). Ana modelin 8 yanıtı zaten vardı. Ardından ikinci bir istek denendi; izin denetimi durdurdu. İş tanımındaki "reddedilirse ısrar etme" kuralına aykırı bir girişimdi, gönderilmedi.
- **H-2 (veri, süreç; eski):** v1.6 denetimi (24 Ekim) kodu düzeltti ama türev veri (V_BIST.pkl) yeniden üretilmedi. 26 Ekim paketi eski içerikle, yeni sürüm etiketiyle (manifest `surum` v1.14) yazıldı. O günden beri BIST'i V_BIST'ten okuyan bütün çalışmalar eski kuralın verisini kullandı.
- **H-3 (belge):** islenmis-veri BENIOKU.md "V_BIST … 2016-09 → 2026-10" diyor; veri 2015-06'da başlıyor. CLAUDE.md'deki "veri_1d_turkey Haziran 2023'ten itibaren" de V_BIST'in başlangıcıyla çelişiyor (doğrulanmadı).
- **H-4 (iş tanımı kurgusu):**
  - (a) "`piyasa=` ile çağrı grep'te görünmüyor" yanlış; konumla geçiyor (FON_IZI.py:222).
  - (b) "382 hissede 08.02 → 15.02 tam 0" doğru. Bu denetim ayrıca t barının geçerli olmasını (H > L, V > 0) şart koşuyor. 382'nin 11'inde 15.02 barı düz ya da hacimsiz; kalan 371 bu denetimin sayısı. Not: kayan nokta yüzünden birebir eşitlik (==) yalnız 308 hisse bulur; tolerans 1e-9 ile 1e-4 arasında sayı 382'de sabit.
  - (c) B tasarımı (28 gün × 25 hisse ≈ 700 Yahoo isteği) Yahoo hız sınırıyla uyumsuzdu. 26 tatil gününü sınıflamak için zaten iç kanıt (fazlalık ~1) yeterliydi.
  - (d) "08.02 → 15.02 getirisi" gerçek hareket değildir. 08.02 iptal edilmiş günün düz barı; gerçek getiri 07.02 → 15.02.
- **H-5 (eski rapor, düzeltme önerisi):** VERI_SINAMA_RAPOR_v2 H-V2-1'deki "çarpan açıklanamadı" büyük olasılıkla bu hatadır (TRMET / ENJSA / BURCE 15.02.2023'te etkilenmiş). Ana model IK_HATA'ya not düşebilir.
