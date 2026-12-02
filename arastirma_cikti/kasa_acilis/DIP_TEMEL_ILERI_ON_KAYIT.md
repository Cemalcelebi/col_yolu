# DİP KURULUMU + SAĞLAM TEMEL — İLERİ TEST, ALT ÖN KAYIT (2 Aralık 2026; giriş 2023-01-01+, r60 penceresi <= 2026-08-31)

Bağlayıcı ana ön kayıt: `arastirma_cikti/kasa/KASA_ACILIS_20261202_ON_KAYIT.md`, paragraf `KASA_HIPOTEZ: DIP_TEMEL_ILERI` (commit 006761f).
Bu dosya getiri OKUNMADAN yazıldı: `say` yalnız olay / sınıf / eş sayılarını üretir (FI_OLCUT 'ok' maskesi = ölçülebilirlik; r60 değeri okunmaz);
tutarlılık denetiminde dt2_satir.pkl'den yalnız olay / sınıf / T / eş sayısı sütunları seçildi.

**SONUÇ (sayımdan): DUR: ÖLÇÜLMEZ.** SAĞLAM ölçülebilir dip olayı iki hücrede toplam **23 < 30** (2023-24: 14, 2025-26: 9). Ana ön kayıttaki
DUR şartı gereği ölçüm koşulmaz; `kos` çalıştırılırsa yalnız 'DUR: ÖLÇÜLMEZ' kararını yazar, getiri hesaplamaz.

