# İZ ARAMA DEVRİ 1 — T0b ORTAK VERİ RAPORU (7 Aralık 2026)

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md`, bölüm 2. Kod: `arastirma_cikti/iz_ara/iz_ara_veri.py` (önek `iv_`, çakışma kapısı var; komutlar `sec`, `eylem`, `saglama`, `kapsam`). Ham veri ve çıktılar repoda değil, `IA_SCR/veri/` altında (`IA_SCR = <scratchpad>/iz_ara`).

**Sağlama: 8 / 8 bilinen cevap TUTTU. İki dosya T1 - T3 için kullanılabilir.**

## 1. DOSYALAR (IA_SCR/veri/)

| dosya | içerik |
|---|---|
| `sec_bildirim.parquet` | 898.912 satır (sembol başına; tekil accession 885.719) |
| `eylem.parquet` | 62.043 satır (2.322 sembolde en az bir eylem) |
| `sec_ham/*.gz` | SEC submissions ham JSON önbelleği (3.749 ana + ek dosyalar; 5.662 istek) |
| `eylem_ham/<sembol>.csv` | Yahoo önbelleği (sembol başına; eylemsiz sembol de `#bos` satırıyla yazılı) |
| `sec_meta.json`, `eylem_meta.json` | eşleme, indirme hataları, CIK başına ilk bildirim, uyumsuz semboller |
| `saglama.json`, `kapsam.json` | bu rapordaki sayıların kaynağı |
| `sec_indir.log`, `eylem_indir.log`, `saglama.log` | indirme günlükleri |

İndirme kesilirse aynı komut yeniden koşulur: ham dosyası olan CIK / sembol atlanır (bu koşuda doğrulandı: ikinci `sec` koşusu 0 yeni istekle bitti).

## 2. ŞEMA

### sec_bildirim.parquet
| sütun | tip | anlam |
|---|---|---|
| sembol | str | panel sembolü (fiyat_2013.pkl anahtarı) |
| cik | int64 | SEC CIK (company_tickers.json'dan) |
| form | str | iş tanımındaki 23 formdan biri (SC 13D, SC 13D/A, SCHEDULE 13D, SCHEDULE 13D/A, SC 13G, SC 13G/A, SCHEDULE 13G, SCHEDULE 13G/A, NT 10-K, NT 10-Q, 8-K, 8-K/A, 424B5, S-3, S-3ASR, SC TO-I, SC TO-T, 10-K, 10-Q, 25, 25-NSE, 15-12B, S-1) |
| filingDate | datetime64 (saatsiz) | SEC dosyalama günü; >= 2012-01-01 |
| kabul_ny | datetime64[America/New_York] | acceptanceDateTime (kaynakta UTC, 'Z') New York saatine çevrilmiş; boş değer 0 |
| items | str | 8-K madde listesi, virgülle ("2.02,9.01"); öteki formlarda boş dize |
| accession | str | SEC erişim numarası |
| karar_gunu | datetime64 (saatsiz) | iş tanımındaki KARAR GÜNÜ kuralı uygulanmış t |
| karar_dosyadan_once | bool | bilgi bayrağı: karar_gunu < filingDate (358 satır; aşağıda) |

UTC doğrulaması: AAPL bilanço 8-K'ları yazın 20:30Z, kışın 21:30Z kabul ediliyor = her ikisinde New York 16:30. Kaynak saat gerçekten UTC; çeviri doğru.

**KARAR GÜNÜ kuralının uygulanışı** (`iv_karar_gunu`): kabul_ny saati < 16:00 VE o takvim günü işlem günüyse t = o gün; değilse t = o günden SONRAKİ ilk işlem günü. 16:00:00 tam "önce" sayılmaz. İşlem günü takvimi = fiyat panelinde en az 500 sembolün geçerli barı (Volume > 0, High > Low) olan günler: 3.436 gün, 2013-01-02 .. 2026-08-31; hafta içi 128 gün dışarıda (NYSE tatilleri, yılda ortalama 9,3; eşik altında atılan gün 0). Birim sınaması 6 / 6 tuttu (16:30 -> ertesi gün; 15:59 -> aynı gün; Cuma 16:00 -> Pazartesi; Cumartesi -> Pazartesi; Noel 09:00 -> 26 Ara; 3 Tem 23:00 -> 5 Tem).
- karar_gunu NaT: 61.526 satır = 2012 bildirimleri (takvim 2013-01-02'de başlıyor; 40.743), 2026-08-31 sonrası (20.781) ve 2012 sonu kabul edilip 2013'e tarihlenen 2 satır. 2012 satırları yalnız "önceki 180 / 365 günde aynı tür yok" geriye bakışı içindir; bu bakışta filingDate ya da kabul_ny kullanılır.
- Tüketiciye: giriş = takvimde karar_gunu'ndan sonraki ilk işlem günü açılışı (cetvel `iz_ara_cetvel.py` bunu yapar). Sembolün o gün geçerli barı yoksa cetvel kuralı uygulanır (olay atılır, sayılır).
- karar_dosyadan_once (358 satır; kural DEĞİŞMEDİ, yalnız işaret): kabul 17:30 sonrası ya da federal tatil öncesi; SEC ertesi iş gününe tarihlemiş ama NYSE arada açık (Veterans Day 11 Kasım, Columbus Day, 24 Aralık federal kapanışları, 18 Haziran 2021). Bu bildirimler kabul anında yayımlanır; t kabul saatine göredir.
- Kabulü dosyalama gününden 4+ gün SONRA olan 77 bildirim var (en uzun 633 gün; geç kabul / tarih hakkı tanınmış dosyalar): t kabul saatine göre, yani temkinli tarafta.

### eylem.parquet
| sütun | tip | anlam |
|---|---|---|
| sembol | str | panel sembolü |
| tarih | datetime64 (saatsiz, New York günü) | Yahoo olay günü: temettüde hak düşüm (ex) günü, bölünmede geçerlilik günü |
| temettu | float64 | pay başı nakit temettü; 0 = o gün temettü yok |
| bolunme_orani | float64 | yeni pay / eski pay (4:1 -> 4,0; 1:10 ters -> 0,1); 0 = o gün bölünme yok |

Her satırda en az biri sıfırdan farklı; (sembol, tarih) tekil (yineleme 0); aynı gün hem temettü hem bölünme 53 satır. Aralık 2013-01-02 .. 2026-08-31.
- **Temettü tutarı Yahoo'nun bölünmeye göre DÜZELTİLMİŞ tutarıdır** (AAPL 2013-02-07: 0,0946 = 2,65 / 28). Panel Close da bölünme düzeltmeli olduğu için temettü / Close oranı tutarlıdır; ardışık ödemeler aynı birimdedir (E4 kesinti oranı için uygun). Çok ters bölünme yapmış hissede tutar dev görünür (WHLR 3,2 x 10^12): hata değil, birim.
- Yahoo'nun bugünkü geçmişi panel geçmişiyle aynı menkul değilse (ilk bar 7 günden çok ya da bar sayısı 5'ten çok farklı) o sembolün eylemleri ATILDI: 1 sembol, **ARI** (Yahoo bugün 2026-07-17'den başlayan 32 barlık başka bir seri veriyor; panelde 3.436 bar). T1, ARI'yi evrenden çıkarmalı (eylemi yok sanılmasın). Liste `eylem_meta.json` -> `uyumsuz`.
- 2 eylem günü sembolün panel barlarında yok (INRE 2025-12-31 ve 2026-06-30): tüketici sonraki geçerli bara eşler ya da atar.

## 3. KAPSAM

SEC eşleme: panelin 3.749 sembolünün **3.749'u** CIK'e eşlendi (biçim farkı 0, eşleşmeyen 0); 3.749 ayrı CIK (aynı CIK'i paylaşan sembol yok). 3.749 CIK'in hepsi indirildi, eksik ek dosya 0, indirme hatası 0.

Geçmiş: SEC'teki ilk bildirimi 2013-01-31 ya da öncesi olan CIK **2.289**; 2013 sonuna kadar **2.380** (panelde ilk barı 2013-01-02 olan sembol 1.973).

Form başına satır (tekil accession):

| form | satır | form | satır |
|---|---|---|---|
| 8-K | 467.906 | NT 10-Q | 5.329 |
| 10-Q | 123.104 | SC 13D | 5.244 |
| SC 13G/A | 100.460 | S-3ASR | 5.119 |
| 10-K | 40.190 | S-1 | 4.638 |
| SC 13G | 35.147 | SCHEDULE 13D/A | 4.558 |
| SCHEDULE 13G/A | 21.139 | NT 10-K | 3.228 |
| SC 13D/A | 19.367 | 25-NSE | 1.679 |
| 424B5 | 17.959 | SCHEDULE 13D | 1.011 |
| 8-K/A | 11.776 | SC TO-I | 486 |
| SCHEDULE 13G | 11.180 | 25 | 331 |
| S-3 | 5.378 | SC TO-T | 308 |
| | | 15-12B | 182 |

8-K madde sayıları (tekil): 2.02 -> 144.640; 3.01 -> 5.695; 4.02 -> 996. Boş items'lı 8-K: 0.

Yıl yıl satır (tekil accession, filingDate yılı): 2012 40.342; 2013 42.081; 2014 44.409; 2015 47.614; 2016 48.743; 2017 51.577; 2018 53.213; 2019 55.427; 2020 62.582; 2021 67.077; 2022 66.562; 2023 69.299; 2024 78.034; 2025 77.600; 2026 81.159 (Aralık başına kadar).

Eylemler, yıl yıl (2026 yalnız 31 Ağustos'a kadar):

| yıl | ileri bölünme (>1) | ileri >= 1,5 | ters bölünme (<1) | temettü satırı | temettü ödeyen sembol |
|---|---|---|---|---|---|
| 2013 | 62 | 38 | 32 | 3.578 | 953 |
| 2014 | 68 | 44 | 36 | 3.928 | 1.017 |
| 2015 | 45 | 32 | 48 | 4.072 | 1.050 |
| 2016 | 34 | 17 | 62 | 4.138 | 1.063 |
| 2017 | 41 | 26 | 50 | 4.245 | 1.093 |
| 2018 | 41 | 21 | 51 | 4.390 | 1.125 |
| 2019 | 24 | 10 | 100 | 4.522 | 1.154 |
| 2020 | 28 | 19 | 75 | 4.091 | 1.142 |
| 2021 | 39 | 27 | 52 | 4.348 | 1.130 |
| 2022 | 35 | 23 | 82 | 4.703 | 1.198 |
| 2023 | 35 | 17 | 168 | 4.877 | 1.243 |
| 2024 | 52 | 34 | 208 | 4.936 | 1.256 |
| 2025 | 42 | 20 | 208 | 4.994 | 1.283 |
| 2026 | 36 | 20 | 213 | 3.307 | 1.274 |

Toplam: ileri bölünme (>1) 582, bunun >= 1,5 olanı 348; ters bölünme 1.385. "İleri > 1" içinde %5 gibi pay temettüleri de var (oran 1,05); E1 eşiği 1,5 bunları ayırır. Hiç eylemi olmayan sembol 1.426.

## 4. SAĞLAMA (bilinen cevap; `saglama.json`)

| sınama | sonuç |
|---|---|
| AAPL 4:1, 2020-08-31 | TUTTU (4,0) |
| TSLA 5:1, 2020-08-31 | TUTTU (5,0) |
| TSLA 3:1, 2022-08-25 | TUTTU (3,0) |
| NVDA 10:1, 2024-06-10 | TUTTU (10,0) |
| AAPL son 8 çeyrek (2025Ç1 .. 2026Ç4), 8-K items "2.02" | TUTTU: 8 / 8 çeyrekte birer tane (2025-01-30, 05-01, 07-31, 10-30; 2026-01-29, 04-30, 07-30, 11-02); hepsi 16:30 NY kabul, karar günü ertesi gün (2026-11-02 NaT: kesik sonrası) |
| NT 10-K en az 5 şirkette, ham SEC dosyası YENİDEN indirilip bağımsız ayrıştırmayla | TUTTU 6 / 6: GAIA 2014-03-18, EAF 2016-02-29, MNTR 2021-04-01, FSI 2026-03-31, TCRI 2020-03-31, MAT 2024-02-29 (form, gün, kabul saati aynı) |
| K10: rastgele 6 satır (BLK 13G/A, PLPC 10-K, ACGL 8-K, FENC 8-K, IVZ 13G/A, BCC 10-Q) ham kaynaktan yeniden; form, items, kabul saati | TUTTU 6 / 6 |
| Karar günü birim sınaması (elle hesaplanmış 6 örnek) | TUTTU 6 / 6 |
| Bilgi: Yahoo temettü günleri panelin Adj Close / Close oranında basamak yapıyor mu (200 rastgele sembol) | 6.922 / 6.922 (aynı kaynak olduğu için hizalama sağlaması, bağımsız kanıt değil) |
| K11 bağımsız sayım: ham önbellekten ayrı kodla NT 10-K / 424B5 / SC TO-I tekil sayısı | 3.228 / 17.959 / 486: parquet ile aynı |

## 5. KAYNAK

- SEC: `https://data.sec.gov/submissions/` çalıştı (istemci adı `col-yolu-arastirma/1.0`; 6 istek / sn tavanı; 5.662 istek, 429 / 403 / 5xx 0). `www.sec.gov` kullanılmadı.
- Eylemler: **Yahoo (yfinance 1.8.0) çalıştı**; 3.749 sembolün hepsi indi, hata 0 (oturum başında bir kez "crumb 429" uyarısı geldi, veri yine indi). Adj Close basamağından türetme ve Tiingo **kullanılmadı** (gerekmedi).

## 6. SINIRLAR

1. Evren yalnız bugün yaşayan 3.749 ABD hissesi (hayatta kalma yanlılığı): batan, devralınan, kottan çıkan şirketlerin bildirimleri yok. Özellikle S2 / S3 / S4 / S5 / E2 (kaçınma hipotezleri) için batanlar dışarıda olduğundan ölçülen etki KÜÇÜLÜR. 25 / 25-NSE / 15-12B satırları yalnız yaşayan şirketlerdedir (ör. bir menkulünü kottan çıkaran).
2. **SEC submissions JSON başvuranı ve konu şirketi ayırmaz.** Bir CIK'in listesinde hem kendi hakkındaki hem kendisinin BAŞKASI hakkında verdiği 13D / 13G bulunur. En çok SC 13G / SCHEDULE 13G satırı olan semboller varlık yöneticileri: STT 3.096, BLK 1.425, IVZ 614, BEN 366, AMP 268, PRU 230, BAC 190. 13D'de BAC 85, SHAK 45. İş tanımındaki S1 (5'ten çok ilk 13D) ve S7 (yılda 20'den çok ilk 13G) ayıklaması bu yüzden gereklidir; ayıklama T2'nindir, bu dosyada yapılmadı.
3. Aynı accession birden çok sembolde olabilir (başvuran ve konu ikisi de panelde; ortak başvurular): 13.193 accession iki sembolde (çoğu 13G/A, 13G, 13D/A; 1.098'i 8-K). Sembol başına satır 898.912, tekil 885.719.
4. Form adları 2024 sonunda değişti: 13D / 13G Aralık 2024'ten beri "SCHEDULE 13D / 13G" (son "SC 13G" 2024-12-17; "SCHEDULE" 2024'te 765, 2025'te 18.904, 2026'da 22.867). İki ad birlikte okunmalı.
5. CIK eşlemesi BUGÜNKÜ company_tickers.json'dandır. Şirket yeniden yapılanmayla CIK değiştirdiyse (holding kurulumu, birleşme) eski CIK'in bildirimleri yok: geçmişi kısa görünen şirketlerde "ilk" olay yanlış "ilk" olabilir. Bu koşuda ölçülmedi.
6. Karar günü 16:00 kuralı erken kapanış günlerini (13:00) ayırmaz: 13:00 - 16:00 arası kabul o gün sayılır (iş tanımının kuralı aynen).
7. Yahoo eylemleri bugünkü Yahoo kaydıdır; geçmişte duyurulup iptal edilen bölünmeler yoktur. Temettü tutarı bölünme düzeltmeli. Yalnız tarih (geçerlilik / hak düşüm) var, duyuru günü yok (iş tanımındaki T1 sınırı).
8. 2026 satırları Aralık başına kadar indi; fiyat 2026-08-31'de bittiği için bu satırların karar_gunu NaT'tır.

## 7. KONTROL LİSTESİ (veri işine uyan maddeler)

| kod | yanıt | kanıt |
|---|---|---|
| K2 | EVET | karar_gunu kabul saatinden (UTC -> NY) hesaplandı; filingDate'ten değil; birim sınaması 6 / 6; geç kabul edilen 77 bildirimde t kabul gününe göre |
| K3 | EVET | takvim yalnız geçerli barlardan (Volume > 0, High > Low) kuruldu |
| K6 | EVET | temettü bölünme düzeltmeli birimde (panel Close ile aynı); bölünme oranı yeni / eski; sağlama 4 bilinen bölünme |
| K7 | EVET | yalnız yaşayan hisse; SINIRLAR 1'de yazılı |
| K10 | EVET | ham kaynaktan 12 satır yeniden indirilip doğrulandı (6 NT 10-K + 6 rastgele) |
| K11 | EVET | 3 form sayısı ham önbellekten bağımsız kodla aynı |
| K13 | EVET | yasak dosyalara dokunulmadı; yeni dosyalar yalnız arastirma_cikti/iz_ara/ altında; kodda / dosyalarda e-posta / anahtar yok (tarandı); www.sec.gov ve ücretli kaynak kullanılmadı; commit yok |

## 8. HATA

1. (kendi hatam, düzeltildi) İlk ayrıştırmada `np.datetime64("NaT")` birimsiz yazılmıştı ve karar günü işlevinde gereksiz bir `timedelta64(0)` satırı vardı (NumPy uyarısı; sonuç etkilenmedi). Birimli NaT ile düzeltildi, `-W error::DeprecationWarning` ile yeniden koşuldu.
2. (kendi hatam, düzeltildi) Kapsam sayımındaki düzenli ifade yakalama grubu kullanıyordu (pandas uyarısı; sayı etkilenmedi); yakalamasız gruba çevrildi.
3. (veri) ARI: Yahoo bugün başka bir seri veriyor (2026-07-17'den 32 bar). Tutarlılık kapısı eklendi; ARI eylemleri atıldı ve `uyumsuz` listesinde. Kapı olmadan ARI "13 yıl eylemsiz" görünecekti.
4. (veri, bilgi) INRE'nin 2 eylem günü panelde bar olarak yok.
5. (veri, bilgi) 358 bildirimde karar günü dosyalama gününden önce (federal tatil / 17:30 sonrası tarihleme); kural değiştirilmedi, `karar_dosyadan_once` bayrağıyla işaretlendi.
