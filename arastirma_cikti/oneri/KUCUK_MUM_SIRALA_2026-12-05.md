# DAHA KÜÇÜK MUMLU HİSSELER (DOJİ / GÖVDE ÖLÇÜSÜ) — karar günü 4 Aralık 2026

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_SIRALA_IS_TANIMI_2026-12-05.md. Kod: arastirma_cikti/oneri/kucuk_mum_sirala.py (`test`, `kos`, `pdf`).
Çıktılar: arastirma_cikti/oneri/kucuk_mum_sirala_2026-12-05.csv (4.681 hisse: BIST 587, ABD 4.094), arastirma_cikti/oneri/KUCUK_MUM_SIRALA_GRAFIK_2026-12-05.pdf (32 sayfa).
TARAMA / BETİMLEME. Getiri, yön, sonrası ÖLÇÜLMEDİ. Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez.

**Web teyidi:** iki pazarda da yapıldı (BIST 28 ad, ABD 28 ad). BIST'te 'temiz' = 4 Ara 2026 VBTS tablosunda ve bültenlerde bulgu yok; çağrı / işlem sırası kapalı için KAP sembol sayfası açılamadı (kesin yokluk değil). ABD'de 25 'temiz' adın kaynak adresi yok (web aramasında bulgu yok).

**Bilinen örnek uyarısı (§6):** TEHOL 6 Ara 2024 bu gövde ölçüsünde KÜÇÜK ÇIKMIYOR (D1 %1,20 = DEĞİL; D3 0,76 > BIST liste ortancası 0,55, aday olmazdı). TEHOL 13 Ara 2024 KÜÇÜK (D1 %0,56; D3 0,38; D4 %6) ve aday olurdu. Yani ölçü olumlu örneğin iki tarihinden birini tutuyor.

## 1. Düz yanıt

- Evet, var. Gövde (açılış-kapanış) ölçüsüyle 20'lik listeden daha küçük mumlu hisse: BIST havuzda 38, ABD havuzda 172. Ayrıca tarama dışında BIST 14, ABD 50.
- En küçükler (kendi geçmişine göre sıra): BIST ARSAN, INVES, ZRGYO, ALGYO, CLEBI; ABD RSG, OTIS, WM, MSI, CF.
- Neden listede değillerdi: havuzdaki 210 adayın 209'u haftalık 4 haftalık bölge şartından kaldı; 207'sinde son 4 haftanın en az 3'ü küçük değil (K4_SAY < 3), BIST PNSUT ve ABD CI'da kutu / en büyük hafta şartı. Yalnız ABD BCRX haftalık bölgeydi ama günlük boy şartından (G5_MED 1,12 > 0,75) kaldı.
- BIST'in 8'lik listesi gövde ölçüsünde küçük değil: liste ortancası gövde %1,46 (DEĞİL sınıfı), 8'in 5'i DEĞİL. Bu yüzden BIST adaylarının 8'i de DEĞİL sınıfında (listeden yine küçük). ABD liste ortancası %0,61.
- Web teyidinde 3 ABD adı sahte küçük mum çıktı ve ayıklandı: LIND ve HHS (bekleyen nakit devralma), GETYQ (NYSE işlemi durdurdu, listeden çıkış).
- PDF'te pazar başına ilk 15 aday var; BIST'te 23, ABD'de 157 aday gösterilmedi (csv'de). OZYSR BIST 16. sırada, PDF'te yok.
- Gözlem (sayı değil, yorum): ABD'nin en küçük gövdeli adlarının çoğu oynaklığı düşük büyük şirketler (RSG, WM, OTIS, MSI); gövde ölçüsü sakin büyük hisseleri öne çıkarıyor.

## Sayılar

| pazar | veri | havuz | tarama dışı | ayıklanan | havuz aday (DOJİ / KÜÇÜK / DEĞİL) | tarama dışı aday | REF_MED D1 / D3 / D4 |
|---|---|---|---|---|---|---|---|
| BIST | 587 | 429 | 158 | 24 (hepsi tarama dışı) | 38 (9 / 21 / 8) | 14 | %1,46 / 0,55 / %25 |
| ABD | 4.094 | 2.270 | 1.824 | 488 (havuz 27, dışı 461) | 172 (137 / 35 / 0) | 50 | %0,61 / 0,61 / %12 |

ABD REF_MED 11 liste hissesiyle hesaplandı: LCLN'nin D4'ü NA (önceki geçerli gün 133 < 150; yeni işlem gören hisse), pandas ortancası NA'yı atladı.


## 2. 20'lik liste (üç ölçü, havuzdaki sıra, sınıf)

### BIST — 20'lik liste
REF_MED: D1 1.457, D3 0.547, D4 0.252 (n 8)

| hisse | D1 % | sınıf | D3 | D4 | sıra D1 | sıra D3 | sıra D4 |
|---|---|---|---|---|---|---|---|
| TKFEN | 0,62 | KÜÇÜK | 0,33 | 0,06 | 16 | 12 | 12 |
| GSDHO | 0,78 | KÜÇÜK | 0,42 | 0,10 | 30 | 21 | 19 |
| AVGYO | 1,36 | DEĞİL | 0,44 | 0,15 | 108 | 28 | 32 |
| ENERY | 0,94 | KÜÇÜK | 0,53 | 0,22 | 43 | 44 | 49 |
| CELHA | 1,57 | DEĞİL | 0,60 | 0,28 | 138 | 56 | 69 |
| GSDDE | 1,55 | DEĞİL | 0,71 | 0,37 | 135 | 91 | 92 |
| KOCMT | 1,72 | DEĞİL | 0,56 | 0,50 | 164 | 51 | 158 |
| BLUME | 2,14 | DEĞİL | 0,92 | 0,54 | 232 | 151 | 173 |

### ABD — 20'lik liste
REF_MED: D1 0.606, D3 0.611, D4 0.122 (n 12)

| hisse | D1 % | sınıf | D3 | D4 | sıra D1 | sıra D3 | sıra D4 |
|---|---|---|---|---|---|---|---|
| DIN | 0,43 | DOJİ | 0,25 | 0,01 | 127 | 57 | 27 |
| MAS | 0,23 | DOJİ | 0,19 | 0,02 | 23 | 27 | 60 |
| SPGI | 0,39 | DOJİ | 0,38 | 0,07 | 95 | 148 | 159 |
| LH | 0,42 | DOJİ | 0,45 | 0,09 | 117 | 229 | 213 |
| MIAX | 0,60 | KÜÇÜK | 0,33 | 0,09 | 263 | 114 | 213 |
| PDM | 0,62 | KÜÇÜK | 0,59 | 0,12 | 287 | 421 | 276 |
| GILD | 0,72 | KÜÇÜK | 0,63 | 0,13 | 392 | 498 | 310 |
| SEB | 0,80 | KÜÇÜK | 0,64 | 0,19 | 488 | 518 | 419 |
| H | 0,85 | KÜÇÜK | 0,79 | 0,26 | 558 | 782 | 589 |
| IDA | 0,58 | KÜÇÜK | 0,74 | 0,34 | 248 | 688 | 758 |
| CARG | 1,21 | DEĞİL | 0,73 | 0,40 | 1024 | 675 | 896 |
| LCLN | 1,36 | DEĞİL | 0,97 | - | 1185 | 1077 |  |

## 3. DAHA KÜÇÜK ADAYLAR — havuz içi (sıra: D4, eşitlikte D1)

