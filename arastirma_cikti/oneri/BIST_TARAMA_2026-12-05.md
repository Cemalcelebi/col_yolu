# BIST TARAMA v2 — 5 Aralık 2026 (öneri modülü TARAMA kapısı; ADAY sıralaması, öneri değil)

> ÖLÇÜLMÜŞ SİNYAL YOK. 'Sıkı dosya' profili (YEOTK / DGXX mantığı) geçmişte eşlerini güvenilir biçimde geçmedi (K57 / K59: İZ DEĞİL); sektör rüzgârı (Ç315), yapı + rüzgâr (Ç312), dip + sağlam temel (Ç304-305), 200 günlük ortalama (Ç318), ana ortak alımı / geri alım yoğunluğu (Ç329) tutmadı.
> Bu tablo bir aday sıralamasıdır; hiçbir satır 'al' ya da 'öneri' değildir. Alım-satım kararı Cemal'indir.
> Taban oranlar: 12 ayda ikiye katlanma %4-7, yarıya inme %6-7; oynak havuzda (60 gün oynaklığı üst %20) %9-16 / %17-21; 3 yılda 10 kat yaklaşık %1-2.

## A. ÖN KAYIT (koşudan önce yazıldı: 2026-12-05 ~09:50 UTC; ŞART / PUAN / eşikler iş tanımından birebir, sonuç görüldükten sonra değişmez)

İş tanımı: arastirma_cikti/oneri/TARAMA_IS_TANIMI_2026-12-05.md (§2 ortak tanımlar, §3 ŞART S1-S4, §4 PUAN D1-D8, §5 E1-E8, §7 BIST). Koşu betiği: arastirma_cikti/oneri/tarama_v2_bist.py (sha256 B bölümünde; eşikler TV2B_ESIK).

