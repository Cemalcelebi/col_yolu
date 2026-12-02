# DİP KURULUMU + SAĞLAM TEMEL — İLERİ TEST RAPORU (giriş 2023-01-01+, r60 penceresi <= 2026-08-31)

DIP_TEMEL_ILERI v1.0 (2026-12-02): DIP_TEMEL2 tanımı aynen; giriş 2023-01-01+, r60 penceresi <= 2026-08-31; hücreler 2023-24 / 2025-26.
Ön kayıt 08007fbd8ff7a39a9cf0874d208dc4e6383ab74f 2026-12-02T20:53:09+00:00. Ayar mührü c021f080616fe027be406e4043309ea2cd720207b8b3ebf70757093d92865bc7; DT2_ESIK afebc12525f26e245272d20123648b42b8dbafb5ca46687d9d68ecac39f6f83b.

Kaçıncı yöntem: DIP_TEMEL2 (bu sorunun 2. yöntemi) AYNEN, yeni veride ileri test (yöntem değişikliği yok, tek koşu).

## KARAR: DUR: ÖLÇÜLMEZ

- SAĞLAM ölçülebilir dip olayı 23 < 30

## SAYIM (dti_sayim.json; getiri okunmadı)

| hücre | dip olayı | hisse | ölçülebilir | ölçülebilir SAĞLAM / ZAYIF / EKSİK / VERİ YOK | SAĞLAM ölçülebilir hisse / ay |
|---|---|---|---|---|---|
| 2023-24 | 141 | 77 | 141 | **14** / 102 / 10 / 15 | 13 / 10 |
| 2025-26 | 105 | 59 | 86 | **9** / 66 / 3 / 8 | 9 / 8 |
| toplam | 246 | 114 | 227 | **23** / 168 / 13 / 23 | 22 / 18 |

- DUR şartı (ana ön kayıt): SAĞLAM ölçülebilir toplam 23 < 30 -> ölçüm koşulmadı; r60, eşli fark, bootstrap HESAPLANMADI. SAĞLAM − ZAYIF
  (ikinci) ve ZAYIF − ZAYIF eş (bilgi) de bu yüzden yok.
- Neden: 2023-26'da -%80 dip kurulumu seyrek (246 olay; 2016-22'de 508, bunun 363'ü 2020-22'de) ve olayların %74'ü ZAYIF (2016-22: %57).
  19 olay r60 penceresi 2026-08-31 kesiğini aştığı için ölçülemez.

## YAN YANA: açık veri 2016-22 (DIP_TEMEL2, aynı tanım; dip_temel2.json)

| dönem | SAĞLAM ölçülebilir n | ANA fark (puan) | %95 GA | karar |
|---|---|---|---|---|
| 2016-2019 | 11 | -14,9 | [-33,8; +4,0] | (n < 30) |
| 2020-2022 | 52 | +9,8 | [-10,8; +36,3] | |
| 2016-22 birleşik | 63 | +5,5 | [-13,1; +27,9] | ÖLÇÜLEMEDİ |
| 2023-24 | 14 | — | — | ölçülmedi |
| 2025-26 | 9 | — | — | ölçülmedi |
| 2023-26 birleşik | 23 | — | — | DUR: ÖLÇÜLMEZ |

- 2016-22'de SAĞLAM − ZAYIF (ikinci): -4,5 puan [-24,0; +17,8] (n 63 / 261). İleri testte ölçülmedi.
- Sonuç: soru açık veride ÖLÇÜLEMEDİ, ileri veride ÖLÇÜLMEZ (örneklem yetmiyor). 'İz değil' ya da 'tuttu' denemez.

## TUTARLILIK (ölçümden önce; ön kayıt §4)

- Aynı kod yolu (tam SEC indirmesi + tam fiyat) giriş <= 2022 olaylarında: DT2'nin 437 ölçülebilir olayının 419'u bulundu; 419 / 419 kurulum
  günü, sınıf, T1, T2, T3 birebir. Bulunamayan 18: 16'sı V_ABD2'de olmayan sembollerin (ACHV 10, INDV 4, ROKU 2), 2'si BORR (kayan nokta sınırı).
- SEC tam tablonun filed <= 2022-12-31 kısmı eski sec_temel.pkl ile 730.213 / 730.213 satır birebir.

## KESİK DENETİMİ

- okunan en geç fiyat: 2026-08-31; kullanılan en geç SEC bildirimi: 2026-08-31; en geç ölçüm çıkışı: — (assert <= 2026-08-31); olayda yalnız filed < kurulum günü

## SINIRLAR

- Yaşayan evren (DT2 evreni = islenmis-veri V_ABD, bugün işlem görenler): batan dip hisseleri yok; mutlak getiriler yukarı yanlı, ZAYIF daha çok.
- V_ABD2'de bulunmayan 10 DT2 sembolü evrende yok (dti_sayim.json fiyat.v2de_yok).
- Yalnız ABD; 60 gün; XBRL kapsaması küçük / yabancı (IFRS) şirketlerde eksik (VERİ YOK / EKSİK).
- Geçen sonuç ADAY'dır (iz değil); İZ için kasa kuralı (iki-üç iz birlikte) geçerli.