### BIST — DAHA KÜÇÜK ADAYLAR (havuz içi): 38
| # | hisse | D1 % | sınıf | D3 | D4 | sabit | neden listede değil | teyit |
|---|---|---|---|---|---|---|---|---|
| 1 | ARSAN | 0,33 | DOJİ | 0,17 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,96 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 2 | INVES | 0,38 | DOJİ | 0,31 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 3 | ZRGYO | 0,22 | DOJİ | 0,19 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,40 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 4 | ALGYO | 0,39 | DOJİ | 0,24 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,67 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 5 | CLEBI | 0,41 | DOJİ | 0,37 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,64 > 1,50; KUTU4 2,69 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 6 | GSRAY | 0,00 | DOJİ | 0,00 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,96 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 7 | LRSHO | 0,70 | KÜÇÜK | 0,44 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,46 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 8 | TURSG | 0,35 | DOJİ | 0,27 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,39 > 1,50; KUTU4 4,35 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 9 | SAYAS | 0,57 | KÜÇÜK | 0,19 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 3,72 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 10 | KLSYN | 0,54 | KÜÇÜK | 0,33 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,59 > 1,50; KUTU4 1,94 > 1,50 | temiz [https://www.hisse.net/haber/bigen-dstkf-ve-klsyn-hisselerine-tedbir-geldi-yarin-basliyor-107965] |
| 11 | KUTPO | 0,46 | DOJİ | 0,37 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,88 > 1,50; KUTU4 3,14 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 12 | EDIP | 0,66 | KÜÇÜK | 0,43 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,57 > 1,50; KUTU4 2,13 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 13 | USHOL | 0,99 | KÜÇÜK | 0,37 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 3,21 > 1,50; KUTU4 4,57 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 14 | GENTS | 0,72 | KÜÇÜK | 0,51 | 0,08 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 2,94 > 1,50; KUTU4 4,58 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 15 | CEOEM | 0,62 | KÜÇÜK | 0,32 | 0,08 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,81 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 16 | OZYSR | 0,62 | KÜÇÜK | 0,33 | 0,08 |  | haftalık bölge değil: K4_SAY 2 < 3 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 17 | FZLGY | 0,96 | KÜÇÜK | 0,31 | 0,08 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,28 > 1,50; KUTU4 2,93 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 18 | AKFIS | 0,56 | KÜÇÜK | 0,16 | 0,10 |  | haftalık bölge değil: K4_SAY 2 < 3 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 19 | DOFRB | 1,21 | DEĞİL | 0,41 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,54 > 1,50; KUTU4 2,45 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 20 | METRO | 0,82 | KÜÇÜK | 0,43 | 0,11 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,02 > 1,50 | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 21 | SELEC | 0,95 | KÜÇÜK | 0,29 | 0,12 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,08 > 1,50; KUTU4 4,12 > 1,50 |  |
| 22 | PNSUT | 0,49 | DOJİ | 0,34 | 0,13 |  | haftalık bölge değil: KUTU4 1,78 > 1,50 |  |
| 23 | OZGYO | 0,72 | KÜÇÜK | 0,50 | 0,14 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,60 > 1,50 |  |
| 24 | SANFM | 0,91 | KÜÇÜK | 0,43 | 0,14 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,60 > 1,50; KUTU4 2,08 > 1,50 |  |
| 25 | VBTYZ | 1,12 | DEĞİL | 0,46 | 0,14 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,37 > 1,50 |  |
| 26 | THYAO | 0,55 | KÜÇÜK | 0,53 | 0,15 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,65 > 1,50; KUTU4 1,91 > 1,50 |  |
| 27 | BOBET | 0,63 | KÜÇÜK | 0,42 | 0,15 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,70 > 1,50 |  |
| 28 | BORLS | 1,35 | DEĞİL | 0,44 | 0,16 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,12 > 1,50 |  |
| 29 | ERCB | 0,86 | KÜÇÜK | 0,50 | 0,17 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,87 > 1,50 |  |
| 30 | ULUSE | 1,32 | DEĞİL | 0,54 | 0,17 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 2,30 > 1,50 |  |
| 31 | EGPRO | 0,94 | KÜÇÜK | 0,51 | 0,17 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 2,19 > 1,50; KUTU4 2,37 > 1,50 |  |
| 32 | PETUN | 0,70 | KÜÇÜK | 0,52 | 0,18 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 2,11 > 1,50 |  |
| 33 | FMIZP | 0,84 | KÜÇÜK | 0,54 | 0,19 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,47 > 1,50 |  |
| 34 | FRIGO | 1,27 | DEĞİL | 0,47 | 0,19 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,64 > 1,50 |  |
| 35 | TARKM | 1,12 | DEĞİL | 0,54 | 0,20 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,82 > 1,50 |  |
| 36 | SERNT | 1,04 | DEĞİL | 0,50 | 0,21 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,53 > 1,50 |  |
| 37 | AZTEK | 0,98 | KÜÇÜK | 0,53 | 0,21 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,04 > 1,50; KUTU4 4,27 > 1,50 |  |
| 38 | BALSU | 1,17 | DEĞİL | 0,38 | 0,24 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,59 > 1,50 |  |

### ABD — DAHA KÜÇÜK ADAYLAR (havuz içi): 172
| # | hisse | D1 % | sınıf | D3 | D4 | sabit | neden listede değil | teyit |
|---|---|---|---|---|---|---|---|---|
| 1 | RSG | 0,02 | DOJİ | 0,04 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3 | temiz |
| 2 | OTIS | 0,08 | DOJİ | 0,10 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3 | temiz |
| 3 | WM | 0,09 | DOJİ | 0,17 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,51 > 1,50 | temiz |
| 4 | MSI | 0,10 | DOJİ | 0,12 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,28 > 1,50 | temiz |
| 5 | CF | 0,12 | DOJİ | 0,09 | 0,00 |  | haftalık bölge değil: K4_SAY 2 < 3 | temiz |
| 6 | CRC | 0,14 | DOJİ | 0,13 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,64 > 1,50; KUTU4 2,44 > 1,50 | temiz |
| 7 | NI | 0,16 | DOJİ | 0,20 | 0,00 |  | haftalık bölge değil: K4_SAY 2 < 3 | temiz |
| 8 | HWKN | 0,16 | DOJİ | 0,14 | 0,00 |  | haftalık bölge değil: K4_SAY 2 < 3 | temiz |
| 9 | HRMY | 0,20 | DOJİ | 0,15 | 0,00 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,63 > 1,50 | temiz |
| 10 | OSCR | 0,20 | DOJİ | 0,09 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,72 > 1,50; KUTU4 3,28 > 1,50 | temiz |
| 11 | NESR | 0,25 | DOJİ | 0,12 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,59 > 1,50; KUTU4 2,13 > 1,50 | temiz |
| 12 | PURR | 0,25 | DOJİ | 0,08 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,53 > 1,50 | temiz |
| 13 | VIR | 0,30 | DOJİ | 0,12 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 4,29 > 1,50; KUTU4 5,45 > 1,50 | temiz |
| 14 | IMMX | 0,38 | DOJİ | 0,13 | 0,00 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,63 > 1,50 | temiz |
| 15 | ESTC | 0,53 | KÜÇÜK | 0,26 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,76 > 1,50; KUTU4 2,11 > 1,50 | temiz |
| 16 | OUT | 0,09 | DOJİ | 0,12 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,87 > 1,50; KUTU4 1,91 > 1,50 | temiz |
| 17 | CNQ | 0,17 | DOJİ | 0,18 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,22 > 1,50; KUTU4 2,45 > 1,50 | temiz |
| 18 | RYAN | 0,20 | DOJİ | 0,13 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3 | temiz |
| 19 | FIGR | 0,23 | DOJİ | 0,07 | 0,00 |  | haftalık bölge değil: K4_SAY 1 < 3 | temiz |
| 20 | DEC | 0,24 | DOJİ | 0,17 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,71 > 1,50 |  |
| 21 | PSX | 0,36 | DOJİ | 0,28 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,60 > 1,50; KUTU4 2,17 > 1,50 |  |
| 22 | MAMA | 0,44 | DOJİ | 0,25 | 0,00 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,15 > 1,50; KUTU4 3,02 > 1,50 |  |
| 23 | L | 0,13 | DOJİ | 0,23 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,68 > 1,50 |  |
| 24 | MLM | 0,26 | DOJİ | 0,24 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,41 > 1,50 |  |
| 25 | CMBT | 0,27 | DOJİ | 0,23 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,02 > 1,50 |  |
| 26 | PTLO | 0,32 | DOJİ | 0,15 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,09 > 1,50 |  |
| 27 | AWI | 0,32 | DOJİ | 0,32 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,16 > 1,50; KUTU4 2,42 > 1,50 |  |
| 28 | ATLC | 0,35 | DOJİ | 0,23 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,05 > 1,50; KUTU4 3,13 > 1,50 |  |
| 29 | MGTX | 0,45 | DOJİ | 0,21 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,55 > 1,50; KUTU4 1,81 > 1,50 |  |
| 30 | DFTX | 0,51 | KÜÇÜK | 0,24 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,63 > 1,50; KUTU4 1,98 > 1,50 |  |
| 31 | NXE | 0,54 | KÜÇÜK | 0,32 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,91 > 1,50; KUTU4 3,13 > 1,50 |  |
| 32 | IOVA | 0,56 | KÜÇÜK | 0,18 | 0,01 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,91 > 1,50 |  |
| 33 | SSNC | 0,14 | DOJİ | 0,16 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,61 > 1,50; KUTU4 1,55 > 1,50 |  |
| 34 | RYTM | 0,23 | DOJİ | 0,16 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,06 > 1,50; KUTU4 2,16 > 1,50 |  |
| 35 | DOV | 0,25 | DOJİ | 0,25 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,91 > 1,50; KUTU4 2,30 > 1,50 |  |
| 36 | ABBV | 0,25 | DOJİ | 0,31 | 0,01 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 37 | IRM | 0,27 | DOJİ | 0,23 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,89 > 1,50; KUTU4 2,11 > 1,50 |  |
| 38 | GTX | 0,28 | DOJİ | 0,22 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,51 > 1,50 |  |
| 39 | NBIX | 0,29 | DOJİ | 0,25 | 0,01 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,06 > 1,50; KUTU4 2,65 > 1,50 |  |
| 40 | LOGI | 0,30 | DOJİ | 0,23 | 0,01 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 41 | MAR | 0,16 | DOJİ | 0,20 | 0,02 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 42 | ROP | 0,18 | DOJİ | 0,19 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,65 > 1,50 |  |
| 43 | CLH | 0,19 | DOJİ | 0,28 | 0,02 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,62 > 1,50; KUTU4 1,85 > 1,50 |  |
| 44 | NMM | 0,22 | DOJİ | 0,19 | 0,02 |  | haftalık bölge değil: K4_SAY 2 < 3; K4_MAX 1,53 > 1,50; KUTU4 1,68 > 1,50 |  |
| 45 | KN | 0,52 | KÜÇÜK | 0,33 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,76 > 1,50; KUTU4 1,99 > 1,50 |  |
| 46 | ALGT | 0,60 | KÜÇÜK | 0,30 | 0,02 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 47 | AWR | 0,16 | DOJİ | 0,24 | 0,02 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 48 | HII | 0,34 | DOJİ | 0,32 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,87 > 1,50; KUTU4 2,15 > 1,50 |  |
| 49 | MTUS | 0,42 | DOJİ | 0,27 | 0,02 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,82 > 1,50 |  |
| 50 | KMT | 0,43 | DOJİ | 0,27 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,67 > 1,50; KUTU4 2,35 > 1,50 |  |
| 51 | JBI | 0,51 | KÜÇÜK | 0,28 | 0,02 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 4,74 > 1,50; KUTU4 5,38 > 1,50 |  |
| 52 | HPQ | 0,54 | KÜÇÜK | 0,31 | 0,02 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,59 > 1,50 |  |
| 53 | ITW | 0,18 | DOJİ | 0,22 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,74 > 1,50 |  |
| 54 | FSK | 0,26 | DOJİ | 0,22 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,84 > 1,50; KUTU4 2,03 > 1,50 |  |
| 55 | WH | 0,29 | DOJİ | 0,25 | 0,02 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 56 | TPC | 0,38 | DOJİ | 0,27 | 0,02 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,69 > 1,50; KUTU4 1,96 > 1,50 |  |
| 57 | CAKE | 0,43 | DOJİ | 0,29 | 0,02 |  | haftalık bölge değil: K4_SAY 2 < 3; K4_MAX 1,58 > 1,50; KUTU4 1,98 > 1,50 |  |
| 58 | LBTYA | 0,48 | DOJİ | 0,38 | 0,02 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 59 | MMM | 0,24 | DOJİ | 0,26 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,00 > 1,50 |  |
| 60 | CAT | 0,24 | DOJİ | 0,18 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,90 > 1,50; KUTU4 2,08 > 1,50 |  |
| 61 | ALB | 0,39 | DOJİ | 0,25 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,59 > 1,50; KUTU4 2,88 > 1,50 |  |
| 62 | FOXF | 0,40 | DOJİ | 0,27 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,91 > 1,50 |  |
| 63 | FCX | 0,45 | DOJİ | 0,37 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,89 > 1,50; KUTU4 3,68 > 1,50 |  |
| 64 | OII | 0,49 | DOJİ | 0,32 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,75 > 1,50 |  |
| 65 | MOD | 0,54 | KÜÇÜK | 0,24 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 2,43 > 1,50; KUTU4 2,51 > 1,50 |  |
| 66 | UVSP | 0,23 | DOJİ | 0,32 | 0,03 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 2,17 > 1,50 |  |
| 67 | FTDR | 0,26 | DOJİ | 0,26 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,12 > 1,50 |  |
| 68 | BKNG | 0,27 | DOJİ | 0,18 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,59 > 1,50; KUTU4 2,00 > 1,50 |  |
| 69 | UMH | 0,28 | DOJİ | 0,39 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,77 > 1,50 |  |
| 70 | PR | 0,36 | DOJİ | 0,30 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,69 > 1,50; KUTU4 1,85 > 1,50 |  |
| 71 | ISRG | 0,37 | DOJİ | 0,33 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,79 > 1,50; KUTU4 2,28 > 1,50 |  |
| 72 | FELE | 0,38 | DOJİ | 0,45 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,61 > 1,50 |  |
| 73 | IT | 0,46 | DOJİ | 0,26 | 0,03 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 74 | BCRX | 0,53 | KÜÇÜK | 0,31 | 0,03 |  | günlük boy şartı: G5_MED 1,12 > 0,75 |  |
| 75 | MPC | 0,55 | KÜÇÜK | 0,42 | 0,03 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,69 > 1,50; KUTU4 2,86 > 1,50 |  |
| 76 | UVE | 0,32 | DOJİ | 0,38 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 77 | FWONA | 0,33 | DOJİ | 0,31 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3 |  |
| 78 | RVMD | 0,40 | DOJİ | 0,26 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,24 > 1,50; KUTU4 2,71 > 1,50 |  |
| 79 | CDNA | 0,50 | DOJİ | 0,24 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,04 > 1,50 |  |
| 80 | RGR | 0,26 | DOJİ | 0,26 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,96 > 1,50; KUTU4 2,06 > 1,50 |  |
| 81 | LUV | 0,30 | DOJİ | 0,21 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3 |  |
| 82 | XERS | 0,38 | DOJİ | 0,21 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,12 > 1,50 |  |
| 83 | WKC | 0,46 | DOJİ | 0,51 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,74 > 1,50 |  |
| 84 | SPOT | 0,46 | DOJİ | 0,29 | 0,04 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 85 | DOLE | 0,46 | DOJİ | 0,49 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 3,85 > 1,50; KUTU4 4,03 > 1,50 |  |
| 86 | DXC | 0,60 | KÜÇÜK | 0,35 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 87 | ALX | 0,31 | DOJİ | 0,34 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,82 > 1,50 |  |
| 88 | PRG | 0,38 | DOJİ | 0,25 | 0,04 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,25 > 1,50 |  |
| 89 | NE | 0,38 | DOJİ | 0,27 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,73 > 1,50; KUTU4 2,67 > 1,50 |  |
| 90 | ABNB | 0,38 | DOJİ | 0,35 | 0,04 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,86 > 1,50; KUTU4 2,81 > 1,50 |  |
| 91 | TXNM | 0,05 | DOJİ | 0,27 | 0,05 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 2,23 > 1,50 |  |
| 92 | ASH | 0,35 | DOJİ | 0,34 | 0,05 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,52 > 1,50 |  |
| 93 | MSA | 0,35 | DOJİ | 0,41 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,60 > 1,50; KUTU4 2,57 > 1,50 |  |
| 94 | BR | 0,39 | DOJİ | 0,38 | 0,05 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,92 > 1,50 |  |
| 95 | CGAU | 0,41 | DOJİ | 0,31 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,23 > 1,50; KUTU4 3,24 > 1,50 |  |
| 96 | PLMR | 0,45 | DOJİ | 0,35 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,70 > 1,50 |  |
| 97 | SCCO | 0,45 | DOJİ | 0,41 | 0,05 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 2,29 > 1,50; KUTU4 3,41 > 1,50 |  |
| 98 | FIS | 0,46 | DOJİ | 0,32 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,25 > 1,50; KUTU4 2,52 > 1,50 |  |
| 99 | ICL | 0,23 | DOJİ | 0,26 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,86 > 1,50; KUTU4 2,79 > 1,50 |  |
| 100 | CR | 0,29 | DOJİ | 0,31 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,13 > 1,50 |  |
| 101 | EBAY | 0,34 | DOJİ | 0,30 | 0,05 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,78 > 1,50 |  |
| 102 | XHR | 0,40 | DOJİ | 0,49 | 0,05 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 103 | BTG | 0,42 | DOJİ | 0,28 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,22 > 1,50; KUTU4 3,56 > 1,50 |  |
| 104 | TRUP | 0,56 | KÜÇÜK | 0,35 | 0,05 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,72 > 1,50 |  |
| 105 | URBN | 0,33 | DOJİ | 0,23 | 0,06 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,57 > 1,50; KUTU4 3,73 > 1,50 |  |
| 106 | AMT | 0,34 | DOJİ | 0,36 | 0,06 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 107 | ICE | 0,34 | DOJİ | 0,43 | 0,06 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 108 | HGTY | 0,39 | DOJİ | 0,33 | 0,06 |  | haftalık bölge değil: K4_SAY 2 < 3; K4_MAX 2,33 > 1,50; KUTU4 2,94 > 1,50 |  |
| 109 | MSEX | 0,39 | DOJİ | 0,47 | 0,06 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,75 > 1,50 |  |
| 110 | TRI | 0,42 | DOJİ | 0,27 | 0,06 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 111 | CRAI | 0,47 | DOJİ | 0,39 | 0,06 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,56 > 1,50 |  |
| 112 | EQT | 0,50 | KÜÇÜK | 0,52 | 0,06 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,78 > 1,50 |  |
| 113 | UNP | 0,24 | DOJİ | 0,32 | 0,06 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,57 > 1,50; KUTU4 1,53 > 1,50 |  |
| 114 | HLT | 0,29 | DOJİ | 0,35 | 0,06 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,53 > 1,50 |  |
| 115 | AVGO | 0,39 | DOJİ | 0,30 | 0,06 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,59 > 1,50; KUTU4 3,34 > 1,50 |  |
| 116 | NOG | 0,50 | DOJİ | 0,30 | 0,06 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,59 > 1,50; KUTU4 2,05 > 1,50 |  |
| 117 | NTST | 0,37 | DOJİ | 0,42 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,62 > 1,50; KUTU4 2,13 > 1,50 |  |
| 118 | GIC | 0,39 | DOJİ | 0,51 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,85 > 1,50; KUTU4 1,79 > 1,50 |  |
| 119 | GRC | 0,42 | DOJİ | 0,38 | 0,07 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,72 > 1,50 |  |
| 120 | CI | 0,43 | DOJİ | 0,44 | 0,07 |  | haftalık bölge değil: K4_MAX 2,32 > 1,50; KUTU4 2,37 > 1,50 |  |
| 121 | COP | 0,48 | DOJİ | 0,54 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,55 > 1,50 |  |
| 122 | CMCO | 0,57 | KÜÇÜK | 0,25 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,73 > 1,50; KUTU4 2,13 > 1,50 |  |
| 123 | ATRO | 0,59 | KÜÇÜK | 0,37 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,78 > 1,50 |  |
| 124 | OVV | 0,27 | DOJİ | 0,27 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,65 > 1,50; KUTU4 1,87 > 1,50 |  |
| 125 | CVE | 0,31 | DOJİ | 0,27 | 0,07 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 126 | CSR | 0,34 | DOJİ | 0,38 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 127 | APA | 0,40 | DOJİ | 0,32 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,52 > 1,50; KUTU4 1,71 > 1,50 |  |
| 128 | AMCR | 0,42 | DOJİ | 0,46 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,51 > 1,50; KUTU4 1,70 > 1,50 |  |
| 129 | VRSK | 0,52 | KÜÇÜK | 0,45 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 130 | ACT | 0,29 | DOJİ | 0,36 | 0,07 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,06 > 1,50 |  |
| 131 | BVS | 0,47 | DOJİ | 0,26 | 0,07 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 132 | HURN | 0,52 | KÜÇÜK | 0,37 | 0,08 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,83 > 1,50 |  |
| 133 | ATMU | 0,53 | KÜÇÜK | 0,47 | 0,08 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,52 > 1,50 |  |
| 134 | SAH | 0,54 | KÜÇÜK | 0,31 | 0,08 |  | haftalık bölge değil: K4_SAY 0 < 3 |  |
| 135 | IVZ | 0,55 | KÜÇÜK | 0,53 | 0,08 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,88 > 1,50; KUTU4 2,07 > 1,50 |  |
| 136 | EE | 0,56 | KÜÇÜK | 0,39 | 0,08 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,16 > 1,50; KUTU4 2,48 > 1,50 |  |
| 137 | PTEN | 0,57 | KÜÇÜK | 0,32 | 0,08 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,51 > 1,50; KUTU4 1,98 > 1,50 |  |
| 138 | GNW | 0,26 | DOJİ | 0,33 | 0,08 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,42 > 1,50; KUTU4 3,69 > 1,50 |  |
| 139 | RNR | 0,30 | DOJİ | 0,43 | 0,08 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,70 > 1,50; KUTU4 2,48 > 1,50 |  |
| 140 | BTE | 0,50 | DOJİ | 0,41 | 0,08 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,11 > 1,50 |  |
| 141 | ESTA | 0,58 | KÜÇÜK | 0,36 | 0,08 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,51 > 1,50 |  |
| 142 | AIT | 0,34 | DOJİ | 0,40 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,66 > 1,50; KUTU4 2,14 > 1,50 |  |
| 143 | CRGY | 0,46 | DOJİ | 0,30 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,78 > 1,50; KUTU4 2,19 > 1,50 |  |
| 144 | PAY | 0,60 | KÜÇÜK | 0,40 | 0,09 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 145 | MAA | 0,28 | DOJİ | 0,41 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,51 > 1,50; KUTU4 1,82 > 1,50 |  |
| 146 | GD | 0,36 | DOJİ | 0,50 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,95 > 1,50; KUTU4 2,95 > 1,50 |  |
| 147 | CPB | 0,50 | KÜÇÜK | 0,41 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,81 > 1,50 |  |
| 148 | BV | 0,43 | DOJİ | 0,36 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 4,29 > 1,50; KUTU4 6,53 > 1,50 |  |
| 149 | CAE | 0,45 | DOJİ | 0,40 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,67 > 1,50; KUTU4 2,59 > 1,50 |  |
| 150 | GXO | 0,50 | DOJİ | 0,41 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,83 > 1,50; KUTU4 2,20 > 1,50 |  |
| 151 | AMRZ | 0,53 | KÜÇÜK | 0,48 | 0,09 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,58 > 1,50; KUTU4 1,96 > 1,50 |  |
| 152 | LYV | 0,49 | DOJİ | 0,56 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,10 > 1,50 |  |
| 153 | GIL | 0,49 | DOJİ | 0,35 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,74 > 1,50 |  |
| 154 | FHI | 0,49 | DOJİ | 0,50 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,21 > 1,50; KUTU4 2,53 > 1,50 |  |
| 155 | WLY | 0,51 | KÜÇÜK | 0,40 | 0,10 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,74 > 1,50; KUTU4 2,14 > 1,50 |  |
| 156 | CRCT | 0,58 | KÜÇÜK | 0,45 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,62 > 1,50; KUTU4 2,12 > 1,50 |  |
| 157 | TTE | 0,33 | DOJİ | 0,47 | 0,10 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,67 > 1,50; KUTU4 1,96 > 1,50 |  |
| 158 | CWST | 0,42 | DOJİ | 0,43 | 0,10 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,88 > 1,50; KUTU4 2,02 > 1,50 |  |
| 159 | F | 0,57 | KÜÇÜK | 0,42 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 1,71 > 1,50 |  |
| 160 | REPX | 0,59 | KÜÇÜK | 0,54 | 0,10 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,85 > 1,50; KUTU4 2,31 > 1,50 |  |
| 161 | TRNO | 0,29 | DOJİ | 0,45 | 0,11 |  | haftalık bölge değil: K4_SAY 0 < 3 |  |
| 162 | KRP | 0,35 | DOJİ | 0,44 | 0,11 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 2,37 > 1,50; KUTU4 3,25 > 1,50 |  |
| 163 | LIN | 0,39 | DOJİ | 0,55 | 0,11 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 1,59 > 1,50 |  |
| 164 | IR | 0,53 | KÜÇÜK | 0,51 | 0,11 |  | haftalık bölge değil: K4_SAY 1 < 3; KUTU4 2,01 > 1,50 |  |
| 165 | STLA | 0,57 | KÜÇÜK | 0,35 | 0,11 |  | haftalık bölge değil: K4_SAY 0 < 3; K4_MAX 1,89 > 1,50; KUTU4 3,55 > 1,50 |  |
| 166 | NDSN | 0,34 | DOJİ | 0,49 | 0,11 |  | haftalık bölge değil: K4_SAY 0 < 3; KUTU4 2,24 > 1,50 |  |
| 167 | TXT | 0,49 | DOJİ | 0,50 | 0,11 |  | haftalık bölge değil: K4_SAY 1 < 3; K4_MAX 1,85 > 1,50; KUTU4 1,98 > 1,50 |  |
| 168 | CMS | 0,35 | DOJİ | 0,47 | 0,12 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 169 | IRT | 0,40 | DOJİ | 0,47 | 0,12 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |
| 170 | GHC | 0,41 | DOJİ | 0,48 | 0,12 |  | haftalık bölge değil: K4_SAY 1 < 3 |  |
| 171 | SBUX | 0,50 | KÜÇÜK | 0,53 | 0,12 |  | haftalık bölge değil: K4_SAY 2 < 3; KUTU4 1,59 > 1,50 |  |
| 172 | HAE | 0,56 | KÜÇÜK | 0,59 | 0,12 |  | haftalık bölge değil: K4_SAY 2 < 3 |  |

## 4. Tarama dışı adaylar (havuzda değil; ayrı tablo)

### BIST — Tarama dışı adaylar: 14
| # | hisse | D1 % | sınıf | D3 | D4 | sabit | neden listede değil | teyit |
|---|---|---|---|---|---|---|---|---|
| 1 | MNDTR | 0,35 | DOJİ | 0,33 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 2 | CMENT | 0,22 | DOJİ | 0,20 | 0,00 |  | tarama dışı: haftalık ölçülemedi (karar_gecersiz); likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 3 | COSMO | 0,53 | KÜÇÜK | 0,26 | 0,01 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 4 | HUBVC | 0,48 | DOJİ | 0,24 | 0,02 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 5 | VKFYO | 0,48 | DOJİ | 0,25 | 0,03 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 6 | ERSU | 0,81 | KÜÇÜK | 0,37 | 0,08 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 7 | KLNMA | 0,30 | DOJİ | 0,27 | 0,08 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 8 | GRNYO | 0,90 | KÜÇÜK | 0,43 | 0,08 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz [https://rotaborsa.com/tedbirli-hisseler/] |
| 9 | BEYAZ | 0,72 | KÜÇÜK | 0,36 | 0,10 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 10 | QNBFK | 0,50 | DOJİ | 0,32 | 0,12 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 11 | AYES | 0,62 | KÜÇÜK | 0,27 | 0,12 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 12 | ETYAT | 1,11 | DEĞİL | 0,43 | 0,15 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 13 | IZINV | 0,94 | KÜÇÜK | 0,47 | 0,22 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 14 | SASA | 0,74 | KÜÇÜK | 0,53 | 0,22 |  | tarama dışı: haftalık ölçülemedi (karar_gecersiz) |  |

### ABD — Tarama dışı adaylar: 50
| # | hisse | D1 % | sınıf | D3 | D4 | sabit | neden listede değil | teyit |
|---|---|---|---|---|---|---|---|---|
| 1 | UAVS | 0,00 | DOJİ | 0,00 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz |
| 2 | COCH | 0,14 | DOJİ | 0,06 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz |
| 3 | RNGR | 0,18 | DOJİ | 0,14 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz |
| 4 | AMWL | 0,28 | DOJİ | 0,12 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz |
| 5 | CURLF | 0,28 | DOJİ | 0,11 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz |
| 6 | MYPS | 0,39 | DOJİ | 0,16 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) | temiz |
| 7 | FHTX | 0,44 | DOJİ | 0,19 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 8 | CREX | 0,49 | DOJİ | 0,21 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 9 | UNCY | 0,50 | KÜÇÜK | 0,22 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 10 | REFR | 0,00 | DOJİ | 0,00 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 11 | LIQT | 0,00 | DOJİ | 0,00 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 12 | AGPU | 0,49 | DOJİ | 0,15 | 0,00 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 13 | IKT | 0,00 | DOJİ | 0,00 | 0,01 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 14 | JRSH | 0,27 | DOJİ | 0,15 | 0,01 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 15 | SGC | 0,29 | DOJİ | 0,21 | 0,01 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 16 | SMID | 0,38 | DOJİ | 0,23 | 0,01 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 17 | MPTI | 0,39 | DOJİ | 0,20 | 0,01 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 18 | INFU | 0,34 | DOJİ | 0,26 | 0,02 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 19 | OSG | 0,45 | DOJİ | 0,29 | 0,02 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 20 | GPOX | 0,00 | DOJİ | 0,00 | 0,02 |  | tarama dışı: haftalık ölçülemedi (karar_gecersiz); likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 21 | TLSI | 0,41 | DOJİ | 0,14 | 0,02 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 22 | ULH | 0,53 | KÜÇÜK | 0,20 | 0,02 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 23 | PRTA | 0,58 | KÜÇÜK | 0,33 | 0,02 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 24 | DVLT | 0,00 | DOJİ | 0,00 | 0,03 |  | tarama dışı: haftalık ölçülemedi (karar_gecersiz); likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 25 | AMCX | 0,42 | DOJİ | 0,32 | 0,03 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 26 | COHN | 0,45 | DOJİ | 0,27 | 0,03 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 27 | AMPY | 0,56 | KÜÇÜK | 0,39 | 0,03 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 28 | RMSL | 0,00 | DOJİ | 0,00 | 0,03 |  | tarama dışı: haftalık ölçülemedi (pencere_yok); likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 29 | KRMD | 0,56 | KÜÇÜK | 0,36 | 0,04 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 30 | BCYC | 0,59 | KÜÇÜK | 0,31 | 0,04 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 31 | INR | 0,57 | KÜÇÜK | 0,34 | 0,04 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 32 | HRZN | 0,30 | DOJİ | 0,22 | 0,04 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 33 | CZFS | 0,41 | DOJİ | 0,42 | 0,04 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 34 | BNBX | 0,00 | DOJİ | 0,00 | 0,05 |  | tarama dışı: haftalık ölçülemedi (karar_gecersiz); likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 35 | VNRX | 0,00 | DOJİ | 0,00 | 0,06 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 36 | XMAX | 0,30 | DOJİ | 0,22 | 0,06 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 37 | CWGL | 0,27 | DOJİ | 0,28 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 38 | FCCO | 0,35 | DOJİ | 0,42 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 39 | FRAF | 0,44 | DOJİ | 0,57 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 40 | MOV | 0,54 | KÜÇÜK | 0,47 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 41 | PBFS | 0,34 | DOJİ | 0,39 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 42 | NC | 0,55 | KÜÇÜK | 0,46 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 43 | AITX | 0,00 | DOJİ | 0,00 | 0,07 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 44 | NKSH | 0,29 | DOJİ | 0,33 | 0,08 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 45 | TIPT | 0,23 | DOJİ | 0,34 | 0,09 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 46 | BYFC | 0,29 | DOJİ | 0,27 | 0,09 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 47 | LOCO | 0,39 | DOJİ | 0,39 | 0,09 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 48 | ACU | 0,38 | DOJİ | 0,40 | 0,10 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 49 | FXB | 0,06 | DOJİ | 0,49 | 0,11 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |
| 50 | EML | 0,52 | KÜÇÜK | 0,28 | 0,11 |  | tarama dışı: likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $) |  |

