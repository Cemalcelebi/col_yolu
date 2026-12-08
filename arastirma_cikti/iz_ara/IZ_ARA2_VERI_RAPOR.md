# İZ ARAMA DEVRİ 2 — T0 ORTAK VERİ RAPORU (8 Aralık 2026)

İş tanımı: `IZ_ARA2_IS_TANIMI_2026-12-08.md` bölüm 0 ve 2 (a - f). Bu adımda ölçüm, getiri hesabı, hipotez sınaması YOKTUR; yalnız veri kuruldu ve sağlandı.
Kod: `arastirma_cikti/iz_ara/iz_ara2_veri.py` (I2_SURUM `iz_ara2_veri 1.0`; çakışma kapısı, dosya günlüğü, atomik yazım, parça önbelleğiyle kaldığı yerden sürme). Test: `python -I arastirma_cikti/iz_ara/test_iz_ara2_veri.py` -> 14 / 14 GEÇTİ (kurulu veri şeması ve EK companyfacts dahil).
Ortam: `SCR=/tmp/claude-0/s/332912054668/scratchpad`, `IA_SCR=$SCR/iz_ara`, `KM_SCR=$SCR/oneri_zemin`. Bütün ham veri scratchpad'dedir; repoya yalnız kod, test ve bu rapor girdi.

Komutlar (sırayla): `python arastirma_cikti/iz_ara/iz_ara2_veri.py evren | fiyat | sec | wiki | frames | saglama | kapsam` (ya da `hepsi`). EK (iş tanımında yok, HATA 3 için; `hepsi` koşmaz): `companyfacts`.

## KAPSAM

### (a) islenmis-veri dalı
- `/tmp/iv` worktree (origin/islenmis-veri); `FON_IZI.py vpac` ile `/tmp/veri` ve `/tmp/veri2` açıldı. Kullanılan: `/tmp/iv/secfs/company_tickers.json`, `arastirma_cikti/k55_dallanma/K55_EVREN_DISI.csv` (repoda).
- `evren_disi_ABD.csv` repo kökünde YOK (bu klonda hiçbir dalın geçmişinde de yok: `git log --all -- evren_disi_ABD.csv` boş). `tarama_v2_abd.py` kendi yedeğini kullanır: K55_EVREN_DISI.csv `fon_evren_disi` satırları (aynı 7 emtia / döviz / kripto fonu). Bkz. HATA 4.

### (b) ABD evreni
- `tarama_v2_abd.py evren` DEĞİŞTİRİLMEDEN alt süreçte koşuldu (`T2A_SCR=$SCR/oneri/abd`); çıktı `$SCR/oneri/abd/evren_ham.csv`: 3.859 sembol, yinelenen 0, izleme adı 12 (T2A_IZLEME). Mantık farkı yok (aynı kod).
- İndirme listesi Devir 1 yoluyla aynı: `kucuk_mum_zemin_tara_abd.zta_evren()` (fon listesi = K55 fon_evren_disi + SPY, IWM, QQQ, DIA + AGQ, USO, FXE, FXY): 4 sembol çıktı -> 3.855 sembol denendi.
- evren sha256 `db59451a...` (`veri2/evren_meta.json`).

