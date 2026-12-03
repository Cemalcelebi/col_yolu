# RZ_OYN — RAPOR (sektör rüzgârı ABD; eş kontrol oynaklıkta da eşli; yöntem 2)

Koşu 2026-12-03 09:56:00 UTC; ön kayıt commit 428e6d909c8c (2026-12-03T09:55:43+00:00); süre 170.3 sn.

## KARAR (yeni eş): **DÖNEMSEL ADAY** (eski eşle aynı kural: DÖNEMSEL ADAY)

- Üç hücre birleşik, yeni eş: n 15174, +1,41 [+0,28; +2,50] puan; eski eş: n 15193, +1,44 [+0,31; +2,50]; eski eş yeni eşin örnekleminde: +1,45 [+0,32; +2,51].
- 2023 + 2024-26, yeni eş: n 7247, +3,55 [+2,08; +5,17]; eski eş: +3,52 [+1,95; +5,17].
- Anlamlı ters hücre (yeni): yok; dönem farkı z 3.60 (2024-26 en yüksek, 2016-22 en düşük). Anlamlı etki 5 puan (Ç313 ön kaydı).
- ADAY İZ değildir (ileri test + kasa kuralı).

## Hücreler (r60 eşli fark, puan; ay kümeli bootstrap %95)

| Hücre | eski n | eski fark [%95] | eski sıra-0,5 | eski ortanca | yeni n | yeni fark [%95] | yeni sıra-0,5 | yeni ortanca |
|---|---|---|---|---|---|---|---|---|
| ABD 2016-22 | 7696 | -0,41 [-1,84; +0,79] | -0,5 | -1,52 | 7680 | -0,53 [-2,07; +0,66] | -0,5 | -1,33 |
| ABD 2023 | 1917 | +2,76 [-0,35; +5,78] | +1,0 | -1,19 | 1917 | +3,22 [+0,22; +6,05] | +2,4 | -0,41 |
| ABD 2024-26 | 5333 | +3,79 [+2,00; +5,72] | +1,7 | -1,83 | 5330 | +3,67 [+1,87; +5,53] | +1,8 | -1,44 |

## Kalibrasyon (plasebo; gerçek yeni sonuçtan önce koştu)

- 200 tekrar, 15193 plasebo olay (adaysız 0). Yeni eş: 'alt uç > 0' payı %42,5 (beklenen <= %5), mekanik ADAY payı %42,5, yanlılık +1,00 puan (sd +0,93). Eski eş: %32,0, ADAY %32,0, yanlılık +1,01.
- Yakalama (yeni eş): +2 puan gömülü 'alt uç > 0' %100,0 (ADAY %100,0); +3,5 puan %100,0 (ADAY %100,0). Eski eş: +2 %100,0, +3,5 %100,0.

## Bilgi (1): eşleme oynaklığı kapatıyor mu (sg60 = günlük ln getiri std, yüzde; fark = olay - eş ortalaması)

| Hücre | olay sg60 ortanca | eş sg60 ortanca eski / yeni | fark ort eski / yeni | fark ortanca eski / yeni |
|---|---|---|---|---|
| ABD 2016-22 | +2,46 | +2,51 / +2,57 | +0,146 / +0,044 | -0,142 / -0,039 |
| ABD 2023 | +2,95 | +2,79 / +2,71 | +0,264 / -0,042 | -0,068 / -0,084 |
| ABD 2024-26 | +3,01 | +3,06 / +2,83 | +0,154 / -0,043 | -0,192 / -0,072 |

## Bilgi (2): yeni eşli fark, olayın oynaklık üçlüğüne göre (üç hücre birleşik)

| sg60 üçlüğü | n | yeni fark [%95] | aynı olaylarda eski fark |
|---|---|---|---|
| düşük | 4496 | -0,09 [-0,60; +0,44] | -0,86 [-1,72; -0,04] |
| orta | 5056 | +0,76 [-0,22; +1,77] | +0,74 [-0,43; +1,85] |
| yüksek | 5622 | +3,18 [+0,57; +5,64] | +3,94 [+1,53; +6,47] |

## Bilgi (3) ve (4)

- Her hücrede r60'ın üst %1'i çıkınca üç hücre: eski -0,42 [-1,47; +0,47], yeni -0,38 [-1,47; +0,53].
- Her hücrede r60'ın üst %2'i çıkınca üç hücre: eski -1,30 [-2,37; -0,41], yeni -1,23 [-2,35; -0,30].
- Eski - yeni (ortak örneklem), hücre başına: 2016-22 -0,39 - -0,53 = +0,14 (n 7680; eski tam -0,41); 2023 +2,76 - +3,22 = -0,46 (n 1917; eski tam +2,76); 2024-26 +3,80 - +3,67 = +0,13 (n 5330; eski tam +3,79).

## Düşen olaylar (yeni eş)

- 2016-22: 16 / 7696 (%0,2; sg60 yok 0, eş < 3 16); 2023: 0 / 1917 (%0,0; sg60 yok 0, eş < 3 0); 2024-26: 3 / 5333 (%0,1; sg60 yok 0, eş < 3 3).
- İkilik eşleme (düşen > %15 hücre): gerekmedi.

## Uç değer (r60 > 20 eş satırları)

- Olay havuzlarında r60 > 20 eş satırı: eski 30 (etkilenen olay 30), yeni 19 (19); r60 > 20 olay 0. Çıkarılınca üç hücre: eski +1,74 [+0,79; +2,70] (DÖNEMSEL ADAY), yeni +1,71 [+0,76; +2,66] (DÖNEMSEL ADAY).

## Denetim

- Sağlama (eski eş = Ç313 'ii', 1e-9): EVET; vektör eski eş = OC.oc_esli (maks fark 8.9e-16). sg60 gelecek denetimi 30 olay + 30 eş TUTTU.
- Öz denetim (satır dosyasından ayrı kod): 2023 n 1917 fark +3,224; 2024-26 n 5330 fark +3,669; hücre tablosuyla birebir: EVET; açık maske 30 olay (maks fark 8.3e-17).

## Sınırlar

- Evren bugün işlem görenler (batan yok; getiriler yukarı yanlı, eşler de aynı evrenden). Sektör listesi bugünkü; sektör momentumu eşlenmez.
- Oynaklık üçlüğü günün bütün havuzunda kurulur; hücre içi kalan oynaklık farkı bilgi (1)'de görülür.
