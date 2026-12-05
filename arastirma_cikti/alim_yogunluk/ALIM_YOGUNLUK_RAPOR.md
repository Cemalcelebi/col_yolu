# Ç329 ALIM YOĞUNLUĞU: AŞAMA 2 sonuç raporu (5 Aralık 2026)

Kod sha 772420ba… ve eşik sha 051101d3…, ön kayıt commit'i 7356872 ile aynı. Ölçüm sırası:
1. `plasebo`, 08:24:38'de.
2. Plasebo sonuçları okundu.
3. `kos`, 08:24:51'de, bir kez.

Çökme olmadı. Kod, ön kayıt ve test değişmedi.

Sonuç dosyası: ALIM_YOGUNLUK_SONUC.json (repo).

Satır verisi repo dışında, W içinde: /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/alim/veri/
- kos_satir.csv
- ek_satir.csv

## Sonuç özeti
- **B3 GEÇTİ → BIST-ADAY (bilgi; ileri test).**
  - B3 = bildirimin kendi günlerinde geri alım adedi / hacim ≥ %5.
  - Eşli fark +5,7 puan [+1,7; +10,3], n 449. BH q 0,10 ile reddedildi (p 0,002). Plasebo temiz.
  - Etki D2'de (+7,0 puan). D1'de +3,2 puan, anlamlı değil. Hücreler arasındaki fark anlamlı değil (z 0,97), dönemsel değil.
  - Medyan eşli fark eksi (-2,2 puan). Ortalamayı kuyruk taşıyor; buna karşın hücre içi sıra 0,566 ve en büyük 3 olay çıkınca da +3,2 puan kalıyor.
- **İçeriden alım yoğunluğu (A1, A3) TUTMADI.**
  - A1 -2,5 puan [-7,3; +3,2]. A3 -1,4 puan [-4,3; +1,6].
  - Doz yok: rho -0,02.
  - Olaylarda r60 ≤ -%20 payı eşlerden yüksek (A1 %17,5, eşler %12,5).
- **A2, B1, B2 ÖLÇÜLEMEDİ** (üst uç ≥ +5 puan).
  - B2 D2 tek başına +11,2 puan [+0,04; +22,3]. Birleşik sonuç +7,2 puan [-2,0; +17,0].
- Plasebo altı hipotezin hepsinde temiz: pay %1 – %3,5, |yanlılık| ≤ 0,36 puan. CETVEL KUSURLU yok.