### (c) Fiyat (Yahoo)
- yfinance 1.8.0, günlük, 2013-01-01 .. 2026-12-09 indirildi (bölünme listesi için kesik sonrası da), `auto_adjust=False`, `actions=True`, 150'lik partiler, tek indirme; eksikler tek tek 3 denemeyle yeniden.
- `$SCR/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl` (539 MB; sha256 `5b7d29c7...`): `{"veri": {sembol: DataFrame(Open, High, Low, Close, Adj Close, Volume)}, "evren", "kesim": "2026-08-31", "veri_bas": "2013-01-01"}` (yalnız bu dört anahtar). `evren` alanı Devir 1'deki gibi `zta_evren` özet sözlüğüdür (evren 3.859, fon_cikan 4, fon_kaynak, fon_sonrasi 3.855) + bilgi alanları (deneme, basarili, basari_payi, yahoo_bitis, kaynak); evren tablosunun kendisi `evren_ham.csv`'dedir. Fiyat 2026-08-31'de kesildi.
- PANEL: 3.753 sembol; deneme 3.855; BAŞARI PAYI 0,9735 (eşik 0,80 geçti). Devir 1 paneli 3.749 -> FARK +4.
- Başarısız 102 sembol: 59'unda Yahoo yalnız 2026-08-31 SONRASI bar veriyor (1 - 65 bar; bkz. SINIRLAR 1), 43'ünde boş yanıt.
- İlk barı Ocak 2013'te olan sembol 1.971.
- İşlem takvimi (en az 1.000 sembolün geçerli barı; geçerli bar = H > L ve V > 0): 3.436 gün, 2013-01-02 .. 2026-08-31; eşiğin altında kalan iş günü 0.
- `veri2/bolunme.parquet` (sembol, tarih, oran; Stock Splits > 0 ve != 1): 2.056 satır, 1.184 sembol; ileri 588, ters 1.468; 2026-08-31 SONRASI 98 satır (bkz. HATA 1; bu satırlar BİLEREK tabloda).

### (d) SEC bildirimleri (bütün formlar)
- Panelin 3.753 sembolü CIK'e eşlendi (company_tickers.json; önce tam ad, yoksa '-' <-> '.'): eşleşmeyen 0, biçim farkıyla eşlenen 0, iki sembolün paylaştığı CIK 0.
- `data.sec.gov/submissions/CIK##########.json` + bütün `filings.files[]` ek dosyaları; istemci adı tam olarak `col-yolu-arastirma/1.0`, en çok 6 istek / sn (sınır 8). İndirme hatası 0, eksik ek dosya 0. Ham: `veri2/sec_ham/` (121 MB, gzip).
- `veri2/sec_tum.parquet` (82,5 MB): 3.161.817 satır (sembol başı); tekil accession 3.144.510 (aynı bildirim panelde birden çok şirketi ilgilendiriyorsa, ör. iki panel şirketi arasındaki Form 4, her sembolde bir satır). 3.753 CIK'in hepsinde satır var. filingDate 2012-01-03 .. 2026-12-08 (form süzülmedi; 308 form türü). 2013 öncesine geçmişi olan CIK 2.289.
- Form sayıları (tekil accession): 4 1.598.071; 8-K 467.475; 10-Q 123.122; 144 104.790; SC 13G/A 100.446; 3 87.979; 424B2 46.557; 10-K 40.193; DEFA14A 36.959; DEF 14A 36.802 (ilk 40 tür `kapsam.json`).
- Hipotezlerin formları (tekil accession / CIK): 10-12B 157 / 156; 10-12B/A 508 / 155; 424B4 2.485 / 1.491; 8-K 467.475 / 3.739; 10-Q 123.122 / 3.740; 10-K 40.193 / 3.665; SC 13D 5.240 / 2.003; SC 13D/A 19.348 / 1.948; SCHEDULE 13D 1.008 / 685; SCHEDULE 13D/A 4.572 / 1.173 (SEC Aralık 2024'ten sonra 'SC 13D' yerine 'SCHEDULE 13D' adını kullanıyor; iş tanımındaki F_H ikisini de içeriyor); 6-K 11.987 / 95; 425 19.515 / 971; S-1 4.645 / 1.840; S-3 5.377 / 1.652. Bütün liste `kapsam.json` `form_satir_secili`, `form_cik_secili`.
- KARAR GÜNÜ (Devir 1 `iv_karar_gunu` kuralı aynen): kabul NY 16:00'dan önce ve işlem günüyse o gün, değilse sonraki ilk işlem günü; takvim dışı NaT. NaT 215.134 satır: kabulü takvim başından (2013-01-02) önce olan 149.729 (2012 kabullü 149.727 + filingDate'i 2012 olan 2011 sonu kabullü 2) ve kabulü 2026-08-31 16:00 NY'den sonra olan 65.405; başka NaT yok. (`kapsam.json` `karar_gunu_nat_kesik_sonrasi` = 64.909 kabul GÜNÜ > 2026-08-31 sayımıdır; fark 496 satır 2026-08-31 akşamı kabul edilenler.) kabul saati boş 0. Kabul tarihi filingDate'ten önce olan (karar günü dosya gününden önce) 915 satır; kabul filingDate'ten 4+ gün sonra 5.248 satır (bilgi; ham veride böyle).
- 10-12B: 156 şirket (156 sembol). İlk 10-12B ile panel ilk barı arası: 0 - 400 gün 138 (bunların 134'ünün ilk barı 2013-03-01 ve sonrası), negatif 13 (şirket 10-12B'den önce zaten işlem görüyordu), 400 günden uzun 5.
- `veri2/sirket.parquet`: 3.753 satır (cik, sembol, ad, sic, sicDescription, entityType, exchanges, tickers, formerNames; son üçü JSON metni). SIC boş 0; SIC 6770 (boş çek) 5; SIC 6000 - 6799 619.