## 5. Ayıklananlar ve teyit kaynakları

Ayıklama nedenleri (bir hissede birden çok olabilir): BIST 24 (devralma süzgeci 10; son geçerli gün karar günü değil 12; D3 NA 2; D4 NA 2; bölge csv'sinde yok 1). ABD 488 (devralma süzgeci 193; son geçerli gün 271; D3 NA 244; D4 NA 310; kucuk_mum_devralma.csv teyitli devralma 21; web teyidi 3). Sabit fiyat şüphesi (SABIT_SUPHE) taşıyan aday yok.

Web teyidinde ayıklanan 3 ad (kucuk_mum_devralma.csv'ye eklendi, etiket 'hayır'):

| hisse | tür | ilan | kaynak (WebFetch ile açıldı, 5 Ara 2026) | not |
|---|---|---|---|---|
| LIND | devralma | 2026-11-30 | https://finviz.com/news/427739/lindblad-expeditions-announces-agreement-to-be-acquired-by-advance | Advance (Latitude Parent), 41,00 $ nakit; kapanış 2027 ilkbahar; şirket duyurusunun yeniden yayını |
| HHS | devralma | 2026-12-02 | https://finviz.com/news/429063/harte-hanks-enters-into-agreement-to-be-acquired-by-stran-company-for-460-per-share-in-cash | Stran & Company, 4,60 $ nakit; kapanış 2027 Ç1; şirket duyurusunun yeniden yayını |
| GETYQ | listeden çıkış | 2026-09-29 | https://ppc.land/nyse-halts-getty-images-trading-after-shares-fall-to-12-cents/ | NYSE işlemi durdurdu, delisting süreci (ikincil kaynak) |

Teyidi 'temiz' çıkan adlar: BIST 28 (kaynak: rotaborsa.com/tedbirli-hisseler, 4 Ara 2026 VBTS tablosu; KLSYN için hisse.net 19.11.2026: açığa satış + kredili işlem yasağı 20.11-18.12.2026, tek fiyat / brüt takas yok, sabit fiyat yaratmaz; AKFIS için gcmyatirim 3 Ara bülteni). ABD 25 (web aramasında bekleyen devralma / SPAC / listeden çıkış bulgusu yok; kaynak adresi yok). 'Temiz' = bulgu yok, kesin yokluk değil.

Teyide girmeyen adaylar (BIST havuz 21.-38., BIST dışı 9.-14., ABD havuz 20.-172., ABD dışı 7.-50.) PDF'e girmedi; csv'de teyit_girdi = False.

### BIST — Ayıklananlar: 24
| hisse | grup | neden | teyit |
|---|---|---|---|
| BALAT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CRDFA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| DUNYH | tarama_disi | son geçerli gün karar günü değil (2025-10-06) |  |
| EUHOL | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| GUNDG | tarama_disi | son geçerli gün karar günü değil (2026-11-20) |  |
| IHLGM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| ISBTR | tarama_disi | son geçerli gün karar günü değil (2026-12-01) |  |
| IZFAS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| KARCL | tarama_disi | D3 NA (oran: önceki geçerli gün 63 < 100; yüzde: önceki geçerli gün 63 < 150); D4 NA (oran: önceki geçerli gün 63 < 100; yüzde: önceki geçerli gün 63 < 150) |  |
| KGYO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| KRGYO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| KUYAS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| MARTI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| MEPET | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| ORMA | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| PEKGY | tarama_disi | son geçerli gün karar günü değil (2026-11-20) |  |
| PRKAB | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| TERA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-09-16) |  |
| TKNKA | tarama_disi | D3 NA (oran: önceki geçerli gün 57 < 100; yüzde: önceki geçerli gün 57 < 150); D4 NA (oran: önceki geçerli gün 57 < 100; yüzde: önceki geçerli gün 57 < 150) |  |
| TRHOL | tarama_disi | son geçerli gün karar günü değil (2026-11-26) |  |
| TRILC | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| USAK | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| XU100 | tarama_disi | bölge csv'sinde yok (evren dışı / endeks) |  |
| YYAPI | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |

### ABD — Ayıklananlar: 488
| hisse | grup | neden | teyit |
|---|---|---|---|
| AADX | havuz | D4 NA (yüzde: önceki geçerli gün 124 < 150) |  |
| BILL | havuz | teyitli devralma (kucuk_mum_devralma.csv) |  |
| BXDC | havuz | D4 NA (yüzde: önceki geçerli gün 137 < 150) |  |
| CART | havuz | teyitli devralma (kucuk_mum_devralma.csv) |  |
| CBRS | havuz | D4 NA (yüzde: önceki geçerli gün 137 < 150) |  |
| EROC | havuz | D4 NA (yüzde: önceki geçerli gün 119 < 150) |  |
| EROK | havuz | D4 NA (yüzde: önceki geçerli gün 137 < 150) |  |
| FDXF | havuz | D4 NA (yüzde: önceki geçerli gün 129 < 150) |  |
| FRVO | havuz | D4 NA (yüzde: önceki geçerli gün 138 < 150) |  |
| GMRS | havuz | D4 NA (yüzde: önceki geçerli gün 138 < 150) |  |
| HAWK | havuz | D4 NA (yüzde: önceki geçerli gün 142 < 150) |  |
| HONA | havuz | D4 NA (yüzde: önceki geçerli gün 115 < 150) |  |
| INIO | havuz | D4 NA (yüzde: önceki geçerli gün 121 < 150) |  |
| LCLN | havuz | D4 NA (yüzde: önceki geçerli gün 133 < 150) |  |
| LFTO | havuz | D4 NA (yüzde: önceki geçerli gün 123 < 150) |  |
| LIND | havuz | teyitli sahte küçük mum (web teyidi) | sahte: Lindblad Expeditions; Advance 41 USD nakit; kapanis 2027 ilkbahar; Nasdaq'tan cikacak [https://finviz.com/news/427739/lindblad-expeditions-announces-agreement-to-be-acquired-by-advance] |
| LNTH | havuz | teyitli devralma (kucuk_mum_devralma.csv) |  |
| MG | havuz | teyitli devralma (kucuk_mum_devralma.csv) | sabit fiyat şüphesi, teyit edilemedi |
| OCTV | havuz | D4 NA (yüzde: önceki geçerli gün 132 < 150) |  |
| ODTX | havuz | D4 NA (yüzde: önceki geçerli gün 141 < 150) |  |
| PBLS | havuz | D4 NA (yüzde: önceki geçerli gün 119 < 150) |  |
| PS | havuz | D4 NA (yüzde: önceki geçerli gün 148 < 150) |  |
| QGEN | havuz | teyitli devralma (kucuk_mum_devralma.csv) |  |
| QNT | havuz | D4 NA (yüzde: önceki geçerli gün 123 < 150) |  |
| SPCX | havuz | D4 NA (yüzde: önceki geçerli gün 117 < 150) |  |
| SSMR | havuz | D4 NA (yüzde: önceki geçerli gün 123 < 150) |  |
| VRNS | havuz | teyitli devralma (kucuk_mum_devralma.csv) |  |
| AAQL | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 25 < 100; yüzde: önceki geçerli gün 25 < 150); D4 NA (oran: önceki geçerli gün 25 < 100; yüzde: önceki geçerli gün 25 < 150) |  |
| ACA | tarama_disi | son geçerli gün karar günü değil (2026-10-22); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ACBM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-03-23); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ACH | tarama_disi | son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 0 < 100; yüzde: önceki geçerli gün 0 < 150); D4 NA (oran: önceki geçerli gün 0 < 100; yüzde: önceki geçerli gün 0 < 150) |  |
| ACHV | tarama_disi | D3 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150); D4 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150) |  |
| ACUT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-02); D4 NA (yüzde: önceki geçerli gün 138 < 150) |  |
| ACVA | tarama_disi | son geçerli gün karar günü değil (2026-10-15); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ADBT | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 54 < 100; yüzde: önceki geçerli gün 54 < 150); D4 NA (oran: önceki geçerli gün 54 < 100; yüzde: önceki geçerli gün 54 < 150) |  |
| ADIG | tarama_disi | D3 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150); D4 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150) |  |
| ADMQ | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| ADMT | tarama_disi | D4 NA (yüzde: önceki geçerli gün 115 < 150) |  |
| ADRX | tarama_disi | D3 NA (oran: önceki geçerli gün 45 < 100; yüzde: önceki geçerli gün 45 < 150); D4 NA (oran: önceki geçerli gün 45 < 100; yüzde: önceki geçerli gün 45 < 150) |  |
| ADT | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| AES | tarama_disi | D3 NA (son5_yok); D4 NA (son5_yok) |  |
| AGIO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| AIAI | tarama_disi | D4 NA (yüzde: önceki geçerli gün 137 < 150) |  |
| AIEV | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| AKOM | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| ALCE | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| ALDS | tarama_disi | D3 NA (oran: önceki geçerli gün 75 < 100; yüzde: önceki geçerli gün 75 < 150); D4 NA (oran: önceki geçerli gün 75 < 100; yüzde: önceki geçerli gün 75 < 150) |  |
| ALTX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D4 NA (yüzde: önceki geçerli gün 108 < 150) |  |
| AMRO | tarama_disi | D3 NA (oran: önceki geçerli gün 31 < 100; yüzde: önceki geçerli gün 31 < 150); D4 NA (oran: önceki geçerli gün 31 < 100; yüzde: önceki geçerli gün 31 < 150) |  |
| AMSS | tarama_disi | D4 NA (yüzde: önceki geçerli gün 133 < 150) |  |
| AMZE | tarama_disi | D3 NA (oran: önceki geçerli gün 86 < 100; yüzde: önceki geçerli gün 86 < 150); D4 NA (oran: önceki geçerli gün 86 < 100; yüzde: önceki geçerli gün 86 < 150) |  |
| ANKM | tarama_disi | son geçerli gün karar günü değil (2025-07-01); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| AOXY | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-05); D3 NA (oran: önceki geçerli gün 21 < 100; yüzde: önceki geçerli gün 21 < 150); D4 NA (oran: önceki geçerli gün 21 < 100; yüzde: önceki geçerli gün 21 < 150) |  |
| APHP | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| APMD | tarama_disi | D3 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150); D4 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150) |  |
| ARI | tarama_disi | son geçerli gün karar günü değil (2026-11-06) |  |
| ARL | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| ARRT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-09-04); D3 NA (oran: önceki geçerli gün 21 < 100; yüzde: önceki geçerli gün 21 < 150); D4 NA (oran: önceki geçerli gün 21 < 100; yüzde: önceki geçerli gün 21 < 150) |  |
| ARX | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| ASBP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| ASFH | tarama_disi | son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150); D4 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150) |  |
| ASFT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-05-21); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ATDS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-04) |  |
| ATKR | tarama_disi | son geçerli gün karar günü değil (2026-10-16); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ATTO | tarama_disi | D3 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150); D4 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150) |  |
| ATVK | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-11) |  |
| ATXI | tarama_disi | son geçerli gün karar günü değil (2026-12-01) |  |
| AURX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| AUSI | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| AVBP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| AWCA | tarama_disi | son geçerli gün karar günü değil (2026-11-20); D4 NA (yüzde: önceki geçerli gün 142 < 150) |  |
| AYTU | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| BABB | tarama_disi | son geçerli gün karar günü değil (2026-11-30) |  |
| BCRD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-08); D3 NA (oran: önceki geçerli gün 32 < 100; yüzde: önceki geçerli gün 32 < 150); D4 NA (oran: önceki geçerli gün 32 < 100; yüzde: önceki geçerli gün 32 < 150) |  |
| BDCO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| BDTB | tarama_disi | son geçerli gün karar günü değil (2026-11-09); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| BHIC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D4 NA (yüzde: önceki geçerli gün 131 < 150) |  |
| BICX | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 64 < 100; yüzde: önceki geçerli gün 64 < 150); D4 NA (oran: önceki geçerli gün 64 < 100; yüzde: önceki geçerli gün 64 < 150) |  |
| BIOE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-11); D3 NA (oran: önceki geçerli gün 30 < 100; yüzde: önceki geçerli gün 30 < 150); D4 NA (oran: önceki geçerli gün 30 < 100; yüzde: önceki geçerli gün 30 < 150) |  |
| BIPC | tarama_disi | son geçerli gün karar günü değil (2026-11-20); D3 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150); D4 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150) |  |
| BKH | tarama_disi | son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 2 < 100; yüzde: önceki geçerli gün 2 < 150); D4 NA (oran: önceki geçerli gün 2 < 100; yüzde: önceki geçerli gün 2 < 150) |  |
| BLFS | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| BLGO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki 120 ortancası 0) |  |
| BLNC | tarama_disi | son geçerli gün karar günü değil (2025-11-05); D3 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150); D4 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150) |  |
| BMBL | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| BMPA | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| BMTM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-03); D3 NA (oran: önceki geçerli gün 71 < 100; yüzde: önceki geçerli gün 71 < 150); D4 NA (oran: önceki geçerli gün 71 < 100; yüzde: önceki geçerli gün 71 < 150) |  |
| BOW | tarama_disi | son geçerli gün karar günü değil (2026-11-27); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| BRLL | tarama_disi | son geçerli gün karar günü değil (2026-11-30) |  |
| BRQL | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| BRZE | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) |  |
| BSCL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-07); D3 NA (oran: önceki geçerli gün 54 < 100; yüzde: önceki geçerli gün 54 < 150); D4 NA (oran: önceki geçerli gün 54 < 100; yüzde: önceki geçerli gün 54 < 150) |  |
| BSFC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-30) |  |
| BTBD | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| BTCY | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| BUDZ | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-30) |  |
| BWMG | tarama_disi | son geçerli gün karar günü değil (2026-11-27); D3 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150); D4 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150) |  |
| BWMN | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| BZH | tarama_disi | son geçerli gün karar günü değil (2026-10-19); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| CAHO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-06-10); D3 NA (oran: önceki geçerli gün 33 < 100; yüzde: önceki geçerli gün 33 < 150); D4 NA (oran: önceki geçerli gün 33 < 100; yüzde: önceki geçerli gün 33 < 150) |  |
| CBDY | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D4 NA (yüzde: önceki geçerli gün 127 < 150) |  |
| CBZ | tarama_disi | son geçerli gün karar günü değil (2026-10-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| CCC | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| CCO | tarama_disi | son geçerli gün karar günü değil (2026-10-14); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| CDR-PB | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| CENN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CEPL | tarama_disi | D4 NA (yüzde: önceki geçerli gün 101 < 150) |  |
| CFOO | tarama_disi | son geçerli gün karar günü değil (2026-08-27); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| CIMG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-05) |  |
| CIRX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150); D4 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150) |  |
| CJAX | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| CLRI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-27); D3 NA (oran: önceki geçerli gün 29 < 100; yüzde: önceki geçerli gün 29 < 150); D4 NA (oran: önceki geçerli gün 29 < 100; yüzde: önceki geçerli gün 29 < 150) |  |
| CLRO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CLUS | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| CLYD | tarama_disi | D3 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150); D4 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150) |  |
| CMLSQ | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| CMRF | tarama_disi | son geçerli gün karar günü değil (2026-11-24); D3 NA (oran: önceki geçerli gün 16 < 100; yüzde: önceki geçerli gün 16 < 150); D4 NA (oran: önceki geçerli gün 16 < 100; yüzde: önceki geçerli gün 16 < 150) |  |
| CMTG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CNBX | tarama_disi | son geçerli gün karar günü değil (2026-11-25) |  |
| CNFN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-30); D3 NA (oran: önceki geçerli gün 38 < 100; yüzde: önceki geçerli gün 38 < 150); D4 NA (oran: önceki geçerli gün 38 < 100; yüzde: önceki geçerli gün 38 < 150) |  |
| COBA | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| CODQL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-27); D3 NA (oran: önceki geçerli gün 17 < 100; yüzde: önceki geçerli gün 17 < 150); D4 NA (oran: önceki geçerli gün 17 < 100; yüzde: önceki geçerli gün 17 < 150) |  |
| CONC | tarama_disi | son geçerli gün karar günü değil (2026-02-24); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| COSM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CPIX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CPWR | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 79 < 100; yüzde: önceki geçerli gün 79 < 150); D4 NA (oran: önceki geçerli gün 79 < 100; yüzde: önceki geçerli gün 79 < 150) |  |
| CRBU | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CRCE | tarama_disi | son geçerli gün karar günü değil (2026-11-30); D3 NA (oran: önceki geçerli gün 91 < 100; yüzde: önceki geçerli gün 91 < 150); D4 NA (oran: önceki geçerli gün 91 < 100; yüzde: önceki geçerli gün 91 < 150) |  |
| CRCW | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-08-26); D3 NA (oran: önceki geçerli gün 92 < 100; yüzde: önceki geçerli gün 92 < 150); D4 NA (oran: önceki geçerli gün 92 < 100; yüzde: önceki geçerli gün 92 < 150) |  |
| CRMT | tarama_disi | D3 NA (son5_yok); D4 NA (son5_yok) |  |
| CRVW | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150); D4 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150) |  |
| CRWE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-08-03); D3 NA (oran: önceki geçerli gün 18 < 100; yüzde: önceki geçerli gün 18 < 150); D4 NA (oran: önceki geçerli gün 18 < 100; yüzde: önceki geçerli gün 18 < 150) |  |
| CSQR | tarama_disi | D3 NA (oran: önceki geçerli gün 95 < 100; yüzde: önceki geçerli gün 95 < 150); D4 NA (oran: önceki geçerli gün 95 < 100; yüzde: önceki geçerli gün 95 < 150) |  |
| CSUI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 65 < 100; yüzde: önceki geçerli gün 65 < 150); D4 NA (oran: önceki geçerli gün 65 < 100; yüzde: önceki geçerli gün 65 < 150) |  |
| CTSO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| CTY | tarama_disi | D3 NA (oran: önceki geçerli gün 30 < 100; yüzde: önceki geçerli gün 30 < 150); D4 NA (oran: önceki geçerli gün 30 < 100; yüzde: önceki geçerli gün 30 < 150) |  |
| CVAT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-23); D3 NA (oran: önceki 120 ortancası 0; yüzde: önceki geçerli gün 147 < 150); D4 NA (oran: önceki 120 ortancası 0; yüzde: önceki geçerli gün 147 < 150) |  |
| CVSI | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki 120 ortancası 0; yüzde: önceki geçerli gün 140 < 150); D4 NA (oran: önceki 120 ortancası 0; yüzde: önceki geçerli gün 140 < 150) |  |
| CZR | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| DBHL | tarama_disi | D3 NA (oran: önceki geçerli gün 76 < 100; yüzde: önceki geçerli gün 76 < 150); D4 NA (oran: önceki geçerli gün 76 < 100; yüzde: önceki geçerli gün 76 < 150) |  |
| DBMM | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| DBRG | tarama_disi | son geçerli gün karar günü değil (2026-09-29); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| DBRHP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| DIT | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| DPC | tarama_disi | D4 NA (yüzde: önceki geçerli gün 109 < 150) |  |
| DQWS | tarama_disi | son geçerli gün karar günü değil (2026-11-20); D3 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150); D4 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150) |  |
| DRCT | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| DSGR | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| DSNY | tarama_disi | son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 88 < 100; yüzde: önceki geçerli gün 88 < 150); D4 NA (oran: önceki geçerli gün 88 < 100; yüzde: önceki geçerli gün 88 < 150) |  |
| DSS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| DV | tarama_disi | son geçerli gün karar günü değil (2026-11-27); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| DXYN | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| DYNR | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| EACO | tarama_disi | son geçerli gün karar günü değil (2026-10-29); D3 NA (oran: önceki geçerli gün 33 < 100; yüzde: önceki geçerli gün 33 < 150); D4 NA (oran: önceki geçerli gün 33 < 100; yüzde: önceki geçerli gün 33 < 150) |  |
| ECXJ | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-09-21); D3 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150); D4 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150) |  |
| EEGI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-02) |  |
| EFTY | tarama_disi | son geçerli gün karar günü değil (2025-10-03); D3 NA (oran: önceki geçerli gün 35 < 100; yüzde: önceki geçerli gün 35 < 150); D4 NA (oran: önceki geçerli gün 35 < 100; yüzde: önceki geçerli gün 35 < 150) |  |
| EHSI | tarama_disi | son geçerli gün karar günü değil (2026-11-24); D3 NA (oran: önceki geçerli gün 66 < 100; yüzde: önceki geçerli gün 66 < 150); D4 NA (oran: önceki geçerli gün 66 < 100; yüzde: önceki geçerli gün 66 < 150) |  |
| ELRE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-12); D3 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150); D4 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150) |  |
| ELVG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-06-15); D3 NA (oran: önceki geçerli gün 20 < 100; yüzde: önceki geçerli gün 20 < 150); D4 NA (oran: önceki geçerli gün 20 < 100; yüzde: önceki geçerli gün 20 < 150) |  |
| EMMA | tarama_disi | son geçerli gün karar günü değil (2026-11-24) |  |
| ENHA | tarama_disi | D4 NA (yüzde: önceki geçerli gün 141 < 150) |  |
| ESBA | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| ESGH | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| ESMC | tarama_disi | son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 89 < 100; yüzde: önceki geçerli gün 89 < 150); D4 NA (oran: önceki geçerli gün 89 < 100; yüzde: önceki geçerli gün 89 < 150) |  |
| ESSI | tarama_disi | son geçerli gün karar günü değil (2026-12-01) |  |
| EVFM | tarama_disi | son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 72 < 100; yüzde: önceki geçerli gün 72 < 150); D4 NA (oran: önceki geçerli gün 72 < 100; yüzde: önceki geçerli gün 72 < 150) |  |
| EVOH | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| EWTX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| EXYN | tarama_disi | D4 NA (yüzde: önceki geçerli gün 136 < 150) |  |
| EZRA | tarama_disi | D3 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150); D4 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150) |  |
| FBDT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D3 NA (oran: önceki geçerli gün 70 < 100; yüzde: önceki geçerli gün 70 < 150); D4 NA (oran: önceki geçerli gün 70 < 100; yüzde: önceki geçerli gün 70 < 150) |  |
| FCBM | tarama_disi | D4 NA (yüzde: önceki geçerli gün 113 < 150) |  |
| FFLO | tarama_disi | son geçerli gün karar günü değil (2026-08-20); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| FLYE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| FMHS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-19); D3 NA (oran: önceki geçerli gün 64 < 100; yüzde: önceki geçerli gün 64 < 150); D4 NA (oran: önceki geçerli gün 64 < 100; yüzde: önceki geçerli gün 64 < 150) |  |
| FNGR | tarama_disi | D3 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150); D4 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150) |  |
| FOFA | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 36 < 100; yüzde: önceki geçerli gün 36 < 150); D4 NA (oran: önceki geçerli gün 36 < 100; yüzde: önceki geçerli gün 36 < 150) |  |
| FOXO | tarama_disi | son geçerli gün karar günü değil (2026-11-30) |  |
| FREVS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-24) |  |
| FTFT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| FULC | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) |  |
| FUST | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-19); D3 NA (oran: önceki geçerli gün 42 < 100; yüzde: önceki geçerli gün 42 < 150); D4 NA (oran: önceki geçerli gün 42 < 100; yüzde: önceki geçerli gün 42 < 150) |  |
| GAIA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| GAMG | tarama_disi | D4 NA (yüzde: önceki geçerli gün 109 < 150) |  |
| GBTG | tarama_disi | son geçerli gün karar günü değil (2026-09-28); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| GDLG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-09-30); D3 NA (oran: önceki geçerli gün 56 < 100; yüzde: önceki geçerli gün 56 < 150); D4 NA (oran: önceki geçerli gün 56 < 100; yüzde: önceki geçerli gün 56 < 150) |  |
| GETYQ | tarama_disi | teyitli sahte küçük mum (web teyidi) | sahte: NYSE 29 Eyl 2026 islemi durdurdu, delisting sureci; Chapter 11 (Ekim 2026, kesin tarih kaynakta yok); mevcut hissedar 0 aliyor (saastr kaynagi acildi) [https://ppc.land/nyse-halts-getty-images-trading-after-shares-fall-to-12-cents/] |
| GFLT | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 37 < 100; yüzde: önceki geçerli gün 37 < 150); D4 NA (oran: önceki geçerli gün 37 < 100; yüzde: önceki geçerli gün 37 < 150) |  |
| GFR | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) |  |
| GGROU | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| GHST | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-10); D3 NA (oran: önceki geçerli gün 57 < 100; yüzde: önceki geçerli gün 57 < 150); D4 NA (oran: önceki geçerli gün 57 < 100; yüzde: önceki geçerli gün 57 < 150) |  |
| GIFT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| GIPL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| GIW | tarama_disi | son geçerli gün karar günü değil (2026-12-03) | sabit fiyat şüphesi, teyit edilemedi |
| GIX | tarama_disi | son geçerli gün karar günü değil (2026-11-16); D3 NA (oran: önceki geçerli gün 45 < 100; yüzde: önceki geçerli gün 45 < 150); D4 NA (oran: önceki geçerli gün 45 < 100; yüzde: önceki geçerli gün 45 < 150) | sabit fiyat şüphesi, teyit edilemedi |
| GLGI | tarama_disi | son geçerli gün karar günü değil (2026-12-01) |  |
| GLTK | tarama_disi | D4 NA (yüzde: önceki geçerli gün 126 < 150) |  |
| GRHI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-25); D3 NA (oran: önceki geçerli gün 22 < 100; yüzde: önceki geçerli gün 22 < 150); D4 NA (oran: önceki geçerli gün 22 < 100; yüzde: önceki geçerli gün 22 < 150) |  |
| GSAT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| GWHT | tarama_disi | son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 1 < 100; yüzde: önceki geçerli gün 1 < 150); D4 NA (oran: önceki geçerli gün 1 < 100; yüzde: önceki geçerli gün 1 < 150) |  |
| GWLL | tarama_disi | son geçerli gün karar günü değil (2026-09-11); D3 NA (oran: önceki geçerli gün 15 < 100; yüzde: önceki geçerli gün 15 < 150); D4 NA (oran: önceki geçerli gün 15 < 100; yüzde: önceki geçerli gün 15 < 150) |  |
| GYGY | tarama_disi | D3 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150); D4 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150) |  |
| HAFG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-08-19); D3 NA (oran: önceki geçerli gün 18 < 100; yüzde: önceki geçerli gün 18 < 150); D4 NA (oran: önceki geçerli gün 18 < 100; yüzde: önceki geçerli gün 18 < 150) |  |
| HBUV | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| HCMC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-04); D3 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150); D4 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150) |  |
| HGYN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-03) |  |
| HHS | tarama_disi | teyitli sahte küçük mum (web teyidi) | sahte: Harte Hanks; Stran 4,60 USD nakit (onceki Star Equity 5,00 teklifi feshedildi); kapanis 2027 Q1 [https://finviz.com/news/429063/harte-hanks-enters-into-agreement-to-be-acquired-by-stran-company-for-460-per-share-in-cash] |
| HIGR | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D3 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150); D4 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150) |  |
| HKHC | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| HLYK | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| HOST | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| HRGN | tarama_disi | son geçerli gün karar günü değil (2026-11-20); D4 NA (yüzde: önceki geçerli gün 125 < 150) |  |
| HSCT | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| HSTA | tarama_disi | son geçerli gün karar günü değil (2026-10-23); D3 NA (oran: önceki geçerli gün 26 < 100; yüzde: önceki geçerli gün 26 < 150); D4 NA (oran: önceki geçerli gün 26 < 100; yüzde: önceki geçerli gün 26 < 150) |  |
| HYEX | tarama_disi | D4 NA (yüzde: önceki geçerli gün 100 < 150) |  |
| HYOR | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| HZO | tarama_disi | son geçerli gün karar günü değil (2026-11-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| IAM | tarama_disi | D3 NA (oran: önceki geçerli gün 31 < 100; yüzde: önceki geçerli gün 31 < 150); D4 NA (oran: önceki geçerli gün 31 < 100; yüzde: önceki geçerli gün 31 < 150) |  |
| IBO | tarama_disi | son geçerli gün karar günü değil (2026-11-17); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ICR-PA | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| IDXG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| INBP | tarama_disi | son geçerli gün karar günü değil (2026-11-24) |  |
| INDV | tarama_disi | son geçerli gün karar günü değil (2026-11-02); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| INIS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| INO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| INRE | tarama_disi | son geçerli gün karar günü değil (2026-06-12); D3 NA (oran: önceki geçerli gün 1 < 100; yüzde: önceki geçerli gün 1 < 150); D4 NA (oran: önceki geçerli gün 1 < 100; yüzde: önceki geçerli gün 1 < 150) |  |
| INSM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| IOND | tarama_disi | D3 NA (oran: önceki geçerli gün 87 < 100; yüzde: önceki geçerli gün 87 < 150); D4 NA (oran: önceki geçerli gün 87 < 100; yüzde: önceki geçerli gün 87 < 150) |  |
| IRD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| ISCO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-23); D4 NA (yüzde: önceki geçerli gün 138 < 150) |  |
| ITG | tarama_disi | D4 NA (yüzde: önceki geçerli gün 105 < 150) |  |
| ITGR | tarama_disi | son geçerli gün karar günü değil (2026-11-16); D3 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150); D4 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150) | sabit fiyat şüphesi, teyit edilemedi |
| ITOX | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| IVHI | tarama_disi | son geçerli gün karar günü değil (2026-09-30); D3 NA (oran: önceki geçerli gün 73 < 100; yüzde: önceki geçerli gün 73 < 150); D4 NA (oran: önceki geçerli gün 73 < 100; yüzde: önceki geçerli gün 73 < 150) |  |
| IWAL | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 61 < 100; yüzde: önceki geçerli gün 61 < 150); D4 NA (oran: önceki geçerli gün 61 < 100; yüzde: önceki geçerli gün 61 < 150) |  |
| JANL | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 11 < 100; yüzde: önceki geçerli gün 11 < 150); D4 NA (oran: önceki geçerli gün 11 < 100; yüzde: önceki geçerli gün 11 < 150) |  |
| JANX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| JFIL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-06); D3 NA (oran: önceki geçerli gün 42 < 100; yüzde: önceki geçerli gün 42 < 150); D4 NA (oran: önceki geçerli gün 42 < 100; yüzde: önceki geçerli gün 42 < 150) |  |
| JMKE | tarama_disi | D3 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150); D4 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150) |  |
| KANP | tarama_disi | son geçerli gün karar günü değil (2026-05-21); D3 NA (oran: önceki geçerli gün 15 < 100; yüzde: önceki geçerli gün 15 < 150); D4 NA (oran: önceki geçerli gün 15 < 100; yüzde: önceki geçerli gün 15 < 150) |  |
| KAVL | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| KBLB | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| KBSR | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 17 < 100; yüzde: önceki geçerli gün 17 < 150); D4 NA (oran: önceki geçerli gün 17 < 100; yüzde: önceki geçerli gün 17 < 150) |  |
| KCRD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-27); D3 NA (oran: önceki geçerli gün 26 < 100; yüzde: önceki geçerli gün 26 < 150); D4 NA (oran: önceki geçerli gün 26 < 100; yüzde: önceki geçerli gün 26 < 150) |  |
| KLNG | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| KPEA | tarama_disi | D3 NA (oran: önceki geçerli gün 29 < 100; yüzde: önceki geçerli gün 29 < 150); D4 NA (oran: önceki geçerli gün 29 < 100; yüzde: önceki geçerli gün 29 < 150) |  |
| KPTI | tarama_disi | D3 NA (oran: önceki geçerli gün 5 < 100; yüzde: önceki geçerli gün 5 < 150); D4 NA (oran: önceki geçerli gün 5 < 100; yüzde: önceki geçerli gün 5 < 150) |  |
| KTEL | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| KVUE | tarama_disi | son geçerli gün karar günü değil (2026-10-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| KWIK | tarama_disi | son geçerli gün karar günü değil (2026-10-30); D3 NA (oran: önceki geçerli gün 43 < 100; yüzde: önceki geçerli gün 43 < 150); D4 NA (oran: önceki geçerli gün 43 < 100; yüzde: önceki geçerli gün 43 < 150) |  |
| LCTC | tarama_disi | son geçerli gün karar günü değil (2026-11-19); D3 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150); D4 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150) |  |
| LDDD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2025-09-17); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| LEAT | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| LFCR | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| LGMK | tarama_disi | son geçerli gün karar günü değil (2026-10-15); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| LIFD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 76 < 100; yüzde: önceki geçerli gün 76 < 150); D4 NA (oran: önceki geçerli gün 76 < 100; yüzde: önceki geçerli gün 76 < 150) |  |
| LIME | tarama_disi | D4 NA (yüzde: önceki geçerli gün 105 < 150) |  |
| LIMX | tarama_disi | D4 NA (yüzde: önceki geçerli gün 109 < 150) |  |
| LIVG | tarama_disi | D4 NA (yüzde: önceki geçerli gün 126 < 150) |  |
| LSEB | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-06-03); D3 NA (oran: önceki geçerli gün 11 < 100; yüzde: önceki geçerli gün 11 < 150); D4 NA (oran: önceki geçerli gün 11 < 100; yüzde: önceki geçerli gün 11 < 150) |  |
| LUCY | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| LUVU | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 62 < 100; yüzde: önceki geçerli gün 62 < 150); D4 NA (oran: önceki geçerli gün 62 < 100; yüzde: önceki geçerli gün 62 < 150) |  |
| LXFR | tarama_disi | son geçerli gün karar günü değil (2026-11-18); D3 NA (oran: önceki geçerli gün 83 < 100; yüzde: önceki geçerli gün 83 < 150); D4 NA (oran: önceki geçerli gün 83 < 100; yüzde: önceki geçerli gün 83 < 150) | sabit fiyat şüphesi, teyit edilemedi |
| LXP | tarama_disi | son geçerli gün karar günü değil (2026-10-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| LYCA | tarama_disi | D3 NA (oran: önceki geçerli gün 25 < 100; yüzde: önceki geçerli gün 25 < 150); D4 NA (oran: önceki geçerli gün 25 < 100; yüzde: önceki geçerli gün 25 < 150) |  |
| LYNX | tarama_disi | D3 NA (oran: önceki geçerli gün 71 < 100; yüzde: önceki geçerli gün 71 < 150); D4 NA (oran: önceki geçerli gün 71 < 100; yüzde: önceki geçerli gün 71 < 150) |  |
| MBGL | tarama_disi | D4 NA (yüzde: önceki geçerli gün 108 < 150) |  |
| MDIA | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| MDLK | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| MDNC | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| MDRR | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| MDWK | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-20); D3 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150); D4 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150) |  |
| MEGR | tarama_disi | D3 NA (oran: önceki geçerli gün 30 < 100; yüzde: önceki geçerli gün 30 < 150); D4 NA (oran: önceki geçerli gün 30 < 100; yüzde: önceki geçerli gün 30 < 150) |  |
| MERC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D3 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150); D4 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150) |  |
| MFP | tarama_disi | D4 NA (yüzde: önceki geçerli gün 105 < 150) |  |
| MGLD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| MGNC | tarama_disi | D4 NA (yüzde: önceki geçerli gün 112 < 150) |  |
| MGNO | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150); D4 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150) |  |
| MGPI | tarama_disi | son geçerli gün karar günü değil (2026-11-13); D3 NA (oran: önceki geçerli gün 5 < 100; yüzde: önceki geçerli gün 5 < 150); D4 NA (oran: önceki geçerli gün 5 < 100; yüzde: önceki geçerli gün 5 < 150) |  |
| MINR | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 56 < 100; yüzde: önceki geçerli gün 56 < 150); D4 NA (oran: önceki geçerli gün 56 < 100; yüzde: önceki geçerli gün 56 < 150) |  |
| MITI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-13) |  |
| MKTX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| MMCP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-05); D3 NA (oran: önceki geçerli gün 43 < 100; yüzde: önceki geçerli gün 43 < 150); D4 NA (oran: önceki geçerli gün 43 < 100; yüzde: önceki geçerli gün 43 < 150) |  |
| MMEX | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 90 < 100; yüzde: önceki geçerli gün 90 < 150); D4 NA (oran: önceki geçerli gün 90 < 100; yüzde: önceki geçerli gün 90 < 150) |  |
| MNTR | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-05) |  |
| MOBI | tarama_disi | D4 NA (yüzde: önceki geçerli gün 141 < 150) |  |
| MSGR | tarama_disi | D3 NA (oran: önceki geçerli gün 24 < 100; yüzde: önceki geçerli gün 24 < 150); D4 NA (oran: önceki geçerli gün 24 < 100; yüzde: önceki geçerli gün 24 < 150) |  |
| MSGS | tarama_disi | D3 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150); D4 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150) |  |
| MTTN | tarama_disi | son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 17 < 100; yüzde: önceki geçerli gün 17 < 150); D4 NA (oran: önceki geçerli gün 17 < 100; yüzde: önceki geçerli gün 17 < 150) |  |
| MVNC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-12); D3 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150); D4 NA (oran: önceki geçerli gün 23 < 100; yüzde: önceki geçerli gün 23 < 150) |  |
| MWAI | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| MWYN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| NATH | tarama_disi | son geçerli gün karar günü değil (2026-10-23); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| NCRA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| NNUP | tarama_disi | D4 NA (yüzde: önceki geçerli gün 125 < 150) |  |
| NOBH | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 66 < 100; yüzde: önceki geçerli gün 66 < 150); D4 NA (oran: önceki geçerli gün 66 < 100; yüzde: önceki geçerli gün 66 < 150) |  |
| NPHC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-07-01); D3 NA (oran: önceki geçerli gün 13 < 100; yüzde: önceki geçerli gün 13 < 150); D4 NA (oran: önceki geçerli gün 13 < 100; yüzde: önceki geçerli gün 13 < 150) |  |
| NRIS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-06-12); D3 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150); D4 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150) |  |
| NROM | tarama_disi | son geçerli gün karar günü değil (2026-11-25) |  |
| NSARO | tarama_disi | son geçerli gün karar günü değil (2026-11-19); D3 NA (oran: önceki geçerli gün 22 < 100; yüzde: önceki geçerli gün 22 < 150); D4 NA (oran: önceki geçerli gün 22 < 100; yüzde: önceki geçerli gün 22 < 150) |  |
| NTCS | tarama_disi | son geçerli gün karar günü değil (2026-11-19); D3 NA (oran: önceki geçerli gün 2 < 100; yüzde: önceki geçerli gün 2 < 150); D4 NA (oran: önceki geçerli gün 2 < 100; yüzde: önceki geçerli gün 2 < 150) |  |
| NTNX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| NUAI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| NUMD | tarama_disi | son geçerli gün karar günü değil (2026-10-19); D3 NA (oran: önceki geçerli gün 57 < 100; yüzde: önceki geçerli gün 57 < 150); D4 NA (oran: önceki geçerli gün 57 < 100; yüzde: önceki geçerli gün 57 < 150) |  |
| NUVR | tarama_disi | son geçerli gün karar günü değil (2026-11-30) |  |
| NWE | tarama_disi | son geçerli gün karar günü değil (2026-11-13); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| NWPP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-02); D3 NA (oran: önceki geçerli gün 82 < 100; yüzde: önceki geçerli gün 82 < 150); D4 NA (oran: önceki geçerli gün 82 < 100; yüzde: önceki geçerli gün 82 < 150) |  |
| NXGL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| NXL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| NXNT | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 31 < 100; yüzde: önceki geçerli gün 31 < 150); D4 NA (oran: önceki geçerli gün 31 < 100; yüzde: önceki geçerli gün 31 < 150) |  |
| OBX | tarama_disi | D3 NA (oran: önceki geçerli gün 83 < 100; yüzde: önceki geçerli gün 83 < 150); D4 NA (oran: önceki geçerli gün 83 < 100; yüzde: önceki geçerli gün 83 < 150) |  |
| OGN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| OIG | tarama_disi | D3 NA (oran: önceki geçerli gün 50 < 100; yüzde: önceki geçerli gün 50 < 150); D4 NA (oran: önceki geçerli gün 50 < 100; yüzde: önceki geçerli gün 50 < 150) |  |
| OKMN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-09); D3 NA (oran: önceki geçerli gün 12 < 100; yüzde: önceki geçerli gün 12 < 150); D4 NA (oran: önceki geçerli gün 12 < 100; yüzde: önceki geçerli gün 12 < 150) |  |
| OLB | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| OMER | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| OMTK | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 33 < 100; yüzde: önceki geçerli gün 33 < 150); D4 NA (oran: önceki geçerli gün 33 < 100; yüzde: önceki geçerli gün 33 < 150) |  |
| ONEI | tarama_disi | son geçerli gün karar günü değil (2026-12-01) |  |
| OPCH | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| OPI | tarama_disi | D4 NA (yüzde: önceki geçerli gün 112 < 150) |  |
| OPTT | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| ORIB | tarama_disi | son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 13 < 100; yüzde: önceki geçerli gün 13 < 150); D4 NA (oran: önceki geçerli gün 13 < 100; yüzde: önceki geçerli gün 13 < 150) |  |
| OTLC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-24) |  |
| OYCG | tarama_disi | son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 25 < 100; yüzde: önceki geçerli gün 25 < 150); D4 NA (oran: önceki geçerli gün 25 < 100; yüzde: önceki geçerli gün 25 < 150) |  |
| OZVN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-03-03); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| PAAI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| PAG | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| PAPL | tarama_disi | D3 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150); D4 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150) |  |
| PAXH | tarama_disi | son geçerli gün karar günü değil (2025-08-01); D3 NA (oran: önceki geçerli gün 0 < 100; yüzde: önceki geçerli gün 0 < 150); D4 NA (oran: önceki geçerli gün 0 < 100; yüzde: önceki geçerli gün 0 < 150) |  |
| PAYD | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 68 < 100; yüzde: önceki geçerli gün 68 < 150); D4 NA (oran: önceki geçerli gün 68 < 100; yüzde: önceki geçerli gün 68 < 150) |  |
| PAYO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| PBSV | tarama_disi | D3 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150); D4 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150) |  |
| PCRX | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| PCSV | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D4 NA (yüzde: önceki geçerli gün 105 < 150) |  |
| PEN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| PFHO | tarama_disi | son geçerli gün karar günü değil (2026-11-30); D4 NA (yüzde: önceki geçerli gün 121 < 150) |  |
| PGOL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| PLCE | tarama_disi | D3 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150); D4 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150) |  |
| PMHS | tarama_disi | son geçerli gün karar günü değil (2026-11-25); D3 NA (oran: önceki geçerli gün 36 < 100; yüzde: önceki geçerli gün 36 < 150); D4 NA (oran: önceki geçerli gün 36 < 100; yüzde: önceki geçerli gün 36 < 150) |  |
| PMI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| PMNT | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| PNMXO | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 28 < 100; yüzde: önceki geçerli gün 28 < 150); D4 NA (oran: önceki geçerli gün 28 < 100; yüzde: önceki geçerli gün 28 < 150) |  |
| PNYG | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 32 < 100; yüzde: önceki geçerli gün 32 < 150); D4 NA (oran: önceki geçerli gün 32 < 100; yüzde: önceki geçerli gün 32 < 150) |  |
| PPTA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| PRKA | tarama_disi | son geçerli gün karar günü değil (2026-11-25); D3 NA (oran: önceki geçerli gün 38 < 100; yüzde: önceki geçerli gün 38 < 150); D4 NA (oran: önceki geçerli gün 38 < 100; yüzde: önceki geçerli gün 38 < 150) |  |
| PRLD | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| PRPH | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-06) |  |
| PRSI | tarama_disi | son geçerli gün karar günü değil (2026-10-30); D3 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150); D4 NA (oran: önceki geçerli gün 8 < 100; yüzde: önceki geçerli gün 8 < 150) |  |
| PRTH | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| PSFE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| PSKY | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| PSNL | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| PTC | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| PYYX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-01) |  |
| QDMI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-06); D3 NA (oran: önceki geçerli gün 68 < 100; yüzde: önceki geçerli gün 68 < 150); D4 NA (oran: önceki geçerli gün 68 < 100; yüzde: önceki geçerli gün 68 < 150) |  |
| QIND | tarama_disi | son geçerli gün karar günü değil (2026-11-20) |  |
| QMCI | tarama_disi | D3 NA (oran: önceki geçerli gün 63 < 100; yüzde: önceki geçerli gün 63 < 150); D4 NA (oran: önceki geçerli gün 63 < 100; yüzde: önceki geçerli gün 63 < 150) |  |
| QMCO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| QMLS | tarama_disi | D3 NA (oran: önceki geçerli gün 95 < 100; yüzde: önceki geçerli gün 95 < 150); D4 NA (oran: önceki geçerli gün 95 < 100; yüzde: önceki geçerli gün 95 < 150) |  |
| QPRC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 61 < 100; yüzde: önceki geçerli gün 61 < 150); D4 NA (oran: önceki geçerli gün 61 < 100; yüzde: önceki geçerli gün 61 < 150) |  |
| QRVO | tarama_disi | son geçerli gün karar günü değil (2026-10-02); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| QSJC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2025-08-08); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| QURT | tarama_disi | son geçerli gün karar günü değil (2026-11-12); D3 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150); D4 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150) |  |
| QVCG | tarama_disi | D3 NA (oran: önceki geçerli gün 78 < 100; yüzde: önceki geçerli gün 78 < 150); D4 NA (oran: önceki geçerli gün 78 < 100; yüzde: önceki geçerli gün 78 < 150) |  |
| QXO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| RAMP | tarama_disi | son geçerli gün karar günü değil (2026-10-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| RDSC | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| REAX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| REF | tarama_disi | D3 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150); D4 NA (oran: önceki geçerli gün 85 < 100; yüzde: önceki geçerli gün 85 < 150) |  |
| RIME | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| RLBY | tarama_disi | son geçerli gün karar günü değil (2026-11-02); D3 NA (oran: önceki geçerli gün 70 < 100; yüzde: önceki geçerli gün 70 < 150); D4 NA (oran: önceki geçerli gün 70 < 100; yüzde: önceki geçerli gün 70 < 150) |  |
| RLEA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-02-05); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| RLYB | tarama_disi | D3 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150); D4 NA (oran: önceki geçerli gün 94 < 100; yüzde: önceki geçerli gün 94 < 150) |  |
| RNGC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D3 NA (oran: önceki geçerli gün 22 < 100; yüzde: önceki geçerli gün 22 < 150); D4 NA (oran: önceki geçerli gün 22 < 100; yüzde: önceki geçerli gün 22 < 150) |  |
| RNW | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| ROKU | tarama_disi | son geçerli gün karar günü değil (2026-11-06); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| ROYL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D4 NA (yüzde: önceki geçerli gün 123 < 150) |  |
| RPDL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-24); D3 NA (oran: önceki geçerli gün 75 < 100; yüzde: önceki geçerli gün 75 < 150); D4 NA (oran: önceki geçerli gün 75 < 100; yüzde: önceki geçerli gün 75 < 150) |  |
| RPID | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| RSRV | tarama_disi | son geçerli gün karar günü değil (2026-11-24); D4 NA (yüzde: önceki geçerli gün 121 < 150) |  |
| RSSS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| RWAX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-27) |  |
| RXO | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) |  |
| RYM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SAFT | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| SBFM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SCE-PM | tarama_disi | D3 NA (son5_yok); D4 NA (son5_yok) |  |
| SCKT | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| SCND | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 96 < 100; yüzde: önceki geçerli gün 96 < 150); D4 NA (oran: önceki geçerli gün 96 < 100; yüzde: önceki geçerli gün 96 < 150) |  |
| SCTH | tarama_disi | D4 NA (yüzde: önceki geçerli gün 130 < 150) |  |
| SCTX | tarama_disi | D3 NA (oran: önceki geçerli gün 88 < 100; yüzde: önceki geçerli gün 88 < 150); D4 NA (oran: önceki geçerli gün 88 < 100; yüzde: önceki geçerli gün 88 < 150) |  |
| SDSYA | tarama_disi | son geçerli gün karar günü değil (2026-10-26); D3 NA (oran: önceki geçerli gün 10 < 100; yüzde: önceki geçerli gün 10 < 150); D4 NA (oran: önceki geçerli gün 10 < 100; yüzde: önceki geçerli gün 10 < 150) |  |
| SECZ | tarama_disi | D4 NA (yüzde: önceki geçerli gün 104 < 150) |  |
| SEII | tarama_disi | son geçerli gün karar günü değil (2026-11-30); D4 NA (yüzde: önceki geçerli gün 104 < 150) |  |
| SGLA | tarama_disi | son geçerli gün karar günü değil (2026-11-18); D3 NA (oran: önceki geçerli gün 64 < 100; yüzde: önceki geçerli gün 64 < 150); D4 NA (oran: önceki geçerli gün 64 < 100; yüzde: önceki geçerli gün 64 < 150) |  |
| SGRY | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) |  |
| SHFH | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-10-29); D3 NA (oran: önceki geçerli gün 19 < 100; yüzde: önceki geçerli gün 19 < 150); D4 NA (oran: önceki geçerli gün 19 < 100; yüzde: önceki geçerli gün 19 < 150) |  |
| SHIM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SKAS | tarama_disi | son geçerli gün karar günü değil (2026-10-20); D3 NA (oran: önceki geçerli gün 29 < 100; yüzde: önceki geçerli gün 29 < 150); D4 NA (oran: önceki geçerli gün 29 < 100; yüzde: önceki geçerli gün 29 < 150) |  |
| SKKY | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D4 NA (yüzde: önceki geçerli gün 118 < 150) |  |
| SKVI | tarama_disi | son geçerli gün karar günü değil (2026-11-27); D3 NA (oran: önceki geçerli gün 35 < 100; yüzde: önceki geçerli gün 35 < 150); D4 NA (oran: önceki geçerli gün 35 < 100; yüzde: önceki geçerli gün 35 < 150) |  |
| SKYI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-04); D3 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150); D4 NA (oran: önceki geçerli gün 81 < 100; yüzde: önceki geçerli gün 81 < 150) |  |
| SLAB | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| SLE | tarama_disi | D3 NA (son5_yok); D4 NA (son5_yok) |  |
| SLN | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| SLND | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SMTI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SNAL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SNBH | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 91 < 100; yüzde: önceki geçerli gün 91 < 150); D4 NA (oran: önceki geçerli gün 91 < 100; yüzde: önceki geçerli gün 91 < 150) |  |
| SNTI | tarama_disi | D3 NA (son5_yok); D4 NA (son5_yok) |  |
| SNTL | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SODI | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| SPFX | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D4 NA (yüzde: önceki geçerli gün 119 < 150) |  |
| SPND | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D3 NA (oran: önceki geçerli gün 96 < 100; yüzde: önceki geçerli gün 96 < 150); D4 NA (oran: önceki geçerli gün 96 < 100; yüzde: önceki geçerli gün 96 < 150) |  |
| SPRS | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| SPST | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-02); D4 NA (yüzde: önceki geçerli gün 106 < 150) |  |
| SRCO | tarama_disi | son geçerli gün karar günü değil (2026-11-13) |  |
| SRRE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-05-18); D3 NA (oran: önceki geçerli gün 0 < 100; yüzde: önceki geçerli gün 0 < 150); D4 NA (oran: önceki geçerli gün 0 < 100; yüzde: önceki geçerli gün 0 < 150) |  |
| SRZN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SSM | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SST | tarama_disi | D3 NA (son5_yok); D4 NA (son5_yok) |  |
| SSTI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-17); D3 NA (oran: önceki geçerli gün 82 < 100; yüzde: önceki geçerli gün 82 < 150); D4 NA (oran: önceki geçerli gün 82 < 100; yüzde: önceki geçerli gün 82 < 150) |  |
| STDN | tarama_disi | D3 NA (oran: önceki geçerli gün 95 < 100; yüzde: önceki geçerli gün 95 < 150); D4 NA (oran: önceki geçerli gün 95 < 100; yüzde: önceki geçerli gün 95 < 150) |  |
| STEK | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-01) | sabit fiyat şüphesi, teyit edilemedi |
| STLY | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 27 < 100; yüzde: önceki geçerli gün 27 < 150); D4 NA (oran: önceki geçerli gün 27 < 100; yüzde: önceki geçerli gün 27 < 150) |  |
| SUIC | tarama_disi | son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 79 < 100; yüzde: önceki geçerli gün 79 < 150); D4 NA (oran: önceki geçerli gün 79 < 100; yüzde: önceki geçerli gün 79 < 150) |  |
| SUJA | tarama_disi | D4 NA (yüzde: önceki geçerli gün 142 < 150) |  |
| SUNE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SURG | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| SVMB | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-16); D3 NA (oran: önceki geçerli gün 15 < 100; yüzde: önceki geçerli gün 15 < 150); D4 NA (oran: önceki geçerli gün 15 < 100; yüzde: önceki geçerli gün 15 < 150) |  |
| SWAGW | tarama_disi | son geçerli gün karar günü değil (2026-11-09); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| SWDR | tarama_disi | son geçerli gün karar günü değil (2026-11-05); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| SWRD | tarama_disi | D3 NA (oran: önceki geçerli gün 56 < 100; yüzde: önceki geçerli gün 56 < 150); D4 NA (oran: önceki geçerli gün 56 < 100; yüzde: önceki geçerli gün 56 < 150) |  |
| SYNA | tarama_disi | teyitli devralma (kucuk_mum_devralma.csv); devralma süzgeci (fiyat tabanlı şüphe) |  |
| TAAG | tarama_disi | D4 NA (yüzde: önceki geçerli gün 109 < 150) |  |
| TCRG | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| TCRI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D4 NA (yüzde: önceki geçerli gün 122 < 150) |  |
| TECH | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| TKLS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-09-15); D3 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150); D4 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150) |  |
| TMDX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| TMGI | tarama_disi | son geçerli gün karar günü değil (2026-12-02) |  |
| TOFB | tarama_disi | son geçerli gün karar günü değil (2026-11-25); D3 NA (oran: önceki geçerli gün 63 < 100; yüzde: önceki geçerli gün 63 < 150); D4 NA (oran: önceki geçerli gün 63 < 100; yüzde: önceki geçerli gün 63 < 150) |  |
| TOP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| TPTS | tarama_disi | D3 NA (oran: önceki geçerli gün 77 < 100; yüzde: önceki geçerli gün 77 < 150); D4 NA (oran: önceki geçerli gün 77 < 100; yüzde: önceki geçerli gün 77 < 150) |  |
| TRCK | tarama_disi | son geçerli gün karar günü değil (2026-12-02); D4 NA (yüzde: önceki geçerli gün 120 < 150) |  |
| TRSO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); D3 NA (oran: önceki geçerli gün 83 < 100; yüzde: önceki geçerli gün 83 < 150); D4 NA (oran: önceki geçerli gün 83 < 100; yüzde: önceki geçerli gün 83 < 150) |  |
| TSEOQ | tarama_disi | son geçerli gün karar günü değil (2026-11-13) |  |
| TTEC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| UCFI | tarama_disi | son geçerli gün karar günü değil (2025-10-01); D3 NA (oran: önceki geçerli gün 76 < 100; yüzde: önceki geçerli gün 76 < 150); D4 NA (oran: önceki geçerli gün 76 < 100; yüzde: önceki geçerli gün 76 < 150) |  |
| UELMO | tarama_disi | son geçerli gün karar günü değil (2026-11-20); D3 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150); D4 NA (oran: önceki geçerli gün 4 < 100; yüzde: önceki geçerli gün 4 < 150) |  |
| ULBI | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) | sabit fiyat şüphesi, teyit edilemedi |
| UMEW | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-23); D3 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150); D4 NA (oran: önceki geçerli gün 9 < 100; yüzde: önceki geçerli gün 9 < 150) |  |
| UPYY | tarama_disi | son geçerli gün karar günü değil (2026-11-25); D3 NA (oran: önceki geçerli gün 5 < 100; yüzde: önceki geçerli gün 5 < 150); D4 NA (oran: önceki geçerli gün 5 < 100; yüzde: önceki geçerli gün 5 < 150) |  |
| USAQ | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-02); D4 NA (yüzde: önceki geçerli gün 133 < 150) |  |
| USAS | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| USDE | tarama_disi | D4 NA (yüzde: önceki geçerli gün 108 < 150) |  |
| USDW | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| UTGN | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 49 < 100; yüzde: önceki geçerli gün 49 < 150); D4 NA (oran: önceki geçerli gün 49 < 100; yüzde: önceki geçerli gün 49 < 150) |  |
| UTKN | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-12-03); D3 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150); D4 NA (oran: önceki geçerli gün 69 < 100; yüzde: önceki geçerli gün 69 < 150) |  |
| UTZ | tarama_disi | son geçerli gün karar günü değil (2026-11-19); D3 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150); D4 NA (oran: önceki geçerli gün 84 < 100; yüzde: önceki geçerli gün 84 < 150) | sabit fiyat şüphesi, teyit edilemedi |
| VAL | tarama_disi | son geçerli gün karar günü değil (2026-11-30); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| VDTA | tarama_disi | D4 NA (yüzde: önceki geçerli gün 138 < 150) |  |
| VGTK | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-30); D3 NA (oran: önceki 120 ortancası 0; yüzde: önceki geçerli gün 120 < 150); D4 NA (oran: önceki 120 ortancası 0; yüzde: önceki geçerli gün 120 < 150) |  |
| VIDA | tarama_disi | D4 NA (yüzde: önceki geçerli gün 136 < 150) |  |
| VNOV | tarama_disi | son geçerli gün karar günü değil (2026-12-01); D3 NA (oran: önceki geçerli gün 6 < 100; yüzde: önceki geçerli gün 6 < 150); D4 NA (oran: önceki geçerli gün 6 < 100; yüzde: önceki geçerli gün 6 < 150) |  |
| VPRB | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| VREX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| VSBC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| VYCO | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-11-12); D3 NA (oran: önceki geçerli gün 70 < 100; yüzde: önceki geçerli gün 70 < 150); D4 NA (oran: önceki geçerli gün 70 < 100; yüzde: önceki geçerli gün 70 < 150) |  |
| VYLR | tarama_disi | D3 NA (oran: önceki geçerli gün 41 < 100; yüzde: önceki geçerli gün 41 < 150); D4 NA (oran: önceki geçerli gün 41 < 100; yüzde: önceki geçerli gün 41 < 150) |  |
| VYND | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2026-06-15); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| VZLA | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| WBD | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| WBHC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (2025-08-14); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| WEAV | tarama_disi | son geçerli gün karar günü değil (2026-10-23); D3 NA (son5_yok); D4 NA (son5_yok) |  |
| WELPP | tarama_disi | D3 NA (oran: önceki geçerli gün 91 < 100; yüzde: önceki geçerli gün 91 < 150); D4 NA (oran: önceki geçerli gün 91 < 100; yüzde: önceki geçerli gün 91 < 150) |  |
| WEWA | tarama_disi | son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| WHK | tarama_disi | D4 NA (yüzde: önceki geçerli gün 120 < 150) |  |
| WORX | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| XAGE | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| XESP | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe); son geçerli gün karar günü değil (-); D3 NA (nan); D4 NA (nan) |  |
| XLAB | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| XTND | tarama_disi | D3 NA (oran: önceki geçerli gün 59 < 100; yüzde: önceki geçerli gün 59 < 150); D4 NA (oran: önceki geçerli gün 59 < 100; yüzde: önceki geçerli gün 59 < 150) |  |
| YBGJ | tarama_disi | D3 NA (oran: önceki geçerli gün 40 < 100; yüzde: önceki geçerli gün 40 < 150); D4 NA (oran: önceki geçerli gün 40 < 100; yüzde: önceki geçerli gün 40 < 150) |  |
| YHC | tarama_disi | devralma süzgeci (fiyat tabanlı şüphe) |  |
| ZEOX | tarama_disi | son geçerli gün karar günü değil (2026-12-03) |  |
| ZICX | tarama_disi | D3 NA (oran: önceki geçerli gün 39 < 100; yüzde: önceki geçerli gün 39 < 150); D4 NA (oran: önceki geçerli gün 39 < 100; yüzde: önceki geçerli gün 39 < 150) |  |

