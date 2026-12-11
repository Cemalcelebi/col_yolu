# ONKAT T1 — 10 kat taban oranı (ABD; BİLGİ sayımı, hüküm değil)

**SINIR (önce okunmalı):** fiyat verisi yalnız BUGÜN YAŞAYAN hisseleri içerir; batan / kottan çıkan şirketler yok. Bu yüzden
aşağıdaki 10 kat payları olduğundan YÜKSEK, 'sonunda yarıda' payları olduğundan DÜŞÜK çıkar. Sayılar hüküm değil, bilgi.

İş tanımı: ONKAT_IS_TANIMI_2026-12-11.md (31599cf), bölüm 8. Kod: onkat_taban.py (uygulama ayrıntıları U1 - U13 kodun
başında, koşudan önce yazıldı).

## KONTROL LİSTESİ (koşudan önce dolduruldu; `kos` bu tabloyu IZ_KARNE.ik_kontrol_kapisi ile okur)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | taban oran sayımı: sinyal / eş karşılaştırması yok; kırılımlar betimleyici (ot_kirilimlar) |
| K2 | geleceğe bakma | EVET | özellikler yalnız t'ye kadarki barlardan (ot_ozellik [0,k]); temel olgu filed <= t (ot_ceyrekler, ot_pay); kesme testi 200 nokta (ot_kesme, U13) fark 0 şart |
| K3 | geçerli bar | EVET | ot_seri: O/H/L/C > 0, H >= L, Volume > 0; hacim 0 bar atılır (test T5) |
| K4 | tekilleştirme | EVET | birim (hisse, ay sonu) iş tanımı gereği tekrarlı; 'şirket başına' kol (U12) ve başlangıç yılı dağılımı her tabloda; 10 kat gören başlangıç ve şirket sayısı ayrı yazılır |
| K5 | giriş fiyatı | EVET | giriş = t'den sonraki ilk geçerli barın açılışı (ot_baslangic, searchsorted side=right) |
| K6 | veri birimi | EVET | panel başına tek kip (A: bölünme + temettü düzeltmeli; B: bölünme düzeltmeli Close); piyasa değeri ham fiyatla (B Close x sonraki bölünmeler); bilinen 5 ham fiyat 2019-12-31 birebir (test T9); sıçra-dön ve bölünme şüpheli sıçrama ayıklanır (U7, test T4 / T6) |
| K7 | hayatta kalma | EVET | evren bugünün yaşayan hisseleri (A 1.411; B 3.749); raporun başında yazılı: 10 kat payı yukarı, yarıya inme aşağı yanlı |
| K8 | örneklem ve dönem | EVET | başlangıç yılına göre dağılım (10 katların yığılması) ve şirket başına kol; profil satırlarında n ve 10 kat gören şirket sayısı yazılır; küçük n 'bilgi' |
| K9 | ön kayıt | EVET | iş tanımı 31599cf koşudan önce; U1 - U13 kod başında koşudan önce; sapmalar bu raporda SAPMA başlığında |
| K10 | ayrıştırma | EVET | AAPL 2019-12-31 elle: net kâr TTM 55.256 M$ (10-K FY2019 ile aynı), piyasa değeri 1,30 T$ (test T10); 5 bilinen ham fiyat (T9); koşu sonrası 3 satır elle (bölüm ELLE) |
| K11 | yeniden üretim | EVET | koşu sonrası en az iki hücre satır dosyasından ayrı kısa kodla yeniden üretilir (bölüm YENİDEN ÜRETİM) |
| K12 | ifade | EVET | yalnız pay ve sayı; 'iz / emare / anlamlı' sözü yok; BİLGİ sayımı, hüküm değil |
| K13 | süreç | EVET | çakışma kapısı (_cakisma_kontrol_ot); SEC isteğinde genel istemci adı, e-posta / proje adı yok; ücretsiz veri; defter dosyalarına ve onkat/ dışına yazılmadı; commit yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil; bu dosyanın kendisi taban oran tablosudur |

## VERİ VE SAPMALAR (iş tanımına göre; koşudan önce yazıldı, gerekçeli)

- **Fiyat, iki panel.** İş tanımının dosyası /tmp/veri/V_ABD.pkl (A paneli: 1.411 hisse, 2015-06 -> 2026-10-22, Yahoo bölünme +
  temettü düzeltmeli) 2013 - 2014 başlangıçlarını kapsamıyor ve büyük hisselere ağırlıklı. Bu yüzden B paneli de koşuldu: aynı
  oturumda 7 Aralık'ta kurulmuş ABD fiyat paneli (geçici alan, fiyat_2013.pkl; 3.749 hisse, 2013-01 -> 2026-08-31, fonlar
  ayıklanmış, Yahoo 'Close' = yalnız bölünme düzeltmeli). **Ana sonuç B paneli** (kapsam ve 2013 başlangıcı iş tanımına uyuyor);
  A paneli iş tanımındaki dosyayla aynı sayım (ikisi aynı yönü veriyor).
