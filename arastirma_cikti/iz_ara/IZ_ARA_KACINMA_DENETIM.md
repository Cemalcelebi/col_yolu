# İZ ARAMA DEVRİ 1b — KAÇINMA İŞARETLERİ: BAĞIMSIZ DENETİM (8 Aralık 2026)

Ön kayıt: `IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md` (+ `IZ_ARA_IS_TANIMI_2026-12-07.md`). Kod: `iz_ara_kacinma_denetim.py` (önek `kd_`, çakışma kapısı; komutlar `hazirla`, `kos`, `dogrula`, `ileri`, `adlar`, `ek`, `karsilastir`). Ara dosyalar `IA_SCR/kacinma_denetim/`. Sayılar `iz_ara_kacinma_denetim.json`.

Bağımsızlık: ölçüm ajanının raporu (`IZ_ARA_KACINMA_RAPOR.md`) ve kodu (`iz_ara_kacinma.py`) okunmadı; ortak cetvel modülü çağrılmadı. İşaretler, kovalar, Kontrol 1, Kontrol 2, bootstrap, plasebo ve ileri test ön kayıttaki yazıdan yeniden kuruldu. Ajanın json'u ve satır dosyaları EN SON, karşılaştırmada açıldı. İstisna: olasılık tablosunun ay kesiği, ileri E2 tekilleştirmesi ve PL-ŞİRKET karşılaştırmadan SONRA koşuldu (HATA 1, 2, 4).

## 1. ÖZET HÜKÜM

| test | yeniden üretildi | geleceğe bakma | iki kontrol x iki kümeleme | denetçi kararı |
|---|---|---|---|---|
| D1 TB (ters bölünme, son 500 gün) | EVET: n 9.195 / 9.195; F1 -8,22 / -8,24; F2 -8,09 / -7,78 puan | yok bulundu | 4 / 4 üst uç < 0 | ÖLÇÜLEMEDİ (CETVEL KUSURLU: PL-ŞİRKET) |
| D2 GB (geç bildirim, son 250 gün) | EVET: n 13.791 / 13.790; F1 -3,93 / -3,98; F2 -4,23 / -4,14 | yok bulundu | 4 / 4 üst uç < 0 | ÖLÇÜLEMEDİ (PL-ŞİRKET havuza duyarlı; ortalama sıçrama kuralına kırılgan) |
| D3 KS (TB ya da GB) | EVET: n 20.920 / 20.919; F1 -4,60 / -4,64; F2 -4,73 / -4,59 | yok bulundu | 4 / 4 üst uç < 0 | ÖLÇÜLEMEDİ (PL-ŞİRKET F2 0,53 puan; ortalama sıçrama kuralına kırılgan) |
| İleri: olay E2 | EVET: 48 / 48 olay ortak; -23,2 / -23,2 | — | — | YÖN TUTTU (ortalama ve medyan < 0) |
| İleri: olay S2 | EVET: 19 / 19 olay ortak; -8,6 / -9,6 | — | — | YÖN TUTTU (n 19; aralık anlamsız) |
| İleri: durum D1 / D2 / D3 | EVET: n 711 / 582 / 1.079 iki tarafta aynı | — | 4 / 4 üst uç < 0 | YÖN TUTTU (üçü de) |
| Cemal'in adları | EVET: 11 / 11 ad aynı | — | — | — |

Karar ölçüm ajanının önerisiyle aynı (üçü de ÖLÇÜLEMEDİ, tek eksik şart plasebo). Ana model için iki not: (a) PL-ŞİRKET yanlılığı TUTUCU yöndedir (plasebo hisseleri eşlerini +0,1 .. +0,6 puan geçiyor; etki -4 .. -8 puan); (b) havuz kendi işaretli şirketleri de içerecek biçimde kurulunca yanlılık eksiye döner ve "üst uç < 0" payı %32-46'ya çıkar: aynı şirketler işaretsiz aylarında da geride (PL-ZAMAN ile tutarlı: ilk ters bölünmeden 120+ gün önce F1 -7,1 puan). Etki işaretten mi şirket türünden mi ayrılamıyor; ama işaret karar gününde bilinir, kural olarak kullanılabilirlik bundan etkilenmez.