## 6. Üç sıralamanın ilk 15'i (havuz; bilgi)

### BIST — Üç sıralamanın ilk 15'i (havuz)
- D1: GSRAY 0,000, ZRGYO 0,221, ARSAN 0,328, TURSG 0,355, INVES 0,381, ALGYO 0,394, CLEBI 0,407, KUTPO 0,460, PNSUT 0,490, KLSYN 0,538, THYAO 0,549, AKFIS 0,559, SAYAS 0,574, CEOEM 0,617, OZYSR 0,622
- D3: GSRAY 0,000, AKFIS 0,155, ARSAN 0,172, SAYAS 0,187, ZRGYO 0,189, ALGYO 0,240, TURSG 0,271, SELEC 0,287, FZLGY 0,309, INVES 0,312, CEOEM 0,325, TKFEN 0,326 (liste), KLSYN 0,328, OZYSR 0,332, PNSUT 0,342
- D4: ARSAN 0,000, INVES 0,008, ALGYO 0,012, ZRGYO 0,012, CLEBI 0,020, GSRAY 0,028, LRSHO 0,028, TURSG 0,033, SAYAS 0,037, KLSYN 0,045, KUTPO 0,049, TKFEN 0,057 (liste), EDIP 0,065, USHOL 0,065, GENTS 0,077