- **Temel veri.** islenmis-veri dalındaki SEC özütleri (secfs, k31_fin, k34_bildirim) yalnız nakit, işletme nakit akışı ve pay
  sayısı taşıyor; satış ve kâr YOK. Satış / net kâr / esas faaliyet kârı / pay sayısı bu yüzden SEC companyfacts'ten
  (data.sec.gov, ücretsiz) yeniden indirildi: 4.028 CIK, 4.026 dolu, 2 boş (404), hata 0; istekte genel istemci adı, e-posta ve
  proje adı YOK. www.sec.gov bir istekte 403 verdi (dolanılmadı).
- **Piyasa değeri** düzeltilmemiş fiyatla: B 'Close' x t'den sonraki Yahoo bölünme oranları (bilinen 5 ham fiyat 2019-12-31'de
  kuruşu kuruşuna tuttu) x t'de bilinen pay. A panelinde profil aynı sembolün B satırından alınır; B'de olmayan 286 A sembolü
  için piyasa değeri yok ('temel verisi yok' satırında).
- **U14 evren:** ana tablolar bugün NYSE / Nasdaq'ta işlem gören sembollerle (B: 3.341 / 3.749; A: 1.401 / 1.411); OTC ayrı bilgi
  satırı. Gerekçe B sonuçları görülmeden yazıldı: B'de OTC kuruş hisselerinde 0,001 -> 0,05 gibi fiyat adımı sıçramaları var;
  iş tanımı evreni NYSE / Nasdaq / NYSE American.
- **Kârlı tanımı (U11):** son 4 çeyrek net kâr > 0 ve son çeyrek esas faaliyet kârı > 0 (varsa). M1 kapısındaki 'işletme nakit
  akışı > 0' ve tek seferlik kalem ayrımı bu sayımda YOK (profil M1'den biraz geniş).
- Panelde hiçbir hissenin verisi pencere bitmeden kesilmiyor (sığmadı = 0): hepsi bugün yaşıyor.

## SONUÇ TABLOLARI — B paneli (ANA; NYSE / Nasdaq; 2013 - 2023 başlangıçları)

### Evren satırları, 3 yıl

| Evren | başlangıç | 10 kat gördü % | tuttu % | 5 kat % | 2 kat % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün semboller (OTC dahil; bilgi) | 318.501 | 2,41 | 0,76 | 6,5 | 31,7 | 19,6 | 3.342 | 18,5 (619) |
| NYSE / Nasdaq (bugün) = ANA EVREN | 291.334 | 1,61 | 0,59 | 5,1 | 30,1 | 17,4 | 2.995 | 14,4 (431) |
| ANA EVREN, tek günde > 5 kat dönmeyen sıçramalı pencereler hariç (duyarlılık) | 289.634 | 1,50 | 0,54 | 5,0 | 29,9 | 17,1 | 2.984 | 14,0 (418) |
| OTC (bugün; bilgi) | 26.170 | 11,37 | 2,75 | 21,5 | 49,3 | 44,0 | 338 | 55,0 (186) |
| Borsası bilinmiyor (bilgi) | 997 | 1,81 | 0,40 | 7,4 | 28,1 | 16,2 | 9 | 22,2 (2) |

### Evren satırları, 5 yıl (2013 - 2021 başlangıçları)

| Evren | başlangıç | 10 kat gördü % | tuttu % | 5 kat % | 2 kat % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün semboller (OTC dahil; bilgi) | 241.628 | 4,59 | 1,28 | 11,9 | 47,5 | 21,2 | 3.092 | 21,4 (663) |
| NYSE / Nasdaq (bugün) = ANA EVREN | 221.495 | 3,36 | 1,07 | 10,1 | 46,4 | 18,9 | 2.779 | 17,5 (486) |
| ANA EVREN, tek günde > 5 kat dönmeyen sıçramalı pencereler hariç (duyarlılık) | 219.751 | 3,18 | 1,00 | 9,9 | 46,3 | 18,6 | 2.769 | 17,0 (472) |
| OTC (bugün; bilgi) | 19.349 | 18,68 | 3,76 | 32,0 | 60,9 | 47,1 | 304 | 56,9 (173) |
| Borsası bilinmiyor (bilgi) | 784 | 3,44 | 1,53 | 13,5 | 43,1 | 19,6 | 9 | 44,4 (4) |

### Kırılımlar, 3 yıl (ana evren) ve başlangıç yılına göre 10 katlar