## 2. BULGU TABLOSU (denetçi; 60 gün, puan; ay kümeli %95 aralık, şirket kümeli üst uç)

| test | n | şirket | F1 ort | F1 medyan | F1 ay aralığı | F1 şirket üst | F2 ort | F2 ay aralığı | F2 şirket üst | işaretli r | K1 r | K2 r |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 9.195 | 598 | -8,22 | -14,5 | [-10,39; -5,77] | -5,69 | -8,09 | [-10,24; -5,72] | -5,55 | -3,3 | +5,0 | +4,8 |
| D2 | 13.791 | 967 | -3,93 | -6,9 | [-5,47; -2,21] | -2,14 | -4,23 | [-5,64; -2,71] | -2,42 | -1,0 | +2,9 | +3,2 |
| D3 | 20.920 | 1.221 | -4,60 | -8,3 | [-6,01; -3,12] | -3,13 | -4,73 | [-6,10; -3,33] | -3,27 | -1,0 | +3,6 | +3,7 |

Ajanın aynı satırları: D1 F1 -8,24 [-10,41; -5,78], F2 -7,78 [-9,92; -5,46]; D2 F1 -3,98 [-5,49; -2,26], F2 -4,14; D3 F1 -4,64 [-6,05; -3,14], F2 -4,59. Hücreler (F1, denetçi / ajan): D1 2015-17 -5,46 / -5,44, 2018-22 -0,80 / -0,86, 2023-26 -14,50 / -14,49; D2 -1,64 / -1,64, -1,62 / -1,67, -6,85 / -6,90; D3 -2,38 / -2,37, -1,60 / -1,66, -8,06 / -8,09. Anlamlı ters hücre yok (iki tarafta).

Satır düzeyi (ajan satır dosyalarıyla): işaret sayıları (tb_n, gb_n) ve r 9.195 / 13.790 / 20.919 ortak satırda BİREBİR (en büyük fark 1,8e-15). Fark Kontrol 1 ve 2 ortalamalarında (HATA 6).

## 3. ÇÜRÜTME (denetçi; F1, puan)

| kol | D1 | D2 | D3 |
|---|---|---|---|
| en büyük 10 satır (en negatif) hariç | -8,07 (F2 -7,88) | -3,83 (-4,09) | -4,54 (-4,63) |
| en kalabalık ay (2025-10) hariç | -7,91 [-10,12; -5,59] | -3,78 [-5,34; -2,15] | -4,41 [-5,87; -2,98] |
| B evreni (DV20 >= 5 M$; kovalar B içinde) | -4,02 [-7,79; +0,31] (F2 -4,16 [-7,78; -0,04]) | -2,72 [-4,03; -1,37] | -2,26 [-3,85; -0,47] |
| 2015-17 hariç | -8,58 [-10,86; -5,96] | -4,32 | -4,96 |
| 2018-22 hariç | -12,81 | -5,57 | -6,72 |
| 2023-26 hariç | -1,88 [-4,35; +0,80] | -1,62 [-3,12; +0,33] | -1,80 [-3,12; -0,30] |
| x3 sıçrama kuralı UYGULANMADAN (duyarlılık) | -7,13 [-10,01; -3,75], medyan -15,0 | **+1,58 [-3,10; +8,20]**, medyan -7,1 | **-0,75 [-4,22; +4,07]**, medyan -8,6 |
| Kontrol 2 fiyatı bölünme düzeltmeli (bilgi; geleceğe bakar) | F2 -5,74 | F2 -3,44 | F2 -3,63 |

