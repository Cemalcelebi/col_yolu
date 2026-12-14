# RAPOR_G6 — 4 saatlik Bollinger (Y5)

Karar günleri: 7 (2025-01-02 … 2026-07-01). A satırı 485, B satırı 928; fiyatı/doğrulaması olmayan **102 sembol** dışlandı. Simülasyona giren A satırı 426.

## TABLOLAR

| Grup | Yol | Sayım | n | İşlem | Kârlı işlem % | Ort. getiri % | Ortanca getiri % | En kötü %5 | ≤-20% | ≥+20% | Ortanca son | 2x % | Yarıda % | Ortanca maxDD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | B0 | satir | 426 | 426 |  |  |  |  |  |  | 1.11 | 23.0 | 7.04 | -0.36 |
| A | B0 | sirket | 199 | 199 |  |  |  |  |  |  | 1.17 | 26.13 | 7.04 | -0.38 |
| A | Y1 | satir | 426 | 1924 | 73.04 | 4.3 | 4.72 | -20.68 | 5.22 | 7.15 | 1.09 | 4.69 | 2.82 | -0.22 |
| A | Y1 | sirket | 199 | 1039 | 71.98 | 3.95 | 4.51 | -20.68 | 5.21 | 6.88 | 1.09 | 7.04 | 2.51 | -0.24 |
| A | Y5 | satir | 426 | 3666 | 67.62 | 1.83 | 2.9 | -19.34 | 4.82 | 3.36 | 1.08 | 3.99 | 1.17 | -0.26 |
| A | Y5 | sirket | 199 | 1997 | 67.56 | 1.83 | 2.76 | -17.64 | 4.45 | 3.3 | 1.09 | 4.02 | 2.01 | -0.28 |
| B | B0 | satir | 737 | 737 |  |  |  |  |  |  | 1.12 | 24.29 | 7.33 | -0.38 |
| B | Y1 | satir | 737 | 3230 | 71.85 | 4.36 | 4.75 | -21.94 | 5.87 | 9.22 | 1.09 | 5.16 | 3.12 | -0.22 |
| B | Y5 | satir | 737 | 6253 | 67.66 | 1.91 | 2.9 | -19.49 | 4.93 | 4.01 | 1.07 | 5.83 | 1.9 | -0.26 |

### Y5 - Y1 karşılaştırması

| Grup | Y5 zararlı ort. | Y1 zararlı ort. | Y5 ≤-20% | Y1 ≤-20% | Y5 kârlı ort. | Y1 kârlı ort. | Y5 ≥+20% | Y1 ≥+20% | Ortanca fark | %95 GA |
|---|---|---|---|---|---|---|---|---|---|---|
| A | -9.17 | -11.36 | 4.82 | 5.22 | 7.09 | 10.08 | 3.36 | 7.15 | -0.02 | [-0.06, 0.02] |
| B | -9.63 | -11.83 | 4.93 | 5.87 | 7.43 | 10.7 | 4.01 | 9.22 | -0.0 | [-0.04, 0.02] |

## ÖRNEK

### AAMI — karar 2026-07-01

- B0: 2026-07-01 al 71.330002; 2026-07-01 al 71.330002
- Y1: işlem yok
- Y5: 2026-07-30 13:30 al 84.720001; 2026-07-31 13:30 al 86.93 → 2026-07-31 13:30 sat 86.93; 2026-07-30 13:30 al 84.720001; 2026-07-31 13:30 al 86.93 → 2026-07-31 13:30 sat 86.93

### ABUS — karar 2026-07-01

- B0: 2026-07-01 al 4.82; 2026-07-01 al 4.82
- Y1: işlem yok
- Y5: işlem yok

### ABX — karar 2026-07-01

- B0: 2026-07-01 al 10.48; 2026-07-01 al 10.48
- Y1: 2026-08-17 al 9.12; 2026-08-17 al 9.12
- Y5: 2026-07-20 13:30 al 10.455; 2026-08-04 13:30 al 10.98 → 2026-08-04 13:30 sat 10.98; 2026-08-11 09:30 al 9.75; 2026-08-24 13:30 al 9.472 → 2026-08-24 13:30 sat 9.472

## EKSİK

- Saatlik/günlük kapanış doğrulaması: günlerin >%2'sinde fark >%1 olan 102 sembol dışlandı (IEX/veri tutarsızlığı).
- 341 CIK için SIC bulunamadı; bu satırlarda SIC dışlaması uygulanamadı.
- DGXX ve QMLS nüfusta değil; 2025-01-02 ve 2026-07-01 için üç yolun işlemleri `grup=EK` olarak işlemler dosyasına eklendi.

## HATA

1. 4 saatlik mum birleştirmede zaman damgası indekslemesi hatalıydı (tuple indeks); düzeltildi.
2. Doğrulamada son saatlik kapanış yerine günün son mevcut mumu kullanılıyordu; 15:30 mumu ile sınırlandırıldı.
3. B0 yolunda satış olmadığı için işlem sayacı 0 görünüyordu; açılan pozisyon sayısına çevrildi.
4. Kural sınaması: bağımsız ikinci kodla 10 başlangıçta Y1/Y5 yeniden üretildi; **fark 0**.