| Kırılım | başlangıç | 3 yılda 10 kat gördü % | 10 kat tuttu % | 5 kat gördü % | 2 kat gördü % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat gören % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün başlangıçlar | 291.334 | 1,61 | 0,59 | 5,1 | 30,1 | 17,4 | 2.995 | 14,4 (431) |
| Oynaklık Q1 (sakin) | 52.340 | 0,07 | 0,01 | 0,4 | 12,5 | 4,3 | 1.285 | 0,5 (7) |
| Oynaklık Q2 | 52.398 | 0,16 | 0,10 | 1,0 | 22,5 | 7,1 | 1.681 | 1,1 (19) |
| Oynaklık Q3 | 52.403 | 0,46 | 0,21 | 2,6 | 30,6 | 11,5 | 1.938 | 2,5 (48) |
| Oynaklık Q4 | 52.398 | 1,44 | 0,59 | 6,6 | 37,8 | 20,8 | 2.001 | 7,2 (144) |
| Oynaklık Q5 (oynak) | 52.403 | 6,06 | 2,16 | 15,1 | 47,1 | 38,1 | 1.509 | 21,2 (320) |
| Oynaklık verisi yok | 29.392 | 1,32 | 0,32 | 5,0 | 30,0 | 26,4 | 2.995 | 2,5 (76) |
| Tepeden düşüş >= %50 (12 ay) | 35.314 | 5,51 | 2,04 | 14,5 | 48,2 | 38,4 | 1.982 | 15,9 (316) |
| Tepeden düşüş < %50 | 221.579 | 0,82 | 0,30 | 3,3 | 26,8 | 12,6 | 2.816 | 7,7 (217) |
| Likit (20g işlem ortancası >= 1 M$; bilgi) | 213.676 | 0,66 | 0,29 | 2,9 | 26,1 | 13,7 | 2.764 | 8,0 (222) |
| Temel verisi olan | 191.076 | 1,40 | 0,57 | 4,7 | 30,1 | 13,8 | 2.385 | 11,8 (282) |
| PROFİL İÇİ (kârlı + büyüme >= %20 + 50 M$ - 3 B$) | 14.084 | 0,49 | 0,24 | 3,1 | 30,0 | 13,9 | 968 | 2,3 (22) |
| PROFİL DIŞI (verisi olan) | 176.992 | 1,47 | 0,59 | 4,8 | 30,1 | 13,8 | 2.377 | 11,7 (278) |
|   kârlı + büyüyen, her boy (bilgi) | 28.579 | 0,60 | 0,29 | 2,7 | 27,5 | 11,7 | 1.616 | 2,5 (40) |
|   50 M$ - 3 B$, her kâr / büyüme (bilgi) | 96.059 | 1,38 | 0,57 | 5,5 | 34,3 | 17,0 | 1.767 | 9,6 (169) |
|   profil içi + oynaklık Q4-Q5 (bilgi) | 5.583 | 0,66 | 0,29 | 4,3 | 34,0 | 21,4 | 572 | 2,8 (16) |
|   profil içi + tepeden düşüş >= %50 (bilgi) | 779 | 0,90 | 0,26 | 4,9 | 37,5 | 30,3 | 234 | 2,1 (5) |
| Temel verisi yok | 100.258 | 2,00 | 0,62 | 6,0 | 30,0 | 24,1 | 2.221 | 9,1 (202) |

| Başlangıç yılı | başlangıç | 3 yılda 10 kat gördü % | 10 kat gören başlangıç | 10 kat gören şirket | yarıda biten % |
|---|---:|---:|---:|---:|---:|
| 2013 | 21.320 | 0,49 | 105 | 26 | 11,7 |
| 2014 | 22.518 | 0,24 | 55 | 12 | 12,9 |
| 2015 | 23.577 | 0,59 | 139 | 30 | 10,2 |
| 2016 | 24.488 | 1,09 | 267 | 54 | 11,3 |
| 2017 | 25.655 | 1,43 | 366 | 69 | 19,8 |
| 2018 | 27.120 | 2,94 | 798 | 131 | 10,1 |
| 2019 | 28.338 | 3,40 | 963 | 140 | 13,8 |
| 2020 | 29.704 | 3,32 | 985 | 207 | 17,0 |
| 2021 | 32.936 | 0,35 | 116 | 30 | 30,3 |
| 2022 | 34.946 | 1,25 | 437 | 88 | 24,7 |
| 2023 | 20.732 | 2,16 | 448 | 102 | 22,4 |

### Kırılımlar, 5 yıl (ana evren) ve başlangıç yılına göre 10 katlar