Okuma: (1) B evreni şartı "işaret yeter": üçünde de fark < 0. (2) Etki dönemsel: 2023-26 çıkınca D1 ve D2 aralığı sıfırı kesiyor; en yüksek / en düşük hücre farkı z yaklaşık 6,8 (D1), 2,9 (D2), 4,4 (D3). (3) D2 ve D3'ün ORTALAMASI, pencerede bir günde x3'ten çok artan 88 / 135 işaretli satıra bağlı: kural uygulanmazsa ortalama kayboluyor, medyan kalıyor. Ajanın "sıçramasız kol"u aynı sonucu veriyor (D2 +1,55, D3 -0,76): ayrışma yok, kırılganlık ortak. D1 iki halde de ayakta.

## 4. PLASEBO

| | D1 | D2 | D3 |
|---|---|---|---|
| PL1 denetçi (50 tekrar): F1 / F2 "üst uç < 0" payı | 0,04 / 0,04 | 0,02 / 0,02 | 0,02 / 0,02 |
| PL1 denetçi yanlılık (puan) F1 / F2 | +0,01 / +0,04 | +0,03 / +0,06 | +0,00 / +0,03 |
| PL1 ajan (200): pay F1 ay / yanlılık F1 | 0,04 / +0,01 | 0,06 / +0,00 | 0,025 / +0,00 |
| PL-ŞİRKET denetçi, havuz = hiç işaretsiz şirketler (50): yanlılık F1 / F2 | +0,56 / +0,59 (TEMİZ DEĞİL) | +0,13 / +0,20 (temiz) | +0,47 / +0,53 (TEMİZ DEĞİL) |
| PL-ŞİRKET denetçi, havuz = kendisi dışındaki bütün şirketler (50): "üst uç < 0" payı F1 ay / yanlılık F1 | 0,36 / -0,48 (TEMİZ DEĞİL) | 0,38 / -0,40 (TEMİZ DEĞİL) | 0,44 / -0,40 (TEMİZ DEĞİL) |
| PL-ŞİRKET ajan (200): yanlılık F1 / F2; pay | +0,48 / +0,52; 0 | +0,52 / +0,55; 0,005 | +0,51 / +0,54; 0 |

PL1 iki tarafta temiz. PL-ŞİRKET ön kayıtta taşıma havuzu tanımlanmamış; iki havuzla da üç testin en az birinde sınır aşılıyor (yalnız D2 işaretsiz havuzda temiz). Ajanın sonucu (yanlılık +0,48 .. +0,55) benim işaretsiz havuz sonucuma yakın. Hüküm: "plasebo temiz" şartı sağlanmadı; karar ÖLÇÜLEMEDİ. PL-ZAMAN (bilgi, F1): TB şirketlerinde ilk ters bölünmeden 120+ gün önceki aylar -7,07 [-8,10; -5,80] (ajan -7,07), son ters bölünmeden 500+ gün sonraki aylar +1,00 [+0,02; +2,09] (ajan +1,00).

Kalibrasyon denetçi tarafından koşulmadı (denetçi listesinde yok); ajanın kalibrasyon sayıları doğrulanmadı.

## 5. GELECEĞE BAKMA DENETİMİ