Veri yolları (hepsi karar günü ve öncesi):
- Fiyat: yfinance 2y günlük, auto_adjust=False (ham OHLC + Adj Close); getiri / oran / zirve / oynaklık düzeltilmiş seriden (OHLC x Adj/Close), gösterilen kapanış, stop ve likidite (C x V) ham. Geçerli bar: V > 0 ve H > L (ve O, C > 0).
- Bilanço (§7 yol 1): fon.org.tr KAP XBRL toplayıcı API (`/api/bilancolar` asOf 2026-12-04; `/api/bilanco/{KOD}`): en son raporun 3 aylık sütunu ve aynı raporun önceki yıl 3 aylık karşılaştırma sütunu (TMS 29 düzeltmeli; USD raporlayanlarda USD), 9 aylık işletme nakit akışı, net borç, özkaynak, ödenmiş sermaye. Yol 2 (yfinance çeyreklik) yalnız karşılaştırma için rastgele 10 şirkette.
- Yayın saati: KAP 'Finansal Rapor' listesi (konu 4028328c594bfdca01594c0af9aa0057, 2026-10-01..2026-12-04), bildirim indeksiyle eşlenir.
- Seyrelme (D5): İş Yatırım şirket kartı 'Sermaye Artırımları' (bedelli / bedelsiz / rüçhan kısıtlı / halka arz ayrımlı).
- Tasfiye fonu payı (S2): SPK 17.09.2026 tasfiye kararı fon listesi (130 fon; SPK bülteni 2026/60'ı aktaran ikincil kaynak: milligazete 'tam liste' sayfası) -> KAP portföy raporu fon unvanlarıyla AD eşlemesi -> FON KODU; K25 G.pkl'de bu kodların lotları. Yönetici adıyla eşleme YOK.
- E6: KAP 'Payların Geri Alınmasına İlişkin Bildirim' ve 'Pay Alım Satım Bildirimi' listeleri (son 60 takvim günü), pay alım satım gövdeleri FON_IZI.fi_k27_ayristir / fi_k27_pdf_ayristir ile (yalnız içe aktarılır).

### OKUMA KARARLARI (belirsiz tanımda en yalın okuma; koşudan önce)
- OK1 Karar günü: 2026-12-04 barı sembollerin >= %90'ında varsa karar günü 4 Ara; yoksa 3 Ara.
- OK2 D2 'önceki iki çeyrek': 3Ç raporunda aynı raporun (9A - 3Ç) / 2'si (aynı satın alma gücü; 9 Kasım 'hız' tanımı). Son raporu 3Ç olmayanlarda API'deki önceki iki raporun 3 aylık satışı (nominal) varsa o, yoksa veri yok.
- OK3 D1 / D3 karşılaştırma: aynı raporun 'Önceki Dönem 3 Aylık' sütunu (TMS 29 düzeltmeli karşılaştırma sütunu budur); 1Ç raporunda kümülatif = çeyrek. Son raporu yıllık (4Ç) olan ve 3 aylık sütunu olmayan şirkette D1 / D3 veri yok.
- OK4 D4 'son 12 ay (ya da yılbaşından beri)': yılbaşından beri işletme faaliyetlerinden nakit akışı (API'de önceki yıl 4Ç yok).
- OK5 D5: İş Yatırım olaylarında son 365 gün içinde (karar günü dahil) tarihli her olay için seyrelme = (sonraki sermaye / önceki sermaye - 1) - bedelsiz oranları; nakit temettü sayılmaz; birleşik çarpım <= %5 ise D5 = 1. Halka arzda sermaye değişimi ayrıştırılamıyorsa veri yok. Tarihi olmayan / gelecekteki bedelli 'planlanan' bilgi notu.
- OK6 D6: API 'netDebt' (finansal borçlar - nakit) / toplam özkaynak.
- OK7 D7 tepki günü: KAP yayın saati 18:00'den önce ve gün işlem günüyse aynı gün, değilse sonraki ilk işlem günü; saat bulunamazsa yayın gününden sonraki ilk işlem günü (işaretli). Getiri = düzeltilmiş kapanış / önceki hacimli günün kapanışı - 1. Tepki günü barı geçerli değilse (V = 0 ya da H = L, kilitli tavan dahil) D7 verilmez (K3; iş tanımı 'geçerli bar'), değer bilgi sütununda yazılır.
- OK8 D8: düzeltilmiş kapanışla 1 - C / max(son 250 geçerli bar kapanışı) [0,30; 0,70] aralığında.
- OK9 S3 finans: alt_bist XBANK, XSGRT, XAKUR, XYORT ya da API taksonomisi 'banks' ya da unvanda 'YATIRIM ORTAKLIĞI' (gayrimenkul hariç: GYO'lar sıralamada kalır, GYO notu).
- OK10 S2 tasfiye payı: her tasfiye fonunun karar gününe kadar bilinen son aylık raporu (rapor ayı >= 2026-08), lot x bölünme oranı / bugünkü sermaye lotu (fi_k25_pay_tablo ile aynı oran). Ad eşlemesi yalnız tam ya da önemsiz farkla ('(TL)' / 'ÖZEL' sözcüğü, tek harf); eşleşmeyen fonlar KAP aylık rapor listesinde yok demektir (G.pkl'de de yok), raporda sayılır. **DÜZELTME (ilk koşudan sonra; HATA H2):** rapor ayı alt sınırı 2026-08 yerine 2026-06: G.pkl Ağustos-Eylül 2026'da tasfiye fonlarının 37'sinden yalnız 1'ini kapsıyor (35'inin son raporu 2026-07), ilk sınır S2'yi fiilen boşaltıyordu (kusur: veri kapsamı, sonuç değil). İlk koşunun S2 sonucu: > %1 olan 0 hisse.
- OK11 E1 'zarar eden': yılbaşından beri konsolide net kâr < 0 (API'de son 12 ay yok). 'Raf kaydı' BIST'te UYGULANMAZ. 'Ters bölünme' BIST karşılığı: son 12 ayda İş Yatırım 'Sermaye Azaltılması' olayı. PD = ödenmiş sermaye (1 TL nominal = pay sayısı) x ham kapanış.
- OK12 E2 / E3 / E4: sepet = aynı alt_bist'teki diğer hisselerin geçerli bar günlük getirilerinin eş ağırlık ortalaması (en az 3 üye); E2 son 100 işlem günü, en az 60 ortak gün; E3 sepet düzeyi = eş ağırlık getirinin birikimi (bütün üyeler); E4 tepki gününden karar gününe.
- OK13 E6: son 60 takvim günü (2026-10-06..2026-12-04). Geri alım listesi bütün evrende; pay alım satım gövdeleri (net alım = alım - satım nominal) yalnız ilk 15 + izleme tablosunda; aracı kurum / portföy şirketi bildirimleri hariç (FI_K27 süzgeci).
- OK14 Sıralama eşitliği: puan, sonra bayrak sayısı az, sonra D7 tepkisi büyük (veri yoksa en sonda), sonra likidite yüksek.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | canlı aday sıralaması; getiri / eş karşılaştırması yapılmıyor, iddia yok ('ölçülmüş sinyal yok'); taban oranlar yazılı |
| K2 | geleceğe bakma | EVET | fiyat karar günü barında kesilir (tv2b_fiyat_olc); son rapor yayın > karar ise kullanılmaz (tv2b_bilanco_olc); KAP listeleri t <= karar; fon tablosu bilinme <= karar (tv2b_tasfiye_pay); sektör listesi aynı hafta |
| K3 | geçerli bar | EVET | geçerli bar V>0 ve H>L (tv2b_fiyat_yukle 'gecerli'); likidite / oynaklık / zirve / ATR yalnız geçerli barlardan; kilitli (H=L) tepki barı D7 almaz (OK7) |
| K4 | tekilleştirme | EVET | hisse başına tek satır (evren yinelenme denetimi tv2b_evren); KAP listeleri bildirim indeksiyle tekil; olay sayımı yok |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri ölçülmüyor; stop adayı ve 2x yalnız bilgi (E7), RİSK kapısı ana modelde |
| K6 | veri birimi | EVET | fiyat tek kip: oranlar düzeltilmiş seri, gösterim ham; bilanço satırları aynı raporun sütunları (birim sütunu raporda); PD = ödenmiş sermaye x kapanış |
| K7 | hayatta kalma | EVET | evren bugünün listesi (sektor_BIST.csv); canlı sıralama, geçmiş başarı iddiası yok; raporda yazılı |
| K8 | örneklem ve dönem | UYGULANMAZ | ölçüm / bulgu yok; tek gün kesiti aday sıralaması |
| K9 | ön kayıt | EVET | şart / puan / eşik iş tanımında (koşudan önce) ve bu A bölümünde; okuma kararları koşudan önce; kod sha raporda; sonuçtan sonra yalnız gösterim |
| K10 | ayrıştırma | EVET | ilk 5 adayda satış / önceki yıl satış / faaliyet kârı KAP bildirim sayfasından (birincil) ikinci kez okunur; rastgele 10 şirkette yfinance çeyrek satışıyla karşılaştırma; tasfiye fon adı eşlemesi tabloyla elle denetlenir |
| K11 | yeniden üretim | EVET | ilk 5'in puanı csv satır verisinden bağımsız kısa kodla yeniden hesaplanır (raporda Ö bölümü) |
| K12 | ifade | EVET | 'aday', 'ölçülmüş sinyal yok' dili; al / öneri sözü yok; taban oranlar başta |
| K13 | süreç | EVET | yasak dosyalara dokunulmaz (git status raporda); modüller yalnız içe aktarılır; commit yok; e-posta sızıntı kapısı (tv2b_sizinti) her yazımda; çakışma kapısı dosya sonunda |
| K14 | boyut (gerçek para) | UYGULANMAZ | TARAMA kapısı; boyut / çıkış / 2x kuralı RİSK kapısında ana model yazar; taban oranlar (10x ~%1-2) raporda |

<!-- KOSU SONUCU BU SATIRDAN SONRA (tarama_v2_bist.py yazar) -->

## B. ÖZET (karar günü 2026-12-04; bulgu dili)

- Taranan: 586 hisse (sektor_BIST.csv 583 + izleme eki 3); fiyat 586 sembol, indirme hatası 0. ŞARTI GEÇEN: 395.
- Puan dağılımı (şartı geçenler): 8 puan: 3, 7 puan: 24, 6 puan: 57, 5 puan: 81, 4 puan: 108, 3 puan: 76, 2 puan: 40, 1 puan: 6.
- İlk 5: FORTE (8 puan); FMIZP (8 puan); SNGYO (8 puan); INTEM (7 puan); YEOTK (7 puan).
- Piyasa (XU100, 2026-12-04): 20 gün -4,9%, 60 gün -24,1%, 120 gün -24,3%; 250 gün zirvesinden -27,8%. Evren hisse medyanı 60 gün: -38,1%. Üretim raporu: === SEKTOR RUZGARI — sektor sepeti 60g > %0 ve piyasadan >= %10 iyi: 0 sektor | piyasa medyani %-37.9
- Karar günü 2026-12-04: sembollerin %99.5'inde 4 Ara barı var (eşik %90).
- Eşikler: likidite alt %20 = 7,4 mn TL/gün; oynak havuz (60 g oynaklık üst %20) >= 5,25% günlük; PD alt %20 = 1,06 mlr TL; fiyat alt %10 = 1,62 TL.
- Kod sha256 `567f2cf5c0b4be890e58ca4b50af5536080e18f87b369c38d5dbfa6f492501f3`; fiyat indirme 2026-12-05T09:36:09.617670+00:00.

## C. İLK 15 (şartı geçenler; puan, eşitlikte bayrak az, D7 büyük, likidite yüksek)

Hücre biçimi: `puan (değer)`; `vy` = veri yok (0 puan). D7 köşeli parantez: tepki günü barı geçersiz (kilitli / hacimsiz), değer bilgi.

| # | Hisse | Puan | Şart | D1 satış y/y | D2 ivme | D3 faal. kârı Ç / önceki yıl Ç (mn TL) | D4 işletme nakdi YB (mn TL) | D5 seyrelme 12 ay | D6 NB/Öz | D7 tepki (gün) | D8 zirve250'den | E1 bayrak | E1 koruma | E2 β / R² | E3 sepet 20g / ort50 | E4 bilançodan beri hisse-sepet / hisse-XU100 | E5 | E6 | E7 stop (uzaklık) · ATR · 2x | Kapanış | Likidite (mn TL) | Oynak | Tasfiye fonu | Alt sektör | Dönem |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FORTE | 8 | E | 1 (3,67) | 1 (2,37) | 1 (658 / -44) | 1 (268) | 1 (+0,0%) | 1 (0,53) | 1 (+10,0% 2026-11-09) | 1 (-45%) | 0: - | 2: profil (D3+D5+D7), likit | 1,10 / 0,37 | -12,8% / alt | +11,4% / +3,2% | - | geri alım 0 · bildirim yok | 69,83 (-11,3%) · ATR 4,9% · 2x 157,40 | 78,70 | 56,9 | - | 0 | XBLSM | 2026/3 |
| 2 | FMIZP | 8 | E | 1 (1,38) | 1 (1,16) | 1 (47 / 32) | 1 (121) | 1 (+0,0%) | 1 (-0,63) | 1 (+10,0% 2026-10-28) | 1 (-41%) | 0: - | 1: profil (D3+D5+D7) | 1,01 / 0,41 | -7,9% / alt | +9,1% / +9,0% | - | geri alım 0 · bildirim yok | 183,65 (-8,4%) · ATR 4,5% · 2x 401,00 | 200,50 | 11,2 | - | 0 | XMESY | 2026/3 |
| 3 | SNGYO | 8 | E | 1 (6,48) | 1 (2,28) | 1 (1986 / 245) | 1 (1314) | 1 (+0,0%) | 1 (0,13) | 1 (+9,6% 2026-11-09) | 1 (-59%) | 0: - | 2: profil (D3+D5+D7), likit | 1,31 / 0,55 | -4,7% / alt | -9,1% / -8,8% | - | geri alım 0 · bildirim yok | 2,11 (-2,0%) · ATR 5,0% · 2x 4,30 | 2,15 | 38,2 | - | 0,44% | XGMYO | 2026/3 |
| 4 | INTEM | 7 | E | 1 (1,22) | 0 (1,10) | 1 (179 / 110) | 1 (78) | 1 (+0,0%) | 1 (0,08) | 1 (+10,0% 2026-10-28) | 1 (-70%) | 0: - | 1: profil (D3+D5+D7) | 1,10 / 0,39 | -10,5% / alt | +11,4% / +6,6% | - | geri alım 0 · bildirim yok | 138,47 (-6,2%) · ATR 5,1% · 2x 295,40 | 147,70 | 7,9 | - | 0 | XTCRT | 2026/3 |
| 5 | YEOTK | 7 | E | 0 (1,18) | 1 (1,99) | 1 (1963 / 1403) | 1 (3310) | 1 (+0,0%) | 1 (0,76) | 1 (+9,9% 2026-11-06) | 1 (-53%) | 0: - | 2: profil (D3+D5+D7), likit | 1,08 / 0,28 | -3,1% / alt | +7,0% / +9,8% | kendisi | geri alım 0 · bildirim yok | 20,85 (-15,8%) · ATR 5,7% · 2x 49,52 | 24,76 | 324,6 | - | 0,01% | XINSA | 2026/3 |
| 6 | THYAO | 7 | E | 1 (1,40) | 1 (1,35) | 1 (44124 / 43078) | 1 (138336) | 1 (+0,0%) | 1 (0,82) | 1 (+9,9% 2026-11-04) | 0 (-9%) | 0: - | 2: profil (D3+D5+D7), likit | 0,63 / 0,30 | -8,5% / alt | +21,7% / +20,6% | - | geri alım 0 · 1 bildirim, 1 ayrıştı; PDF formu: 1 alım / 0 satış bildirimi | 237,36 (-25,2%) · ATR 2,6% · 2x 634,50 | 317,25 | 9944,0 | - | 0,04% | XULAS | 2026/3 |
| 7 | ORGE | 7 | E | 1 (1,45) | 0 (1,09) | 1 (750 / 620) | 1 (245) | 1 (+0,0%) | 1 (-0,06) | 1 (+6,7% 2026-11-10) | 1 (-35%) | 0: - | 2: profil (D3+D5+D7), likit | 0,55 / 0,17 | -3,1% / alt | -4,5% / -3,8% | YEOTK ile aynı alt sektör | geri alım 16 · 13 bildirim, 13 ayrıştı; PDF formu: 13 alım / 0 satış bildirimi | 16,21 (-3,1%) · ATR 3,8% · 2x 33,46 | 16,73 | 109,0 | - | 0 | XINSA | 2026/3 |
| 8 | TCKRC | 7 | E | 1 (3,33) | 1 (1,29) | 1 (873 / -13) | 1 (230) | 1 (+0,0%) | 1 (0,10) | 1 (+6,3% 2026-10-28) | 0 (-29%) | 0: - | 2: profil (D3+D5+D7), likit | 1,30 / 0,33 | -9,2% / alt | +14,3% / +15,6% | - | geri alım 11 · 1 bildirim, 1 ayrıştı; PDF formu: 1 alım / 0 satış bildirimi | 92,86 (-23,6%) · ATR 5,2% · 2x 243,00 | 121,50 | 353,3 | - | 0,09% | XMANA | 2026/3 |
| 9 | ASELS | 7 | E | 1 (1,35) | 1 (1,24) | 1 (15523 / 9737) | 1 (22998) | 1 (+0,0%) | 1 (0,16) | 1 (+5,2% 2026-10-28) | 0 (-23%) | 0: - | 2: profil (D3+D5+D7), likit | 0,56 / 0,30 | -9,6% / alt | +4,6% / +0,7% | - | geri alım 0 · bildirim yok | 307,48 (-8,4%) · ATR 3,8% · 2x 671,50 | 335,75 | 10533,7 | - | 0,01% | XSAVUNMA | 2026/3 |
| 10 | ALTNY | 7 | E | 1 (1,92) | 1 (1,44) | 1 (297 / 126) | 1 (264) | 1 (+0,0%) | 1 (0,47) | 0 (+2,4% 2026-11-10) | 1 (-45%) | 0: - | 1: likit | 0,96 / 0,48 | -9,6% / alt | +10,9% / +4,9% | - | geri alım 0 · bildirim yok | 9,46 (-11,0%) · ATR 4,5% · 2x 21,26 | 10,63 | 107,3 | - | 0,00% | XSAVUNMA | 2026/3 |
| 11 | ASTOR | 7 | E | 1 (1,33) | 1 (1,32) | 1 (4228 / 3014) | 1 (4509) | 1 (+0,0%) | 1 (0,14) | 0 (+1,3% 2026-11-10) | 1 (-55%) | 0: - | 1: likit | 1,18 / 0,23 | -7,9% / alt | +14,0% / +11,1% | - | geri alım 0 · 3 bildirim, ayrıştırılamadı | 139,75 (-13,7%) · ATR 6,2% · 2x 323,80 | 161,90 | 6665,3 | oynak | 0,01% | XMESY | 2026/3 |
| 12 | HTTBT | 7 | E | 1 (1,29) | 1 (1,16) | 1 (124 / 113) | 1 (597) | 1 (+0,0%) | 1 (-0,05) | 0 (+1,1% 2026-11-09) | 1 (-46%) | 0: - | 0: - | 0,50 / 0,28 | -12,8% / alt | -0,5% / -8,3% | - | geri alım 0 · bildirim yok | 25,62 (-2,0%) · ATR 3,6% · 2x 52,28 | 26,14 | 11,2 | - | 0 | XBLSM | 2026/3 |
| 13 | EGEEN | 7 | E | 1 (1,49) | 1 (1,57) | 1 (427 / 263) | 0 (-80) | 1 (+0,0%) | 1 (-0,00) | 1 (+10,0% 2026-11-10) | 1 (-49%) | 1: nakit yakan | 2: profil (D3+D5+D7), likit | 1,11 / 0,30 | -7,9% / alt | +3,0% / +0,3% | - | geri alım 0 · bildirim yok | 3630,90 (-12,8%) · ATR 4,3% · 2x 8330,00 | 4165,00 | 76,7 | - | 0 | XMESY | 2026/3 |
| 14 | PNLSN | 7 | E | 1 (1,31) | 1 (1,32) | 1 (205 / 132) | 0 (-243) | 1 (+0,0%) | 1 (0,07) | 1 (+10,0% 2026-11-09) | 1 (-46%) | 1: nakit yakan | 1: profil (D3+D5+D7) | 0,89 / 0,35 | -9,2% / alt | +7,6% / +3,1% | - | geri alım 0 · bildirim yok | 23,72 (-18,1%) · ATR 4,5% · 2x 57,88 | 28,94 | 14,6 | - | 0 | XMANA | 2026/3 |
| 15 | KBORU | 7 | E | 1 (1,93) | 1 (1,21) | 1 (1036 / 16) | 0 (-518) | 1 (+0,0%) | 1 (0,84) | 1 (+9,9% 2026-11-02) | 1 (-63%) | 1: nakit yakan | 2: profil (D3+D5+D7), likit | 1,59 / 0,45 | -3,3% / alt | +21,8% / +26,6% | - | geri alım 0 · bildirim yok | 7,82 (-23,3%) · ATR 6,6% · 2x 20,40 | 10,20 | 88,4 | - | 0,95% | XKMYA | 2026/3 |

### DOSYA aşaması için ilk 5

- FORTE (FORTE BİLGİ İLETİŞİM TEKNOLOJİLERİ VE SAVUNMA SANAYİ A.Ş.; XBLSM): 8 puan; 3Ç satış 2614 mn TL (önceki yıl 713), faaliyet kârı 658 mn (önceki yıl -44), ana ortaklık 3Ç net kârı 337 mn (önceki yıl 2414); KAP bildirim 1694174, yayın 2026-11-06 18:16:15. Sermaye: son 12 ayda bedelli / tahsisli / ihraç yok.
- FMIZP (FEDERAL MOGUL İZMİT PİSTON VE PİM ÜRETİM TESİSLERİ A.Ş.; XMESY): 8 puan; 3Ç satış 248 mn TL (önceki yıl 180), faaliyet kârı 47 mn (önceki yıl 32), ana ortaklık 3Ç net kârı 53 mn (önceki yıl 29); KAP bildirim 1688302, yayın 2026-10-27 18:12:18. Sermaye: son 12 ayda bedelli / tahsisli / ihraç yok.
- SNGYO (SİNPAŞ GAYRİMENKUL YATIRIM ORTAKLIĞI A.Ş.; XGMYO): 8 puan; 3Ç satış 5511 mn TL (önceki yıl 850), faaliyet kârı 1986 mn (önceki yıl 245), ana ortaklık 3Ç net kârı 1131 mn (önceki yıl -17); KAP bildirim 1694585, yayın 2026-11-09 08:26:52. Sermaye: son 12 ayda bedelli / tahsisli / ihraç yok.
- INTEM (İNTEMA İNŞAAT VE TESİSAT MALZEMELERİ YATIRIM VE PAZARLAMA A.Ş.; XTCRT): 7 puan; 3Ç satış 628 mn TL (önceki yıl 517), faaliyet kârı 179 mn (önceki yıl 110), ana ortaklık 3Ç net kârı 84 mn (önceki yıl 17); KAP bildirim 1688429, yayın 2026-10-27 18:33:07. Sermaye: son 12 ayda bedelli / tahsisli / ihraç yok.
- YEOTK (YEO TEKNOLOJİ ENERJİ VE ENDÜSTRİ A.Ş.; XINSA): 7 puan; 3Ç satış 8729 mn TL (önceki yıl 7414), faaliyet kârı 1963 mn (önceki yıl 1403), ana ortaklık 3Ç net kârı 827 mn (önceki yıl 1055); KAP bildirim 1693502, yayın 2026-11-05 22:51:34. Sermaye: son 12 ayda bedelli / tahsisli / ihraç yok.

## D. MEVCUT POZİSYON VE İZLEME (aynı sütunlar; şarttan kalsa da)

| # | Hisse | Puan | Şart | D1 satış y/y | D2 ivme | D3 faal. kârı Ç / önceki yıl Ç (mn TL) | D4 işletme nakdi YB (mn TL) | D5 seyrelme 12 ay | D6 NB/Öz | D7 tepki (gün) | D8 zirve250'den | E1 bayrak | E1 koruma | E2 β / R² | E3 sepet 20g / ort50 | E4 bilançodan beri hisse-sepet / hisse-XU100 | E5 | E6 | E7 stop (uzaklık) · ATR · 2x | Kapanış | Likidite (mn TL) | Oynak | Tasfiye fonu | Alt sektör | Dönem |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | YEOTK | 7 | E | 0 (1,18) | 1 (1,99) | 1 (1963 / 1403) | 1 (3310) | 1 (+0,0%) | 1 (0,76) | 1 (+9,9% 2026-11-06) | 1 (-53%) | 0: - | 2: profil (D3+D5+D7), likit | 1,08 / 0,28 | -3,1% / alt | +7,0% / +9,8% | kendisi | geri alım 0 · bildirim yok | 20,85 (-15,8%) · ATR 5,7% · 2x 49,52 | 24,76 | 324,6 | - | 0,01% | XINSA | 2026/3 |
| 14 | PNLSN | 7 | E | 1 (1,31) | 1 (1,32) | 1 (205 / 132) | 0 (-243) | 1 (+0,0%) | 1 (0,07) | 1 (+10,0% 2026-11-09) | 1 (-46%) | 1: nakit yakan | 1: profil (D3+D5+D7) | 0,89 / 0,35 | -9,2% / alt | +7,6% / +3,1% | - | geri alım 0 · bildirim yok | 23,72 (-18,1%) · ATR 4,5% · 2x 57,88 | 28,94 | 14,6 | - | 0 | XMANA | 2026/3 |
| 1 | FORTE | 8 | E | 1 (3,67) | 1 (2,37) | 1 (658 / -44) | 1 (268) | 1 (+0,0%) | 1 (0,53) | 1 (+10,0% 2026-11-09) | 1 (-45%) | 0: - | 2: profil (D3+D5+D7), likit | 1,10 / 0,37 | -12,8% / alt | +11,4% / +3,2% | - | geri alım 0 · bildirim yok | 69,83 (-11,3%) · ATR 4,9% · 2x 157,40 | 78,70 | 56,9 | - | 0 | XBLSM | 2026/3 |
| 33 | GWIND | 6 | E | 0 (0,71) | 1 (1,49) | 0 (464 / 707) | 1 (737) | 1 (+0,0%) | 1 (0,15) | 1 (+6,0% 2026-11-04) | 1 (-45%) | 0: - | 1: likit | 0,76 / 0,55 | -6,7% / alt | +0,1% / +4,0% | - | geri alım 0 · bildirim yok | 16,08 (-7,9%) · ATR 3,6% · 2x 34,92 | 17,46 | 30,7 | - | 0 | XELKT | 2026/3 |
| - | EUPWR | 4 | H: S2 tasfiye fonu %1.6 | 0 (0,88) | 0 (1,12) | 0 (-35 / 1156) | 1 (915) | 1 (+0,0%) | 1 (0,22) | 0 (-10,0% 2026-11-10) | 1 (-69%) | 0: - | 1: likit | 1,39 / 0,26 | -7,9% / alt | -18,2% / -20,4% | - | geri alım 0 · bildirim yok | 29,15 (-10,3%) · ATR 6,5% · 2x 65,00 | 32,50 | 741,8 | oynak | 1,58% | XMESY | 2026/3 |
| 57 | VBTYZ | 6 | E | 1 (1,90) | 0 (0,85) | 1 (122 / 2) | 1 (179) | 1 (+0,0%) | 1 (0,52) | 0 (-4,2% 2026-11-10) | 1 (-54%) | 0: - | 0: - | 0,94 / 0,33 | -12,8% / alt | -3,2% / -11,7% | - | geri alım 0 · 2 bildirim, 2 ayrıştı; tablo net satış 255,000 lot (1 bildirim); PDF formu: 0 alım / 1 satış bildirimi | 16,37 (-9,5%) · ATR 5,9% · 2x 36,16 | 18,08 | 24,5 | - | 0 | XBLSM | 2026/3 |
| 332 | SEGMN | 3 | E | 0 (0,99) | 0 (0,96) | 1 (133 / 36) | 0 (-53) | 1 (+0,0%) | 1 (-0,01) | 0 (-3,3% 2026-11-10) | 0 (-77%) | 3: zarar, nakit yakan, zirveden ≥%70 | 1: likit | 1,53 / 0,19 | -7,4% / alt | +14,8% / +12,0% | - | geri alım 0 · bildirim yok | 10,66 (-33,4%) · ATR 10,3% · 2x 32,02 | 16,01 | 64,8 | oynak | 0 | XGIDA | 2026/3 |
| 315 | TKNKA | 3 | E | 0 (0,81) | 1 (1,21) | 0 (169 / 340) | 1 (654) | 0 (+33,0%) | 1 (0,47) | 0 (-4,3% 2026-10-28) | 0 (-83%) | 2: ihraç, zirveden ≥%70 | 1: likit | - / - | - / - | - / - | - | geri alım 10 · bildirim yok | 22,01 (-35,3%) · ATR 14,0% · 2x 68,00 | 34,00 | 288,4 | oynak | 0 | nan | 2026/3 |
| 327 | GIPTA | 3 | E | 0 (0,32) | 1 (3,49) | 0 (33 / 404) | 0 (-501) | 1 (+0,0%) | 1 (-0,40) | 0 (+0,4% 2026-11-02) | 0 (-79%) | 3: zarar, nakit yakan, zirveden ≥%70 | 1: likit | 1,47 / 0,28 | -10,0% / alt | +14,6% / +11,7% | - | geri alım 13 · bildirim yok | 18,53 (-13,4%) · ATR 8,2% · 2x 42,80 | 21,40 | 70,4 | oynak | 0 | XKAGT | 2026/3 |
| 331 | SVGYO | 3 | E | 0 (0,77) | 1 (1,28) | 1 (8 / 4) | 0 (-304) | 0 (+37,5%) | 1 (-0,12) | 0 (-2,7% 2026-10-28) | 0 (-88%) | 3: nakit yakan, ihraç, zirveden ≥%70 | 1: likit | - / - | - / - | - / - | - | geri alım 11 · bildirim yok | 1,59 (-42,9%) · ATR 15,2% · 2x 5,56 | 2,78 | 107,5 | oynak | 0 | nan | 2026/3 |
| 367 | KARCL | 2 | E | 0 (1,02) | 0 (1,13) | 0 (738 / 739) | 0 (-372) | 0 (+18,2%) | 1 (0,81) | 1 (+10,0% 2026-11-10) | 0 (-83%) | 3: nakit yakan, ihraç, zirveden ≥%70 | 1: likit | - / - | - / - | - / - | - | geri alım 1 · bildirim yok | 23,62 (-41,7%) · ATR 18,0% · 2x 81,00 | 40,50 | 692,7 | oynak | 0 | nan | 2026/3 |
| 208 | EKGYO | 4 | E | 0 (0,94) | 0 (0,62) | 1 (7500 / 5810) | 0 (-7885) | 1 (+0,0%) | 1 (0,33) | 0 (+3,7% 2026-11-09) | 1 (-40%) | 1: nakit yakan | 1: likit | 0,98 / 0,33 | -4,7% / alt | -8,5% / -8,2% | - | geri alım 1 · bildirim yok | 15,04 (-2,0%) · ATR 3,8% · 2x 30,70 | 15,35 | 1369,8 | - | 0,05% | XGMYO | 2026/3 |
| 76 | EFOR | 6 | E | 0 (0,98) | 1 (1,31) | 1 (144 / 97) | 0 (-2260) | 1 (+0,0%) | 1 (0,48) | 1 (+9,9% 2026-11-02) | 1 (-64%) | 2: zarar, nakit yakan | 2: profil (D3+D5+D7), likit | 0,10 / 0,00 | -7,4% / alt | +0,4% / +0,7% | - | geri alım 3 · 14 bildirim, 14 ayrıştı; PDF formu: 13 alım / 1 satış bildirimi | 8,92 (-22,5%) · ATR 7,3% · 2x 23,02 | 11,51 | 590,1 | oynak | 0,03% | XGIDA | 2026/3 |
| - | EKSUN | 5 | H: S1 likidite; S2 tasfiye fonu %4.2 | 0 (0,88) | 0 (0,97) | 1 (48 / -3) | 1 (159) | 1 (+0,0%) | 1 (0,78) | 0 (-1,0% 2026-11-10) | 1 (-53%) | 1: zarar | 0: - | 1,03 / 0,38 | -7,4% / alt | +7,0% / +4,4% | - | geri alım 0 · 19 bildirim, 19 ayrıştı; PDF formu: 19 alım / 0 satış bildirimi | 3,24 (-14,0%) · ATR 4,2% · 2x 7,54 | 3,77 | 6,8 | - | 4,22% | XGIDA | 2026/3 |

## E. HARİÇ TUTULANLAR (neden başına; bir hisse birden çok nedende sayılabilir)

- Toplam hariç: 191 / 586.
- S4 geçerli fiyat (karar günü barı yok ya da son 20 günde < 15 geçerli bar): 16
- S1 likidite alt %20: 117
- S2 Uzak listesi: 12
- S2 tasfiye fonu payı > %1: 24
- S3 finans (banka / sigorta / aracı kurum / yatırım ortaklığı; ayrı sayılır): 47
- S3 satış verisi yok (son çeyrek ya da önceki yıl aynı çeyrek): 33
- Tasfiye fonu bayrağı (%0-1, şartı etkilemez): 113 hisse: A1CAP %0.565, A1YEN %0.017, AEFES %0.021, AGHOL %0.010, AKBNK %0.075, AKCNS %0.002, AKFIS %0.006, AKSEN %0.014, ALARK %0.073, ALBRK %0.029, ALTNY %0.000, ARCLK %0.030, ARDYZ %0.673, ARZUM %0.000, ASELS %0.006, ASTOR %0.013, AYDEM %0.262, BARMA %0.393, BERA %0.000, BIGTK %0.000, BIMAS %0.010, BIOEN %0.170, BORSK %0.010, BRSAN %0.002, CCOLA %0.002, CIMSA %0.023, CWENE %0.097, DAPGM %0.596, DARDL %0.354, DOAS %0.009, DOHOL %0.031, EBEBK %0.019, ECILC %0.000, EFOR %0.028, EKGYO %0.053, ENJSA %0.023, ENKAI %0.006, EREGL %0.020, ESCAR %0.360, EUREN %0.000, FRIGO %0.000, FROTO %0.012, GARAN %0.009, GESAN %0.391, GLRMK %0.014, GLRYH %0.084, GRSEL %0.006, GUBRF %0.083, HALKB %0.006, HATSN %0.090, HEDEF %0.138, HEKTS %0.063, HRKET %0.018, IMASM %0.000, INDES %0.017, INFO %0.072, ISCTR %0.027, ISGYO %0.000, ISMEN %0.023, IZENR %0.044, KARSN %0.000, KAYSE %0.000, KBORU %0.952, KCHOL %0.011, KGYO %0.380, KOCMT %0.236, KONTR %0.001, KORDS %0.002, KRDMD %0.101, KTLEV %0.028, LIDER %0.184, MAVI %0.028, MEGMT %0.003, MERIT %0.149, MGROS %0.053, MPARK %0.002, NTHOL %0.087, ODAS %0.001, ONCSM %0.314, OYAKC %0.023, PETKM %0.123, PGSUS %0.115, POLHO %0.000, PRDGS %0.012, PSGYO %0.167, RGYAS %0.005, SAHOL %0.100, SARKY %0.000, SASA %0.035, SISE %0.043, SKBNK %0.010, SNGYO %0.438, SOKM %0.028, TABGD %0.003, TAVHL %0.060, TCELL %0.053, TCKRC %0.091, THYAO %0.036, TKFEN %0.038, TMPOL %0.971, TOASO %0.032, TRALT %0.018, TRMET %0.012, TSKB %0.069, TTKOM %0.032, TUPRS %0.013, ULKER %0.132, VAKBN %0.009, VAKFN %0.000, VESTL %0.116, YATAS %0.848, YEOTK %0.006, YKBNK %0.083.
- Tasfiye fonu > %1 (HARİÇ): ALKLC %9.7 (KHA,TLY, 2026-09), ANELE %15.3 (DOH,TLY, 2026-07), BIGCH %1.1 (FNT, 2026-07), BIGEN %5.5 (KHA,TLY, 2026-09), DAGI %1.1 (PAO,PO9, 2026-07), DSTKF %4.7 (DOH,HEH,TLY, 2026-07), DUNYH %23.2 (BMU, 2026-07), EGEGY %4.5 (BMU, 2026-07), EKSUN %4.2 (KLH,SNY, 2026-07), ELITE %1.3 (KLH,SNY, 2026-07), EUPWR %1.6 (HFI,TLY, 2026-07), IEYHO %15.0 (DFI,HEH, 2026-07), ISKPL %11.3 (DFI,SNY, 2026-07), KONKA %2.3 (BRT,PMP,PYR, 2026-07), LIDFA %1.0 (FNT, 2026-07), MANAS %6.6 (TLY, 2026-07), OZATD %27.5 (DOH,KHA,TLY, 2026-09), PCILT %1.2 (FNT, 2026-07), PEKGY %26.8 (DOH,KHA,TLY, 2026-09), SELEC %2.9 (HFI,KHA,TLY, 2026-09), TEHOL %21.4 (DOH,HEH,TLY, 2026-07), TERA %7.3 (DOH,TLY, 2026-07), TRHOL %16.1 (DOH,KHA,TLY, 2026-09), YUNSA %3.1 (KLH,SNY, 2026-07).
- Uzak listesi: TEHOL, PEKGY, ODINE, ANELE, MANAS, IEYHO, GUNDG, DSTKF, OZATD, TRHOL, SKYLP, HEDEF.

## F. VERİ NOTU (koşunun yazdığı)

- Şartı geçenlerde 'veri yok' (0 puan) sayısı: D1 5, D2 20, D3 0, D4 0, D5 0, D6 18, D7 7, D8 0.
- D7 tepki türü (şartı geçenler): {'yayın': 390, 'yayın (saat yok: ertesi gün)': 5}; geçersiz tepki barı: 7.
- D2 yolu (şartı geçenler): {'aynı rapor (9A-3Ç)/2': 379, nan: 16}.
- Son rapor dönemi (şartı geçenler): {'2026/3': 379, '2026/2': 9, '2026/1': 7}; birim: {'TL': 317, '1.000 TL': 76, '1.000.000 TL': 2}.
- Tasfiye fonu tablosu: {'liste_fon': 130, 'kodu_eslesen': 106, 'G_de_raporlu': 37, 'son_raporu_esik_ve_sonrasi': 31, 'esik_ay': '2026-06', 'G_en_son_ay': '2026-09', 'G_en_gec_bilinme': '2026-10-12 15:06:37'}.
- Sektör sepeti durumu (E3; alt_bist, eş ağırlık, geçerli bar getirileri): 0 / 27 sepet 50 günlük ortalamasının üstünde; 20 gün getirisi en iyi 3: XINSA -3,1%, XKMYA -3,3%, XTAST -3,4%.

## Ö. ÖZ DENETİM (ilk 5; koşudan sonra, bağımsız kısa kodla; ham dosyalar scratchpad/oneri/bist/denetim/)

Birincil kaynak (KAP bildirim sayfası, XBRL satırı `ifrs-full_Revenue` ve `ifrs-full_ProfitLossFromOperatingActivities`, 3 aylık cari ve önceki yıl sütunları) ile csv satırı:

| Hisse | KAP bildirim | 3Ç26 satış (KAP / csv, TL) | 3Ç25 satış (KAP / csv) | 3Ç26 faaliyet kârı (KAP / csv) | 3Ç25 faaliyet kârı (KAP / csv) | Sonuç |
|---|---|---|---|---|---|---|
| FORTE | 1694174 | 2.613.611.544 / 2.613.611.544 | 712.510.667 / 712.510.667 | 657.630.155 / 657.630.155 | -43.538.554 / -43.538.554 | 4/4 tutar |
| FMIZP | 1688302 | 248.018.454 / 248.018.454 | 179.817.242 / 179.817.242 | 47.185.115 / 47.185.115 | 32.173.684 / 32.173.684 | 4/4 tutar |
| SNGYO | 1694585 | 5.510.832.588 / 5.510.832.588 | 850.213.976 / 850.213.976 | 1.986.363.882 / 1.986.363.882 | 245.068.253 / 245.068.253 | 4/4 tutar |
| INTEM | 1688429 | 627.837.248 / 627.837.248 | 516.615.371 / 516.615.371 | 179.447.828 / 179.447.828 | 109.958.528 / 109.958.528 | 4/4 tutar |
| YEOTK | 1693502 | 8.728.643.041 / 8.728.643.041 | 7.413.591.023 / 7.413.591.023 | 1.963.341.871 / 1.963.341.871 | 1.403.256.237 / 1.403.256.237 | 4/4 tutar |

(np.isclose, göreli tolerans 1e-6; 20 / 20 sayı tuttu; ham: scratchpad denetim/kap_ilk5.csv ve kap_*.html.)

- Puanın bağımsız yeniden hesabı (csv ham sütunlarından, koşu kodu kullanılmadan): FORTE 8, FMIZP 8, SNGYO 8, INTEM 7 (D2 1,10 < 1,15), YEOTK 7 (D1 1,18 < 1,20): beşi de csv ile AYNI.
- D7 ve E7 ham fiyattan elle: FORTE 06.11 18:16 yayın -> 09.11 kapanış 88,05 / 80,05 = +%10,0 (H 88,05 > L 86,40, geçerli); YEOTK 05.11 22:51 -> 06.11 +%9,9 (H 25,64 > L 24,80); SNGYO 09.11 08:26 (seans öncesi) -> 09.11 +%9,6. Stop adayları 69,83 / 20,85 / 2,11 ve zirveden düşüş %45,0 / %52,7 / %59,4 csv ile aynı.
- Yol 1 (fon.org.tr KAP XBRL) - yol 2 (yfinance çeyrek tablosu) karşılaştırması, şartı geçen 3Ç raporlulardan rastgele 10 şirket (tohum 20261205): Yahoo'da 3Ç26 sütunu olan 6 şirketin (DCTTR, ADGYO, DERHL, PSDTC, OTKAR, SEGYO) hepsinde 3Ç26 ve 3Ç25 satışı birebir aynı; 4 şirkette (SANFM, AHSGY, MRSHL, SVGYO) Yahoo'da 3Ç26 yok; AHSGY ve SVGYO'da Yahoo 3Ç25 değeri farklı (0,77 ve 0,48 kat: Yahoo nominal, KAP karşılaştırma sütunu TMS 29 düzeltmeli). Yol 2 bu taramada yol 1'den eksik; yol 1 kullanıldı.

## G. VERİ NOTU (kaynak, eksik, vekil)

- Fiyat: yfinance (Yahoo) 586 sembol + XU100, period 2y, indirme 2026-12-05 09:36 UTC, hata 0. 4 Ara barı sembollerin %99,5'inde -> karar günü 2026-12-04. S4'ten kalan 16: ALVES, DUNYH, EUHOL, GUNDG, IDGYO, ISBTR, ORMA, OZATD, PEKGY, PRKAB, RALYH, TERA, TRHOL, TRILC, USAK, YYAPI (tedbir / işlem yasağı / hacimsiz bar).
- Bilanço: fon.org.tr KAP XBRL toplayıcısı (/api/bilancolar asOf 2026-12-04; 625 şirket). Alınamayan 4: DOCO, ISBTR, KRDMA, KRDMB (API'de ayrı kayıt yok; KRDMD grubun raporu). Şartı geçen 395'in 379'unun son raporu 3Ç26; 9'u 2Ç26, 7'si 1Ç26 (farklı mali yıl / geç rapor; D2 bunlarda veri yok). Birim: tutarlar API'de TL'ye çevrilmiş geliyor ('1.000 TL' birimli şirketlerde de satış / sermaye TL ölçeğinde; ADESE örneği); PD = ödenmiş sermaye x kapanış (30.09 sermayesi; sonraki bedelsiz PD'yi düşük gösterebilir, bilgi sütunu).
- Yayın saati: KAP Finansal Rapor listesi (881 bildirim, 01.10-04.12); 390 şirkette bildirim indeksiyle saat bulundu, 5'te saat yok (yayın gününden sonraki ilk işlem günü). Vekil (en yüksek hacimli gün) KULLANILMADI.
- D7 geçersiz tepki barı 7 (H = L kilitli): PINSU +%9,9, SAYAS +%10,0, SMART +%10,0 (tavan, kilitli) ve KUYAS, LIDER, LYDYE, UFUK (taban, kilitli). OK7 gereği tavan kilitlilere D7 verilmedi; SMART bu yüzden 7 puan (D7 verilseydi 8). Kural koşudan önce yazıldı, değiştirilmedi.
- Seyrelme: İş Yatırım sermaye artırımları 583 / 583 şirket; son 12 ayda bedelli / tahsisli / halka arz seyrelmesi > %5 olanlar D5 = 0 (ör. TKNKA +%33, SVGYO +%37,5, KARCL +%18,2).
- Tasfiye fonu payı: SPK 17.09.2026 listesi 130 fon (ikincil kaynak: milligazete 'tam liste' sayfası; SPK bülteni 2026/60 doğrudan okunmadı). 106'sı KAP portföy raporu fon unvanıyla eşleşti (104 tam, 2 önemsiz fark: KSA '(TL)', PYI 'YİRMİİKİNCİ'); 24'ü eşleşmedi (Atlas 7, Hedef 17: ad değişikliği ya da aylık rapordan muaf özel fon olabilir) -> bu fonların pozisyonu SAYILMADI (pay alt sınırdır). G.pkl'de bu kodlardan 37 fon raporlu; son raporu 2026-06 ve sonrası 31 fon (35'inin son raporu 2026-07; yalnız KHA 2026-09). Paylar Temmuz-Eylül pozisyonudur; fonlar 17.09'dan beri tasfiyede, bugünkü lot daha düşük olabilir.
- E2-E4: izleme ekindeki TKNKA, SVGYO, KARCL sektor_BIST.csv'de yok -> sepet yok, '-'. Sepet sayısı 27 alt_bist (>= 3 üyeli).
- E6: KAP geri alım listesi 1.790, pay alım satım listesi 855 bildirim (06.10-04.12). Pay alım satım gövdeleri yalnız ilk 15 + izleme satırlarında okundu. MKK'nın PDF formlarında yalnız yön sayıldı (tutarlar karışık); 'ana ortak / yönetici / %5 üstü yatırımcı' ayrımı yapılmadı. İşaret değil (Ç329: ölçümde eşlerin gerisinde).
- GYO notu (OK9): GYO'lar sıralamada; satış teslim muhasebesiyle sıçrar (SNGYO 3Ç satış 6,5 kat), D1 / D2 tekrar etmeyebilir: DOSYA aşamasına not.
- Hayatta kalma (K7): evren bugünün listesi; ölçüm iddiası olmadığı için sonuç değişmez.

## H. HATA

- H1 (ayrıştırma; koşudan ÖNCE yakalandı): tasfiye fonu ad eşlemesinde ilk kural (difflib oranı >= 0,93) farklı fonları eşledi: Atlas BİRİNCİ / İKİNCİ -> BEŞİNCİ (AP5), Hedef ADA -> BAŞAK (HKM), Hedef GÜNEŞ / EGE / ÇINAR / ZEN / ECE -> NEHİR (NFK), Hedef İDEAL -> MODEL (FNT). Tabloya elle bakınca görüldü; kural yalnız '(TL)' / 'ÖZEL' sözcüğü ya da tek harf farkına daraltıldı (115 -> 106 eşleşme). Ders: Türkçe sıra sözcükleri (BİRİNCİ / BEŞİNCİ) karakter benzerliğinde çok yakın; fon adı eşlemesi sözcük düzeyinde yapılmalı.
- H2 (veri kapsamı / okuma kararı; İLK KOŞUDAN SONRA düzeltildi, SAPMA olarak işaretli): OK10'daki 'rapor ayı >= 2026-08' alt sınırı, G.pkl'in Ağustos-Eylül 2026'da tasfiye fonlarının 37'sinden yalnız 1'ini kapsaması yüzünden S2 tasfiye şartını fiilen boşalttı (ilk koşu: > %1 olan 0 hisse; 211 hissenin 'leke' sayıldığı 16 Kas hatasının tersi). Sınır 2026-06'ya çekildi (tasfiye kararından önceki son çeyrek sonu). Etki: 24 hisse S2'den HARİÇ; ilk 15'ten YUNSA (7 puan, 6. sıra; tasfiye payı %3,1) çıktı, izlemede EUPWR (%1,6) ve EKSUN (%4,2) HARİÇ. Gerekçe veri kapsamıdır (sonuç değil); yine de sonuç görüldükten sonra yapılan bir değişikliktir, ana model denetiminde onaylanmalı.
- H3 (çıktı / hesap; öz denetimde yakalandı): csv `float_format='%.6g'` KAP bildirim indeksini (1694174 -> 1694170) ve TL tutarlarını 6 anlamlı haneye yuvarlıyordu; ilk KAP doğrulaması yanlış bildirimi açtı. `%.10g` + bildirim indeksi tamsayı yapıldı; puanlar etkilenmedi (puan koşu içinde tam sayılarla hesaplanıyordu).
- H4 (kod; koşu başlamadan düştü): pandas 3'te `astype(str)` NaN'ı korudu, KAP kod sütununda `in` hatası; NaN güvenli token kümesiyle düzeltildi. Sonuca etkisi yok.
- H5 (kapsam, bilgi): G.pkl'de tasfiye fonlarının Ağustos 2026 aylık raporları yok, ama KAP listesinde bu kodların '8. Ay' / '9. Ay' raporları var (139 / 137 satır). K25 tablosu Ağustos-Eylül için eksik; S2 payları en geç Temmuz pozisyonu (KHA hariç). Ana modele: G yenilenirse S2 yeniden hesaplanmalı.
- H6 (kapsam, bilgi): 24 tasfiye fonu (Atlas 7, Hedef 17) KAP portföy raporu listesinde adla bulunamadı; pozisyonları sayılmadı.

## I. ÖLÇÜLMÜŞ SİNYAL YOK

Bu puan bir PROFİL benzerliğidir, ölçülmüş bir iz değildir: 'sıkı dosya' profili (K57 / K59) eşlerini güvenilir biçimde geçmedi (İZ DEĞİL). Taban oranlar: 12 ayda ikiye katlanma %4-7, yarıya inme %6-7; 'Oynak' sütunu işaretli hisselerde (60 g oynaklık üst %20; eşik günlük %5,25) %9-16 / %17-21; 3 yılda 10 kat yaklaşık %1-2. İlk 15'te oynak havuzdan 1 hisse var (ASTOR). Piyasa bağlamı: XU100 60 günde -%24,1, evren medyanı -%38,1, 27 sektör sepetinin hiçbiri 50 günlük ortalamasının üstünde değil, rüzgârlı sektör 0. DOSYA (KAP birincil kaynak denetimi) ve RİSK (boyut, olay bazlı çıkış, 2x kuralı) kapıları açılmadan hiçbir satır öneri değildir.

Yasak dosya denetimi: `git status --short` koşu sonunda yalnız yeni dosyaları gösteriyor (BIST_TARAMA_2026-12-05.md, tarama_v2_bist.py; ABD ajanının tarama_v2_abd.py'si); bist_tarama_2026-12-05.csv .gitignore'daki '*.csv' kuralına takılıyor, commit için `git add -f` gerekir (16 Kas csv'si de repoda); IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md ve iş tanımı değişmedi. Kod değiştiyse Colab'da 'çalışma zamanını yeniden başlat'.