| Kırılım | başlangıç | 5 yılda 10 kat gördü % | 10 kat tuttu % | 5 kat gördü % | 2 kat gördü % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat gören % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün başlangıçlar | 221.495 | 3,36 | 1,07 | 10,1 | 46,4 | 18,9 | 2.779 | 17,5 (486) |
| Oynaklık Q1 (sakin) | 39.046 | 0,15 | 0,06 | 1,4 | 31,1 | 6,2 | 1.128 | 1,3 (15) |
| Oynaklık Q2 | 39.086 | 0,48 | 0,22 | 3,7 | 40,2 | 9,3 | 1.525 | 2,5 (38) |
| Oynaklık Q3 | 39.088 | 1,36 | 0,57 | 7,3 | 46,7 | 13,1 | 1.669 | 5,4 (90) |
| Oynaklık Q4 | 39.086 | 3,72 | 1,29 | 13,4 | 52,7 | 22,9 | 1.646 | 11,7 (193) |
| Oynaklık Q5 (oynak) | 39.102 | 11,30 | 3,27 | 24,8 | 59,9 | 40,3 | 1.163 | 28,2 (328) |
| Oynaklık verisi yok | 26.087 | 3,05 | 0,96 | 10,1 | 48,4 | 23,1 | 2.779 | 4,8 (134) |
| Tepeden düşüş >= %50 (12 ay) | 19.529 | 11,65 | 3,39 | 26,0 | 64,3 | 40,2 | 1.388 | 23,1 (321) |
| Tepeden düşüş < %50 | 171.457 | 2,10 | 0,69 | 7,9 | 43,7 | 15,6 | 2.485 | 11,5 (287) |
| Likit (20g işlem ortancası >= 1 M$; bilgi) | 162.158 | 1,61 | 0,63 | 6,7 | 43,4 | 15,3 | 2.517 | 11,0 (278) |
| Temel verisi olan | 141.334 | 2,97 | 1,02 | 9,8 | 47,6 | 15,7 | 2.081 | 15,3 (318) |
| PROFİL İÇİ (kârlı + büyüme >= %20 + 50 M$ - 3 B$) | 9.130 | 1,43 | 0,57 | 8,9 | 48,6 | 16,6 | 735 | 4,4 (32) |
| PROFİL DIŞI (verisi olan) | 132.204 | 3,08 | 1,05 | 9,9 | 47,6 | 15,7 | 2.072 | 15,1 (312) |
|   kârlı + büyüyen, her boy (bilgi) | 17.626 | 1,77 | 0,77 | 8,5 | 47,9 | 14,0 | 1.276 | 4,4 (56) |
|   50 M$ - 3 B$, her kâr / büyüme (bilgi) | 70.993 | 3,09 | 1,06 | 11,1 | 49,8 | 18,9 | 1.491 | 13,5 (201) |
|   profil içi + oynaklık Q4-Q5 (bilgi) | 3.912 | 2,12 | 0,56 | 10,6 | 51,8 | 24,1 | 450 | 4,7 (21) |
|   profil içi + tepeden düşüş >= %50 (bilgi) | 387 | 2,33 | 0,78 | 15,0 | 59,2 | 36,4 | 134 | 5,2 (7) |
| Temel verisi yok | 80.161 | 4,04 | 1,15 | 10,7 | 44,2 | 24,6 | 1.990 | 12,5 (248) |

| Başlangıç yılı | başlangıç | 5 yılda 10 kat gördü % | 10 kat gören başlangıç | 10 kat gören şirket | yarıda biten % |
|---|---:|---:|---:|---:|---:|
| 2013 | 21.320 | 1,27 | 270 | 55 | 12,0 |
| 2014 | 22.518 | 1,07 | 242 | 38 | 17,3 |
| 2015 | 23.577 | 2,04 | 481 | 92 | 21,0 |
| 2016 | 24.488 | 4,93 | 1.207 | 177 | 10,4 |
| 2017 | 25.655 | 5,02 | 1.289 | 163 | 16,3 |
| 2018 | 27.119 | 3,83 | 1.039 | 160 | 20,2 |
| 2019 | 28.331 | 4,10 | 1.162 | 169 | 19,9 |
| 2020 | 29.687 | 4,91 | 1.459 | 280 | 21,9 |
| 2021 | 18.800 | 1,57 | 295 | 67 | 33,1 |

### Profil içi başlangıçlar, yıla göre (3 yıl)

| Başlangıç yılı | başlangıç | 3 yılda 10 kat gördü % | 10 kat gören başlangıç | 10 kat gören şirket | yarıda biten % |
|---|---:|---:|---:|---:|---:|
| 2013 | 886 | 0,00 | 0 | 0 | 11,6 |
| 2014 | 1.008 | 0,00 | 0 | 0 | 8,2 |
| 2015 | 1.040 | 0,10 | 1 | 1 | 6,5 |
| 2016 | 889 | 0,11 | 1 | 1 | 5,6 |
| 2017 | 1.025 | 0,00 | 0 | 0 | 16,0 |
| 2018 | 1.347 | 0,59 | 8 | 4 | 10,5 |
| 2019 | 1.082 | 1,29 | 14 | 5 | 10,5 |
| 2020 | 1.015 | 0,99 | 10 | 7 | 14,8 |
| 2021 | 2.132 | 0,09 | 2 | 1 | 22,4 |
| 2022 | 2.734 | 0,80 | 22 | 5 | 18,0 |
| 2023 | 926 | 1,19 | 11 | 5 | 12,7 |

## SONUÇ TABLOLARI — A paneli (iş tanımı dosyası V_ABD; 2015-06 - 2023 başlangıçları)

### Evren satırları, 3 yıl

