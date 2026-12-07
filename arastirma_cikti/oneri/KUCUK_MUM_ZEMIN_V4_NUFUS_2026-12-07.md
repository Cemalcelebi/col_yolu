# KÜÇÜK MUM · ZEMİN v4 · ABD NÜFUSU (B aşaması `nufus`) · 2026-12-07

Kaynak: Ç358 evreni ve dönemi (fiyat_2013.pkl; 3.749 hisse; olaylar 2016 - 2026-08-31). v3 bölgeleri Ç358 yoluyla yeniden üretildi; olay csv'sindeki G satırlarıyla (tekil atılmamış; hisse, periyot, ilk, tarih) fark 0 (csv 11960, yeniden 11960); tekil atılanlar dahil Ç358 ham olay dosyasıyla fark 0 (12075 olay). Süzgeç: likit, bayrak / devralma / tekil dışı. v4 tanımı EK B1 (G1 / G2 / G3). OLGUN an = bölgenin son mumu (gerçek zaman: bölgenin açık kaldığı son mumdaki son küçük mum). Getiri / sonrası ölçülmedi.

## 1. Periyot x bölge sayısı

| periyot | v3 bölge | olgun anda v3-geçerli | olgun anda v4-geçerli | v4 ilk görüşü olan | v4 gördü, olgunda değil |
|---|---|---|---|---|---|
| günlük | 1335 | 470 | 198 | 731 | 533 |
| haftalık | 973 | 611 | 491 | 768 | 277 |

Ç358'in ölçülen alt nüfusu (ayrıca ufuk var + sıra ölçüsü var; 1.308 / 948):

| periyot | v3 bölge | olgun anda v3-geçerli | olgun anda v4-geçerli | v4 ilk görüşü olan |
|---|---|---|---|---|
| günlük | 1308 | 448 | 193 | 725 |
| haftalık | 948 | 596 | 485 | 758 |

## 2. Kapı başına kalan (olgun anda v3-geçerli bölgeler içinde)

| periyot | taban | G1'den kalan | G2'den kalan | G3'ten kalan | yalnız G1 | yalnız G2 | yalnız G3 | 2+ kapı | v4'ün elediği |
|---|---|---|---|---|---|---|---|---|---|
| günlük | 470 | 119 | 61 | 145 | 76 | 20 | 124 | 52 | 272 |
| haftalık | 611 | 87 | 47 | 0 | 73 | 33 | 0 | 14 | 120 |

## 3. Düşen (olgun mumdan önceki 63 günlük mumda ham kapanış değişimi <= -%20) / düşmeyen

| periyot | grup | bölge (v3-geçerli) | v4-geçerli | G1'den kalan | G2'den kalan |
|---|---|---|---|---|---|
| günlük | düşen | 77 | 14 | 42 | 16 |
| günlük | düşmeyen | 393 | 184 | 77 | 45 |
| günlük | 63 gün yok | 0 | 0 | 0 | 0 |
| haftalık | düşen | 82 | 38 | 37 | 16 |
| haftalık | düşmeyen | 529 | 453 | 50 | 31 |
| haftalık | 63 gün yok | 0 | 0 | 0 | 0 |

## 4. Yüzde boy / gövde ortancası (olgun anda; v3-geçerli bölgeler)

| periyot | v4 kalan n | boy | gövde | v4 elenen n | boy | gövde |
|---|---|---|---|---|---|---|
| günlük | 198 | %1,9 | %0,8 | 272 | %3,6 | %1,5 |
| haftalık | 491 | %4,1 | %1,4 | 120 | %11,6 | %4,5 |

## 5. EMPD, DRK, FLGT, HUMA, ALGN bölgeleri (bütün G olayları; süzgeç sütunu ayrı)

