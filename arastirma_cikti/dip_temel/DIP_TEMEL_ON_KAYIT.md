# DİP KURULUMU + SAĞLAM TEMEL — ÖN KAYIT (2 Aralık 2026; yalnız AÇIK VERİ <= 2022-12-31)

Cemal (2 Ara): "Bir iz temeli kötü olan hisseyi yüzde yüz yükseltmez; bunu beklemek aptallık olur" ve "sağlam vücudu olmayan nasıl spor yapsın".
Ç173'te -%80 dip kurulumu tek başına ölçülmüştü (ABD 2016-22 n 508 eşli fark -2,7). SORU: dip kurulumu YALNIZ temeli sağlam şirketlerde
eşlerinden iyi getiriyor mu; temeli zayıf olanlardan ayrışıyor mu?

Bu dosya getiri OKUNMADAN yazıldı. Sayım (`say`) yalnız olay / sınıf / eş sayılarını üretir; r60 değeri okunmaz (FI_OLCUT 'ok' maskesi = ölçülebilirlik).

- Kod: `arastirma_cikti/dip_temel/dip_temel.py` (komutlar `say`, `kos`, `sha`), sha256 `ba7c27182f6877aad306f02875c0197f2acab3c3b8176854c60875c1802090a1`
- Eşik mührü (DT_ESIK sha256): `2226f55bdb16e7c1a145e1a564a3e173523220bd4ed6c5af6fab450c69ea4ca3` (kos, ön kayıtta bu mühür yoksa ya da ön kayıt git'te değilse durur)
- Okunan modüller (değiştirilmez): BOFA_IZI.py sha256 `fdbf98df…87b6`, FON_IZI.py `ce23940d…49afb`; veri V_ABD.pkl `82871d2c…8d19e` (islenmis-veri), secfs fs_2021q1..fs_2022q4
- Sayım çıktısı: `arastirma_cikti/dip_temel/dt_sayim.json`

## 1. KASA

2023-01-01 ve sonrasına ait hiçbir fiyat ya da sonuç okunmaz. `dt_fiyat`: V_ABD yüklenir yüklenmez her seri `index <= 2022-12-31` ile kesilir,
`assert` okunan en geç tarih <= 2022-12-31 (sayımda: 2022-12-30). FI_OLCUT paneli kesik seriden kurulur, böylece r60 penceresi 2022-12-30'u aşan
olayın r60'ı tanımsızdır (ölçülmez); `dt_olc` ayrıca her ölçülen olayın çıkış günü (d+59) <= 2022-12-30 diye assert eder. SEC: yalnız
fs_2021q*, fs_2022q* özütleri (geçici sembolik klasör) okunur, `assert` filed <= 2022-12-31 (sayımda 2022-12-30). Olay için yalnız
**filed < kurulum günü** bildirimler.

## 2. DİP TANIMI (koddan AYNEN: BOFA_IZI.DP_ESIK['kurulum'], `dp_kurulum_tum(V, "ABD")`)

- D1 derin düşüş: C[t] / max(C[t-250 .. t-1]) - 1 <= -0,80 (tepe penceresinde en az 200 bar, son veri kırığından sonra)
- D2 dip tutuyor: min(C[t-9 .. t]) > min(C[t-59 .. t-10])
- D3 dipten kaçmamış: C[t] <= 1,50 x min(C[t-59 .. t-10])
- Kırık (ABD): günlük r < -0,6667 ya da > +2,0 seriyi keser
- Olay: aynı hissede ilk kurulum günü; sonraki olay en az 60 bar sonra. Giriş = kurulum gününden sonraki ilk bar AÇILIŞI.
- Fiyat: `BOFA_IZI.dp_pkl_fiyat` (V_ABD eksi evren dışı 7 fon; H >= L, O, C > 0 süzgeci), sonra kasa kesiği. Olay dizisi 2015'ten kurulur
  (Ç173 ile aynı 60 bar ayrımı), ölçüme yalnız giriş 2021-01-01 .. 2022-12-31 girer.

## 3. TEMEL TANIMLARI (hangi fonksiyon / alan)

Hazır tanım arandı: K57 (F4 seyrelme = `FON_IZI.fi_k31_finansal` 'pay_yil' + `K57.k57_f4` bölünme kuralı), K31 (`fi_k31_finansal` 'ocf_ceyrek',
'nakit', 'pist'). Bunlar kullanılır. Bileşen başına: o bileşeni taşıyan, **filed < kurulum günü** ve kurulum gününden en çok 450 gün önce yayımlanmış
EN SON bildirim (`dt_bilesen`).

- **T1 GELİR ARTIYOR**: VERİ YOK. SEC özütlerinde (islenmis-veri secfs) yalnız 6 etiket var (CommonStockSharesOutstanding, Cash…, NetCashProvidedByUsedInOperatingActivities,
  WeightedAverageNumberOfSharesOutstandingBasic, EntityCommonStockSharesOutstanding); gelir etiketi (Revenues vb.) YOK. K57'nin gelir verisi SEC
  XBRL frames indirmesiydi (/tmp/secframes); repoda yok, indirme yasak. Bu yüzden T1 her olayda hesaplanamıyor.
- **T2 NAKİT YETER**: `ocf_ceyrek >= 0` YA DA `pist >= 4` (pist = nakit / (-ocf_ceyrek), çeyrek cinsinden; 4 çeyrek = nakit / yıllık faaliyet
  nakit açığı >= 1,0). Not: ocf_ceyrek = bildirimdeki en geç faaliyet nakit akışı / kapsadığı çeyrek sayısı (10-Q'da yılbaşından beri ortalama,
  10-K'da 4 çeyrek ortalaması) — iş tanımındaki 'son 12 ay' yerine fi_k31 tanımı.
- **T3 SEYRELME YOK**: `pay_yil <= +0,10` YA DA bölünme (1 + pay_yil bir tamsayıya >= 2 ±%3 yakın; K57.k57_f4 kuralı). pay_yil fi_k31'de aynı
  şirketin 300-430 gün önceki pay tarihli bildirimine göre hesaplanır; özütler 2021'de başladığı için 2021 olaylarında pay_yil yoktur.

### Sınıf (iki varyant; ikisi de sonuç görülmeden yazıldı)

- **Varyant A (iş tanımı)**: SAĞLAM = T1 ve T2 ve T3 hesaplı ve sağlanıyor; ZAYIF = hesaplanan en az biri sağlanmıyor; VERİ YOK = üçü de
  hesaplanamıyor; EKSİK = hiçbiri 'sağlanmıyor' değil ama en az biri hesaplanamıyor (ölçüye girmez; iş tanımı bu durumu tanımlamıyordu).
  T1 her olayda yok -> SAĞLAM = 0 -> **DUR ŞARTI**.
- **Varyant B (T1'siz; gelir verisi yok diye)**: SAĞLAM = T2 ve T3 hesaplı ve sağlanıyor; ZAYIF = T2 ya da T3 hesaplı ve sağlanmıyor;
  VERİ YOK = ikisi de yok; EKSİK = biri sağlanıyor, öteki yok.
- **Seçim**: `kos`, işaret dosyası `dt_kos`'un ilk satırı tam `VARYANT=B` ise B, değilse A tanımıyla koşar. Ana model ön kayıt commit'iyle seçer.
  A seçilirse ölçüm koşmaz (DUR) ve rapor 'ölçülemez' yazar.

## 4. SAYIM (getiri okunmadan; dt_sayim.json)

Dip olayı (giriş 2021-2022): **278 olay, 145 hisse**. Ölçülebilir (FI_OLCUT 'ok', r60 penceresi 2022-12-30 içinde): 207. Kurulum / giriş barı
geçersiz (V <= 0 ya da H <= L): 2 olay (tanım Ç173 ile aynı kalır; yalnız bilgi).

| giriş yılı | olay | hisse | ölçülebilir | A: SAĞLAM / ZAYIF / EKSİK / VERİ YOK (ölçülebilir) | B: SAĞLAM / ZAYIF / EKSİK / VERİ YOK (ölçülebilir) |
|---|---|---|---|---|---|
| 2021 | 16 | 13 | 16 | 0 / 2 / 9 / 5 (0 / 2 / 9 / 5) | 0 / 2 / 9 / 5 (0 / 2 / 9 / 5) |
| 2022 | 262 | 143 | 191 | 0 / 112 / 126 / 24 (0 / 80 / 93 / 18) | 86 / 112 / 40 / 24 (**58** / 80 / 35 / 18) |
| toplam | 278 | 145 | 207 | 0 / 114 / 135 / 29 (0 / 82 / 102 / 23) | 86 / 114 / 49 / 29 (**58** / 82 / 44 / 23) |

Bileşenler (bütün olaylar): T1 sağlıyor 0 / sağlamıyor 0 / yok 278; T2 161 / 86 / 31; T3 138 / 51 / 89 (2021'de T3 16 olayın 16'sında yok).

Eş hücreleri (ölçülebilir olaylar): hücre eşi ortancası 2021: 96,5, 2022: 112; B'de SAĞLAM eş ortancası 2021: 0, 2022: 38; SAĞLAM olaylarda
SAĞLAM eş ortancası 41; SAĞLAM eşi < 5 olan SAĞLAM olay: 0.

**Sonuç**: A'da DUR şartı çalışır (SAĞLAM 0 < 30). B'de SAĞLAM ölçülebilir 58 >= 30 (hepsi 2022); 2021 hücresi B'de de boştur (n 0), yani
'iki hücre birleşik' fiilen tek hücre (2022) olur.

## 5. ÖLÇÜ VE KARAR (aynen)

- **ANA**: SAĞLAM dip olaylarının r60'ı − aynı giriş günü, aynı momentum x likidite hücresindeki SAĞLAM eşlerin ortalama r60'ı (eşlerin sınıfı da
  aynı kesimle: filed < olayın kurulum günü; SAĞLAM eşi < 5 olan olay için bütün eşler kullanılır ve sayısı yazılır). Hücreler: giriş yılı 2021 ve
  2022. YENİ KARAR KURALI: iki hücre birleşik fark, ay kümeli bootstrap (fi_olcut_hucre, 2000, tohum 27) %95 alt uç > 0 ve n >= 30 olan hiçbir
  hücrenin %95 üst ucu < 0 değil -> **'AÇIK VERİDE ADAY'**; birleşik üst uç < 5 puan -> **TUTMADI**; öteki -> **ÖLÇÜLEMEDİ**. Hücreler arası
  z >= 1,96 ise 'dönemsel' notu.
- **İKİNCİ**: SAĞLAM dip − ZAYIF dip, standart eşli fark (bütün eşlere göre) farkı; iki grup bağımsız ay kümeli bootstrap %95
  (`BOFA_IZI.dp_fark_boot`, 2000, tohum 27).
- **BİLGİ**: ZAYIF ve SAĞLAM (ve EKSİK, VERİ YOK) standart eşli fark; her sınıf için ortanca eşli fark, r60 > eş ortalaması payı, r60 >= +%50
  payı, r60 <= -%30 payı; T1 / T2 / T3 tek tek (sayı ve ortalama eşli fark).
- **DUR ŞARTI**: SAĞLAM ölçülebilir dip olayı toplam < 30 ise ölçüm KOŞULMAZ; rapora 'ölçülemez; şu veri gerekir' yazılır (T1 için SEC
  gelir etiketleri; 2021 T3 ve daha uzun dönem için SEC özütlerinin 2015-2020 yılları).
- **Sınırlar**: yaşayan evren (2026'da işlem görenler; batan dip hisseleri yok: iki sınıf da yukarı yanlı, ZAYIF daha çok; SAĞLAM − ZAYIF farkı
  bu yüzden küçük görünür); yalnız ABD; yalnız 2021-2022; 2023+ kapalı; B varyantı gelir şartını içermez (Cemal'in 'sağlam temel'inin bir
  parçası eksik).
- Geçen sonuç ADAY'dır (iz değil); İZ için ileri test (2023+ kasa) ve kasa kuralı (iki-üç iz birlikte) geçerli.

## 6. KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | FI_OLCUT eşi: aynı giriş günü, aynı 60 gün momentum beşliği x likidite üçlüsü (fi_olcut_panel / fi_olcut_olay); ANA'da eşler de aynı temel sınıfından (SAĞLAM eş, aynı filed < kurulum günü kesimi) -> temel farkının mekanik üstünlüğü dışlanır; 200 rastgele eş portföy fi_olcut_hucre'de bilgi |
| K2 | geleceğe bakma | EVET | kurulum D1-D3 yalnız t ve öncesi kapanış (dp_kurulum_seri); SEC bileşeni filed < kurulum günü (dt_bilesen, searchsorted side=left), assert filed <= 2022-12-31; fiyat assert <= 2022-12-31; çıkış assert <= 2022-12-30 |
| K3 | geçerli bar | EVET | dp_pkl_fiyat H >= L, O > 0, C > 0 süzgeci (Ç173 ile aynı); kurulum / giriş barı V <= 0 ya da H <= L olan 2 olay sayıldı (bilgi, tanım aynen) |
| K4 | tekilleştirme | EVET | dp_kurulum_tum aynı hissede 60 barda tek olay; n bağımsız olay sayısı; ortalama yanında ortanca eşli fark ve ortanca r60 raporlanır |
| K5 | giriş fiyatı | EVET | giriş = kurulum gününden sonraki ilk bar açılışı (dp_kurulum_tum 'giris', fi_olcut_panel Op[d]); kurulum günü kapanışı değil |
| K6 | veri birimi | EVET | yalnız ABD, USD, V_ABD tek kip (fi_k1_veri düzeltilmiş); kırık kuralı [-0,6667, +2,0] düzeltilmemiş bölünmeyi keser; pay sayısı bölünme kuralı (k57_f4) |
| K7 | hayatta kalma | EVET | evren V_ABD = bugün işlem görenler, batanlar yok; raporda 'yukarı yanlı, ZAYIF daha çok' sınırı yazılı (§5) |
| K8 | örneklem ve dönem | EVET | n >= 30 şartı; 2021 hücresi B'de SAĞLAM n 0 (raporda 'örneklem yetersiz' yazılır); fiilen tek dönem (2022) olduğu raporda açıkça yazılır; küçük hücreden bulgu denmez |
| K9 | ön kayıt | EVET | bu dosya getiri okunmadan yazıldı; DT_ESIK mührü 2226f55b… ve kod sha burada; kos ön kayıt git'te değilse / mühür tutmazsa durur (_dt_onkayit_dogrula) |
| K10 | ayrıştırma | EVET | SEC özütü fi_k31_finansal ile (hazır fonksiyon); öz denetimde 5 olayın T2 / T3'ü ayrı kaynaktan (veri2 k31_fin.pkl, filed <= 2022 süzülmüş) yeniden hesaplanır; haber ayrıştırma yok |
| K11 | yeniden üretim | EVET | öz denetim: 5 rastgele olayın r60'ı ham seriden (birleşik takvim, ayrı kısa kod) ve sınıfı k31_fin.pkl'den; satır verisi /root/.kasa/ham/dip_temel/dt_satir.pkl ana modelin bağımsız yeniden üretimi için |
| K12 | ifade | EVET | geçen sonuç 'AÇIK VERİDE ADAY' (iz değil); B varyantı gelir şartsız 'sağlam' diye sınırlı okunur; sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | yasak defter dosyalarına dokunulmaz; commit / push ana modelde; çakışma kapısı dosya sonunda (_cakisma_kontrol_dt); yeni veri indirilmez; e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; açık veride araştırma ölçümü |