| Evren | başlangıç | 10 kat gördü % | tuttu % | 5 kat % | 2 kat % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün semboller (OTC dahil; bilgi) | 112.339 | 1,90 | 0,86 | 6,0 | 33,7 | 10,9 | 1.377 | 15,3 (211) |
| NYSE / Nasdaq (bugün) = ANA EVREN | 111.637 | 1,83 | 0,81 | 5,9 | 33,6 | 10,9 | 1.367 | 15,1 (207) |
| ANA EVREN, tek günde > 5 kat dönmeyen sıçramalı pencereler hariç (duyarlılık) | 111.404 | 1,80 | 0,79 | 5,9 | 33,6 | 10,8 | 1.364 | 15,0 (204) |
| OTC (bugün; bilgi) | 300 | 23,33 | 16,00 | 26,7 | 51,3 | 29,0 | 3 | 100,0 (3) |
| Borsası bilinmiyor (bilgi) | 402 | 3,48 | 3,48 | 7,5 | 45,3 | 3,2 | 7 | 14,3 (1) |

### Evren satırları, 5 yıl

| Evren | başlangıç | 10 kat gördü % | tuttu % | 5 kat % | 2 kat % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün semboller (OTC dahil; bilgi) | 79.854 | 3,78 | 1,49 | 11,4 | 51,2 | 11,1 | 1.310 | 16,0 (210) |
| NYSE / Nasdaq (bugün) = ANA EVREN | 79.384 | 3,74 | 1,49 | 11,3 | 51,1 | 11,1 | 1.302 | 15,9 (207) |
| ANA EVREN, tek günde > 5 kat dönmeyen sıçramalı pencereler hariç (duyarlılık) | 79.156 | 3,65 | 1,43 | 11,2 | 51,0 | 11,0 | 1.301 | 15,8 (205) |
| OTC (bugün; bilgi) | 228 | 21,05 | 2,63 | 38,2 | 69,3 | 26,3 | 3 | 100,0 (3) |
| Borsası bilinmiyor (bilgi) | 242 | 0,00 | 0,00 | 18,6 | 74,4 | 3,3 | 5 | 0,0 (0) |

### Kırılımlar, 3 yıl

| Kırılım | başlangıç | 3 yılda 10 kat gördü % | 10 kat tuttu % | 5 kat gördü % | 2 kat gördü % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat gören % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün başlangıçlar | 111.637 | 1,83 | 0,81 | 5,9 | 33,6 | 10,9 | 1.367 | 15,1 (207) |
| Oynaklık Q1 (sakin) | 19.703 | 0,10 | 0,01 | 0,3 | 13,3 | 2,6 | 565 | 0,5 (3) |
| Oynaklık Q2 | 19.734 | 0,05 | 0,02 | 0,6 | 22,9 | 5,3 | 772 | 0,8 (6) |
| Oynaklık Q3 | 19.741 | 0,55 | 0,31 | 2,5 | 32,6 | 7,2 | 858 | 2,1 (18) |
| Oynaklık Q4 | 19.734 | 1,57 | 0,74 | 7,1 | 42,1 | 14,4 | 873 | 6,9 (60) |
| Oynaklık Q5 (oynak) | 19.775 | 7,13 | 3,02 | 18,9 | 56,5 | 22,1 | 663 | 24,3 (161) |
| Oynaklık verisi yok | 12.950 | 1,47 | 0,70 | 6,2 | 34,4 | 15,2 | 1.367 | 2,4 (33) |
| Tepeden düşüş >= %50 (12 ay) | 10.483 | 8,59 | 3,73 | 21,7 | 60,6 | 21,3 | 829 | 18,7 (155) |
| Tepeden düşüş < %50 | 87.542 | 1,04 | 0,45 | 3,9 | 30,1 | 8,9 | 1.336 | 8,4 (112) |
| Likit (20g işlem ortancası >= 1 M$; bilgi) | 101.133 | 1,02 | 0,48 | 4,1 | 30,9 | 9,8 | 1.343 | 11,0 (148) |
| Temel verisi olan | 64.260 | 1,66 | 0,83 | 5,3 | 34,4 | 9,1 | 915 | 12,3 (113) |
| PROFİL İÇİ (kârlı + büyüme >= %20 + 50 M$ - 3 B$) | 2.452 | 1,39 | 0,57 | 7,2 | 41,0 | 11,0 | 225 | 4,9 (11) |
| PROFİL DIŞI (verisi olan) | 61.808 | 1,67 | 0,84 | 5,3 | 34,1 | 9,0 | 911 | 12,0 (109) |
|   kârlı + büyüyen, her boy (bilgi) | 10.205 | 0,85 | 0,44 | 3,2 | 32,0 | 8,9 | 632 | 2,7 (17) |
|   50 M$ - 3 B$, her kâr / büyüme (bilgi) | 20.135 | 3,58 | 1,65 | 11,9 | 49,2 | 12,6 | 509 | 17,7 (90) |
|   profil içi + oynaklık Q4-Q5 (bilgi) | 1.290 | 2,02 | 1,01 | 9,9 | 44,9 | 16,1 | 159 | 6,3 (10) |
|   profil içi + tepeden düşüş >= %50 (bilgi) | 162 | 1,23 | 0,00 | 13,6 | 51,9 | 22,8 | 62 | 3,2 (2) |
| Temel verisi yok | 47.377 | 2,07 | 0,78 | 6,7 | 32,6 | 13,3 | 980 | 11,5 (113) |