- Kaçıncı yöntem: bu sorunun **2. yöntemi** (DIP_TEMEL2) AYNEN; yeni veride ileri test. Yöntem değişikliği yok.
- Tanım: `arastirma_cikti/dip_temel/DIP_TEMEL2_ON_KAYIT.md` §2-§3, §6 AYNEN (dip D1-D3 `BOFA_IZI.dp_kurulum_tum`; T1 gelir artıyor, T2 nakit yeter,
  T3 seyrelme yok; SAĞLAM = üçü hesaplı ve sağlanıyor; ANA = SAĞLAM dip r60 − aynı gün aynı momentum x likidite hücresindeki SAĞLAM eşlerin
  ortalama r60'ı, SAĞLAM eşi < 5 ise bütün eşler). Kod `dip_temel.py`'nin dt2_* / dt_* işlevlerini İÇE AKTARIR.
- `arastirma_cikti/dip_temel/dip_temel.py` sha256 `de96253e44e4118e727095d27ac12f1f537837f9f32d216d7232078f4913323f` (başta doğrulandı; sürücü her
  yüklemede yeniden denetler, farklıysa durur); DT2_ESIK mührü `afebc12525f26e245272d20123648b42b8dbafb5ca46687d9d68ecac39f6f83b` (denetlenir).
- Sürücü: `arastirma_cikti/kasa_acilis/dip_temel_ileri.py` (komutlar `indir`, `say`, `kos_sahte`, `kos_sahte_tam`, `kos`, `sha`); sürücü sha256
  `7268374749b8a34e7b500658c763ae0cf24ee6af014fcbdaa7e40eb81e1f1edb` (ön kayıt anı; dip_temel_ileri.json'a yeniden yazılır).
- **DTI_AYAR mührü** (sha256): `c021f080616fe027be406e4043309ea2cd720207b8b3ebf70757093d92865bc7` (`kos` bu mühür ön kayıtta yoksa, ön kayıt git'te
  değilse ya da commit'ten sonra değişmişse, `dt_kos` işareti yoksa, `dip_temel_ileri.json` zaten varsa durur; başında `IZ_KARNE.ik_kontrol_kapisi`).
- Sayım çıktısı: `arastirma_cikti/kasa_acilis/dti_sayim.json`. Satır verisi (yalnız ölçüm koşulursa): /root/.kasa/ham/kasa_acilis/dti_satir.pkl.

## 1. TEK FARK: DÖNEM VE KESİK

- Giriş günü 2023-01-01 .. ; r60 penceresi (giriş + 59 işlem günü) 2026-08-31'i aşan olay ölçülmez (FI_OLCUT 'kriz' = 2026-08-31; fiyat serisi
  yüklenir yüklenmez 2026-08-31'de kesilir, assert).
- Hücreler (giriş günü): **2023-24** (2023-01-01 .. 2024-12-31) ve **2025-26** (2025-01-01 .. 2026-08-31).
- Süreç içi ayar (dip_temel.py dosyası değişmez): dip_temel modülünün `DT_KASA` sabiti bu süreçte 2026-08-31'e çekilir (dt2_t23 / dt2_panel
  içindeki kasa denetimleri yeni kesikle çalışsın diye); `DT2_YOL['is']` iş klasörüne yönlendirilir. `dt_olc` içindeki sabit '2022-12-30' çıkış
  denetimi yüzünden ölçüm `dti_olc` ile yapılır: dt_olc'nin satır satır aynısı, yalnız çıkış denetimi <= 2026-08-31 (+ bilgi için aynı kuralla
  ZAYIF-eşli fark).

## 2. VERİ

**Fiyat.** DT2'nin fiyat kaynağı koddan okundu: `DT_YOL['v_abd']` = /tmp/veri/V_ABD.pkl (islenmis-veri, sha `82871d2c…d19e`, 1.411 sembol)
+ `BOFA_IZI.dp_pkl_fiyat` süzgeci (evren dışı 7 fon, H >= L, C > 0, O > 0) + 2022-12-31 kesiği. NOT: bu dosya kendisi 2026-10-22'ye kadar fiyat
içeriyor (DT2 yüklerken kesiyordu). İş tanımı gereği tam seri **/root/.kasa/ham/veri3/V_ABD2.pkl** (sha `cd91b999…8786`) kullanıldı: yalnız DT2
evreninin sembolleri, her sembolde V_ABD'nin ilk tarihinden (en erken 2015-06-01) 2026-08-31'e, V_ABD'nin sütunları; kopya
/root/.kasa/ham/kasa_acilis/dti_tam/V_ABD.pkl (sha `f79b7683…26ef`), sonra aynı `dp_pkl_fiyat` süzgeci (1.401 hisse, atlanan 0).

<= 2022 denetimi (V_ABD2 kopyası vs açık kopya V_ABD, 1.401 ortak sembol):
- tarih dizini: 1.401 / 1.401 aynı;
- değerler birebir: 654; **sabit ölçek** (OHLC oranı sembol içinde sabit, sapma <= 1e-5; hacim aynı): 746 — temettü düzeltme tabanı farklı indirme
  gününe göre yeniden ölçeklenmiş; oran tabanlı bütün tanımlar (D1-D3, kırık, r60) bundan etkilenmez, yalnız likidite (Close x Volume) aynı oranda
  ölçeklenir (eş üçlüsü sınırında küçük kaymalar); farklı: 1 (SCCO: OHLC aynı, hacim farklı);
- **V_ABD2'de olmayan 10 DT2 sembolü** (ACHV, ACVA, ATKR, BKH, CBZ, INDV, KVUE, RAMP, ROKU, WEAV) evrene girmez (sınır).
- 2023-01-01 .. 2026-08-31 kısmı da açık kopyayla aynı ölçek ilişkisinde (yalnız FISV'de bir gün fazla, SCCO hacmi farklı; bilgi).

**Temel veri.** data.sec.gov/api/xbrl/companyfacts (şirket başına tek istek), `DT2_ETIKET` aynen, 2022 kesiği OLMADAN; istemci adı yalnız
`col-yolu-arastirma/1.0` (e-posta / kişisel bilgi yok; www.sec.gov kullanılmadı). 1.406 CIK: 1.404 200, 2 404, hata 0; 1.073.596 olgu satırı,
en geç filed 2026-12-02; çıktı /root/.kasa/ham/sec_temel/sec_temel_tam.pkl (sha `1a534bb2…c390`; eski sec_temel.pkl EZİLMEDİ). Kullanımda tablo
filed <= 2026-08-31 ile süzülür (kullanılan en geç filed 2026-08-31); olay başına yalnız **filed < kurulum günü** ve kurulumdan en çok 450 gün önceki
bildirimler (dt2_bilesen, DT2 kuralı aynen). Denetim: yeni tablonun filed <= 2022-12-31 kısmı eski sec_temel.pkl ile **730.213 / 730.213 satır
birebir** (sonradan yapılan düzeltme bildirimleri filed tarihiyle dışarıda kalıyor). SEC ham verisi repoya konmaz.

## 3. SAYIM (getiri okunmadan; dti_sayim.json)

Dip olayı (giriş 2023-01-01 .. 2026-08-31): **246 olay, 114 hisse**; ölçülebilir 227 (19 olay 2026'da r60 penceresi kesiği aştığı için ölçülemez).
Kurulum / giriş barı geçersiz (V <= 0 ya da H <= L): 2 (tanım aynen; bilgi). Kurulumu 2022'de, girişi 2023'te olan olay: 0.

| hücre | olay | hisse | ölçülebilir | SAĞLAM / ZAYIF / EKSİK / VERİ YOK (bütün) | ölçülebilir S / Z / E / V | ölçülebilir hisse S / Z / E / V |
|---|---|---|---|---|---|---|
| 2023-24 | 141 | 77 | 141 | 14 / 102 / 10 / 15 | **14** / 102 / 10 / 15 | 13 / 54 / 9 / 8 |
| 2025-26 | 105 | 59 | 86 | 11 / 79 / 4 / 11 | **9** / 66 / 3 / 8 | 9 / 44 / 3 / 4 |
| toplam | 246 | 114 | 227 | 25 / 181 / 14 / 26 | **23** / 168 / 13 / 23 | 22 / 82 / 12 / 11 |

Bileşenler (bütün olaylar; sağlıyor / sağlamıyor / yok): T1 102 / 86 / 58; T2 84 / 134 / 28; T3 132 / 72 / 42. T1'de iki yılda farklı etiket: 3.

| hücre | ölçülebilir: ay / en kalabalık ay (pay) / eş ortancası / SAĞLAM eş ortancası | SAĞLAM ölçülebilir: hisse / ay / en kalabalık ay (pay) / SAĞLAM eş ortancası |
|---|---|---|
| 2023-24 | 24 / 2023-01 (%8,5) / 121 / 35 | 13 / 10 / 2023-01 (%28,6) / 36,5 |
| 2025-26 | 18 / 2025-04 (%14,0) / 115,5 / 33 | 9 / 8 / 2026-04 (%22,2) / 36 |
| toplam | 42 / 2023-01 (%5,3) / 120 / 34 | 22 / 18 / 2023-01 (%17,4) / 36 |

SAĞLAM eşi < 5 olan SAĞLAM olay: 0. ZAYIF ölçülebilir 168 (82 hisse, 40 ay).

**DUR ŞARTI (ana ön kayıt)**: SAĞLAM ölçülebilir toplam **23 < 30 -> DUR: ÖLÇÜLMEZ**. Neden (sayıyla): 2023-26'da -%80 dip kurulumu seyrek
(246 olay; 2016-22'de 508, bunun 363'ü 2020-22'de); olayların %74'ü ZAYIF (2016-22: %57).

## 4. TUTARLILIK (aynı kod yolu, tam indirme + tam fiyat, giriş <= 2022 olayları vs /root/.kasa/ham/dip_temel/dt2_satir.pkl; getiri okunmadı)

- DT2 ölçülebilir olay 437; tam kod yolunda bulunan **419**; bulunan 419'un **kurulum günü, sınıf, T1, T2, T3: 419 / 419 aynı**; 419'u da
  ölçülebilir.
- Bulunamayan 18: 16'sı V_ABD2'de olmayan sembollerin (ACHV 10, INDV 4, ROKU 2; liste dti_sayim.json) olayları; 2'si BORR (2020-08-21,
  2020-11-16): V_ABD2 ile açık kopya arasında ~1e-7 kayan nokta farkı 2020-08-20'de D3 sınırını (C = 1,5 x dip) çeviriyor; yeni seride olay
  2020-08-28'e kayıyor, 60 bar ayrımı yüzünden 2020-11-16 olayı düşüyor (tanım değil, veri sürümü sınırı).
- Bütün olay sayısı (2016-22): DT2 508, yeni 490 (2016-19: 145 -> 133, 2020-22: 363 -> 357); fark aynı nedenler.
- Yalnız yenide ölçülebilir 71 olay: DT2'de r60 penceresi 2022-12-30'u aştığı için ölçülemeyenler (+ BORR kayması), beklenen.
- Eş sayısı: 419'un 154'ünde es_n, 247'sinde es_saglam aynı; farklar ±1-2 (10 eksik sembol + likidite ölçek kayması eş üçlüsü sınırında).
  Sınıflandırma bundan etkilenmez; ANA ölçüdeki eş kümesi bu düzeyde farklı olabilir (sınır).
- SEC: yeni tablonun <= 2022 kısmı eski tabloyla birebir (730.213 satır).

## 5. KOD YOLU SINAMASI (sahte)

- `kos_sahte`: r60 matrisi rastgele N(0; 0,3) (tohum 99); gerçek koşuyla aynı yol; DUR şartında durur ve 'DUR: ÖLÇÜLMEZ' json + rapor yazar
  (scratchpad `ka/sahte_dti/`).
- `kos_sahte_tam`: aynı sahte r60 ile DUR şartı atlanarak ölçüm, bootstrap, karar, ikinci, bilgi, öz denetim ve rapor yazımı baştan sona
  (scratchpad `ka/sahte_dti_tam/`); yalnız hata / tamamlanma durumu okundu, sahte sayılar okunmadı. Gerçek r60 ne ekrana ne dosyaya düştü.
  Sonuç: bkz. §8.

## 6. KARAR (AYNEN; yalnız DUR kalkmış olsaydı)

- ANA: iki hücre birleşik fark (olay ağırlıklı; ay kümeli bootstrap %95, `fi_olcut_hucre` 2.000, tohum 27) alt uç > 0 VE n >= 30 olan hiçbir
  hücre anlamlı ters değil (hücre %95 üst ucu < 0 olmayacak) -> **'ADAY'** (hücre farkı z >= 1,96 ise 'ADAY (DÖNEMSEL)'); birleşik üst uç < 5 puan
  -> **'TUTMADI'**; öteki -> **'ÖLÇÜLEMEDİ'**.
- İkinci (bilgi): SAĞLAM − ZAYIF farkı (standart eşli fark farkı, `dp_fark_boot` 2.000, tohum 27; hücre ve birleşik); ZAYIF dip − ZAYIF eşler
  (aynı kural, ZAYIF eşi < 5 ise bütün eşler).
- Öz denetim: 5 rastgele ölçülmüş olayın r60'ı ham fiyat kopyasından yükleyicisiz ayrı kodla; ANA hücre ortalamaları satırlardan ayrı kodla.
- Sınırlar: yaşayan evren (DT2 evreni = bugün işlem görenler; batan şirketler yok; mutlak getiriler yukarı yanlı, ZAYIF daha çok); V_ABD2'de
  olmayan 10 sembol; yalnız ABD; XBRL kapsaması küçük / yabancı şirketlerde eksik (VERİ YOK 23 + EKSİK 13 ölçülebilir olay).
- **Bu koşuda DUR şartı geçerli: karar 'DUR: ÖLÇÜLMEZ'; eşik oynanmaz, ikinci koşu yok.**

## 7. KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | FI_OLCUT eşi aynen (dt2_sinifla / fi_olcut_olay: aynı giriş günü, aynı 60 gün momentum beşliği x likidite üçlüsü); ANA'da eşler de SAĞLAM (aynı filed < kurulum günü kesimi; SAĞLAM eşi < 5 olan SAĞLAM olay 0); 'sağlam temel tek başına' bilgi satırı (dt2_temel_tek); 200 rastgele eş portföy fi_olcut_hucre'de |
| K2 | geleceğe bakma | EVET | dip D1-D3 yalnız t ve öncesi kapanış (dp_kurulum_seri); SEC bileşenleri filed < kurulum günü ve <= 450 gün (dt2_bilesen searchsorted side=left, T1 basamakları bildirim gününe göre); fiyat 2026-08-31'de kesik (assert), panel takvimi assert, çıkış assert <= 2026-08-31; SEC tablosu filed <= 2026-08-31 ile süzülür; sembol -> CIK bugünkü liste (kimlik eşlemesi) |
| K3 | geçerli bar | EVET | dp_pkl_fiyat süzgeci DT2 ile aynı (H >= L, O > 0, C > 0); kurulum / giriş barı V <= 0 ya da H <= L olan 2 olay sayıldı (bilgi, tanım aynen) |
| K4 | tekilleştirme | EVET | dp_kurulum_tum aynı hissede 60 barda tek olay; n bağımsız olay (246 olay / 114 hisse); aynı CIK tek indirme; ortalama yanında ortanca eşli fark |
| K5 | giriş fiyatı | EVET | giriş = kurulum gününden sonraki ilk bar açılışı (dp_kurulum_tum 'giris', fi_olcut_panel Op[d]); öz denetimde ham kopyadan açılış |
| K6 | veri birimi | EVET | yalnız ABD, USD, tek kip; V_ABD2 <= 2022 açık kopyayla 654 birebir + 746 sabit ölçek (temettü tabanı; oran tanımları etkilenmez) + 1 hacim farkı (SCCO), §2; gelir şirket başına tek birim; pay bölünme kuralı (fi_k31); dei pay kalemi T3'ten hariç (DT2 aynen) |
| K7 | hayatta kalma | EVET | evren DT2 evreni = bugün işlem gören hisseler (batanlar yok) + V_ABD2'de olmayan 10 sembol dışarıda; raporda 'mutlak getiriler yukarı yanlı, ZAYIF daha çok' sınırı yazılı (§6) |
| K8 | örneklem ve dönem | EVET | n >= 30 şartı; SAĞLAM ölçülebilir 23 < 30 (2023-24: 14, 2025-26: 9) -> DUR: ÖLÇÜLMEZ; olaylar hücre ve ay ayrımıyla sayımda; küçük örneklemden bulgu denmez |
| K9 | ön kayıt | EVET | bu dosya getiri okunmadan yazıldı; DTI_AYAR mührü c021f080… ve dip_temel.py sha de96253e… burada; kos ön kayıt git'te / değişmemiş / mühür / dt_kos işareti / json yok şartlarıyla tek koşu (_dti_onkayit_dogrula) |
| K10 | ayrıştırma | EVET | companyfacts ayrıştırma _dti_ayristir (DT2 ile aynı alanlar, yalnız filed süzgeci yok); yeni tablonun <= 2022 kısmı eski sec_temel.pkl ile 730.213 satır birebir; tutarlılıkta 419 olayın T1 / T2 / T3'ü DT2 ile birebir; haber ayrıştırma yok |
| K11 | yeniden üretim | EVET | tutarlılık: giriş <= 2022 olayları dt2_satir.pkl ile 419 / 419 aynı (sınıf, T, kurulum günü), 18 fark nedenleriyle (§4); öz denetim: 5 olay r60 ham kopyadan, ANA hücreleri satırlardan ayrı kodla (ölçüm koşulursa) |
| K12 | ifade | EVET | DUR durumunda karar 'DUR: ÖLÇÜLMEZ' (İZ DEĞİL / TUTMADI denmez); geçen sonuç olsaydı 'ADAY' (iz değil); 2. yöntem olduğu yazılı; sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | yasak defter dosyalarına ve dip_temel.py'ye dokunulmadı (sha denetimi); commit / push ana modelde; çakışma kapısı _cakisma_kontrol_dti; SEC isteğinde istemci adı yalnız col-yolu-arastirma/1.0, e-posta yok; ham veri /root/.kasa'da, repoya girmez; KASA.py çağrılmadı |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; ileri test araştırma ölçümü |

## 8. SAHTE KOŞU SONUCU (yalnız kod yolu)

- `kos_sahte` (20:49): hata yok; karar 'DUR: ÖLÇÜLMEZ' (SAĞLAM ölçülebilir 23), json + rapor scratchpad `ka/sahte_dti/`.
- `kos_sahte_tam` (20:50): DUR atlanarak bütün yol hatasız tamamlandı (ANA hücre n 14 / 9, birleşik 23; ZAYIF-ZAYIF, ikinci, bilgi, temel_tek,
  rapor 52 tablo satırı); en geç ölçüm çıkışı 2026-08-27 (<= 2026-08-31); öz denetimin 'ANA hücre ortalaması ayrı kodla' bölümü json ile
  eşit (hata 0). Öz denetimin r60 bölümü sahte r60'a karşı doğal olarak 0 / 5 (ham fiyat gerçek, panel sahte).
- Öz denetim r60 kodunun doğruluğu ayrıca AÇIK veride sınandı: 2016-22 ölçülebilir 5 rastgele olayda panel r60 = ham kopyadan ayrı kodla
  r60: **5 / 5 eşit** (yalnız eşitlik bayrakları basıldı; 2023+ getiri okunmadı).
