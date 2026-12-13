# RAPOR_G2 — kapı tablosu (mekanik)

Girdi: `deepseek_adim2_evren.csv` (2805 satır). Çıktı: `deepseek_g2_kapilar.csv`, `deepseek_g2_b1_ilk40.csv`.

## KAPI SAYIMI

| Kapı | Geçen (1) | Kalan (0) | Boş | En sık 3 neden |
|---|---|---|---|---|
| buyukluk | 1771 | 839 | 195 | işlem değeri < 1M (454); piyasa değeri > 3B (374); pay şüpheli (195) |
| kacinma | 2660 | 145 | 0 | ters bölünme (500g) (88); geç bildirim (250g) (65) |
| b1 | 169 | 2636 | 0 | brüt kâr yok (1609); çeyrek veri yok (1028); gelir_ttm yok (919) |
| pist | 1947 | 858 | 0 | nakit akışı yok (471); pist 0.0 ay < 18 (12); pist 2.2 ay < 18 (9) |
| seyrelme | 2100 | 510 | 195 | pay şüpheli (195); pay artışı yok (159); pay_artis 48.32 > 20 (2) |
| borc | 1037 | 0 | 1768 | vade dosyada (884); borç dosyada (585); borç verisi yok (299) |

Art arda uygulama (kümülatif kalan):

| Aşama | Kalan satır |
|---|---|
| buyukluk sonrası (öncekilerle birlikte) | 1771 |
| kacinma sonrası (öncekilerle birlikte) | 1704 |
| b1 sonrası (öncekilerle birlikte) | 103 |
| pist sonrası (öncekilerle birlikte) | 75 |
| seyrelme sonrası (öncekilerle birlikte) | 59 |
| borc sonrası (öncekilerle birlikte) | 59 |

`hepsi_mekanik` = 1: **59** satır; ilk 40 dosyası 40 satır.

## ÖRNEK

Rastgele 5 satırda her kapının hesabı:

### VCYT (VERACYTE, INC., SIC 8071)

- `piyasa_degeri` = 2.40 B$; `islem_degeri_20g` = 58.9 M$; `pay_suphe` = 0
- **buyukluk** = 1 — geçti
- **kacinma** = 1 — geçti (ters bölünme tarihi: —, geç bildirim: —)
- **b1** = 0 — çeyrek büyüme 1.15 < 1.30 (`gelir_ttm`=581.8 M$, çeyrek oranı=1.151, `brut_kar_ttm`=418.8 M$)
- **pist** = 1 — geçti (`ocf_ttm`=173.9 M$, `capex_ttm`=11.9 M$, fark=161.9 M$, `pist_ay`=—)
- **seyrelme** = 1 — geçti (`pay_artis`=2.08)
- **borc** = 1 — geçti (`borc_tam`=0, `nakit`=199.8 M$, `kv_yatirim`=boş, `net_borc_tahvil`=-199.8 M$)
- **hepsi_mekanik** = 0

### CAPL (CrossAmerica Partners LP, SIC 5172)

- `piyasa_degeri` = 640.9 M$; `islem_degeri_20g` = 985,485; `pay_suphe` = 0
- **buyukluk** = 0 — işlem değeri < 1M
- **kacinma** = 1 — geçti (ters bölünme tarihi: —, geç bildirim: —)
- **b1** = 0 — çeyrek büyüme 1.23 < 1.30 (`gelir_ttm`=4.08 B$, çeyrek oranı=1.229, `brut_kar_ttm`=418.7 M$)
- **pist** = 1 — geçti (`ocf_ttm`=115.0 M$, `capex_ttm`=25.1 M$, fark=89.9 M$, `pist_ay`=—)
- **seyrelme** = 1 — geçti (`pay_artis`=0.14)
- **borc** = boş — vade dosyada (`borc_tam`=732.6 M$, `nakit`=7.8 M$, `kv_yatirim`=boş, `net_borc_tahvil`=724.8 M$)
- **hepsi_mekanik** = 0

### ALCO (ALICO, INC., SIC 6519)