| Başlangıç yılı | başlangıç | 3 yılda 10 kat gördü % | 10 kat gören başlangıç | 10 kat gören şirket | yarıda biten % |
|---|---:|---:|---:|---:|---:|
| 2015 | 6.391 | 0,49 | 31 | 7 | 5,8 |
| 2016 | 11.222 | 0,85 | 95 | 21 | 7,2 |
| 2017 | 11.656 | 1,31 | 153 | 29 | 14,1 |
| 2018 | 12.301 | 2,35 | 289 | 52 | 5,9 |
| 2019 | 12.877 | 2,72 | 350 | 48 | 7,9 |
| 2020 | 13.635 | 2,42 | 330 | 76 | 10,6 |
| 2021 | 15.252 | 0,33 | 50 | 12 | 19,7 |
| 2022 | 16.075 | 1,86 | 299 | 65 | 12,2 |
| 2023 | 12.228 | 3,68 | 450 | 92 | 9,5 |

### Kırılımlar, 5 yıl

| Kırılım | başlangıç | 5 yılda 10 kat gördü % | 10 kat tuttu % | 5 kat gördü % | 2 kat gördü % | sonunda <= 0,5 x % | şirket | şirket başına 10 kat gören % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bütün başlangıçlar | 79.384 | 3,74 | 1,49 | 11,3 | 51,1 | 11,1 | 1.302 | 15,9 (207) |
| Oynaklık Q1 (sakin) | 13.475 | 0,07 | 0,06 | 1,4 | 32,6 | 4,2 | 500 | 0,6 (3) |
| Oynaklık Q2 | 13.498 | 0,36 | 0,21 | 4,2 | 43,6 | 5,9 | 697 | 1,7 (12) |
| Oynaklık Q3 | 13.503 | 1,37 | 0,73 | 7,3 | 51,9 | 7,2 | 753 | 4,9 (37) |
| Oynaklık Q4 | 13.498 | 3,93 | 1,48 | 14,4 | 58,5 | 12,4 | 716 | 10,2 (73) |
| Oynaklık Q5 (oynak) | 13.526 | 12,78 | 4,41 | 28,1 | 68,7 | 21,2 | 519 | 27,9 (145) |
| Oynaklık verisi yok | 11.884 | 3,93 | 2,11 | 12,3 | 51,2 | 16,1 | 1.302 | 6,1 (79) |
| Tepeden düşüş >= %50 (12 ay) | 4.957 | 15,49 | 5,08 | 34,8 | 76,3 | 19,1 | 540 | 24,6 (133) |
| Tepeden düşüş < %50 | 61.990 | 2,71 | 1,08 | 9,0 | 48,9 | 9,3 | 1.181 | 11,0 (130) |
| Likit (20g işlem ortancası >= 1 M$; bilgi) | 71.527 | 2,46 | 1,06 | 9,0 | 48,9 | 10,0 | 1.260 | 12,6 (159) |
| Temel verisi olan | 44.574 | 3,72 | 1,67 | 11,7 | 53,4 | 9,5 | 797 | 14,8 (118) |
| PROFİL İÇİ (kârlı + büyüme >= %20 + 50 M$ - 3 B$) | 1.577 | 3,61 | 1,46 | 17,6 | 66,3 | 11,2 | 171 | 7,0 (12) |
| PROFİL DIŞI (verisi olan) | 42.997 | 3,73 | 1,68 | 11,5 | 52,9 | 9,4 | 794 | 14,6 (116) |
|   kârlı + büyüyen, her boy (bilgi) | 6.262 | 2,14 | 0,85 | 10,7 | 55,4 | 9,8 | 525 | 3,4 (18) |
|   50 M$ - 3 B$, her kâr / büyüme (bilgi) | 13.841 | 8,22 | 3,46 | 22,0 | 65,0 | 11,8 | 399 | 22,8 (91) |
|   profil içi + oynaklık Q4-Q5 (bilgi) | 877 | 5,36 | 1,71 | 22,2 | 70,4 | 13,2 | 125 | 8,0 (10) |
|   profil içi + tepeden düşüş >= %50 (bilgi) | 82 | 3,66 | 2,44 | 35,4 | 74,4 | 18,3 | 38 | 7,9 (3) |
| Temel verisi yok | 34.810 | 3,77 | 1,25 | 10,7 | 48,2 | 13,1 | 906 | 12,5 (113) |