- İşaret günleri: SEC karar günü kabul saatinden (UTC -> New York, 16:00 kuralı) bağımsız yeniden hesaplandı: 837.386 satırda parquet ile fark 0. Ters bölünme yalnız geçerlilik günü <= t ise sayıldı.
- 25 işaretli hisse-ay (tohumlu, KS = 1) ham kaynaktan: TB 25 / 25 (eylem_ham Yahoo csv), GB 25 / 25 (sec_ham gönderim json'u; form, kabul saati, karar günü yeniden), bilgi tarihi <= t 25 / 25, giriş = t+1 açılışı ve geçerli bar 25 / 25. Not: TB'nin ham kaynağı da Yahoo'dur (parquet ile aynı kaynak); bağımsız ikinci kaynak yok.
- Kontrol 2'deki fiyat düzeyi zamanında kuruldu (Yahoo Close'a t'den sonraki bölünmelerin oranları geri uygulandı). Bölünme düzeltmeli fiyat kullanılırsa F2 D1'de -8,09 -> -5,74 olur (geleceğe bakan fiyat düzeyi). Ajanın F2'si (-7,78) zamanında fiyat sonucuna yakın; kodu okunmadığı için kesin değil.
- Getiri Adj Close oranıyla (temettü / bölünme etkisi oranda yok olur).
- Sınır (geleceğe bakma türü, K7): evren bugün yaşayan 3.749 hisse; batan / kottan çıkan yok: kaçınma etkisi küçük ölçülür.

## 6. OLASILIK TABLOSU (250 gün; karar günleri 2015-01 .. 2025-08; denetçi, KAT ay kümeli aralık)

| | n (denetçi / ajan) | yarıya indi (pencere) olay / K1 / KAT | ikiye katladı (pencere) olay / K1 / KAT | 250. gün yarı KAT (K1) | 250. gün ikiye KAT (K1) | 250 gün ortanca getiri |
|---|---|---|---|---|---|---|
| D1 | 7.624 / 7.359 | %52,3 / %34,7 / 1,51 [1,43; 1,59] | %24,6 / %25,2 / 0,97 [0,93; 1,03] | 1,88 [1,72; 2,05] | 0,71 [0,65; 0,78] | -%31,0 |
| D2 | 12.243 / 12.000 | %39,6 / %29,2 / 1,36 [1,31; 1,41] | %18,9 / %18,7 / 1,01 [0,97; 1,05] | 1,57 [1,50; 1,66] | 0,83 [0,77; 0,90] | -%14,2 |
| D3 | 18.313 / 17.926 | %42,3 / %30,7 / 1,38 [1,33; 1,44] | %20,7 / %20,4 / 1,01 [0,98; 1,05] | 1,63 [1,55; 1,74] | 0,82 [0,76; 0,87] | -%17,1 |

Ajanın KAT değerleri: D1 1,50 / 0,97 / 1,87 / 0,70; D2 1,35 / 1,00 / 1,57 / 0,82; D3 1,38 / 1,01 / 1,63 / 0,81 (K1). KAT'lar 0,03 içinde aynı; n farkı nedeni bilinmiyor (HATA 1). İşaretli hisse pencerede ikiye katlamada eşinden farksız, 250. günde ikiye katlamada geride, yarıya inmede 1,4-1,9 kat fazla.

## 7. DOZ VE YAYGINLIK (bilgi)

- TB2 (son 500 günde 2+ ters bölünme): F1 -29,3 [-34,2; -24,0] (n 965; ajan -29,3); tek ters bölünme -5,75 (n 8.230; ajan -5,77).
- Son ters bölünmeden bu yana: 0-125 gün -15,2 (ajan -15,2); 126-250 -6,2 (-6,2); 251-500 -4,2 (-4,2).
- Yaygınlık (KS, evren / OYN üst beşte bir): 2015 %4,6 / %10,9; 2021 %8,9 / %26,8; 2025 %10,7 / %35,7 (ajanla aynı).

## 8. İLERİ TEST (2026-08-31 sonrası ABD verisi; panel / ileri veri örtüşmesi 64 gün, 3.746 sembolde oran sapması 0)

| | n (denetçi / ajan) | ort fark (denetçi / ajan) | medyan (denetçi / ajan) | YÖN TUTTU |
|---|---|---|---|---|
| Olay E2 (K4 tekilleştirmeli) | 48 / 48 | -23,2 / -23,2 | -26,6 / -25,1 | evet / evet |
| Olay E2 (tekilleştirmesiz, bilgi) | 52 | -26,0 | -31,5 | evet |
| Olay S2 (ilk = önceki 180 günde NT yok) | 19 / 19 | -8,6 / -9,6 | -13,8 / -13,0 | evet / evet |
| Olay S2 (ilk = aynı form, bilgi) | 24 | -5,0 | -8,6 | evet |
| Durum D1 F1 / F2 | 711 / 711 | -18,8 / -18,6; F2 -19,0 / -19,0 | -20,5 / -20,0 | evet / evet |
| Durum D2 F1 / F2 | 582 / 582 | -17,4 / -17,2; F2 -17,8 / -18,2 | -17,5 / -17,4 | evet / evet |
| Durum D3 F1 / F2 | 1.079 / 1.079 | -15,9 / -15,7; F2 -16,2 / -16,3 | -16,5 / -16,1 | evet / evet |

Ortak olaylarda r birebir. S2'nin ay kümeli aralığı (3-4 ay) anlamsız geniş [-0,21; +0,63]; n 19. Durum ileri testinin 2026-06/07/08 satırlarının pencereleri panelin son aylarını da içerir (yeni veri yalnız 2026-09-01 sonrası). İşaretli hisseler bu dönemde mutlak olarak da düştü (D1 r -%30).

## 9. CEMAL'İN ADLARI (2026-12-04; denetçi = ajan, 11 / 11)

| ad | TB | TB2 | GB | GZ | RS | KU |
|---|---|---|---|---|---|---|
| DGXX | 0 | 0 | 0 | 0 | 1 (2026-05-11) | 0 |
| EMPD | 1 (2025-06-12) | 0 | 0 | 0 | 1 (2026-03-24) | 0 |
| QMLS, LMB, DCTH, COLL, ASPN, ALGT, ECHO, PLOW, JANX | 0 | 0 | 0 | 0 | 0 | 0 |

## 10. SINIRLAR

1. Yalnız bugün yaşayan hisseler; kaçınma etkisi küçük ölçülür.
2. TB işaretinin tek kaynağı Yahoo; ayrılma (spin-off) düzeltmeleri de "oran < 1" sayılıyor (HATA 9).
3. Kalibrasyon ve PL-ŞİRKET'in 200 tekrarı denetçide yok (PL-ŞİRKET 50 tekrar, kör değil).
4. Kontrol kovaları satır düzeyinde ajandan farklı; toplam etkisi küçük (bölüm 2).

## 11. KONTROL LİSTESİ (denetim işine uyan maddeler)

| kod | yanıt | kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | Kontrol 1 aynı gün aynı OYN x MOM x LİK kovası, KS = 0, >= 15 (yoksa LİK, sonra MOM düşer); Kontrol 2 en yakın 20; plasebo satırında kendisi kontrolden çıkarıldı |
| K2 geleceğe bakma | EVET | karar günü 837.386 satırda yeniden; 25 / 25 ham; Kontrol 2 fiyatı zamanında |
| K3 geçerli bar | EVET | takvim >= 500 geçerli bar; giriş barı Volume > 0 ve High > Low değilse satır atıldı (336) |
| K4 tekilleştirme | EVET | durum testinde satır = hisse-ay, şirket kümeli bootstrap; ileri E2'de 60 günde bir olay (ilk koşuda eksikti: HATA 2) |
| K5 giriş fiyatı | EVET | t+1 açılışı (Open x AdjClose / Close) |
| K6 veri birimi | EVET | getiri tek kipte (Adj Close oranı); ileri veri ekinde ölçek denetimi (sapma 0) |
| K7 hayatta kalma | EVET | SINIRLAR 1 |
| K8 örneklem | EVET | hücre başına n; ileri S2 n 19 yazıldı, bulgu denmedi |
| K9 ön kayıt | UYGULANMAZ | denetçi ön kayıt yazmaz; ek ön kayıt commit 1eaa8bf (ölçümden önce) |
| K10 ayrıştırma | EVET | 25 satır ham Yahoo csv ve SEC json'dan |
| K11 yeniden üretim | EVET | bütün birincil testler ve ileri test kendi kodumla; satır düzeyi karşılaştırma |
| K12 ifade | EVET | ADAY / İZ denmedi; karar ön kayıt şartlarıyla |
| K13 süreç | EVET | yasak dosyalara dokunulmadı; yalnız arastirma_cikti/iz_ara/ altında 3 yeni dosya; commit yok; e-posta / anahtar yok; ağ kullanılmadı |
| K14 boyut | UYGULANMAZ | öneri işi değil |

## 12. HATA

1. DENETÇİ (kendi): olasılık tablosu ilk koşuda 2025-09 karar gününü de aldı (ön kayıt 2025-08). Karşılaştırmada görüldü, `ek` komutuyla düzeltildi (D1 n 7.811 -> 7.624). Düzeltmeden sonra da n ajandan büyük (7.624 / 7.359; 12.243 / 12.000; 18.313 / 17.926); nedeni bilinmiyor (ajan kodu okunmadı); KAT'lar 0,03 içinde aynı.
2. DENETÇİ (kendi): ileri E2'de aynı hissede 60 günde bir olay tekilleştirmesi (K4) ilk koşuda uygulanmadı: 4 fazla olay (IPW 2026-08-07, KIDZ 2026-08-13, WHLR 2026-06-18 ve 2026-08-27). Tekilleştirmeyle olay kümesi 48 / 48 aynı. Yön iki halde de tuttu.
3. DENETÇİ (kendi): tablo sütun adı `sem` pandas yöntemiyle çakıştı, ilk koşu durdu; sonuç üretilmeden düzeltildi.
4. DENETÇİ (süreç): PL-ŞİRKET denetçi listesinde yoktu; karar ona bağlı olduğu için ajan json'u açıldıktan SONRA koşuldu (kör değil). Ön kayıtta taşıma havuzu tanımsız; iki havuz sonucu da yazıldı.
5. TANIM FARKI: x3 sıçrama kuralında giriş günü denetçide giriş açılışına, ajanda önceki kapanışa göre ölçülüyor: MOBX 2026-03-02 (kapanıştan kapanışa 6,3 kat, açılıştan kapanışa 2,4 kat) yalnız denetçide; D2 / D3 n farkı 1.
6. AYRIŞMA: Kontrol 1 ortalaması satırların %96-97'sinde farklı (en çok 0,63), eş sayısı farklı (ajan sayımında LİK düşmesi 2.460 satır; denetçide işaretli satırlarda 53 / 115 / 161). Kontrol 2 satırların %74-79'unda farklı. Toplam fark FARK1'de <= 0,05 puan, FARK2'de <= 0,31 puan (D1). Kova / pencere ayrıntısı farkı; karar değişmiyor.
7. AYRIŞMA: ileri S2 ortalaması -8,6 (denetçi) / -9,6 (ajan); aynı 19 olay, r birebir; eş ortalaması farkı (ortalama 1,0 puan). Yön aynı.
8. AYRIŞMA (tanım): kontrolün 250 gün ortanca getirisi denetçide satır başı eş ortalamalarının ortancası (+%12,6 D1), ajanda -%5,6: farklı tanım; olay ortancası aynı (-%31,0 / -%30,9).
9. VERİ: "oran < 1" kuralı ayrılma düzeltmelerini de ters bölünme sayıyor (HON 0,9535, JCI 0,955, VTR 0,876, FERG 0,947, OUT 0,976, CD 0,90, PETV 0,90): 95 TB satırı (%1); ileri E2'ye HON (2026-06-29) ve DD (2026-06-24) girdi. İki tarafta aynı; kural değiştirilmedi.
10. KIRILGANLIK (hata değil, ana modele): D2 / D3 ortalaması x3 sıçrama kuralına bağlı (kural uygulanmazsa D2 +1,6 [-3,1; +8,2], D3 -0,8 [-4,2; +4,1]; medyanlar -7,1 / -8,6 kalıyor). D1 ayakta (-7,1 [-10,0; -3,8]).