### (e) Wikipedia S&P 500 değişiklikleri
- Bugünkü `List_of_S&P_500_companies` sayfasında "Selected changes" tablosu YOK (taşınmış; bkz. HATA 2). Birincil kaynak: aynı sayfanın tablo taşınmadan önceki son revizyonu (oldid 1368675864, 2026-08-10) -> `veri2/sp500_degisim.csv`, ham `veri2/wiki_sp500.html`. İkincil: tablonun taşındığı `Historical_components_of_the_S&P_500` bugünkü hali -> `veri2/sp500_degisim_tarihsel.csv` (+ `wiki_sp500_tarihsel.html`), yalnız karşılaştırma için.
- sp500_degisim.csv: 407 satır (1976-07-01 .. 2026-08-05); çıkan dolu 384, eklenen dolu 388; 2013 ve sonrası çıkan 285; çıkan sembolü panelde bugünkü adla aynen bulunan 112. Okunamayan tarih 0.
- İki kaynak 2026-08-10'a kadar: birincil 407, tarihsel 406, ortak 398; farklar bölünmüş hücre / sembol yazımı (ör. 2011-10-31 XYL / ITT, 2019-03-19 FOX / FOXA, 2024-02-01 DAY / CDAY, 2024-03-25 CPAY / FLT); ayrıntı `wiki_meta.json`.