### ABD — Üç sıralamanın ilk 15'i (havuz)
- D1: RSG 0,024, TXNM 0,051, OTIS 0,077, WM 0,087, OUT 0,093, MSI 0,102, CF 0,116, L 0,130, CRC 0,137, SSNC 0,140, NI 0,155, AWR 0,158, HWKN 0,164, MAR 0,164, CNQ 0,170
- D3: RSG 0,044, FIGR 0,072, PURR 0,083, OSCR 0,090, CF 0,094, OTIS 0,103, OUT 0,117, MSI 0,119, VIR 0,121, NESR 0,124, RYAN 0,130, IMMX 0,133, CRC 0,133, HWKN 0,136, HRMY 0,153
- D4: CF 0,000, CRC 0,000, ESTC 0,000, FMCC 0,000, HRMY 0,000, HWKN 0,000, IE 0,000, IMMX 0,000, MSI 0,000, NESR 0,000, NI 0,000, OSCR 0,000, OTIS 0,000, PURR 0,000, RSG 0,000

## 7. Dağılım (ayıklanmamış hisseler)

### BIST — Dağılım
- havuz: ölçülen 429; GOVDE5 <= 0,50: 9 (%2,1); <= 1,00: 53 (%12,4)
- tarama_disi: ölçülen 134; GOVDE5 <= 0,50: 6 (%4,5); <= 1,00: 16 (%11,9)

