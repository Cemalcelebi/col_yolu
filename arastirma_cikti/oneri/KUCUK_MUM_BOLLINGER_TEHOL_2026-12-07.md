# KÜÇÜLMÜŞ MUM + SIKIŞMIŞ BOLLINGER: TEHOL ÇALIŞMA ÖRNEĞİ (2026-12-07)

İş tanımı (ön kayıt): arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_2026-12-07.md (f547cc0). Kod: arastirma_cikti/oneri/kucuk_mum_bollinger.py. Çalışma örneğidir, onay seti DEĞİLDİR (ad ve sonrası görünür); getiri / isabet / bölgeden sonraki hareket ölçülmedi, yazılmadı. Tanım sabit (§3); sonuç görüldükten sonra eşik oynatılmadı.

EK 1 (ön kayıt: KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_EK_2026-12-07.md, 503f30a): düzeltilmemiş sermaye işlemi düzeltmesi (E2), yeniden koşu (E3), yakın plan sayfaları (E4), veri taraması (E5). Bütün sayılar DÜZELTİLMİŞ veriden; öncesi yalnız §0 tablosunda.

Kod sha256 a15f8a158a93ee58ae86573421f49d3070090b9206c169192984453c45aafef0; fiyat dosyası sha256 5087c520fb0c05891ab2fb384997314cde2ec9aad1d7d57a5a9dfdeb82428625; csv sha256 b092bd59f3a79c1eeafe68b82937d784c82c4599cb6e45cc5e1c8823c1ab24f5.

