# DİP KURULUMU + SAĞLAM TEMEL, YÖNTEM 2 — ÖN KAYIT (2 Aralık 2026; yalnız AÇIK VERİ <= 2022-12-31; gelir dahil; giriş 2016-2022)

Cemal (2 Ara): "en önemli şey bu; sağlam vücudu olmayan nasıl spor yapsın". SORU: -%80 dip kurulumu, GELİRİ ARTAN + NAKDİ YETEN +
SULANDIRMAYAN şirketlerde eşlerinden iyi getiriyor mu; zayıflardan ayrışıyor mu?

**Kaçıncı yöntem**: bu formasyon + temel sorusunda **2. yöntem**. 1. yöntem Ç304 (DIP_TEMEL_ON_KAYIT.md): yalnız 2022, gelirsiz (varyant B),
SAĞLAM − SAĞLAM eş fark -6,0 [-10,7; -0,7]. Değişiklik gerekçesi (sonuç değil, somut kusur): 1. yöntemde gelir verisi yoktu (T1 hesaplanamadı,
Cemal'in 'sağlam temel'inin bir parçası eksik kaldı) ve SEC özütleri yalnız 2021-2022'yi kapsıyordu (2021'de T3 hesaplanamadı, fiilen tek yıl).

Bu dosya getiri OKUNMADAN yazıldı. Sayım (`say2`) yalnız olay / sınıf / eş sayılarını üretir; r60 okunmaz (FI_OLCUT 'ok' maskesi = ölçülebilirlik).
Kod yolu, r60 matrisi rastgele sayılarla değiştirilerek (`kos2_sahte`) bir kez baştan sona koşuldu; gerçek r60 / fark ne ekrana basıldı ne dosyaya yazıldı.

- Kod: `arastirma_cikti/dip_temel/dip_temel.py` (yeni komutlar `indir`, `say2`, `kos2`, `kos2_sahte`, `sha2`; Ç304 komutları `say`, `kos`, `sha` ve
  DT_ESIK mührü `2226f55b…` DEĞİŞMEDİ), sha256 `de96253e44e4118e727095d27ac12f1f537837f9f32d216d7232078f4913323f`
- Eşik mührü (DT2_ESIK sha256): `afebc12525f26e245272d20123648b42b8dbafb5ca46687d9d68ecac39f6f83b` (kos2, ön kayıtta bu mühür yoksa ya da ön kayıt
  git'te değilse ya da işaret dosyası `dt2_kos` yoksa durur)
- Okunan modüller (değiştirilmez): BOFA_IZI.py sha256 `fdbf98df…87b6`, FON_IZI.py `ce23940d…49afb`, IZ_KARNE.py `3e4602a8…5b8`; veri V_ABD.pkl
  `82871d2c…8d19e` (islenmis-veri); SEC tablosu /root/.kasa/ham/sec_temel/sec_temel.pkl `f9523fce…153f` (repoya girmez)
- Sayım çıktısı: `arastirma_cikti/dip_temel/dt2_sayim.json`

## 1. VERİ İNDİRME (SEC XBRL companyfacts; kişisel bilgi YOK)

- Kaynak: `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` (şirket başına tek istek, bütün etiketler). Seçim ölçümle: 20 rastgele
  şirkette ortalama ~3 MB, ~0,5 sn / istek; companyconcept etiket başına 11 kat istek gerektirirdi.
- İstemci adı genel (`col-yolu-arastirma/1.0`); isteklerde kişisel bilgi yok. www.sec.gov denenmedi.
  4 iş parçacığı, ortak hız sınırı 8 istek / sn; 429 / 403 / 5xx'te üstel bekleme (2-60 sn, 6 deneme); art arda 20 hata -> DUR (olmadı).
- Evren: V_ABD.pkl 1.411 sembol; company_tickers.json (islenmis-veri secfs) ile eşleşen 1.410 sembol (eşleşmeyen 1: HGRAF), 1.406 CIK.
- Sonuç (indir_gunluk.json): 1.404 CIK 200, 2 CIK 404, indirilemeyen 0; 2022 sonuna kadar olgusu olmayan / boş CIK 91 (404 + 2023 sonrası halka
  arz + yalnız IFRS (ifrs-full) raporlayan yabancı şirketler: us-gaap etiketi yok). 730.213 olgu satırı; en erken filed 2009-04-15, **en geç filed
  2022-12-29**; süre 232 sn.
- Etiket kapsaması (en az bir olgusu olan CIK): Revenues 801, RevenueFromContractWithCustomerExcludingAssessedTax 824, …IncludingAssessedTax 215,
  SalesRevenueNet 381, SalesRevenueGoodsNet 254; NetCashProvidedByUsedInOperatingActivities 1.242 (+ContinuingOperations 556);
  CashAndCashEquivalentsAtCarryingValue 1.216, CashCashEquivalentsRestricted… 1.157; CommonStockSharesOutstanding 1.032,
  WeightedAverageNumberOfSharesOutstandingBasic 1.207, dei:EntityCommonStockSharesOutstanding 1.176.
- Ek etiket: WeightedAverageNumberOfSharesOutstandingBasic iş tanımında yoktu; fi_k31_finansal pay önceliğinde 2. sırada olduğu için (T3 'Ç304 ile
  AYNI') indirildi.
- **KASA**: her olgu ayrıştırılırken `filed <= 2022-12-31` süzgecinden geçer (`_dt2_ayristir`); ham JSON diske yazılmaz, sonrası diske yazılmaz.
  Birleştirmede `assert A.filed.max() <= 2022-12-31`. Çıktı /root/.kasa/ham/sec_temel/sec_temel.pkl (cik, tax, etiket, birim, start, end, val, fy,
  fp, form, filed, accn, sembol) + indir_gunluk.json + indir_ilerleme.txt + parca/ (kaldığı yerden sürme).
- Fiyat: `dt_fiyat` (Ç304 ile aynı): V_ABD yüklenir yüklenmez 2022-12-31'de kesilir (assert; okunan en geç fiyat 2022-12-30).

## 2. DİP TANIMI (Ç304 ile AYNEN: BOFA_IZI.DP_ESIK['kurulum'], `dp_kurulum_tum(V, "ABD")`)

D1 C[t] / max(C[t-250..t-1]) - 1 <= -0,80; D2 min(C[t-9..t]) > min(C[t-59..t-10]); D3 C[t] <= 1,50 x min(C[t-59..t-10]); kırık [-0,6667, +2,0];
aynı hissede 60 barda bir olay; giriş = kurulum gününden sonraki ilk bar AÇILIŞI; FI_OLCUT r60 ve eşli fark. Olaylar: giriş 2016-01-01 ..
2022-12-31 ve r60 penceresi 2022-12-30 içinde biten (ölçülebilir). FI_OLCUT paneli 2015-03-01'den (61 bar momentum + 20 bar likidite 2016 başından
önce dolar).

## 3. TEMEL TANIMLARI (SABİT; sonuç görülmeden)

Her bileşen: **filed < kurulum günü** ve kurulum gününden en çok **450 gün** önce yayımlanmış en son bildirimden.

- **T1 GELİR ARTIYOR** (`dt2_t1_dizin`, `dt2_bilesen`): yıllık gelir olguları = gelir etiketleri (öncelik: Revenues,
  RevenueFromContractWithCustomerExcludingAssessedTax, RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueNet, SalesRevenueGoodsNet),
  form 10-K / 10-K/A / 20-F / 40-F, süre 350-380 gün, filed < kurulum günü. Son yıl = bu olgular içinde en geç dönem sonu (end); o end'i taşıyan en geç
  bildirim kurulumdan en çok 450 gün önce olmalı (yoksa 'yok'). Önceki yıl = end'i son yılın end'inden 330-400 gün önce olan olgu. Her yıl için
  öncelik sırasındaki ilk dolu etiket (aynı etiket + dönemde en geç filed değer, yani yeniden düzenlenmiş değer). Şirket başına tek para birimi (USD
  varsa USD, yoksa en sık birim). **T1 = 1**: son > 0 ve önceki var ve son > önceki; **T1 = 0**: son <= 0 YA DA (önceki var ve son <= önceki); öteki
  'yok'. İki yılda farklı etiket kabul; sayısı: 14 olay (2016-2019: 2, 2020-2022: 12).
- **T2 NAKİT YETER**: Ç304 ile AYNI: `FON_IZI.fi_k31_finansal` 'ocf_ceyrek' >= 0 YA DA 'pist' >= 4. Yeni tablo fi_k31'e fs biçiminde verilir
  (`dt2_t23`: adsh = accn, ddate = end, qtrs = round(süre gün / 91,25), anlık olgu qtrs 0, filed). Bir bildirimde
  NetCashProvidedByUsedInOperatingActivities yoksa ...ContinuingOperations onun yerine.
- **T3 SEYRELME YOK**: Ç304 ile AYNI: fi_k31 'pay_yil' <= +0,10 YA DA bölünme (1 + pay_yil bir tamsayıya >= 2, ±%3). Pay girdisi
  CommonStockSharesOutstanding + WeightedAverageNumberOfSharesOutstandingBasic (qtrs 1). **dei:EntityCommonStockSharesOutstanding indirilir ama T3'e
  ALINMAZ** (sayımda, getiri okunmadan bulunan kusur: companyfacts'te bu kapak sayfası kalemi her bildirimde var ve dönem sonundan geç tarihli olduğu
  için fi_k31'in 'en geç ddate' seçiminde bilanço pay sayısını eziyor, iki kaynak karışıyor; Ç304'ün SEC özütlerinde bu kalem neredeyse yoktu.
  Tutarlılık denetiminde T3 uyumu dei dahil %82,4, hariç %92,2; bkz. §5).
- **Sınıf** (Ç304 varyant A kuralı, `dt_sinif(.., "A")`): SAĞLAM = T1, T2, T3 üçü hesaplı ve sağlanıyor; ZAYIF = hesaplananlardan en az biri
  sağlanmıyor; EKSİK = sağlanmayan yok ama en az biri hesaplanamıyor; VERİ YOK = üçü de yok. Eşlerin sınıfı da aynı kesimle (filed < olayın kurulum
  günü). Şirket -> sembol: CIK başına bütün evren sembollerine (ikinci hisse sınıfı dahil) açılır.

## 4. SAYIM (getiri okunmadan; dt2_sayim.json)

Dip olayı (giriş 2016-2022): **508 olay, 226 hisse**; ölçülebilir **437**. Kurulum / giriş barı geçersiz (V <= 0 ya da H <= L): 8 (tanım aynen;
yalnız bilgi).

| hücre | olay | hisse | ölçülebilir | SAĞLAM / ZAYIF / EKSİK / VERİ YOK (bütün) | ölçülebilir SAĞLAM / ZAYIF / EKSİK / VERİ YOK | ölçülebilir hisse S / Z / E / V |
|---|---|---|---|---|---|---|
| 2016-2019 | 145 | 59 | 145 | 11 / 104 / 13 / 17 | **11** / 104 / 13 / 17 | 6 / 44 / 7 / 7 |
| 2020-2022 | 363 | 198 | 292 | 73 / 188 / 67 / 35 | **52** / 157 / 55 / 28 | 38 / 96 / 37 / 18 |
| toplam | 508 | 226 | 437 | 84 / 292 / 80 / 52 | **63** / 261 / 68 / 45 | 43 / 121 / 43 / 21 |

Bileşenler (bütün olaylar; sağlıyor / sağlamıyor / yok): T1 256 / 85 / 167; T2 257 / 182 / 69; T3 231 / 148 / 129.
2016-2019: T1 52 / 43 / 50, T2 48 / 77 / 20, T3 71 / 48 / 26. 2020-2022: T1 204 / 42 / 117, T2 209 / 105 / 49, T3 160 / 100 / 103.

Eş hücreleri (ölçülebilir olaylar): hücre eşi ortancası 2016-2019: 91, 2020-2022: 102,5; SAĞLAM eş ortancası 18 / 25; SAĞLAM olaylarda SAĞLAM eş
ortancası 24 / 28,5 (toplam 27); SAĞLAM eşi < 5 olan SAĞLAM olay: 0 (bütün SAĞLAM olaylar SAĞLAM eşle ölçülür).

**DUR ŞARTI**: SAĞLAM ölçülebilir 63 >= 30 -> ölçüm koşulabilir. **2016-2019 hücresi SAĞLAM n 11 < 30**: o hücre 'örneklem yetersiz'; karar
kuralındaki 'n >= 30 olan hücre ters değil' şartına girmez; birleşik farkın %83'ü (52 / 63) 2020-2022'den gelir (raporda yazılır).

## 5. TUTARLILIK DENETİMİ (2022 olayları: yeni T2 / T3 ile Ç304 satır verisi dt_satir.pkl; yalnız T2 / T3 sütunları okundu)

Ç304'ün 2022 ölçülebilir olayı 191; yeni yöntemde T2 ya da T3'ü hesaplı 168.

- **T2**: ikisi de hesaplı 167, **uyum %98,2**; yalnız Ç304'te hesaplı 6, yalnız yenide 0.
- **T3**: ikisi de hesaplı 116, **uyum %92,2**; yalnız Ç304'te 14, yalnız yenide 16 (yenide bütün yıllar var: Ç304'te 2021 başı bildirimlerin
  bir yıl öncesi yoktu).
- Uyumsuzlukların nedeni (tek tek bakıldı): (a) Ç304 özütlerinde pay sayısı 0 ya da yanlış önceki değer (CCCC pay_yil 73,1; ALOY / IMRX önceki
  pay 0 -> -1,0; UPST -0,999): yeni yöntem burada doğru; (b) halka arz / SPAC birleşmesi ve çok sınıflı şirketler (BFLY, COIN, AFRM): iki kaynak
  farklı pay kalemini seçiyor; (c) yalnız IFRS raporlayan yabancı şirketler (SHOP 40-F, RSKD, DFTX, AMPL): companyfacts'te us-gaap kalemi yok ->
  yenide VERİ YOK. İlk denemede dei kalemi dahil T3 uyumu %82,4 idi (< %90; neden §3'te; düzeltildi).

## 6. ÖLÇÜ VE KARAR (AYNEN)

- **Hücreler**: giriş yılı 2016-2019 ve 2020-2022.
- **ANA**: SAĞLAM dip olaylarının r60'ı − aynı giriş günü, aynı momentum x likidite hücresindeki SAĞLAM eşlerin ortalama r60'ı (SAĞLAM eşi < 5
  ise bütün eşler; sayısı yazılır). YENİ KARAR KURALI: iki hücre birleşik fark, ay kümeli bootstrap %95 (`fi_olcut_hucre`, 2.000, tohum 27) alt uç
  > 0 VE n >= 30 olan hiçbir hücrenin kendi %95 üst ucu < 0 değil -> **'AÇIK VERİDE ADAY'**; hücreler arası z >= 1,96 ise **'DÖNEMSEL'**
  (z = |fark1 − fark2| / sqrt(se1² + se2²), se = (üst − alt) / 3,92); birleşik üst uç < 5 puan -> **TUTMADI**; öteki -> **ÖLÇÜLEMEDİ**.
- **İKİNCİ**: SAĞLAM dip − ZAYIF dip, standart eşli fark (bütün eşlere göre) farkı; iki grup bağımsız ay kümeli bootstrap %95
  (`BOFA_IZI.dp_fark_boot`, 2.000, tohum 27), hücre hücre ve birleşik.
- **BİLGİ**: her sınıf için standart eşli fark (hücre %95 GA), ortanca eşli fark, eşten iyi olanların payı, r60 >= +%50 ve r60 <= -%30 payları;
  T1 / T2 / T3 tek tek (sağlıyor / sağlamıyor / yok: n, ortalama eşli fark, sağlıyor / sağlamıyor için ay kümeli %95); 'sağlam temel tek başına':
  dip olay hücrelerindeki SAĞLAM eşlerin ortalama r60'ı − bütün eşlerin ortalama r60'ı (SAĞLAM eşi >= 5 olan olaylar; hücre hücre ve birleşik,
  ay kümeli %95) — dip olmayan hisselerde temelin kendi etkisi.
- **DUR ŞARTI**: SAĞLAM ölçülebilir dip olayı toplam < 30 ise ölçüm koşulmaz (sayımda 63: koşulur).
- **Öz denetim** (kos2): 5 rastgele ölçülmüş olayın r60'ı ham seriden (birleşik takvim, ayrı kısa kod) ve T1'i ham API yanıtından (bellekte,
  diske yazılmaz, yalnız filed < kurulum ve <= 2022-12-31 olgular; ayrı kısa kod).
- **Sınırlar**: yaşayan evren (V_ABD = bugün işlem görenler; batan dip hisseleri yok: sınıflar yukarı yanlı, ZAYIF daha çok; SAĞLAM − ZAYIF farkı bu
  yüzden küçük görünür); yalnız ABD; 2023+ kapalı; XBRL kapsaması küçük / yabancı (IFRS) şirketlerde eksik (VERİ YOK 45 + EKSİK 68 ölçülebilir
  olay); 2016-2019 SAĞLAM hücresi küçük (11).
- Geçen sonuç ADAY'dır (iz değil); İZ için ileri test (2023+ kasa, aynı kural, aynı eşik) ve kasa kuralı (iki-üç iz birlikte) geçerli.

## 7. KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos2 çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | FI_OLCUT eşi: aynı giriş günü, aynı 60 gün momentum beşliği x likidite üçlüsü (fi_olcut_panel / fi_olcut_olay, dt_olc); ANA'da eşler de SAĞLAM sınıfından (aynı filed < kurulum günü kesimi; SAĞLAM eşi < 5 olan olay 0) -> temelin kendi etkisi dışlanır ve 'sağlam temel tek başına' satırıyla ayrıca ölçülür; 200 rastgele eş portföy fi_olcut_hucre'de bilgi |
| K2 | geleceğe bakma | EVET | dip D1-D3 yalnız t ve öncesi kapanış; SEC bileşenleri filed < kurulum günü (dt2_bilesen searchsorted side=left; T1 basamakları bildirim gününe göre, taze_filed >= t-450); indirmede filed <= 2022-12-31 süzgeci + assert; fiyat assert <= 2022-12-31; çıkış assert <= 2022-12-30; sembol -> CIK eşlemesi bugünkü listeden (bilgi tarihi değil, kimlik eşlemesi) |
| K3 | geçerli bar | EVET | dp_pkl_fiyat H >= L, O > 0, C > 0 süzgeci (Ç173 / Ç304 ile aynı); kurulum / giriş barı V <= 0 ya da H <= L olan 8 olay sayıldı (bilgi, tanım aynen) |
| K4 | tekilleştirme | EVET | dp_kurulum_tum aynı hissede 60 barda tek olay; n bağımsız olay; aynı CIK tek indirme; ortalama yanında ortanca eşli fark ve ortanca r60 |
| K5 | giriş fiyatı | EVET | giriş = kurulum gününden sonraki ilk bar açılışı (dp_kurulum_tum 'giris', fi_olcut_panel Op[d]) |
| K6 | veri birimi | EVET | yalnız ABD, USD, V_ABD tek kip; gelir şirket başına tek birim (USD varsa USD), oran / büyüme birimden bağımsız; pay sayısı bölünme kuralı (k57_f4); dei kapak sayfası pay kalemi kaynak karışması yüzünden T3'ten çıkarıldı (§3, §5) |
| K7 | hayatta kalma | EVET | evren V_ABD = bugün işlem görenler, batanlar yok; raporda 'yukarı yanlı, ZAYIF daha çok' sınırı yazılı (§6) |
| K8 | örneklem ve dönem | EVET | n >= 30 şartı; 2016-2019 SAĞLAM n 11 'örneklem yetersiz' diye yazılır, birleşik farkın %83'ünün 2020-2022'den geldiği raporda yazılır; küçük hücreden bulgu denmez |
| K9 | ön kayıt | EVET | bu dosya getiri okunmadan yazıldı (yalnız sahte r60 ile kod yolu koşusu); DT2_ESIK mührü afebc125… ve kod sha burada; kos2 ön kayıt git'te değilse / mühür tutmazsa / dt2_kos işareti yoksa durur (_dt2_onkayit_dogrula) |
| K10 | ayrıştırma | EVET | companyfacts JSON ayrıştırma _dt2_ayristir (etiket, birim, start, end, val, form, filed, accn); tutarlılık denetimi Ç304'ün ayrı kaynağıyla (SEC FS özütleri) T2 %98,2 / T3 %92,2 uyum, uyumsuzluklar tek tek incelendi (§5); öz denetimde 5 olayın T1'i ham API yanıtından ayrı kodla; haber ayrıştırma yok |
| K11 | yeniden üretim | EVET | öz denetim: 5 rastgele olayın r60'ı ham seriden ve T1'i ham API'den; satır verisi /root/.kasa/ham/dip_temel/dt2_satir.pkl ana modelin bağımsız yeniden üretimi için |
| K12 | ifade | EVET | geçen sonuç 'AÇIK VERİDE ADAY' (iz değil); 2. yöntem olduğu yazılır; 2016-2019 hücresi küçük diye sınırlı okunur; sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | yasak defter dosyalarına dokunulmaz; commit / push ana modelde; çakışma kapısı dosya sonunda (_cakisma_kontrol_dt); SEC isteğinde kişisel bilgi yok (genel istemci adı); ham veri repoya girmez |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; açık veride araştırma ölçümü |