### (f) XBRL frames (yalnız T7 ham verisi)
- 10 kavram x 55 dönem (CY2012Q4I .. CY2026Q2I) = 550 istek; 404 yalnız 1 (CashCashEquivalentsRestricted.../CY2013Q3I; SEC'te o dönem frame'i yok); hata 0. Ham `veri2/frames/` (550 dosya, 54 MB).
- `veri2/frames.parquet` (kavram, donem, cik, accn, end, val): 1.917.615 satır (bütün SEC filer'ları; yalnız panel değil).
- Kavram başına satır (panelde CIK payı): LiabilitiesAndStockholdersEquity 351.615 (%43,7); StockholdersEquity 342.214 (%43,5); CashAndCashEquivalentsAtCarryingValue 317.625 (%44,5); Liabilities 293.828 (%42,1); EntityCommonStockSharesOutstanding 258.919 (%43,2); CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents 173.328 (%53,3); StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest 120.703 (%53,5); ShortTermInvestments 30.602 (%56,2); MarketableSecuritiesCurrent 16.564 (%58,8); AvailableForSaleSecuritiesDebtSecuritiesCurrent 12.217 (%64,2). ('panelde CIK payı' = kavramın CIK'lerinden panelde olanların payı.)
- Kavram x dönem satır sayıları: `frames_meta.json` `kapsam_kavram_donem` ve `kapsam.json` `frames_kavram_donem`.
- UYARI: frames satırının `accn`'si değerin İLK bildirildiği dosya değildir; T7'nin '<= 120 gün' süzgeci bu yüzden satırların çoğunu atar. Bkz. HATA 3.

### EK: companyfacts (iş tanımı DIŞI; yalnız HATA 3 için ham veri)
- `data.sec.gov/api/xbrl/companyfacts/CIK##########.json`, panelin 3.753 CIK'i; 3.753 istek, hata 0, 404 0. Ham `veri2/companyfacts/` (gzip, 566 MB).
- `veri2/ek_companyfacts.parquet` (20,7 MB): T7'nin 10 kavramı, her değerin BÜTÜN bildirimleri (cik, kavram, end, val, accn, form, filed, fy, fp, frame): 2.459.166 satır. Kavram başına: StockholdersEquity 545.482; CashAndCashEquivalentsAtCarryingValue 470.378; LiabilitiesAndStockholdersEquity 353.984; CashCashEquivalentsRestricted... 302.280; Liabilities 279.151; ...IncludingNCI 275.234; EntityCommonStockSharesOutstanding 156.396; ShortTermInvestments 38.599; MarketableSecuritiesCurrent 21.720; AvailableForSaleSecuritiesDebtSecuritiesCurrent 15.942 (`ek_companyfacts_meta.json`).
- Sağlama (test_ek_companyfacts): AAPL 2023-09-30 nakdi 29.965 M$ en az iki kez bildirilmiş; ilk bildirim accn 0000320193-23-000106, 10-K, 2023-11-03 (frames'in verdiği accn 0000320193-24-000123, 2024-11-01).
- Kullanılıp kullanılmayacağı ana modelin kararıdır; ön kayıtlı T7 tanımı bu dosyayla değişmez.

### Panel gösterimi (iz_ara_cetvel)
`IA_SCR=$SCR/iz_ara python -I -c "import iz_ara_cetvel as C; P = C.ia_panel_yukle(yenile=True)"` -> fiyat dosyası okundu, türetme 3,4 sn; 3.436 gün x 3.753 sembol; adj_yok 0; geçerli bar 8.805.458; önbellek `$SCR/iz_ara/cetvel/panel.npz`.

## SAĞLAMALAR (`veri2/saglama.json`; 13 / 13 TUTTU)

| # | Sağlama | Sonuç | Değer |
|---|---|---|---|
| 1 | Bölünme AAPL 4:1 2020-08-31 | TUTTU | 4,0 |
| 2 | Bölünme TSLA 3:1 2022-08-25 | TUTTU | 3,0 |
| 3 | Bölünme NVDA 10:1 2024-06-10 | TUTTU | 10,0 |
| 4 | Yahoo başarı payı >= 0,80 | TUTTU | 3.753 / 3.855 = 0,9735; Devir 1 3.749, fark +4 |
| 5 | AAPL Close 2020-08-31 bölünme düzeltmeli | TUTTU | 129,04 |
| 6 | AAPL son 8 çeyrek 8-K items '2.02' | TUTTU | 2025-01-30, 05-01, 07-31, 10-30; 2026-01-29, 04-30, 07-30, 11-02 (hepsi 16:30 NY kabul -> karar ertesi işlem günü; 2026-11-02 kesik sonrası, karar günü NaT) |
| 7 | Spin-off 10-12B + ilk bar (>= 3 / 5) | TUTTU (4 / 5) | GEV 10-12B 2024-02-15, ilk bar 2024-03-27; SOLV 2024-02-20 / 2024-03-26; VLTO 2023-08-03 / 2023-10-04; FTRE 2023-05-15 / 2023-06-16 (ilk GEÇERLİ bar 2023-06-20: 16 Haziran barında H = L); KVUE panelde yok (SINIRLAR 1) |
| 8 | Wikipedia bilinen değişiklik (>= 3 / 4) | TUTTU (4 / 4) | 2020-12-21 TSLA ekl. / AIV çık.; 2024-03-18 SMCI / WHR ve DECK / ZION; 2024-09-23 PLTR / AAL |
| 9 | Karar günü birim örnekleri (6) | TUTTU | 6 / 6 elle hesapla aynı (15:59 -> aynı gün; 16:00 ve 16:30 -> sonraki işlem günü; Cumartesi; Noel; 3 Temmuz 23:00 -> 5 Temmuz) |
| 10 | Takvim: bilinen tatil yok, bilinen işlem günü var | TUTTU | 3.436 gün; tatil içinde 0, eksik açık gün 0 |
| 11 | K10: rastgele 6 satır ham JSON'dan yeniden | TUTTU (6 / 6) | HD 8-K, URI 4, TRGP 10-Q, ICE SC 13G/A, H 424B5, FG 10-12B: form, filingDate, kabul, items, karar günü aynı |
| 12 | frames AAPL CY2023Q3I bilinen değerler | TUTTU | nakit 29.965 M$, toplam borç 290.437 M$, özsermaye 62.146 M$ (end 2023-09-30) |
| 13 | iz_ara_cetvel `ia_panel_yukle` | TUTTU | 3.436 gün x 3.753 sembol, 2013-01-02 .. 2026-08-31, adj_yok 0 |

Bilgi sağlamaları (karar değil):
- Bölünme günü Close sürekliliği (2.056 satır): düzeltilmiş 1.500, ayırt edilemez (oran 1'e yakın ya da fiyat sıçraması aynı yönde) 187, belirsiz 265 (çoğu ters bölünme; Yahoo'nun eski ters bölünmelerde tutarsızlığı bilinir), düzeltilmemiş görünen 2 (FWONA 2016-04-18 oran 1,424, muhtemelen izleme payı yeniden sınıflaması, denetlenmedi; MOJO 2022-07-20 oran 0,5), bar yok 4. Ölçüm ajanları ters bölünme günlerinde `iz_ara_cetvel`'in sıçrama veri kuşkusu kuralına güvenmeli.
- Kesik sonrası bölünme 98 satır (ör. APH 2:1 2026-09-03): Close bu bölünmelerle de düzeltilmiş (APH 2026-08-31 Close 79,275; bölünme gününde süreklilik var). T7'nin 'düzeltilmemiş kapanış = Close x SONRAKİ bütün bölünmelerin çarpımı' formülü bu yüzden kesik sonrası satırlarla birlikte doğrudur.

## SINIRLAR

1. LİSTEDEN SONRADAN ÇIKAN ŞİRKETLER EKSİK (hayatta kalma, uçta): 59 sembolde Yahoo yalnız 2026-08-31 sonrası 1 - 65 bar veriyor (ör. KVUE yalnız 2026-10-30; ROKU 2026-11-06 ve 11-09; AES 2026-12-04; TECH 2026-12-01; NWE 2 bar). Beşinde SEC kaydı denetlendi: KVUE 25-NSE 2026-11-02 + 15-12G 11-12; ROKU 15-12G 2026-11-16; TECH 25-NSE 2026-12-02; NWE 25-NSE 2026-11-13 + 15-12G; AES 2026-12-02 S-8 POS dizisi (genelde birleşme sonrası kayıt kapatma). Yani bunlar 2026-08-31'de işlem gören, sonra devralma / birleşme ile kottan çıkan şirketler; Yahoo geçmişlerini silmiş. Devralma primi alan şirketler panelde YOK: yukarı olaylarda (T5 N2, T6 H1 / H4) sonuç AŞAĞI, kaçınma sınamalarında YUKARI yönde hafif yanlılık. 43 boş yanıtın çoğu muhtemelen aynı türdendir (tek tek denetlenmedi). Devir 1 paneli de Aralık 2026'da Yahoo'dan indirildiği için muhtemelen aynı sınırı taşır (denetlenmedi).
2. EVREN YALNIZ BUGÜN YAŞAYANLAR: evren = bugünkü company_tickers.json + SEC frames'te CY2026Q2 / Q3 geliri olanlar. 2013 - 2026 arasında batan, devralınan, kottan çıkan şirketler yok; uzun ufuklu (250 gün) sonuçlar yukarı yanlı okunur.
3. SEC verisi panel şirketleriyle sınırlıdır; panelde olmayan (batan / çıkan) şirketlerin bildirimleri `sec_tum`'da yok. frames ise bütün filer'ları içerir (T7'nin 'panelde fiyatı olmayan CIK' sayımı frames'ten yapılmalı).
4. sec_tum filingDate >= 2012-01-01: N1'de [F0 - 400, B0] penceresi 2012 öncesine taşarsa o kısımdaki 424B4 görünmez (F0 2012 başındaysa).
5. Karar günü takvim dışında NaT: 2012 kabullü bütün bildirimler (2012-12-31 akşamı kabul edilen dahil; takvim 2013-01-02'de başlar) ve 2026-08-31 sonrası kabuller. Devir 1 kuralı aynen.
6. Çok sınıflı şirketlerde company_tickers.json bir CIK'e birden çok sembol bağlar; eşleme sembolden CIK'e olduğu için sorun yok, ama aynı CIK'in iki panel sembolü olsaydı bildirim iki kez sayılırdı: panelde böyle CIK 0.
7. Yahoo Close bölünme düzeltmeli, temettü düzeltmesiz; Adj Close ikisiyle de düzeltilmiş (auto_adjust=False). Open / High / Low da bölünme düzeltmeli. Ters bölünme günlerinde 265 satırda süreklilik belirsiz (yukarıda).
8. Wikipedia tablosu topluluk kaydıdır, geriye dönük düzeltilir; 'neden' metni her satırda yok ve biçimi tutarsız (N2'nin metin süzgeci buna duyarlı). Birincil kaynak 2026-08-10 revizyonudur; 2026-08-05'ten sonraki değişiklikler bu tabloda yok (ölçüm kesiği zaten 2026-08-31).
9. frames her (şirket, dönem) için TEK değer verir (son bildirilen); aynı dönemin ilk bildirimi ve düzeltmeleri görünmez (HATA 3).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; T0 veri işi)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | T0'da olay / eş / getiri yok; eşler ölçüm ajanlarında `iz_ara_cetvel` ile kurulur. |
| K2 | geleceğe bakma | EVET | `i2_karar_gunu`: kabul NY saati 16:00 kuralı, sonraki işlem günü, takvim dışı NaT; 6 birim örneği TUTTU (sağlama 9); 2026-08-31 16:00 NY sonrası kabul NaT (65.405). Fiyat 2026-08-31'de kesik. Bilinen gelecek bilgisi (ölçüm ajanları için uyarı): Close / Open sonraki bölünmelerle düzeltilmiş (yalnız oran hesabında kullanılır; fiyat düzeyi ve PD için bolunme.parquet çarpanı gerekir); frames accn'si değerin son bildirimi (HATA 3); sirket.parquet SIC / ad bugünkü hal. |
| K3 | geçerli bar | EVET | Takvim ve ilk geçerli bar H > L ve V > 0 ile (`_i2_panel_yukle`); FTRE 2023-06-16 barı H = L olduğu için ilk geçerli bar 06-20 (sağlama 7). |
| K4 | tekilleştirme | EVET | sec_tum sembol başı 3.161.817 satır, tekil accession 3.144.510; form sayıları tekil accession ile yazıldı; aynı (sembol, accession) yinelenen 0. Olay tekilleştirmesi ölçüm ajanlarında. |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş fiyatı ölçüm ajanlarının işi; Open sütunu var (bölünme düzeltmeli). |
| K6 | veri birimi | EVET | Fiyat tek kip (Yahoo bölünme düzeltmeli Close; Adj Close ayrı sütun); bölünme oranı Yahoo Stock Splits (yeni / eski pay); frames USD ve 'shares'; kabul saati UTC -> America/New_York; bölünme günü süreklilik sınaması (düzeltilmemiş görünen 2: FWONA, MOJO). |
| K7 | hayatta kalma | EVET | Evren bugünün listesi; 59 kesik sonrası kottan çıkan + 43 boş yanıt panelde yok; raporda SINIRLAR 1 - 2 ve 'yukarı yanlı' notu. |
| K8 | örneklem ve dönem | UYGULANMAZ | Örneklem / alt dönem ölçüm ajanlarında; T0 kapsam sayılarını verir (fiyat 2013-01-02 .. 2026-08-31; SEC 2012-01-03 ..). |
| K9 | ön kayıt | EVET | İş tanımı (ön kayıt) bu işten önce commit'li; T0 yalnız iş tanımındaki tanımları uyguladı; eşik / tanım değiştirilmedi. EK companyfacts iş tanımı DIŞIDIR, ayrı dosyada ve 'EK' adıyla (`ek_companyfacts.parquet`); ön kayıtlı T7 tanımını değiştirmez. |
| K10 | ayrıştırma | EVET | 6 rastgele sec_tum satırı ham JSON'dan yeniden (sağlama 11); AAPL 8-K 2.02 (sağlama 6); Wikipedia 4 bilinen satır (sağlama 8); frames AAPL 3 değer (sağlama 12); bugünkü / eski Wikipedia tablosu karşılaştırması (398 ortak). |
| K11 | yeniden üretim | EVET | Bütün sayılar `veri2/kapsam.json` ve `saglama.json`'dan; rapor sayıları dosyalardan yeniden okundu (ör. 8-K 467.475 tekil, 468.024 sembol başı); fiyat sha256 `5b7d29c7...`, evren sha256 `db59451a...`. |
| K12 | ifade | EVET | Rapor yalnız kapsam ve sağlama sayısı; 'iz / emare / anlamlı' sözü yok. |
| K13 | süreç | EVET | Çakışma kapısı (`_cakisma_kontrol_i2`, test_cakisma_kapisi); yasak dosyalar değişmedi (`git status` / `git diff --name-only HEAD`: T0'ın değiştirdiği yalnız bu 3 dosya: iz_ara2_veri.py, test_iz_ara2_veri.py, bu rapor); e-posta / anahtar / kişi adı taraması temiz; istemci adı tam `col-yolu-arastirma/1.0`; www.sec.gov kullanılmadı (adres kapısı yalnız `https://data.sec.gov/`, test_adres_kapisi); commit / push yok. Colab notu: kod değiştiyse çalışma zamanı yeniden başlatılır. |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / gerçek para işi değil. |

## HATA

1. VERİ (çözüldü, bilgi): Yahoo `Close`, indirme gününe kadarki BÜTÜN bölünmelerle düzeltilmiş geliyor; kesik (2026-08-31) sonrası bölünmeler de fiyatı etkiliyor. Bölünme tablosu yalnız kesik öncesine süzülseydi T7'nin düzeltilmemiş fiyatı 98 satırda yanlış çıkacaktı (ör. APH 2:1 2026-09-03). Bu yüzden bolunme.parquet kesik sonrasını da içerir (98 satır) ve `fiyat_meta.json` `yahoo_bitis` = 2026-12-09 yazar. Ölçüm ajanı bölünme çarpanını 'd'den sonraki bütün satırlar' diye almalı, kesikte durmamalı.
2. KAYNAK (çözüldü): iş tanımının verdiği sayfada (`List_of_S&P_500_companies`) "Selected changes" tablosu bugün yok; tablo `Historical_components_of_the_S&P_500`'e taşınmış. Birincil kaynak tablonun bulunduğu son revizyon (oldid 1368675864, 2026-08-10) alındı; taşınan maddenin bugünkü hali ikincil dosya olarak yanında (2026-08-10'a kadar 398 ortak satır; farklar `wiki_meta.json`).
3. YÖNTEM / VERİ (ÇÖZÜLMEDİ; ana modelin kararı): frames API her (şirket, takvim dönemi) için değeri SON bildiren dosyanın accn'sini verir. Bilanço kalemi (instant) bir sonraki 10-Q / 10-K'da karşılaştırmalı olarak yeniden bildirildiği için accn çoğu zaman sonraki dosyadır. T7'nin 'accn sec_tum'da 10-Q / 10-K VE kabul - end <= 120 gün' süzgeci bu yüzden ilk bildirimleri sistematik atar. Sayılar (panel + panel dışı bütün frames satırları; `kapsam.json` `frames_accn_sec_tum_10QK`): CashAndCashEquivalentsAtCarryingValue 317.625 satırdan accn'si sec_tum'da 10-Q / 10-K olan 137.718, <= 120 gün 52.409; Liabilities 293.828 / 119.920 / 85.649; LiabilitiesAndStockholdersEquity 351.615 / 149.380 / 106.535; StockholdersEquity 342.214 / 145.077 / 51.998; ...IncludingNCI 120.703 / 63.180 / 11.528; CashCashEquivalentsRestricted... 173.328 / 90.469 / 8.347; EntityCommonStockSharesOutstanding 258.919 / 108.688 / 108.448. (sec_tum yalnız panel şirketlerini içerdiği için panel dışı satırların accn'si zaten eşleşmez.) Yalnız panel CIK'leri, (şirket, end) başına, süzgeçten geçen pay (frames accn ile -> companyfacts İLK 10-Q / 10-K bildirimiyle): nakit (CashAndCashEquivalentsAtCarryingValue) 141.179 satır, 0,371 -> 0,941; Liabilities 123.570, 0,693 -> 0,964; StockholdersEquity 148.902, 0,349 -> 0,933; EntityCommonStockSharesOutstanding 111.825, 0,969 -> 0,988; NAKİT yedeği CashCashEquivalentsRestricted... 92.408, 0,090 -> 0,790; BORÇ yedeğinin özsermayesi ...IncludingNCI 64.586, 0,178 -> 0,888. Yıla göre nakitte frames yolu 2013 0,032, 2014 0,035, 2015 0,031, 2016 0,062, 2017 0,199, 2018 0,361, 2019 - 2025 0,43 - 0,54, 2026 0,906; ilk bildirim yolu her yıl 0,90 - 0,97 (2012 0,84). Özsermayede frames yolu 2013 - 2017 0,58 - 0,62, 2018 - 2025 0,23 - 0,26 (ilk bildirim yolu 0,88 - 0,95). Aynı (şirket, end) için frames accn'si ilk bildirimden farklı: nakit %59,9, borç %29,3, özsermaye %63,1; değer farkı (> %0,5; yeniden düzenleme) nakit %2,6, borç %2,4, özsermaye %4,1. Hesap: `python arastirma_cikti/iz_ara/iz_ara2_veri.py ek_karsilastir` -> `veri2/ek_companyfacts_karsilastirma.json` (yalnız sayım; bütün kavramlar ve yıllar). Örnek: AAPL CY2023Q3I nakdinin accn'si 0000320193-24-000123 (2024-11-01 tarihli 10-K; end'den 398 gün sonra) -> süzgeç bu değeri atar, oysa değer ilk kez 2023-11-03 10-K'sında bildirildi. Etki: T7 olayları seyrekleşir ve yıllara eşit dağılmaz (eski yıllar daha çok atılır); şirket türüne göre de seçici olabilir. ÖNERİ (karar ana modelin; ön kayıtlı T7 tanımı bu raporla değişmez): değer başına İLK 10-Q / 10-K bildirimi (companyfacts `filed` en küçük) kullanılır; ya da tanım 'accn sec_tum'da' yerine 'aynı CIK'in end'den sonraki ilk 10-Q / 10-K'sı' diye yazılır. EK veri hazır: `veri2/ek_companyfacts.parquet` (panel CIK'leri; panelde olmayan CIK sayımı için frames.parquet kullanılmalı). İlk bildirim yolu da bilgi tarihini (filed) taşır; karar günü sec_tum'daki aynı accn'nin kabul saatinden alınmalı (filed gün düzeyindedir).
4. KAYIT (bilgi): CLAUDE.md'de repoda olduğu yazılı `evren_disi_ABD.csv` bu klonda yok (hiçbir dalın geçmişinde de yok). Evren işine etkisi yok: tarama_v2_abd.py ve ZTA aynı 7 fonu K55_EVREN_DISI.csv'den okuyor; COL_YOLU_ABD.py ise dosya yoksa main'den indirmeyi deniyor ve main'de de yok (o kod koşulursa durur). Defter kaydı ana modelin.
5. KOD (çözüldü): (a) pandas 3'te str dtype None'u NaN'a çeviriyor; test_wiki_tablo `is None` yerine `pd.isna` ile düzeltildi. (b) `i2_saglama` panel belleğe alınmadan ilk bar tablosunu okuyordu (spin-off ilk bar boş çıktı); saglama'nın başına `i2_takvim()` eklendi, yeniden koşuldu. (c) yfinance tz önbelleğinde 'database is locked' görüldü (ilk deneme): önbellek `veri2/yf_tz_onbellek/`'e taşındı + yeniden deneme. (d) Yahoo bir kez 'Crumb fetch rate-limited (HTTP 429)' yazdı; indirme sonucu etkilenmedi (başarı payı ve parça kayıtları tam).