Veri: TEHOL günlük = kucuk_mum_yuruyen.yr_gunluk (geçerli mum hacim > 0 ve H > L; O / H / L Adj Close / Close ile düzeltilmiş, C = Adj Close); haftalık = yr_haftalik (aynı günlükten; index hafta Cuma'sı). Yüzdelik sıra = son 250 mumun tanımlı BG'lerinden BG_t'ye eşit ya da küçük olanların payı.

## 0. Veri düzeltmesi (EK 1 E2) ve öncesi / sonrası (E3)

- 2025-10-13: ln -0,6609; f = Open_t / Close_t-1 = 25,75238 / 50,95000 = 0,505444; önceki 3271 satırın O / H / L / C / Adj Close'u f ile çarpıldı (fiyat_uzun.pkl değişmedi).
- Yahoo çapraz denetimi (tek deneme, yalnız bilgi): splits kaydı 2024-08-28 oran 7.0; 2025-10-13 civarında kayıt YOK (f ile karşılaştırılacak oran yok). 2024-08-28 (7:1) fiyat dosyasında zaten düzeltilmiş (o gün |ln| > 0,25 sıçrama yok).

| periyot | sıkışık payı önce | sonra | bölge önce | sonra | kapsama önce | sonra |
|---|---|---|---|---|---|---|
| haftalik | 0,177 | 0,177 | 4 | 4 | 0,137 | 0,137 |
| gunluk | 0,225 | 0,225 | 29 | 29 | 0,163 | 0,165 |

| kutu | periyot | kesişen / kutu önce | bölge önce | kesişen / kutu sonra | bölge sonra | kutuda sıkışık önce / sonra |
|---|---|---|---|---|---|---|
| TEHOL_B02 | haftalik | 0 / 10 | - | 0 / 10 | - | 0 / 0 |
| TEHOL_CEMAL_2026 | haftalik | 0 / 10 | - | 0 / 10 | - | 0 / 0 |
| TEHOL_B02 | gunluk | 24 / 49 | G24 | 24 / 49 | G24 | 24 / 24 |
| TEHOL_CEMAL_2026 | gunluk | 17 / 45 | G27 | 17 / 45 | G27 | 21 / 21 |
- haftalik: değişmeyen bölge 4; yalnız önce []; yalnız sonra [].
- gunluk: değişmeyen bölge 28; yalnız önce [('2014-05-09', '2014-05-27', 12)]; yalnız sonra [('2014-05-09', '2014-06-05', 19)].

## 1. Yapay test (§4.1; EK 1 (iii))

- GEÇTİ: (i) sakin blokta tam BÖLGE: baş sakin 1.-20. mum, son sakin 30. mum .. bloktan sonraki 12. mum, n >= 10, küçük payı >= 0,50
  - bölge: baş sakin bloğun 11. mumu, son 44. mumu (41+ = bloktan sonra), n 34, küçük payı 0,91, en düşük BG yüzdeliği 0,004
- GEÇTİ: kesme: 25 t'de kesik seri bayrakları = tam seri (t 25, farklı t 0, farklı bayrak 0)
- GEÇTİ: sızıntılı kopya (pencere t + 20) fark verir (t 25, farklı t 25, farklı bayrak 710)
- GEÇTİ: (iii) x2 serisinde tek gün (200. mum), f = 0,5 (± 1e-9), düzeltilmiş seri = (i) (göreli < 1e-9), bölge (i) ile aynı
  - bulunan gün indeksi [200], f [0.5], göreli fark 0.00e+00, bölge (i) ile aynı: True
- GEÇTİ: (iii) işlev (i) serisinin kendisinde gün bulmaz
- (ii) 400 mum sabit %3 (beklenti YOK, yalnız rapor): sıkışık mum payı 0,211 (322 tanımlı mum), bölge sayısı 1 (mum 331-340 n 10 küçük 0,60).
  BİLİNEN SINIR: tanım hissenin kendi geçmişine göre olduğu için sabit oynaklıkta da mumların yaklaşık dörtte biri SIKIŞIK çıkar; bölge şartları (10 mum, küçük payı) bunun bir kısmını eler ama hepsini değil.

## 2. Özet (§4.2)

| periyot | mum | ilk | son | sıkışık payı | küçük payı | bölge | bölgelerin kapladığı mum payı |
|---|---|---|---|---|---|---|---|
| haftalik | 721 | 2013-01-04 | 2026-12-04 | 0,177 | 0,397 | 4 | 0,137 |
| gunluk | 3422 | 2013-01-02 | 2026-12-04 | 0,225 | 0,490 | 29 | 0,165 |

Paylar tanımlı mumlar içindedir (BG yüzdeliği için en az 60 BG: BG ilk 19 mumda yok, yüzdelik ilk 78 mumda tanımsız).

## 3. Bölge listesi

| periyot | no | ilk mum | son mum | n | küçük mum | küçük payı | en düşük BG yüzdeliği |
|---|---|---|---|---|---|---|---|
| haftalik | H1 | 2015-03-27 | 2015-11-27 | 36 | 20 | 0,56 | 0,008 |
| haftalik | H2 | 2016-09-16 | 2016-12-30 | 16 | 9 | 0,56 | 0,005 |
| haftalik | H3 | 2021-08-20 | 2022-02-04 | 25 | 21 | 0,84 | 0,084 |
| haftalik | H4 | 2023-06-30 | 2023-09-08 | 11 | 7 | 0,64 | 0,024 |
| gunluk | G1 | 2013-07-31 | 2013-08-21 | 14 | 10 | 0,71 | 0,085 |
| gunluk | G2 | 2014-05-09 | 2014-06-05 | 19 | 11 | 0,58 | 0,004 |
| gunluk | G3 | 2014-07-08 | 2014-08-11 | 22 | 18 | 0,82 | 0,036 |
| gunluk | G4 | 2014-08-29 | 2014-09-15 | 12 | 8 | 0,67 | 0,008 |
| gunluk | G5 | 2014-10-03 | 2014-10-21 | 11 | 6 | 0,55 | 0,048 |
| gunluk | G6 | 2015-04-02 | 2015-04-28 | 18 | 13 | 0,72 | 0,004 |
| gunluk | G7 | 2015-07-15 | 2015-07-29 | 10 | 7 | 0,70 | 0,060 |
| gunluk | G8 | 2015-10-08 | 2015-11-26 | 34 | 19 | 0,56 | 0,080 |
| gunluk | G9 | 2016-05-31 | 2016-06-29 | 22 | 12 | 0,55 | 0,004 |
| gunluk | G10 | 2016-11-22 | 2016-12-22 | 23 | 14 | 0,61 | 0,076 |
| gunluk | G11 | 2018-09-21 | 2018-10-23 | 23 | 18 | 0,78 | 0,004 |
| gunluk | G12 | 2019-02-04 | 2019-02-15 | 10 | 10 | 1,00 | 0,108 |
| gunluk | G13 | 2019-04-17 | 2019-05-06 | 12 | 6 | 0,50 | 0,020 |
| gunluk | G14 | 2019-05-30 | 2019-08-05 | 44 | 36 | 0,82 | 0,004 |
| gunluk | G15 | 2020-09-14 | 2020-10-07 | 18 | 10 | 0,56 | 0,048 |
| gunluk | G16 | 2020-12-24 | 2021-01-25 | 22 | 19 | 0,86 | 0,004 |
| gunluk | G17 | 2021-05-25 | 2021-06-29 | 26 | 20 | 0,77 | 0,092 |
| gunluk | G18 | 2021-08-26 | 2021-09-23 | 20 | 20 | 1,00 | 0,032 |
| gunluk | G19 | 2021-10-04 | 2021-10-27 | 18 | 13 | 0,72 | 0,028 |
| gunluk | G20 | 2021-11-26 | 2021-12-17 | 16 | 13 | 0,81 | 0,004 |
| gunluk | G21 | 2022-01-12 | 2022-02-04 | 18 | 12 | 0,67 | 0,064 |
| gunluk | G22 | 2023-03-28 | 2023-05-17 | 35 | 23 | 0,66 | 0,004 |
| gunluk | G23 | 2024-02-19 | 2024-03-06 | 13 | 8 | 0,62 | 0,080 |
| gunluk | G24 | 2024-11-12 | 2024-12-17 | 26 | 20 | 0,77 | 0,004 |
| gunluk | G25 | 2025-05-22 | 2025-06-11 | 13 | 12 | 0,92 | 0,004 |
| gunluk | G26 | 2025-06-17 | 2025-06-30 | 10 | 7 | 0,70 | 0,152 |
| gunluk | G27 | 2026-02-17 | 2026-03-11 | 17 | 9 | 0,53 | 0,012 |
| gunluk | G28 | 2026-06-01 | 2026-06-15 | 11 | 10 | 0,91 | 0,152 |
| gunluk | G29 | 2026-07-10 | 2026-08-03 | 16 | 14 | 0,88 | 0,016 |

## 4. Cemal'in iki tarihli kutusuyla kesişim

| kutu | periyot | kutu mum | kesişen mum | kesişen bölge | kutuda sıkışık | kutuda küçük |
|---|---|---|---|---|---|---|
| TEHOL_B02 | haftalik | 10 | 0 | - | 0 | 8 |
| TEHOL_CEMAL_2026 | haftalik | 10 | 0 | - | 0 | 7 |
| TEHOL_B02 | gunluk | 49 | 24 | G24 | 24 | 37 |
| TEHOL_CEMAL_2026 | gunluk | 45 | 17 | G27 | 21 | 30 |

## 5. Kesme denetimi (§4.3)

- haftalik: 50 rastgele t; seri t'de fiziksel kesildi; farklı t 0, farklı bayrak 0 (kesik serinin [0 .. t] bütün SIKIŞIK / KÜÇÜK bayrakları tam seriyle karşılaştırıldı).
- gunluk: 50 rastgele t; seri t'de fiziksel kesildi; farklı t 0, farklı bayrak 0 (kesik serinin [0 .. t] bütün SIKIŞIK / KÜÇÜK bayrakları tam seriyle karşılaştırıldı).
- Yapay seride sızıntılı kopya (pencere t + 20) 710 bayrak farkı verdi: denetim sızıntıyı görür.

## 5b. Veri taraması (EK 1 E5; adsız özet; ayrıntı yalnız KM_SCR/boll/VERI_TARAMA.md)

| dosya | BIST hisse | mutlak ln > 0,25 günü olan BIST hisse | gün | ABD hisse | ABD mutlak ln > 0,69 hisse (bilgi) | gün |
|---|---|---|---|---|---|---|
| fiyat_uzun (yürüyen) | 11 | 3 | 3 | 12 | 1 | 1 |
| kör set 1 | 31 | 8 | 10 | 20 | 2 | 2 |
| kör set 2 | 61 | 18 | 25 | 45 | 4 | 44 |
| kör set 3 | 84 | 28 | 37 | 175 | 19 | 26 |

- Seçki: seçki setinin ayrı fiyat dosyası yok: sayfaları kör set 2 ve 3 fiyat dosyalarından (kucuk_mum_kor_secki SK_KAYNAK). Set 2 / 3 / seçki anahtarları açılmadı.
- Kör set 1 (32 sayfa): hiçbir sayfanın gösterilen penceresinde ya da önceki 104 haftasında böyle gün yok.

## 6. PDF

/home/user/col_yolu/arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_TEHOL_2026-12-07.pdf (22 sayfa, 0,29 MB; sha256 a50b90a3467678585be690b764b1d5f7a70293a2af89b9caa885efd1967413c6). Metin taraması: e-posta False, kullanıcı adı / yol False, getiri sözü False.

- s.1: kapak
- s.2: yakın plan H1 (haftalik; 2014-01-31 .. 2015-11-27)
- s.3: yakın plan H2 (haftalik; 2015-07-24 .. 2016-12-30)
- s.4: yakın plan H3 (haftalik; 2020-06-26 .. 2022-02-04) + kırmızı not
- s.5: yakın plan H4 (haftalik; 2022-05-06 .. 2023-09-08)
- s.6: senin kutun TEHOL_B02 haftalık (2023-08-18 .. 2024-12-13; kod: bölge yok)
- s.7: senin kutun TEHOL_CEMAL_2026 haftalık (2024-12-06 .. 2026-04-03; kod: bölge yok)
- s.8: yakın plan G23 (gunluk; 2023-10-13 .. 2024-03-06)
- s.9: yakın plan G24 (gunluk; 2024-06-28 .. 2024-12-17)
- s.10: yakın plan G25 (gunluk; 2025-01-07 .. 2025-06-11)
- s.11: yakın plan G26 (gunluk; 2025-01-29 .. 2025-06-30)
- s.12: yakın plan G27 (gunluk; 2025-10-08 .. 2026-03-11)
- s.13: yakın plan G28 (gunluk; 2026-01-15 .. 2026-06-15)
- s.14: yakın plan G29 (gunluk; 2026-02-25 .. 2026-08-03)
- s.15: bütün geçmiş haftalik 2013-01-04 .. 2015-10-09 (145 mum: H1)
- s.16: bütün geçmiş haftalik 2015-10-16 .. 2018-07-20 (145 mum: H1, H2)
- s.17: bütün geçmiş haftalik 2018-07-27 .. 2021-04-30 (145 mum: bölge yok)
- s.18: bütün geçmiş haftalik 2021-05-07 .. 2024-02-09 (145 mum: H3, H4)
- s.19: bütün geçmiş haftalik 2024-02-16 .. 2026-12-04 (141 mum: bölge yok)
- s.20: bütün geçmiş gunluk 2024-01-02 .. 2024-12-05 (226 mum: G23, G24)
- s.21: bütün geçmiş gunluk 2024-12-06 .. 2025-11-13 (226 mum: G24, G25, G26)
- s.22: bütün geçmiş gunluk 2025-11-14 .. 2026-12-04 (225 mum: G27, G28, G29)

GÖSTERİM NOTU (ana modelin mesajla verdiği gösterim notu; ön kayıtta yok; tanım / ölçüm değişmez): Cemal 6 Aralık'ta TEHOL'de kodun haftalık iki kutusuna ✗ demişti (kodun gördüğü haftalar 2019-07-12, 2022-01-14); bu haftalardan birini içeren haftalık bölgenin yakın plan sayfasına küçük kırmızı yazı kondu: H3.

Levhalar (4 sayfa / PNG): /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_boll/boll/levha_BOLL_01.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_boll/boll/levha_BOLL_02.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_boll/boll/levha_BOLL_03.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_boll/boll/levha_BOLL_04.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_boll/boll/levha_BOLL_05.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_boll/boll/levha_BOLL_06.png

## KONTROL LİSTESİ (K1 - K14)

- K1 kontrol grubu: UYGULANMAZ (betim / çalışma örneği; karşılaştırma ölçümü yok).
- K2 geleceğe bakma: EVET; bayraklar t dahil geçmiş pencereden; kesme denetimi fark 0 (§5), sızıntılı kopya fark verdi.
- K3 geçerli bar: EVET; hacim > 0 ve H > L (yr_gunluk + haftalıkta yeniden süzme).
- K4 tekilleştirme: EVET; bölgeler ayrık (birleştirme kuralı tek geçişte).
- K5 giriş fiyatı: UYGULANMAZ (getiri yok).
- K6 veri birimi: EVET; b ve BG oran (birimsiz); düzeltilmiş fiyat yalnız oran için, grafikte düzeltilmiş fiyat (bölünme sıçraması yok).
- K7 hayatta kalma: UYGULANMAZ (tek hisse çalışma örneği).
- K8 örneklem / dönem: EVET; TEHOL tek hisse, sonuç genellenmez.
- K9 ön kayıt: EVET; iş tanımı f547cc0 koşudan önce commit'li; tanım değiştirilmedi.
- K10 ayrıştırma: UYGULANMAZ.
- K11 yeniden üretim: EVET; PDF bölgeleri kos sonucuyla yeniden hesaplanıp karşılaştırıldı (aynı değilse PDF durur).
- K12 ifade: EVET; 'çalışma örneğidir, onay seti değildir'; getiri / isabet sözü yok.
- K13 süreç: EVET; test -> kos -> kesme -> pdf; yasak dosyalar değişmedi (git: değişiklik yok).
- K14 boyut: UYGULANMAZ.

## HATA

- (veri; bulan: alt ajan, PDF levhasına bakarken) TEHOL fiyat dosyasında 2025-10-13'te DÜZELTİLMEMİŞ bölünme var: Adj Close 50,95 -> 26,31 (ln -0,66; yüzde 10 taban sınırlı pazarda tek günde yaklaşık -%48; açılış 25,75238 gibi kesirli fiyatlar). Grafikte sahte düşüş olarak görünür; Bollinger(20) bandı sonraki 20 mum (günlükte yaklaşık 1 ay, haftalıkta yaklaşık 20 hafta, 2026 Şubat sonuna kadar) bu sıçramayla şişer. ETKİ: Cemal'in TEHOL_CEMAL_2026 kutusunun (2026-01-30 .. 04-03) HAFTALIK sonucu (kutuda sıkışık 0 / 10) bu hatayla bozuk; günlük sonucu (2026 Şubat ortasından sonrası) ve TEHOL_B02 (2024) etkilenmez. İlk koşuda (1.0) veri sabitti; DÜZELTİLDİ: EK 1 (503f30a) E2 kuralıyla (bb_duzelt; f = Open_t / Close_t-1); fiyat_uzun.pkl değişmedi. 2026-09 sonrasındaki taban serisi gerçektir (fon krizi; ardışık taban kilitli mumlar H = L olduğu için geçerli mum sayılmadı).
- (yanlış yorum; alt ajan; bulan: EK 1 E3 öncesi / sonrası tablosu) 1.0 raporundaki 'TEHOL_CEMAL_2026 haftalık sonucu bu hatayla bozuk' etki tahmini YANLIŞTI: düzeltmeden sonra da kutuda sıkışık 0 / 10 (önce 0 / 10); haftalık BG kutu boyunca 1,12 - 1,51 (bant fiyatın %112 - %151'i; 2025 Eylül - Kasım gerçek yükseliş ve Aralık - Ocak düşüşü 20 haftalık bandın içinde). Bölünme bandı yalnız biraz değiştirdi (yüzdelik 0,72 - 0,86 -> 0,71 - 0,84). DERS: etki, ölçülmeden 'bozuk' diye yazılmaz.
- (kural sınırı; bulan: alt ajan, E5 taraması) E2 kuralı (ardışık satırlarda |ln| > 0,25) sermaye işlemi dışındaki veri boşluklarını da yakalar: tarama dosyalarındaki 75 BIST gününün 32'si 2020-03-12; o gün önceki satır (2020-03-11) hacmi 0 ve kapanışı bir önceki günün aynısı (eksik işlem günü), sıçrama iki günlük gerçek düşüştür (Mart 2020). Bu günlere E2 düzeltmesi uygulanırsa yanlış ölçekleme olur. TEHOL'de yalnız 2025-10-13 bulundu (gerçek sermaye işlemi); bu koşuyu etkilemez. Kural DEĞİŞTİRİLMEDİ (ön kayıt); başka hisseye uygulanmadan önce 'önceki satır hacmi 0 / kapanış değişmemiş' ayrımı ana modelin kararı.
- (sayısal; bulan: alt ajan, öncesi / sonrası karşılaştırması) Sabit f çarpımı oranları değiştirmemeli, ama kayan nokta yuvarlaması eşit sayılan iki BG değerini ayırdı: günlükte 2014-05-30'da yüzdelik 0,252 -> 0,248, SIKIŞIK bayrağı döndü ve G2 2014-05-09 .. 05-27 (n 12) yerine 2014-05-09 .. 06-05 (n 19) oldu. Bütün seride değişen tek bayrak bu (haftalıkta 0). Eşitlik (<=) karşılaştırmaları kayan nokta yuvarlamasına duyarlıdır (ÖNERİ).

## ÖNERİ (tanım değiştirilmedi; yeni ön kayıt ister)

- Yüzdelik sıra hissenin KENDİ son 250 mumuna göredir: sabit oynaklıkta da mumların yaklaşık dörtte biri SIKIŞIK çıkar (yapay (ii)); 'sıkışık' mutlak değil görelidir. Uzun sakin dönemde (bütün pencere dar) sıra yeniden yayılır ve bölge kendiliğinden biter; uzun bir yatay bant tek bölge olarak çizilmeyebilir.
- Bollinger(20) 20 mumluk geçmiş kapanış taşır: bölge sakinliğin başlamasından birkaç mum SONRA başlar ve sakinlik bitince birkaç mum daha sürer (yapay (i)'de başlangıç ve bitiş gecikmesi). Bant düşüşün dibinde açılır kalırsa (büyük düşüş 20 mumun içindeyse) dipteki küçük mumlar sıkışık sayılmaz.
- KÜÇÜK ölçüsü (ortanca) b = (H - L) / C ile yüzdeliktir; Cemal'in gözü doğrusal grafikte komşu mumlara göre görüyor (6 Aralık): bu yazım komşu kıyası yapmaz. Bölgenin 'kenarından bariz ayrılması' (6 Aralık gece sözü) tanımda yok.
- Yüzdelik / ortanca karşılaştırmaları (<=) kayan nokta eşitliğine duyarlı: oranlar karşılaştırmadan önce sabit hassasiyete yuvarlanabilir (ör. 12 anlamlı basamak); ayrı ön kayıt ister.
- Günlük grafikte taban / tavan kilitli günler (H = L) geçerli mum sayılmadığı için çizilmez; x ekseni mum sırası olduğundan bu günler fiyat boşluğu gibi görünür (2025 Nisan, Aralık 2025 - Ocak 2026).
- Haftalık ve günlük ayrı ayrı bölge verir; 'haftalıkta desteklensin' (6 Aralık) ikisinin kesişimi olarak ayrı ön kayıtla sınanabilir.