| hisse | periyot | ilk | olgun | süzgeçte | N | boy | gövde | KAYMA | 63 gün | v3-geçerli | G1 | G2 | G3 | v4 olgunda | v4 ilk görüş |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ALGN | haftalık | 2022-11-25 | 2022-12-30 | evet | 6 | %6,7 | %3,0 | %5,5 | %1,8 | evet | geçti | geçti | geçti | evet | 2022-12-23 |
| DRK | günlük | 2017-01-10 | 2017-03-23 | hayır | 51 | %8,0 | %3,0 | -%11,6 | %45,0 | evet | kaldı | kaldı | geçti | hayır | - |
| DRK | günlük | 2017-04-12 | 2017-09-26 | hayır | 116 | %9,9 | %3,3 | -%26,6 | -%32,7 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | günlük | 2017-10-19 | 2018-03-21 | hayır | 105 | %6,4 | %2,2 | -%15,8 | -%21,7 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | günlük | 2018-12-12 | 2019-05-30 | hayır | 116 | %7,2 | %3,0 | -%14,9 | -%33,7 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | günlük | 2019-11-25 | 2020-02-26 | hayır | 63 | %8,0 | %2,7 | %3,9 | -%2,5 | hayır | kaldı | geçti | geçti | hayır | - |
| DRK | günlük | 2020-07-22 | 2020-10-13 | hayır | 59 | %8,4 | %2,8 | -%22,2 | -%48,5 | evet | kaldı | kaldı | geçti | hayır | - |
| DRK | günlük | 2022-05-23 | 2022-10-10 | hayır | 97 | %7,5 | %2,8 | -%23,3 | -%36,2 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | günlük | 2026-02-27 | 2026-05-05 | hayır | 47 | %8,1 | %2,6 | -%7,5 | -%34,2 | evet | kaldı | geçti | geçti | hayır | - |
| DRK | haftalık | 2017-08-04 | 2017-09-22 | hayır | 8 | %16,7 | %8,7 | -%22,3 | -%19,5 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | haftalık | 2017-10-20 | 2018-03-16 | hayır | 22 | %14,7 | %4,8 | -%16,6 | %3,2 | evet | kaldı | kaldı | geçti | hayır | - |
| DRK | haftalık | 2019-02-01 | 2019-07-26 | hayır | 26 | %14,2 | %7,0 | -%38,1 | -%39,8 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | haftalık | 2019-12-20 | 2020-02-21 | hayır | 10 | %14,8 | %6,3 | %6,4 | -%16,3 | evet | kaldı | geçti | geçti | hayır | - |
| DRK | haftalık | 2020-08-14 | 2020-10-23 | hayır | 11 | %17,5 | %7,3 | -%42,1 | -%47,0 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | haftalık | 2020-11-13 | 2021-01-01 | hayır | 8 | %16,6 | %3,6 | %6,4 | -%41,9 | evet | kaldı | geçti | geçti | hayır | - |
| DRK | haftalık | 2022-03-18 | 2022-06-10 | evet | 13 | %21,9 | %10,0 | -%45,3 | -%47,7 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | haftalık | 2022-06-24 | 2022-11-11 | hayır | 21 | %19,4 | %6,9 | -%38,0 | -%51,7 | hayır | kaldı | kaldı | geçti | hayır | - |
| DRK | haftalık | 2024-05-03 | 2025-01-31 | hayır | 40 | %19,4 | %8,8 | -%12,2 | -%24,7 | evet | kaldı | geçti | geçti | hayır | - |
| DRK | haftalık | 2026-03-27 | 2026-05-01 | hayır | 6 | %14,6 | %4,6 | %2,7 | -%35,7 | evet | kaldı | geçti | geçti | hayır | - |
| EMPD | günlük | 2025-08-06 | 2026-08-07 | evet | 253 | %5,7 | %2,5 | -%44,1 | -%42,6 | hayır | kaldı | kaldı | geçti | hayır | - |
| EMPD | haftalık | 2024-12-06 | 2025-07-11 | hayır | 32 | %18,5 | %7,4 | -%73,0 | %33,1 | hayır | kaldı | kaldı | geçti | hayır | - |
| EMPD | haftalık | 2025-08-08 | 2026-08-28 | evet | 56 | %12,9 | %4,1 | -%47,9 | -%33,9 | hayır | kaldı | kaldı | geçti | hayır | - |
| FLGT | günlük | 2019-01-18 | 2019-02-21 | hayır | 20 | %3,4 | %2,0 | %9,9 | %28,4 | evet | geçti | geçti | geçti | evet | 2019-02-13 |
| FLGT | günlük | 2021-03-11 | 2021-08-02 | evet | 100 | %6,2 | %2,9 | -%7,6 | %21,3 | evet | kaldı | kaldı | geçti | hayır | - |
| FLGT | haftalık | 2021-04-23 | 2021-07-30 | evet | 15 | %11,7 | %4,1 | %17,6 | %19,8 | evet | kaldı | geçti | geçti | hayır | - |
| FLGT | haftalık | 2022-03-25 | 2022-10-07 | evet | 29 | %10,3 | %3,4 | -%25,5 | -%33,3 | hayır | kaldı | kaldı | geçti | hayır | 2022-07-22 |
| HUMA | günlük | 2022-06-10 | 2022-08-10 | hayır | 42 | %5,7 | %1,7 | -%3,6 | -%33,1 | evet | kaldı | geçti | geçti | hayır | - |
| HUMA | günlük | 2022-09-09 | 2022-11-14 | hayır | 47 | %6,0 | %2,4 | -%8,3 | -%38,7 | evet | kaldı | kaldı | geçti | hayır | - |
| HUMA | günlük | 2023-06-29 | 2023-08-09 | hayır | 29 | %5,0 | %2,4 | %8,4 | -%30,6 | evet | kaldı | geçti | geçti | hayır | 2023-08-04 |
| HUMA | günlük | 2025-01-03 | 2025-02-20 | evet | 32 | %5,6 | %2,0 | -%14,3 | -%22,4 | hayır | kaldı | kaldı | geçti | hayır | - |
| HUMA | günlük | 2025-04-16 | 2025-05-09 | hayır | 17 | %5,9 | %3,2 | -%17,0 | -%71,3 | hayır | kaldı | kaldı | geçti | hayır | - |
| HUMA | günlük | 2025-06-12 | 2025-10-02 | evet | 78 | %6,7 | %2,5 | -%17,9 | -%21,5 | hayır | kaldı | kaldı | geçti | hayır | - |
| HUMA | günlük | 2026-06-15 | 2026-08-12 | hayır | 41 | %7,0 | %4,0 | -%11,7 | -%26,9 | evet | kaldı | kaldı | geçti | hayır | - |
| HUMA | haftalık | 2022-07-01 | 2022-08-05 | hayır | 6 | %10,8 | %2,6 | %1,9 | -%50,9 | evet | kaldı | geçti | geçti | hayır | - |
| HUMA | haftalık | 2023-07-07 | 2023-08-04 | hayır | 5 | %8,1 | %0,7 | %9,2 | -%29,5 | evet | geçti | geçti | geçti | evet | 2023-08-04 |
| HUMA | haftalık | 2025-01-03 | 2025-02-21 | evet | 8 | %11,1 | %5,2 | -%23,3 | -%20,4 | hayır | kaldı | kaldı | geçti | hayır | - |

## 6. Sınırlar

- Evren yaşayan hisseler (batan şirket yok). 63 gün değişimi ham (boşluk düzeltmesiz) günlük kapanıştan; v4 ölçüleri tespit serisinden (oransal).
- 'v4 ilk görüş' = v3 bölgesi açık ve geçerliyken, ilk mumdan t'ye kadarki mumlarla v4'ün ilk tuttuğu mum (v3 ilk görüşünden olgun ana kadar).