| Başlangıç yılı | başlangıç | 5 yılda 10 kat gördü % | 10 kat gören başlangıç | 10 kat gören şirket | yarıda biten % |
|---|---:|---:|---:|---:|---:|
| 2015 | 6.391 | 2,21 | 141 | 33 | 12,4 |
| 2016 | 11.222 | 4,81 | 540 | 79 | 5,5 |
| 2017 | 11.656 | 4,89 | 570 | 73 | 8,4 |
| 2018 | 12.301 | 3,28 | 404 | 66 | 10,7 |
| 2019 | 12.877 | 3,75 | 483 | 65 | 9,7 |
| 2020 | 13.635 | 4,38 | 597 | 117 | 11,8 |
| 2021 | 11.302 | 2,09 | 236 | 46 | 19,7 |

### Profil içi başlangıçlar, yıla göre (3 yıl)

| Başlangıç yılı | başlangıç | 3 yılda 10 kat gördü % | 10 kat gören başlangıç | 10 kat gören şirket | yarıda biten % |
|---|---:|---:|---:|---:|---:|
| 2015 | 132 | 0,00 | 0 | 0 | 4,5 |
| 2016 | 205 | 0,00 | 0 | 0 | 2,9 |
| 2017 | 265 | 0,00 | 0 | 0 | 17,0 |
| 2018 | 333 | 2,40 | 8 | 4 | 6,0 |
| 2019 | 278 | 2,52 | 7 | 3 | 9,0 |
| 2020 | 176 | 3,41 | 6 | 3 | 11,4 |
| 2021 | 287 | 0,70 | 2 | 1 | 14,6 |
| 2022 | 520 | 1,73 | 9 | 2 | 15,0 |
| 2023 | 256 | 0,78 | 2 | 1 | 10,9 |

## OKUMA (sayı ile yorum ayrı; hüküm değil)

- Sayı: B ana evrende bir başlangıç 3 yılda %1,61 ihtimalle 10 katı görüyor, %0,59 ihtimalle pencere sonunda 10 kat üstünde;
  5 yılda %3,36 / %1,07. Aynı başlangıçların %17,4'ü (3 yıl) ve %18,9'u (5 yıl) pencere sonunda yarıda.