## Ana tablo
Değerler 60 günlük eşli farktır (r60 − eşlerin ortalama r60'ı), puan cinsinden. Köşeli parantezler ay kümeli bootstrap ile %95 aralıktır (2000 tekrar). "Sıra", olayın r60'ının eşleri içindeki yüzdelik sırasıdır (0,50 = eşit).

| H | n D1 | n D2 | n birleşik | D1 ort [%95] | D2 ort [%95] | Birleşik ort [%95] | Medyan | Sıra (D1 / D2 / birleşik) | Karar | BH p / red | Plasebo pay / yanlılık |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 93 | 182 | 275 | -5,80 [-13,23; +2,45] | -0,76 [-7,06; +6,98] | -2,46 [-7,26; +3,25] | -7,72 | 0,438 / 0,491 / 0,473 | TUTMADI | 0,362 / hayır | %1 / -0,04 |
| A2 | 18 | 27 | 45 | +8,65 [-16,65; +38,05] | -3,05 [-18,24; +9,50] | +1,63 [-11,33; +16,19] | -2,20 | 0,520 / 0,494 / 0,504 | ÖLÇÜLEMEDİ | 0,816 / hayır | %2 / +0,06 |
| A3 | 294 | 446 | 740 | -1,47 [-6,19; +2,99] | -1,29 [-5,07; +2,55] | -1,36 [-4,27; +1,55] | -5,43 | 0,491 / 0,497 / 0,495 | TUTMADI (doz yok) | 0,681 (rho) / hayır | %1 / -0,16 |
| B1 | 116 | 193 | 309 | +0,04 [-6,78; +6,71] | +5,08 [-2,45; +11,31] | +3,19 [-1,97; +8,30] | -3,89 | 0,517 / 0,539 / 0,531 | ÖLÇÜLEMEDİ | 0,269 / hayır | %3,5 / +0,02 |
| B2 | 59 | 102 | 161 | +0,34 [-13,39; +14,25] | +11,18 [+0,04; +22,32] | +7,21 [-1,98; +16,99] | -2,43 | 0,553 / 0,556 / 0,555 | ÖLÇÜLEMEDİ | 0,141 / hayır | %2 / -0,05 |
| B3 | 162 | 287 | 449 | +3,24 [-1,17; +9,09] | +7,03 [+1,51; +12,74] | **+5,66 [+1,73; +10,27]** | -2,23 | 0,551 / 0,574 / 0,566 | **GEÇTİ → BIST-ADAY (bilgi; ileri test)** | 0,002 / **evet** | %3 / -0,36 |

Tablo notları:
- n, olay sayısından (1b: A1 279, A2 45, A3 756, B1 319, B2 164, B3 463) birkaç olay az. Aradaki olaylar eş < 3 ya da giriş barı ölçülemediği için düştü:
  - A1: 4 olay
  - A3: 16 olay
  - B1: 10 olay
  - B2: 3 olay
  - B3: 14 olay
- A3 doz: Spearman rho(Y, eşli fark) = -0,018 [-0,096; +0,061], p 0,681. Doz yok.
- DÖNEMSEL z değerlerinin hepsi < 1,96:
  - A1 0,95
  - A2 0,74
  - A3 0,06
  - B1 1,02
  - B2 1,17
  - B3 0,97
- "Sıra" sütunu kos çıktısında yok. ek_hesap.py ile modül yalnız içe aktarılarak hesaplandı; aynı eşler kullanıldı ve eşli ortalamalar birebir tuttu (en büyük sapma 1e-16).

## Mutlak paylar (birleşik; olay / eş)
- "Eş" sütunları her olayın eşlerindeki payın olaylar üzerinden ortalamasıdır.
- "Medyan r60" için eş tarafında olay başına eş ortalamasının medyanı alındı.
- x20 = 60 günde High ≥ 1,20 × giriş. h5 = 15 mumda +%5, -%5'ten önce. İkisi de ön kayıttaki tanımlardır.

| H | r60 > 0 | r60 ≥ +%20 | r60 ≤ -%20 | Ort. ham r60 | Medyan ham r60 | x20 | h5 |
|---|---|---|---|---|---|---|---|
| A1 | %58,2 / %56,3 | %31,3 / %31,7 | %17,5 / %12,5 | %13,5 / %16,0 | %4,1 / %8,7 | %57,5 / %58,6 | %56,4 / %57,3 |
| A2 | %62,2 / %55,6 | %40,0 / %33,4 | %13,3 / %11,0 | %18,7 / %17,0 | %7,3 / %5,2 | %60,0 / %58,7 | %55,6 / %48,7 |
| A3 | %58,2 / %57,3 | %32,4 / %32,7 | %15,7 / %12,5 | %14,7 / %16,0 | %5,8 / %10,1 | %58,4 / %59,2 | %57,8 / %55,9 |
| B1 | %60,5 / %53,6 | %31,7 / %26,7 | %10,0 / %12,2 | %14,0 / %10,8 | %6,6 / %6,6 | %58,6 / %56,7 | %58,9 / %59,2 |
| B2 | %68,3 / %59,3 | %36,0 / %33,0 | %4,3 / %10,4 | %23,3 / %16,1 | %9,3 / %8,0 | %60,2 / %57,1 | %59,6 / %55,8 |
| B3 | %69,5 / %59,6 | %37,2 / %32,8 | %7,1 / %10,3 | %21,6 / %15,9 | %11,2 / %10,3 | %61,2 / %58,2 | %61,5 / %55,4 |

## İkincil ölçüler (bilgi; birleşik)
- M2r: 15 mumluk oynaklık birimli getirinin eşler içindeki sırası − 0,50. Anlamlı etki eşiği +0,10.
- Ham 15 mum değeri eşli farktır (puan).

| H | M2r [%95] | Ham 15 mum eşli fark [%95] |
|---|---|---|
| A1 | -0,007 [-0,047; +0,029] | -0,58 [-2,68; +1,56] |
| A2 | -0,046 [-0,144; +0,050] | -0,37 [-6,16; +5,78] |
| A3 | +0,010 [-0,010; +0,031] | -0,12 [-1,36; +1,11] |
| B1 | +0,014 [-0,018; +0,048] | +0,01 [-1,61; +1,77] |
| B2 | +0,046 [+0,007; +0,080] | +2,88 [+0,72; +5,42] |
| B3 | +0,049 [+0,021; +0,076] | +0,90 [-0,36; +2,06] |

B3 ve B2 15 mumda da artıda. Ancak M2r +0,05 civarında; bu yaklaşık +%2,5'e denk gelir ve +0,10 eşiğinin yarısıdır.

## Bilgi satırları (karar dışı; birleşik)

| Satır | n | Ort [%95] | Etiket | M2r |
|---|---|---|---|---|
| A_hepsi | 946 | -1,23 [-4,18; +1,74] | TUTMADI | +0,009 |
| A_y05 | 417 | -1,20 [-5,21; +3,34] | TUTMADI | |
| A_y20 | 139 | +0,23 [-6,31; +7,30] | ÖLÇÜLEMEDİ | |
| A_y001 | 254 | -1,42 [-6,61; +4,01] | TUTMADI | |
| A_doran05 | 41 | -5,81 [-12,01; +0,30] | TUTMADI | |
| B_duyuru_hepsi | 445 | +2,95 [-1,30; +7,35] | ÖLÇÜLEMEDİ | +0,025 |
| B_program | 247 | -0,01 [-3,35; +3,49] | TUTMADI | +0,040 [+0,004; +0,086] |

## A3 doz: Y dilimleri
Dilim eşikleri ön kayıttaki bilgi eşikleridir.

| Y | n | Ort eşli fark | Medyan | Sıra | Olay r60 | Eş r60 |
|---|---|---|---|---|---|---|
| < 0,01 | 179 | -3,46 | -5,10 | 0,490 | %13,4 | %16,8 |
| 0,01 – 0,05 | 204 | +0,27 | -4,97 | 0,513 | %16,7 | %16,5 |
| 0,05 – 0,10 | 142 | -2,08 | -4,82 | 0,507 | %12,8 | %14,9 |
| 0,10 – 0,20 | 105 | -2,93 | -7,72 | 0,466 | %12,4 | %15,3 |
| ≥ 0,20 | 110 | +1,44 | -7,32 | 0,479 | %17,6 | %16,2 |

Yoğunluk arttıkça sonuç iyileşmiyor (rho -0,02).

## A2 olay listesi (n 45; hepsi)
Sütunlar: sembol, giriş, hücre, Y, hacim katı, r60, eş r60, fark. Satırlar D1, D2 sırasıyla.

OZRDN 2022-08-03 D1 0,18 3,7 -%6,6 %35,4 -42,0 · EGGUB 2022-08-31 D1 0,65 3,6 %34,3 %68,5 -34,2 · PAGYO 2022-09-09 D1 0,87 23,5 %49,8 %62,0 -12,2 ·
BAYRK 2022-10-17 D1 0,74 8,6 %29,9 %66,3 -36,4 · GLCVY 2022-11-17 D1 0,56 4,1 -%5,8 -%2,0 -3,8 · DOGUB 2023-01-10 D1 0,32 4,6 %66,3 -%2,9 +69,2 ·
SAMAT 2023-02-20 D1 0,38 3,1 %26,6 %2,9 +23,7 · HEKTS 2023-02-22 D1 0,17 5,7 -%35,0 -%6,1 -28,9 · PAGYO 2023-03-13 D1 0,49 20,4 %1,3 %3,5 -2,2 ·
KRGYO 2023-03-16 D1 0,16 3,4 %28,8 %7,8 +21,0 · ATAGY 2023-04-25 D1 0,17 4,9 %61,1 %59,1 +1,9 · PAGYO 2023-05-03 D1 0,31 4,5 %24,0 %62,7 -38,7 ·
OYLUM 2023-05-05 D1 0,14 4,6 %25,5 %66,5 -41,0 · AVGYO 2023-06-06 D1 0,16 5,9 %148,5 %81,6 +66,9 · BRKVY 2023-07-12 D1 0,10 6,2 %76,2 %71,9 +4,3 ·
GLRYH 2023-10-26 D1 0,51 3,1 %0,2 %8,4 -8,2 · BSOKE 2023-12-04 D1 0,54 7,0 %10,5 %33,5 -23,1 · BAYRK 2023-12-19 D1 0,32 10,7 %280,2 %40,7 +239,4 ·
PAPIL 2024-01-25 D2 0,15 3,3 %67,8 %11,9 +55,9 · AKSA 2024-02-19 D2 0,24 6,6 %31,8 %17,6 +14,2 · VERTU 2024-05-13 D2 0,11 3,9 -%5,6 -%6,3 +0,8 ·
SANEL 2024-05-14 D2 0,12 4,3 -%16,8 -%9,9 -6,9 · MMCAS 2024-05-15 D2 0,65 3,6 -%0,9 -%11,7 +10,8 · GLRYH 2024-06-11 D2 0,13 8,0 %14,6 %4,0 +10,6 ·
ULUSE 2024-07-12 D2 0,28 14,6 -%14,2 -%9,0 -5,3 · AKSEN 2024-08-23 D2 0,42 4,3 -%13,3 -%5,9 -7,4 · SAMAT 2024-08-23 D2 0,14 5,2 -%58,7 -%3,0 -55,7 ·
TKNSA 2024-08-23 D2 0,31 11,8 -%11,6 -%9,7 -1,9 · USAK 2024-10-01 D2 0,13 3,1 %24,3 %3,8 +20,6 · BIGCH 2024-10-02 D2 0,25 3,5 %14,3 %11,0 +3,3 ·
OBAMS 2024-10-08 D2 0,14 5,3 %59,3 %15,6 +43,7 · GLYHO 2024-11-14 D2 0,14 4,2 %7,3 %7,8 -0,5 · GUBRF 2024-11-27 D2 0,24 3,0 %14,1 %2,7 +11,4 ·
ULAS 2024-11-28 D2 0,56 4,9 -%3,4 -%3,3 -0,1 · KUYAS 2024-11-29 D2 0,10 5,1 %48,6 -%0,8 +49,3 · ICUGS 2025-02-10 D2 0,11 3,0 -%63,4 %5,2 -68,6 ·
LRSHO 2025-04-30 D2 0,54 3,7 %61,1 %14,9 +46,2 · DGNMO 2025-06-17 D2 0,24 6,2 %3,6 %42,9 -39,3 · GSDHO 2025-08-21 D2 0,32 5,0 -%15,9 -%2,9 -13,0 ·
AKSGY 2025-09-30 D2 0,19 3,1 -%5,1 -%2,8 -2,2 · AVGYO 2025-10-06 D2 0,38 8,2 -%45,7 %0,9 -46,6 · VKGYO 2025-11-18 D2 0,20 4,0 %3,9 %13,9 -9,9 ·
FLAP 2025-12-15 D2 0,12 3,3 %3,0 %5,1 -2,1 · FORMT 2026-04-15 D2 0,32 4,6 -%30,4 -%1,7 -28,7 · DCTTR 2026-05-26 D2 0,18 3,1 -%44,2 %17,0 -61,1

A2'nin +1,6 puanlık ortalamasını tek olay (BAYRK +239 puan) taşıyor. En büyük 3 olay çıkınca ortalama -7,2 puan.

## En iyi ve en kötü 5 olay (eşli fark, puan) ve büyük 3 olay çıkınca ortalama

| H | En iyi 5 | En kötü 5 | Ort / medyan | En büyük 3 çıkınca | En büyük 5 çıkınca | Sembol ortalamalarının ortalaması |
|---|---|---|---|---|---|---|
| A1 | ADESE +450, CEMAS +252, BAYRK +239, BTCIM +143, KUYAS +141 | BORLS -83, PCILT -73, ICUGS -69, SANFM -66, VANGD -65 | -2,5 / -7,7 | -6,0 | -7,1 | -3,2 (135 sembol) |
| A2 | BAYRK +239, DOGUB +69, AVGYO +67, PAPIL +56, KUYAS +49 | ICUGS -69, DCTTR -61, SAMAT -56, AVGYO -47, OZRDN -42 | +1,6 / -2,2 | -7,2 | -10,2 | +0,3 (39) |
| A3 | ADESE +450, EMKEL +253, CEMAS +252, BAYRK +239, BURCE +173 | ISSEN -134, DERHL -116, PAPIL -95, BURCE -91, MRGYO -86 | -1,4 / -5,4 | -2,7 | -3,2 | -3,0 (235) |
| B1 | TERA +486, TRHOL +297, FONET +282, ENERY +124, BLUME +98 | SASA -96, PEKGY -71, MERCN -66, DAGI -54, MSGYO -50 | +3,2 / -3,9 | -0,3 | -1,0 | +5,0 (175) |
| B2 | TERA +562, EFOR +187, CEMZY +140, ENERY +102, MERCN +101 | TEHOL -76, GEDIK -68, HALKB -64, VERUS -50, SANFM -45 | +7,2 / -2,4 | +1,7 | +0,4 | +11,0 (85) |
| B3 | TERA +534, TRHOL +297, FONET +282, SARKY +166, INVEO +134 | BORLS -78, PEKGY -77, LKMNH -65, MERCN -63, INVES -57 | +5,7 / -2,2 | **+3,2** | +2,5 | +5,3 (137) |

Notlar:
- B1 ve B2'nin artısı büyük ölçüde 1-3 olaydan geliyor. B3'ün artısı ise kuyruk çıkınca da sürüyor.
- TERA (2025 Mart – Nisan) B1, B2 ve B3'ün en iyi olayı. Bu, CLAUDE.md'deki "TEHOL / BINBN / KETLV gibi grup girişi" türü bir hisse. Fon krizi kesiği öncesinde kalıyor.

## ÖN KAYITSIZ BİLGİ (iki kesit; karar değil)
1. B3, sembol kümeli bootstrap (aynı hissenin tekrar eden olayları için):
   - +5,66 [+1,14; +10,85], 137 sembol.
   - En çok olaylı semboller: LKMNH 19, MPARK 19, VERUS 16, NTHOL 16, AHGAZ 15.
   - Sembol ortalamalarının ortalaması +5,3.
   - Sonuç tek bir sık geri alımcı hisseden gelmiyor.
2. B3, en büyük 3 olay çıkarılıp ay kümeli bootstrap:
   - Birleşik +3,20 [+0,22; +6,30].
   - D1 +1,51 [-2,50; +6,73].
   - D2 +4,16 [+0,13; +8,22].
   - Alt uç sıfıra yakın; sonuç kuyruğa duyarlı.

## K7 (hayatta kalma) notu
- Yahoo yalnız bugün işlem gören sembolleri verdi: 785 sembolün 609'u.
- Kayıp olaylar:
  - A kolu: 34 sembol / 447 bildirim (309'u net alım).
  - B kolu: 6 sembol / 51 bildirim.
- Bu olaylar da, işlem görmeyen hisselerden gelecek eşler de ölçüme girmedi.
- Kayıp B'de küçük (%0,6 bildirim). A'da daha büyük; batan şirketlerde içeriden alım sonrası kayıp varsa A'nın zaten eksi olan sonucu daha da kötüleşir, iyileşmez.
- Eş havuzu olayla aynı evrenden (aynı Yahoo BIST verisi, aynı maske). Plasebo bunu sayıyla doğruluyor.

## ÖZ DENETİM (modülsüz yeniden hesap; oz_denetim.py)
- r60 ham fiyat.pkl'den yeniden hesaplandı: takvim ≥ 30 geçerli bar, kapanış 5 güne dek ileri taşındı, 59 işlem günü sonrası kapanış / giriş açılışı − 1, kesik 2026-08-31.
  - A1 D2: 182/182 birebir.
  - B3 D2: 287/287 birebir.
  - B3 D1: 162/162 birebir.
  - En büyük sapma 4e-16.
- fark = r60 − esli_r60 bütün satırlarda tutuyor.
- Aralıklar kendi ay kümeli bootstrap'ımla (farklı tohum) yeniden hesaplandı:

  | Hücre | Benim sonucum | Modülün sonucu |
  |---|---|---|
  | A1 D2 | -0,76 [-6,94; +6,43] | -0,76 [-7,06; +6,98] |
  | B3 D2 | +7,03 [+1,39; +12,70] | +7,03 [+1,51; +12,74] |
  | B3 birleşik | +5,66 [+1,61; +9,89] | +5,66 [+1,73; +10,27] |
  | A1 birleşik | -2,46 [-7,48; +3,31] | -2,46 [-7,26; +3,25] |

  Hepsi tutuyor; kararlar aynı.
- Eş havuzu ayrıca ek_hesap.py'de olaylı maskeyle yeniden kuruldu: esli_r60 birebir (1e-16).
- Bu denetim bağımsız bir eşleme değil. Eşleme kodu modülün kodu.
- Plasebo kos'tan ÖNCE koşuldu: plasebo.json 08:24:38, SONUC.json 08:24:51. Plasebo kod sha'sı kos kapısında sınandı.

## KONTROL LİSTESİ
K1-K14 ön kayıtta EVET / UYGULANMAZ olarak dolu; kapı geçti. Bu aşamadaki uygulama:

| Madde | Konu | Uygulama |
|---|---|---|
| K1 | Eş | Aynı gün, aynı evren, olaysız, ≥ 3 eş. Plasebo %1 – %3,5. |
| K2 | Geleceğe bakma | Giriş, yayından sonraki ilk takvim günü açılışı. |
| K3 | Geçerli bar | Kilitli bar ve şüpheli gün penceresi elendi. |
| K4 | Tekilleştirme | 20 gün tekilleştirme. |
| K5 | Giriş fiyatı | Giriş açılışı. |
| K6 | Birim | Hacim gün birimi. |
| K7 | Hayatta kalma | Yukarıda. |
| K8 | Örneklem / dönem | İki hücre, BH. |
| K9 | Ön kayıt | Plasebo → kos sırası, sha. |
| K10 | Ayrıştırma | 1c düzeltmesi sonuçtan önce yapıldı. |
| K11 | Yeniden üretim | Öz denetim. |
| K12 | İfade | En fazla BIST-ADAY; İZ yazılmadı. |
| K13 | Süreç | Commit yok, yasak dosyalar değişmedi. |
| K14 | Boyut | Uygulanmaz. |

## HATA
- Bu aşamada yeni hesap ya da veri hatası bulunmadı.
- H3 (1c'de düzeltildi; tarih okuma, plaseboda çökme) defter için açık duruyor.
- Eksik (hata değil, süreç notu):
  - Koordinatörün istediği "hücre içi sıra" ve "r60 > 0, ≥ +%20, ≤ -%20 eş payları" ön kayıtta ve kos çıktısında yoktu. Ön kayıttaki mutlak paylar x20 ve h5'ti.
  - Bu ölçüler, modül değiştirilmeden, ayrı betikle (ek_hesap.py) aynı eşler üzerinden betimleme olarak hesaplandı. Karara girmediler.

## Defter satırı TASLAKLARI (yalnız ana model işler)
- **IK_KAYIT Ç329** (ALIM YOĞUNLUĞU, BIST, KAP, 2022-07 .. 2026-08; ön kayıt 5c33fc0 + 7356872):
  - B3 (geri alım adedi / hacim ≥ %5): BIST-ADAY (bilgi; ileri test). +5,7 puan [+1,7; +10,3], n 449; D2 +7,0, D1 +3,2 (anlamlı değil). BH reddedildi. Plasebo %3. Medyan -2,2, sıra 0,566; en büyük 3 çıkınca +3,2 [+0,2; +6,3] (ön kayıtsız).
  - A1 TUTMADI (-2,5 [-7,3; +3,2]).
  - A3 TUTMADI, doz yok (rho -0,02).
  - A2, B1, B2 ÖLÇÜLEMEDİ. B2 D2 +11,2 [+0,04; +22,3].
  - ABD / Avrupa verisi yok; İZ yazılamaz (28 Ekim kuralı). Kasa kuralı gereği tek iz.
- **IK_GOREV**: 5 Aralık 2026, Ç329 AŞAMA 2.
  - Plasebo temiz; kos bir kez koşuldu.
  - B3 BIST-ADAY. İçeriden alım yoğunluğu tutmadı.
  - Öz denetim: A1 D2, B3 D2 ve B3 D1 r60 değerleri ham fiyattan birebir.
- **IK_ILERI** (B3): aynı kod, aynı eşik (≥ %5), aynı FI_OLCUT r60 eşli fark ve 2 Aralık kuralı.
  - Veri: kriz sonrası olağan döneme ait yeni B3 olayları (en az 150, ölçülebilir r60).
  - Tarih: koordinatör belirler. Kriz sonrası dönem testlere giremediği için en erken olağan dönem tanımlanınca.
  - Ek olarak ABD karşılığı: SEC 10-Q geri alım tabloları. Veri / izin kararı Cemal'in.
- **IK_HATA H3**: 5 Aralık 2026, Ç329 AŞAMA 2.
  - Hata: ay_olay_yukle, KAP ham tarih dizgisini (gg.aa.yyyy) biçimsiz okudu; plasebo çöktü.
  - Tür: ayrıştırma. Bulan: alt ajan (koşu).
  - Karara etkisi: yok; sonuç üretilmeden düzeltildi (7356872).
  - Ders: sürücü komutlarının dosyadan yükleme yolu, gerçek dosya biçimiyle uçtan uca sentetik testten geçmeli.
