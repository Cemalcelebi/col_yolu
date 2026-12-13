# RAPOR_G4 — sepet nüfusunda al-sat yolları

A satırı: 2513 | C örnek satırı: 3000 | toplam işlem: 361.433

## TABLOLAR

| Grup | Yol | Sayım | n | 10x gördü % | 10x son % | 2x gördü % | yarıda % | ortanca son | ortanca maxDD | ortanca işlem |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Y0 | satir | 2513 | 0.44 | 0.16 | 35.3 | 16.55 | 1.15 | -0.53 | 1 |
| A | Y0 | sirket | 756 | 0.93 | 0.4 | 35.98 | 15.87 | 1.14 | -0.53 | 1.0 |
| A | Y1 | satir | 2513 | 0.04 | 0.0 | 14.6 | 10.03 | 1.08 | -0.43 | 14 |
| A | Y1 | sirket | 756 | 0.0 | 0.0 | 14.15 | 10.45 | 1.11 | -0.45 | 14.0 |
| A | Y2 | satir | 2513 | 0.04 | 0.04 | 5.29 | 2.35 | 0.96 | -0.28 | 28 |
| A | Y2 | sirket | 756 | 0.13 | 0.13 | 5.03 | 3.17 | 0.97 | -0.28 | 28.0 |
| A | Y3 | satir | 2513 | 0.0 | 0.0 | 15.84 | 11.22 | 1.09 | -0.45 | 15 |
| A | Y3 | sirket | 756 | 0.0 | 0.0 | 16.27 | 11.51 | 1.08 | -0.46 | 14.5 |
| A | Y4 | satir | 2513 | 0.0 | 0.0 | 16.16 | 10.98 | 1.1 | -0.45 | 15 |
| A | Y4 | sirket | 756 | 0.0 | 0.0 | 16.53 | 11.11 | 1.1 | -0.46 | 15.0 |
| C | Y0 | satir | 3000 | 0.47 | 0.13 | 33.67 | 11.7 | 1.28 | -0.49 | 1.0 |
| C | Y1 | satir | 3000 | 0.0 | 0.0 | 10.6 | 9.07 | 1.1 | -0.41 | 14.0 |

Y4 bildirim çıkışı: **2541**; bunlardan sonradan üst banda varıp kârla kapanacak olan **1586**, dönüp kârsız kapanacak **864**, pencere sonuna kadar hiç dönmeyen **91**.

## ÖRNEK

### MATV — karar 2021-10-01 (Y0)

- 2021-10-01: al @ 27.3136 (baslangic)
- pencere sonu değeri: 0.5517, en yüksek: 1.0826, maxDD: -0.659

### MATV — karar 2021-10-01 (Y1)

- 2021-11-08: al @ 27.4151 (bollinger)
- 2021-12-29: sat @ 24.3287 (ust_band)
- 2022-01-25: al @ 23.8146 (bollinger)
- 2022-02-16: sat @ 24.2417 (ust_band)
- 2022-02-28: al @ 24.3762 (bollinger)
- 2022-05-06: sat @ 20.7875 (ust_band)
- 2022-06-27: al @ 20.377 (bollinger)
- 2022-08-11: sat @ 19.0718 (ust_band)
- 2022-09-09: al @ 21.073 (bollinger)
- 2022-09-13: sat @ 20.8492 (ust_band)
- 2022-09-29: al @ 19.2492 (bollinger)
- 2022-10-27: sat @ 19.7715 (ust_band)
- … toplam 31 işlem
- pencere sonu değeri: 0.5491, en yüksek: 1.0152, maxDD: -0.664

### MATV — karar 2021-10-01 (Y2)

- 2021-11-08: al @ 27.4151 (bollinger)
- 2021-11-10: sat @ 26.9235 (sma_alti)
- 2021-12-03: al @ 23.1819 (bollinger)
- 2021-12-07: sat @ 24.0756 (sma_alti)
- 2022-01-25: al @ 23.8146 (bollinger)
- 2022-01-27: sat @ 23.8542 (sma_alti)
- 2022-02-07: al @ 23.174 (bollinger)
- 2022-02-10: sat @ 23.5536 (sma_alti)
- 2022-02-28: al @ 24.3762 (bollinger)
- 2022-03-08: sat @ 23.2452 (sma_alti)
- 2022-04-04: al @ 22.4977 (bollinger)
- 2022-04-06: sat @ 21.6788 (sma_alti)
- … toplam 66 işlem
- pencere sonu değeri: 0.6251, en yüksek: 1.0543, maxDD: -0.418

## EKSİK

- Fiyatı (OHLC) olmayan sembol: A ve C örnekleminde eşleşmeyen satırlar simülasyona alınmadı.
- `deepseek_g3_satirlar.csv` A grubu 2.513 satır; C örneği 3.000 satır (tohum 20261213).
- 8-K maddeleri ve raf/424B5, submissions `recent` kapsamındadır (çok eski bildirimler kapsam dışı kalabilir).
## HATA

1. Y0'da alım sonrası nakit sıfırlanmıyordu; hesap değeri 1 + pozisyon olarak hesaplanıp 2x hemen tetikleniyordu → düzeltildi.
2. Y3 satışı ertesi açılışa bırakılmıştı; kural aynı gün `max(açılış, dünkü üst bant)` olduğu için düzeltildi.
3. Submissions dosyaları `.json.gz` adıyla düz JSON yazılmıştı; okuma düzeltildi.
4. Kural sınaması: bağımsız ikinci kodla 10 başlangıçta Y1/Y3 yeniden üretildi; **fark 0**.
