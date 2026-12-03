# RZ3 — RAPOR (sektör rüzgârı ABD; yöntem 3: eş havuzu V_ABD + sektörlü + rüzgârsız + mom x lik x sg60)

Koşu 2026-12-03 10:22:19 UTC; ön kayıt commit a80c0cb66e0f; süre 179.3 sn. Formasyonda 3. yöntem.

## KARAR: **TUTMADI** (mekanik: TUTMADI; eski eş DÖNEMSEL ADAY; RZ_OYN DÖNEMSEL ADAY)

- Yöntem 3 üç hücre: n 14731, -0,02 [-1,63; +1,36] puan; 2023 + 2024-26: n 7123, +1,20 [-0,91; +3,42]. Ters hücre: yok; z 1.64.
- Kalibrasyon (önce koştu; 200 plasebo): yöntem 3 'alt uç > 0' payı %0,0 (eşik %10), yanlılık -0,01 puan (eşik 0,5; sd +0,95); hücre başına yanlılık 2016-22 -0,07, 2023 +0,08, 2024-26 +0,05. Cetvel kusurlu: HAYIR.
- Yakalama (yöntem 3): +2 puan %97,0, +3,5 puan %100,0. Aynı plasebo RZ_OYN eşiyle: alarm %37,5, yanlılık +1,00.
- ADAY İZ değildir.

## Hücreler (r60 eşli fark, puan; [%95]; sıra-0,5 x100; ortanca)

| Hücre | eski (Ç313) | RZ_OYN | yöntem 3 | y3 sıra-0,5 | y3 ortanca |
|---|---|---|---|---|---|
| ABD 2016-22 | n 7696 -0,41 [-1,84; +0,79] | n 7680 -0,53 [-2,07; +0,66] | n 7608 -1,15 [-3,46; +0,51] | -1,0 | -1,47 |
| ABD 2023 | n 1917 +2,76 [-0,35; +5,78] | n 1917 +3,22 [+0,22; +6,05] | n 1893 +0,16 [-4,22; +3,89] | -0,0 | -1,38 |
| ABD 2024-26 | n 5333 +3,79 [+2,00; +5,72] | n 5330 +3,67 [+1,87; +5,53] | n 5230 +1,57 [-1,04; +4,13] | +0,1 | -2,03 |
| 2023+24-26 | +3,52 [+1,95; +5,17] | +3,55 [+2,08; +5,17] | +1,20 [-0,91; +3,42] | | |
| üç hücre (karar) | n 14946 +1,50 [+0,38; +2,58] | n 14927 +1,45 [+0,27; +2,54] | n 14731 -0,02 [-1,63; +1,36] | | |
| + dönemsiz 247 (bilgi; eski tanım) | n 15193 +1,44 [+0,31; +2,50] | n 15174 +1,41 [+0,28; +2,50] | n 14976 -0,04 [-1,54; +1,34] | | |

## Mutlak paylar (olay / yöntem 3 eşleri, eş ağırlıklı)

| Küme | Hücre | n olay | r60 >= +%50 | r60 <= -%33 | r60 > 0 |
|---|---|---|---|---|---|
| hepsi | 2016-22 | 7608 | %3,5 / %3,1 | %4,6 / %4,5 | %54,7 / %54,4 |
| hepsi | 2023 | 1893 | %5,6 / %3,7 | %5,9 / %3,8 | %48,9 / %54,5 |
| hepsi | 2024-26 | 5230 | %7,5 / %3,6 | %5,9 / %3,8 | %53,5 / %54,6 |
| hepsi | 2023+2024-26 | 7123 | %7,0 / %3,6 | %5,9 / %3,8 | %52,3 / %54,6 |
| oynak (sg60 >= 0,030) | 2016-22 | 2853 | %8,0 / %7,8 | %9,3 / %9,5 | %53,3 / %53,5 |
| oynak (sg60 >= 0,030) | 2023 | 927 | %10,1 / %10,5 | %9,8 / %9,5 | %45,4 / %48,9 |
| oynak (sg60 >= 0,030) | 2024-26 | 2608 | %13,3 / %9,4 | %9,9 / %9,0 | %53,2 / %53,2 |
| oynak (sg60 >= 0,030) | 2023+2024-26 | 3535 | %12,4 / %9,7 | %9,9 / %9,1 | %51,2 / %52,1 |

## Bilgi

- sg60 üçlüğüne göre (yöntem 3, üç hücre): düşük n 4349 -0,22 [-0,84; +0,36]; orta n 4956 +0,56 [-0,61; +1,73]; yüksek n 5426 -0,38 [-4,31; +2,85].
- Üst uç çıkınca (yöntem 3, üç hücre): üst %1 -1,80 [-3,28; -0,55]; üst %2 -2,63 [-4,15; -1,39].
- r60 > 20 eş satırı (yöntem 3 havuzlarında) 11; çıkarılınca üç hücre +0,48 [-0,72; +1,67] (TUTMADI).
- Düşen olay (eşi < 3): 2016-22 88 / 7696 (%1,1); 2023 24 / 1917 (%1,3); 2024-26 103 / 5333 (%1,9). sg60'sız eşleme (düşen > %15): gerekmedi.
- Sinyal günü t ile d-1 farklı olay: 5.

## Denetim

- Sağlama: eski eş = Ç313 'ii' True; RZ_OYN yeni = rz_oyn.json True; OC.oc_esli maks fark 8.9e-16. sg60 gelecek denetimi 30 olay + 30 eş TUTTU.
- Öz denetim (satır dosyası, ayrı kod): 2023 n 1893 +0,161; 2024-26 n 5230 +1,572; birebir True; açık maske 30 olay (maks 1.7e-16).

## Sınırlar

- Evren bugün işlem görenler (batan yok; yukarı yanlı). Sektör listesi bugünkü; sektör momentumu eşlenmez.