## KONTROL LİSTESİ

Ön kayıttaki K1-K14 tablosu (DIP_TEMEL_ILERI_ON_KAYIT.md §7, commit 08007fb) geçerli; `ik_kontrol_kapisi` kos başında geçti. Özet: K1 FI_OLCUT eşi
aynen (SAĞLAM eşler); K2 filed < kurulum günü, fiyat / panel / çıkış 2026-08-31 assert; K3 dp_pkl_fiyat süzgeci; K4 60 barda tek olay; K5 ertesi
açılış; K6 V_ABD2 <= 2022 denetimi (654 birebir, 746 sabit ölçek, 1 hacim farkı); K7 yaşayan evren sınırı yazılı; K8 n 23 < 30 -> DUR; K9 ön kayıt
commit 20:53:09, kos 20:53:29 (sonra), mühür c021f080… tuttu; K10 SEC <= 2022 birebir; K11 tutarlılık 419 / 419; K12 'DUR: ÖLÇÜLMEZ' (iz değil
denmez); K13 yasak dosyalara / dip_temel.py'ye dokunulmadı, istemci adı yalnız col-yolu-arastirma/1.0, e-posta yok; K14 uygulanmaz.

## HATA

- H1 (iş tanımı öncülü / veri): DT2'nin fiyat kaynağı /tmp/veri/V_ABD.pkl 'kesik açık kopya' değil; 2026-10-22'ye kadar fiyat içeriyor, DT2 onu
  yüklerken 2022-12-31'de kesiyordu (dt_fiyat). İş tanımı gereği V_ABD2 kullanıldı; iki kaynak <= 2022'de BAYT BAYT aynı değil: 746 sembolde OHLC
  sabit oranla ölçeklenmiş (temettü düzeltme tabanı, farklı indirme günü; en büyük sapma %63,6), SCCO'da hacim farklı. Oran tabanlı tanımlar
  etkilenmez; likidite (Close x Volume) aynı oranla kayar (eş sayılarında ±1-2 fark: 419 olayın 154'ünde es_n, 247'sinde es_saglam aynı).
- H2 (veri / evren): DT2 evreninin 10 sembolü V_ABD2'de yok (ACHV, ACVA, ATKR, BKH, CBZ, INDV, KVUE, RAMP, ROKU, WEAV); 2016-22 tutarlılığında 16 olay
  bu yüzden yok; ileri testte bu hisselerin olası olayları evren dışı.
- H3 (tanım sınırı): BORR 2020-08-20'de C / dip tam 1,5 sınırında; iki kaynak arasındaki ~1e-7 kayan nokta farkı D3'ü çeviriyor, olay bir hafta
  kayıyor ve 60 bar ayrımı yüzünden ikinci olay (2020-11-16) düşüyor. Eşitlik sınırındaki karşılaştırmalar veri sürümüne duyarlı (tanım değişmedi).
- H4 (kod tasarımı, dip_temel.py): dt_olc içinde sabit '2022-12-30' çıkış assert'i ve modül sabiti DT_KASA ileri testte doğrudan yeniden kullanımı
  engelliyor; süreç içinde DT_KASA = 2026-08-31 yapıldı ve dt_olc'nin satır satır kopyası (dti_olc) yazıldı. Kopya kodun ayrışma riski var
  (ölçüm koşulmadığı için bu koşuda etkisi yok; kos_sahte_tam ile kod yolu hatasız).
- H5 (kendi hatam, ön kayıt taslağı, commit'ten önce düzeltildi): tutarlılık açıklamasında 'INDV 3' yazmıştım; doğrusu INDV 4 (bulunamayan 18 =
  ACHV 10 + INDV 4 + ROKU 2 + BORR 2).

## ÖNERİLEN DEFTER SATIRI (ana model yazar)

- IK_KAYIT: 'DIP_TEMEL_ILERI (kasa ileri testi, 2. yöntem aynen): giriş 2023-01 .. 2026-06, ABD DT2 evreni (V_ABD2, 1.401 hisse); dip olayı 246,
  SAĞLAM ölçülebilir 23 (14 / 9) < 30 -> DUR: ÖLÇÜLMEZ. 2016-22 açık veri sonucu ÖLÇÜLEMEDİ (+5,5 [-13,1; +27,9], n 63). Soru kapanmadı; iki
  dönemde de örneklem yetmiyor.'
- IK_ILERI: aynı komut, aynı eşik; SAĞLAM ölçülebilir >= 30 olunca (bu hızla ~6-7 olay / yıl; fon krizi kesiği 2026-08-31 sonrası veri dışarıda
  kaldıkça dolmaz). Genişletme (V_ABD2 geniş evreni 5.394 sembol + yeni SEC indirmesi) YÖNTEM değişikliği olur: yeni ön kayıt ve Cemal / ana
  model kararı gerekir.
- IK_HATA: H1-H4 (veri sürümü / evren farkı, kayan nokta sınırı, sabit kesikli kod).
