# RUZGAR_BILINMIYOR — RAPOR (Ç181c sektör rüzgârı ABD; 'BILINMIYOR' yer tutucu etiketi düzeltildi)

Koşu 2026-12-03 07:19:31 UTC; ön kayıt commit {'commit': '33b85ae7b8b705a60b5a1f4558ef0fbed3069aa0', 'commit_zamani': '2026-12-03T07:19:21+00:00'}; süre 300.0 sn. Geleceğe bakma denetimi 30 olay TUTTU. Kör değil (Ç181c sonucu biliniyordu); hata düzeltmesi.

## KARAR (düzeltilmiş): **DÖNEMSEL ADAY**

- Üç hücre birleşik: n 15193, +1,44 puan [+0,31; +2,50]; anlamlı ters hücre: yok; dönem farkı z 3.61 (2024-26 en yüksek, 2016-22 en düşük).
- Aynı kural olduğu gibi koşuya (i): **DÖNEMSEL ADAY** (üç hücre n 16054, +1,44 [+0,35; +2,48]; z 3.54).
- ADAY İZ değildir: ileri test (yeni veride aynı kural) ve kasa kuralı gerekir.

## Sağlama (i) — kayıtlı d9_yeniden_sonuc.json 'ana.c' ABD

| Hücre | n / kayıt | fark / kayıt | alt95 / kayıt | üst95 / kayıt | birebir |
|---|---|---|---|---|---|
| ABD 2016-22 | 7933 / 7933 | -0,39 / -0,39 | -1,80 / -1,80 | +0,81 / +0,81 | EVET |
| ABD 2023 | 2001 / 2001 | +2,84 / +2,84 | -0,29 / -0,29 | +5,72 / +5,72 | EVET |
| ABD 2024-26 | 5873 / 5873 | +3,58 / +3,58 | +1,90 / +1,90 | +5,45 / +5,45 | EVET |

Üç hücre birebir: **EVET**; cetvel düşme sayımı birebir: EVET.

## Hücreler (eşli fark r60, puan; ay kümeli bootstrap %95)

| Koşu | Hücre | n | ort fark | %95 GA | ortanca | ay |
|---|---|---|---|---|---|---|
| (i) olduğu gibi | ABD 2016-22 | 7933 | -0,39 | [-1,80; +0,81] | -1,51 | 84 |
| (i) olduğu gibi | ABD 2023 | 2001 | +2,84 | [-0,29; +5,72] | -0,87 | 12 |
| (i) olduğu gibi | ABD 2024-26 | 5873 | +3,58 | [+1,90; +5,45] | -1,83 | 30 |
| (ii) düzeltilmiş | ABD 2016-22 | 7696 | -0,41 | [-1,84; +0,79] | -1,52 | 84 |
| (ii) düzeltilmiş | ABD 2023 | 1917 | +2,76 | [-0,35; +5,78] | -1,19 | 12 |
| (ii) düzeltilmiş | ABD 2024-26 | 5333 | +3,79 | [+2,00; +5,72] | -1,83 | 30 |

## Birleşikler (satır düzeyinde ay kümeli bootstrap)

| Birleşik | n | fark | %95 GA (bootstrap) | ortanca | %95 GA (analitik küme se, bilgi) |
|---|---|---|---|---|---|
| (i) 2023 + 2024-26 | 7874 | +3,40 | [+1,93; +4,95] | -1,62 | [+1,87; +4,92] |
| (i) üç hücre | 16054 | +1,44 | [+0,35; +2,48] | -1,53 | [+0,35; +2,53] |
| (ii) 2023 + 2024-26 | 7250 | +3,52 | [+1,95; +5,17] | -1,67 | [+1,92; +5,12] |
| (ii) üç hücre | 15193 | +1,44 | [+0,31; +2,50] | -1,56 | [+0,33; +2,55] |

## (a) Düşen olaylar (koşu (i)'de BILINMIYOR hisselerinden gelenler)

| Hücre | olay n | hisse | fark | %95 GA | ortanca |
|---|---|---|---|---|---|
| ABD 2016-22 | 237 | 115 | +0,08 | [-4,20; +3,22] | -0,94 |
| ABD 2023 | 84 | 84 | +4,55 | [+4,55; +4,55] | +3,98 |
| ABD 2024-26 | 540 | 133 | +1,57 | [-0,51; +4,82] | -1,97 |
| toplam | 861 | 137 | +1,45 | [-0,44; +3,55] | -0,85 |

## (b) Gerçek sektörlü olaylarda rüzgâr değişti mi

- Koşu (i) BILINMIYOR dışı olay 15834, koşu (ii) olay 15834; anahtarlar (sembol, sinyal, giriş, dönem) aynı: True; eşli farkı değişen olay: 0.
- (c) durum satırları (gerçek sektörlü / sektörsüz hisseler) iki koşuda ruz ve rüzgâr bayrağı dahil aynı: True (n (i) 503299, bunun BILINMIYOR dışı 490302, (ii) 490302).

## Öz denetim (ayrı kod, satır dosyasından)

| Hücre | n | ort fark |
|---|---|---|
| (ii) ABD 2023 | 1917 | +2,764 |
| (ii) ABD 2024-26 | 5333 | +3,789 |

Hücre tablosuyla birebir: EVET.

## Sektör etiketi taraması

- sektor_ABD.csv 1416 satır; 'endustri' NaN 0, boş 0; BILINMIYOR 138; öteki yer tutucu adları: NAN 0, NONE 0, NULL 0, N/A 0, NA 0, - 0, ? 0, UNKNOWN 0, BİLİNMİYOR 0, DIGER 0, DİĞER 0, OTHER 0, BOS 0, BOŞ 0. Benzer etiket: ['BILINMIYOR'].

## KONTROL LİSTESİ

Ön kayıttaki tablo (RUZGAR_BILINMIYOR_ON_KAYIT.md) kapıdan geçti: True.

## HATA

- H1 (bu işin konusu): sektor_ABD.csv 'endustri' = 'BILINMIYOR' yer tutucu etiketi D9_YENIDEN.d9_sektor tarafından gerçek alt sektör gibi okundu; BILINMIYOR hisseleri tek bir sepet oluşturdu ve Ç181c (c) kolu olayı üretti (koşu (i)'deki düşen olaylar yukarıda). Tür: veri / ayrıştırma. Aynı hata sektor_ABD.csv 'endustri' kullanan öteki ölçümlerde (D9_YENIDEN a / b kolları değil: onlar D9'a bağlı; ama rüzgâr bayrağı kullanan her iş, ör. guclu_havuz sektör rüzgârı) de olabilir; ana model denetlemeli.

## Sınırlar

- Sektör listesi bugünkü; evren V_ABD + k34_yahoo (bugün işlem görenler, batan yok: getiriler yukarı yanlı); sektör momentumu eşlenmez (Moskowitz-Grinblatt 1999).
- Kör değil: Ç181c sonucu biliniyordu; düzeltme adı konmuş bir veri hatasıdır, eşik / tanım oynanmadı.