- `piyasa_degeri` = 267.0 M$; `islem_degeri_20g` = 1.2 M$; `pay_suphe` = 0
- **buyukluk** = 1 — geçti
- **kacinma** = 1 — geçti (ters bölünme tarihi: —, geç bildirim: —)
- **b1** = 0 — gelir_ttm < 20M; brüt kâr yok (`gelir_ttm`=18.1 M$, çeyrek oranı=84.198, `brut_kar_ttm`=boş)
- **pist** = 1 — geçti (`ocf_ttm`=-158,000, `capex_ttm`=2.2 M$, fark=-2.4 M$, `pist_ay`=264.0)
- **seyrelme** = 1 — geçti (`pay_artis`=-3.07)
- **borc** = boş — vade dosyada (`borc_tam`=83.1 M$, `nakit`=52.6 M$, `kv_yatirim`=boş, `net_borc_tahvil`=30.5 M$)
- **hepsi_mekanik** = 0

### GRRR (Gorilla Technology Group Inc., SIC 7372)

- `piyasa_degeri` = 140.9 M$; `islem_degeri_20g` = 9.0 M$; `pay_suphe` = 0
- **buyukluk** = 1 — geçti
- **kacinma** = 1 — geçti (ters bölünme tarihi: —, geç bildirim: —)
- **b1** = 0 — gelir_ttm yok; çeyrek veri yok; brüt kâr yok (`gelir_ttm`=boş, çeyrek oranı=—, `brut_kar_ttm`=boş)
- **pist** = 0 — nakit akışı yok (`ocf_ttm`=boş, `capex_ttm`=boş, fark=boş, `pist_ay`=—)
- **seyrelme** = 0 — pay_artis 45.03 > 20 (`pay_artis`=45.03)
- **borc** = boş — borç verisi yok (`borc_tam`=0, `nakit`=boş, `kv_yatirim`=boş, `net_borc_tahvil`=boş)
- **hepsi_mekanik** = 0

### FUBO (FuboTV Inc., SIC 7812)

- `piyasa_degeri` = 532.0 M$; `islem_degeri_20g` = 13.0 M$; `pay_suphe` = 0
- **buyukluk** = 1 — geçti
- **kacinma** = 0 — ters bölünme (500g) (ters bölünme tarihi: 2026-03-23, geç bildirim: —)
- **b1** = 0 — çeyrek veri yok; brüt kâr yok (`gelir_ttm`=6.11 B$, çeyrek oranı=—, `brut_kar_ttm`=boş)
- **pist** = 0 — pist 8.4 ay < 18 (`ocf_ttm`=-378.2 M$, `capex_ttm`=1.1 M$, fark=-379.4 M$, `pist_ay`=8.4)
- **seyrelme** = 0 — pay_artis 282.84 > 20 (`pay_artis`=282.84)
- **borc** = 1 — geçti (`borc_tam`=177.5 M$, `nakit`=266.3 M$, `kv_yatirim`=boş, `net_borc_tahvil`=-88.8 M$)
- **hepsi_mekanik** = 0

## EKSİK

| Alan | Boş | Neden |
|---|---|---|
| brut_kar_ttm | 1609 | GrossProfit ve maliyet etiketi yok |
| gelir_ttm_2y | 981 | 2 yıl önceki dönemde 12 aylık satış kurulamıyor |
| buyume_2y | 1110 | gelir_ttm veya gelir_ttm_2y yok/negatif |
| varlik_buyume | 405 | Assets dönem sonu veya bir yıl öncesi yok |
| islem_degeri_20g | 11 | Yahoo günlük veri yok |
| pist_ay | 1905 | serbest nakit akışı artı (pist gerekmiyor) veya veri yok |

## HATA

Bulunan ve düzeltilen hatalar:

1. İlk tam koşu, serbest nakit akışı tam 0 olan bir satırda `ZeroDivisionError` ile durdu (2.805 satırın A aşaması bitmiş, B aşamasındaydı); pist hesabı `fcf >= 0` kontrolüne çevrildi ve koşu yeniden yapıldı.
2. Mali yılı takvim yılı olmayan şirketlerde `donem_sonu − 2 yıl` tarihi bir dönem sonuna denk gelmiyordu (AAP: 2024-10-10); 12 aylık satış, hedefe ±60 gün içindeki en yakın dönem sonunda hesaplandı.
3. `gelir_ttm_2y` düzeltmeden önce yalnız tam tarihte aranıyordu; ±60 gün toleransı, ilk 800 satırın 52'sinde 2 yıl öncesi değeri kurtardı (tam tarihte kayıt yoktu). Tolerans olmasa bu satırlar boş kalacaktı.