### ABD — Dağılım
- havuz: ölçülen 2243; GOVDE5 <= 0,50: 177 (%7,9); <= 1,00: 753 (%33,6)
- tarama_disi: ölçülen 1363; GOVDE5 <= 0,50: 58 (%4,3); <= 1,00: 195 (%14,3)

## 8. Bilinen örnekler (§6; betimleme, kapı değil; `test` yeniden üretti)

| örnek | karar | D1 gövde % | sınıf | D3 oran | D4 yüzdelik | BOY5_ORAN (v3 G5_MED) | DOJİ / KÜÇÜK gün (5'te) | bugünkü pazar REF_MED'e göre aday olur mu |
|---|---|---|---|---|---|---|---|---|
| TEHOL | 2024-12-06 | 1,20 | DEĞİL | 0,76 | %30 | 0,53 (0,53) | 1 / 2 | hayır (D3 0,76 > 0,55; D4 %30 > %25) |
| TEHOL | 2024-12-13 | 0,56 | KÜÇÜK | 0,38 | %6 | 0,62 (0,62) | 1 / 4 | evet |
| RKLB | 2026-03-13 | 3,01 | DEĞİL | 0,88 | %45 | 0,86 (0,86) | 0 / 0 | hayır |
| RKLB | 2026-03-20 | 6,62 | DEĞİL | 1,93 | %97 | 1,30 (1,30) | 0 / 0 | hayır |
| OZYSR | 2026-12-04 | 0,62 | KÜÇÜK | 0,33 | %8 | 0,57 (0,57) | 2 / 5 | evet (BIST havuz 16. aday; PDF'te yok) |

Olumlu örnek TEHOL'ün 6 Ara 2024 tarihi bu ölçüde küçük çıkmıyor; 13 Ara 2024 çıkıyor. RKLB iki tarihte de küçük değil (v3'te de elenmişti).

## 9. KONTROL LİSTESİ (K1-K14)

| madde | durum | kanıt |
|---|---|---|
| K1 kontrol grubu | UYGULANMAZ | betimleme / sıralama; getiri ve eş karşılaştırması yok |
| K2 geleceğe bakma | EVET | `kos` karar sonrası bar kalırsa durur (gelecek bar atılan 0); teyitli devralma ilan_tarihi <= karar; web teyidi karar sonrası haber kullanmadı (en geç ilan 2 Ara 2026) |
| K3 geçerli bar | EVET | geçerli gün = hacim > 0 ve H > L; `test` T: geçersiz gün atlama geçti; son geçerli gün karar günü değilse ayıklandı (BIST 12, ABD 271) |
| K4 tekilleştirme | UYGULANMAZ | olay yok; hisse başına tek satır (csv'de yinelenen sembol denetimi) |
| K5 giriş fiyatı | UYGULANMAZ | alım / getiri yok |
| K6 veri birimi | EVET | ham (düzeltilmemiş) fiyat, oranlar yüzde; tek kip. AÇIK KUSUR: fiyat adımı (aşağıda HATA 1) |
| K7 hayatta kalma | EVET | evren bugünün listesi; tarama betimleme, yanlılık sonuç taşımaz; listeden çıkan GETYQ ayıklandı |
| K8 örneklem | UYGULANMAZ | istatistik iddia yok; adaylar tek tek listeli |
| K9 ön kayıt | EVET | iş tanımı koşudan önce yazıldı; eşikler (0,50; 1,00; 5 / 120 / 250; 15 sayfa) değişmedi |
| K10 ayrıştırma | EVET | 4 hissede (ARSAN, TKFEN, RSG, ESTC) D1 / D3 / D4 bağımsız kısa kodla ham pkl'den yeniden üretildi, dördü tuttu; 3 teyit kaynağı WebFetch ile açılıp okundu |
| K11 yeniden üretim | EVET | yukarıdaki 4 hisse x 3 ölçü; aday sayıları csv'den yeniden sayıldı (BIST 38 / 14, ABD 172 / 50) |
| K12 ifade | EVET | 'aday listesi; ölçülmüş sinyal değil'; yön / öneri dili yok; yorum ayrı cümlede |
| K13 süreç | EVET | çakışma kapısı korundu; yasak dosyalara dokunulmadı; PDF metninde ad / e-posta yok; commit yok |
| K14 boyut | UYGULANMAZ | öneri değil |

## 10. HATA

1. ÖLÇÜ KUSURU (fiyat adımı; düzeltilmedi, eşikler değişmez; karar ana modelin): düşük fiyatlı hissede bir fiyat adımı (0,01) gövde eşiğinden büyük; gövde ya 0 ya da >= 1 adım olur, 'doji' yapay çıkar. Adaylarda 1 adımın > %0,5 olduğu 15 ad: BIST GSRAY (0,66 TL, 1 adım %1,52, gövde 0, PDF #6), LRSHO (#7), OZGYO, BORLS, SASA (dışı); ABD tarama dışı UAVS (PDF son sayfa #1), REFR, LIQT, IKT, GPOX, DVLT, RMSL, BNBX, VNRX, AITX (hepsinde gövde 0). GSRAY'ın günlük boyu ~%3; mum gözle küçük olmayabilir.
2. KOD (A3 buldu, düzeltti): PDF, son sayfa ve levhalara teyide girmemiş ad girebiliyordu (web teyidi ayıklayınca sıra kayıyor; ABD tarama dışı FHTX ve CREX teyitsiz girecekti). Düzeltme: kucuk_mum_sirala.py'ye `teyit_girdi` sütunu, `_ks_teyitli` süzgeci ve `ks_pdf` kapısı (teyitsiz ya da ayıklanmış ad PDF'e girerse durur). `test` 19 / 19 geçti.
3. BİÇİM: web teyidi dosyaları (teyit_BIST.json, teyit_ABD.json) kodun beklediği teyit.json biçiminde değildi; A3 dönüştürdü (sahte = devralma, spac, cagri, tek_fiyat_tedbir, islem_kapali, listeden_cikis).
4. KAYNAK: iş tanımı birincil kaynak istiyor; LIND / HHS kaynağı şirket duyurusunun finviz yeniden yayını, GETYQ ikincil haber sitesi; SEC 8-K açılmadı. ABD 25 'temiz' adın kaynak adresi yok. BIST'te çağrı / işlem sırası kapalı için KAP sembol sayfası açılamadı ('temiz' = bulgu yok).
5. ABD REF_MED 12 değil 11 liste hissesiyle (LCLN D4 NA); kod uyarı verdi, ortanca NA'yı atladı.
6. GÖSTERİM: son sayfadaki sıra paydası ayıklanmamış havuz (ABD 2.243), sıra ise liste hisseleri dahil hesaplandı (LCLN 1.185 / 2.243 gibi). Küçük tutarsızlık; düzeltilmedi.
7. Web teyidi ham notunda yazım hatası ('acigia'); KLSYN tedbir türü kaynak tablosunda okunamadı, haber sitesinden alındı.