- Sayı: profil içinde (kârlı + büyüme >= %20 + 50 M$ - 3 B$) 3 yılda 10 kat gören %0,49 (n 14.084; 22 şirket, 968 şirketin
  %2,3'ü), 5 yılda %1,43 (n 9.130; 32 şirket); sonunda yarıda %13,9 (3 yıl) / %16,6 (5 yıl). Profil dışı (verisi olan):
  %1,47 / %3,08; yarıda %13,8 / %15,7.
- Yorum: kârlı-büyüyen-küçük profil 10 katı bütün evrenden daha SEYREK görüyor (3 yılda yaklaşık üçte biri), yarıya inme payı
  ise verisi olan öteki hisselerle aynı. 10 katlar en çok oynaklığın en yüksek beşte birinde (%6,1 / 5 yılda %11,3) ve 12 ayda
  %50+ düşmüş hisselerde (%5,5 / %11,7) toplanıyor; aynı gruplarda sonunda yarıda olanlar da %38 - 40.
- Yorum: 10 katlar yıllara yığılıyor: 3 yıllık pencerede 2018 - 2020 başlangıçları (%2,9 - 3,4) ve 2023 (%2,2); 2021
  başlangıçları %0,35 (ve yarıda biten %30). Profil içinde 10 kat gören 22 şirketin 10 kat gören başlangıçlarının çoğu 2018 - 2020
  ve 2022 - 2023 (SMCI, CELH, ENPH, STRL, IESC, POWL gibi).
- Aylık tekrar: 10 kat gören başlangıç sayısı şirket sayısının birkaç katı (B 3 yıl: 4.679 başlangıç, 431 şirket); şirket başına
  kol iki ayrı soruyu yanıtlıyor ('o dönemde herhangi bir ayda alan biri' ile 'rastgele bir ayda alan').

## KESME TESTİ (U13)

200 rastgele (sembol, ay sonu) noktası (100'ü temel verili, 10'u profil içi): fiyat t'de, SEC olguları filed <= t ile FİZİKSEL
kesilip oynaklık, düşüş, likidite, net kâr TTM, son çeyrek faaliyet kârı, satış büyümesi, pay, piyasa değeri ve profil etiketi
yeniden hesaplandı: **fark 0**. Ham veri t'de kesilip sıçrama temizliği yeniden yapılınca da özellik farkı 0. İlk koşuda 4 fark
çıktı (HATA 2; etiket farkı değil) ve düzeltildi. Not: düzeltilmemiş fiyat, Yahoo'nun sonradan uyguladığı bölünme düzeltmesinin
tersidir (t günündeki işlem fiyatı); bölünme kaydı kesilmedi.

## AYIKLANAN SAHTE SERİ (U7)

| | B paneli | A paneli |
|---|---:|---:|
| Sıçra-dön (> 5 kat ya da < 1/5, 5 bar içinde dönen) olay / atılan bar | 463 / 900 | 3 / 5 |
| Bölünme kaydıyla çakışan dönmeyen sıçrama (pencere ölçülmedi) | 13 (3 yıl 58, 5 yıl 48 pencere) | 0 |
| Dönmeyen, bölünme kaydı olmayan sıçrama (gerçek sayıldı) | 419 | 14 |
| Bunları içeren 10 kat başlangıcı, ana evren (duyarlılık satırında çıkarıldı) | 3 yıl 325 / 5 yıl 447 | 3 yıl 47 / 5 yıl 85 |

Dönmeyen sıçramaların bir kısmı gerçek (2025 kripto hazine şirketleri: SBET, BMNR, ASST, DFDV), bir kısmı veri birleştirme
hatası (CHRD 2020-11-20: iflastan çıkışta eski pay 0,073 $ ile yeni pay 18,84 $ aynı seride -> sahte 1.485 kat). Duyarlılık
satırı bunların hepsini çıkarınca B 3 yıl 10 kat %1,61 -> %1,50, 5 yıl %3,36 -> %3,18; profil satırları etkilenmiyor (sayıldı:
profil içi 10 kat başlangıçlarının 0'ı bu pencerelerde; profil içinde bu pencerelerden 3 yılda 11, 5 yılda 8 başlangıç var).

## ELLE (K10) — 3 profil satırı ham SEC olgusuyla

- SMCI 2021-11-30: son çeyrek (2021-07..09) satış 1.032,7 M$ / bir yıl önce 762,3 M$ = 1,355 (dosyalama 2021-11-05 <= t);
  ham fiyat 41,40 $ (2024 10:1 bölünmesinden önce), pay 51,1 M, piyasa değeri 2,11 B$ -> profil içi; 3 yılda en çok 28,3 kat.
- CELH 2019-11-30: 20,42 / 16,57 M$ = 1,233; ham fiyat 4,85 $; piyasa değeri 334 M$ -> profil içi; 3 yılda 24,4 kat.
- IESC 2022-08-31: 567,3 / 405,9 M$ = 1,398; ham fiyat 30,39 $; piyasa değeri 624 M$ -> profil içi; 3 yılda 12,0 kat.
- AAPL 2019-12-31 (test T10): net kâr TTM 55.256 M$, piyasa değeri 1,30 T$.

## YENİDEN ÜRETİM (K11)

Ayrı yazılmış kısa kod (geçici alan bagimsiz.py; onkat_taban.py'yi çağırmaz, ham fiyattan):
- A paneli, 2019 başlangıçları, 3 yılda 10 kat gördü: bağımsız 12.949 başlangıç / %2,7956; ana kod (bütün semboller) 12.949 /
  %2,7956 (birebir).
- B paneli, 2016 başlangıçları, 5 yılda sonunda yarıda: bağımsız 26.609 / %12,06; ana kod 26.581 / %12,00 (fark 28 pencere:
  ana kod bölünme şüpheli sıçramalı pencereleri ve sıçra-dön barlarını ayıklıyor, bağımsız kod ayıklamıyor).
- B profil içi 3 yıl 10 kat: satır dosyasının ham sütunlarından eşikler yeniden yazılınca 14.473 / %0,4906 (bütün borsalar);
  ana kod aynı.

## HATA

1. Test T3'ün beklentisi yanlıştı (2021-06 başlangıcının 5 yıllık penceresi B panel sonuna sığıyor); test 2021-11'e alındı, kod
   değişmedi.
2. Kesme testi ilk koşuda 4 fark buldu: kesik veride hiç SEC olgusu yoksa ham kapanış yazılmıyordu (etiketler aynıydı); kod
   düzeltildi, yeniden koşu fark 0.
3. U7 sıçrama kuralı bölünme kaydı olmayan veri birleştirme hatalarını (iflastan çıkış, CHRD) yakalamıyor; ana satırlarda kaldı,
   duyarlılık satırı eklendi (koşudan sonra eklendi; ana satır değişmedi).
4. İlk 'indir' koşusu komut satırı işlevi yazılmadan başlatıldı (hiçbir şey yapmadan çıktı); yeniden başlatıldı.
5. Sınır (düzeltilemedi): Yahoo bölünme kaydı 2026-08-31'de bitiyor, fiyat 7 Aralık'ta indirildi; Eylül - Aralık 2026'da bölünen
   hissede düzeltilmemiş fiyat (dolayısıyla piyasa değeri) bölünme oranı kadar yanlış olabilir. Sayısı bilinmiyor; bilinen 5
   fiyatta tuttu.
6. Sınır: borsa bugünkü borsadır (sonradan NYSE / Nasdaq'a geçen OTC hissesi ana evrende): 10 kat payını yukarı iter.
7. Sınır: iş tanımındaki SEC özütleri satış / kâr taşımadığı için temel veri yeniden indirildi (SAPMA, yukarıda).
