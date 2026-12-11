# EK 3 RAPORU — SEÇİLMİŞ LİSTE + BOLLINGER: YENİDEN GİRİŞ (Y1) VE 'KOŞANI BIRAK' (Y2) (10 Aralık 2026; ABD)

Ön kayıt: IZ_ARA7_LISTE_BOLL_EK3_2026-12-10.md (ef4cb4c; ölçümden önce). Kod: para_denetim/liste_boll.py (`ek3kuru`, `ek3`). Sonuç: para_denetim/liste_boll_ek3_sonuc.json. Açık veri (en fazla ADAY); veride batan şirket YOK; öneri DEĞİLDİR. 1.000 $, 10 yuva, maliyet %0,2, 200 eşli kura sırası; D1 = 2021 - 2026-08-31, D2 = 2015 - 2020.

## ETİKETLER (ön kayıt tablosu, sırayla)
| kol | D1 a (liste: tabanı geçen sıra payı) | D1 c (havuz) | D1 h | D2 a | D2 c | D2 h | b (bilgi) D1 / D2 | en derin düşüş liste kol / taban (D1; D2) | ETİKET |
|---|---|---|---|---|---|---|---|---|---|
| Y1 | HAYIR (%31) | HAYIR (%16) | HAYIR (1 432 / 1 595) | HAYIR (%4) | HAYIR (%81) | HAYIR (1 877 / 2 313) | EVET / HAYIR | %48,6 / %46,2; %48,2 / %37,3 | **İYİLEŞTİRMİYOR — DÜŞÜŞÜ ARTIRIYOR** |
| Y2 | EVET (%97) | HAYIR (%16) | HAYIR (1 335 / 1 595) | EVET (%93) | HAYIR (%64) | HAYIR (1 551 / 2 313) | HAYIR / EVET | %41,2 / %46,2; %40,2 / %37,3 | **YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)** |

- Y1: a iki dönemde HAYIR -> kural 4 'İYİLEŞTİRMİYOR'; liste kolunun en derin düşüşü D2'de tabandan 10,9 puan derin -> 'DÜŞÜŞÜ ARTIRIYOR'.
- Y2: a iki dönemde EVET, c iki dönemde HAYIR -> kural 1 ve 2 tutmaz, kural 3 'YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)'. Havuzda Y2 tabandan kötü (D1 1 335 / 2 007; D2 1 551 / 1 376 ama sıraların yalnız %63,5'inde) ve iki dönemde de havuzu beklemenin altında.
- OKUMA KARARI: 'DÜŞÜŞÜ ARTIRIYOR' notu liste kolunun süren hesap düşüşüyle (ortanca) okundu (etiketin a şartı liste kolu); havuz düşüşü tabloda ayrıca yazılı (Y1 D1 havuz %45,2 / %35,1; Y2 D1 havuz %44,1 / %35,1).

## D1 (2021 - 2026 (31 Ağu)): süren hesap
| kol | nüfus | süren ortanca [5; 95] | beklemek | en derin düşüş (beklemek) | en kötü yıl | yuva doluluğu | tabanı geçen sıra payı |
|---|---|---|---|---|---|---|---|
| TABAN | puanlı liste | 1 487 [1 278; 1 574] | 1 312 | %46,2 (%47,2) | 2023: 788 | %63 | - |
| TABAN | uygun havuz | 2 007 [1 354; 2 711] | 1 595 | %35,1 (%44,9) | 2022: 572 | %88 | - |
| TABAN | işaretli (bilgi) | 1 048 [761; 1 260] | 1 044 | %48,2 (%62,2) | 2022: 672 | %64 | - |
| Y1 | puanlı liste | 1 350 [918; 1 570] | 1 312 | %48,6 (%47,2) | 2022: 837 | %71 | %31 |
| Y1 | uygun havuz | 1 432 [827; 2 125] | 1 595 | %45,2 (%44,9) | 2022: 605 | %81 | %16 |
| Y1 | işaretli (bilgi) | 1 468 [967; 1 805] | 1 044 | %48,8 (%62,2) | 2022: 667 | %70 | - |
| Y2 | puanlı liste | 1 781 [1 537; 2 006] | 1 312 | %41,2 (%47,2) | 2023: 876 | %79 | %97 |
| Y2 | uygun havuz | 1 335 [766; 2 116] | 1 595 | %44,1 (%44,9) | 2022: 672 | %82 | %16 |
| Y2 | işaretli (bilgi) | 894 [638; 1 274] | 1 044 | %53,9 (%62,2) | 2022: 677 | %67 | - |

Her yıl baştan (ortanca; liste kolu / havuz):
| yıl | liste TABAN | liste Y1 | liste Y2 | listeyi beklemek | havuz TABAN | havuz Y1 | havuz Y2 | havuzu beklemek |
|---|---|---|---|---|---|---|---|---|
| 2021 | 1 056 | 1 005 | 915 | 959 | 1 439 | 1 322 | 1 198 | 1 276 |
| 2022 | 1 000 | 837 | 902 | 911 | 572 | 605 | 672 | 759 |
| 2023 | 788 | 924 | 876 | 880 | 1 146 | 1 192 | 1 092 | 1 138 |
| 2024 | 1 291 | 1 330 | 1 231 | 1 135 | 1 220 | 1 035 | 1 162 | 1 052 |
| 2025 | 1 337 | 1 189 | 1 428 | 1 243 | 1 229 | 1 288 | 1 096 | 1 141 |
| 2026 | 1 190 | 1 226 | 1 192 | 1 210 | 1 234 | 1 080 | 884 | 1 206 |
- Y1 b (bilgi): liste kol 1 350 > beklemek 1 312 ? ; kol >= beklemek yıl sayısı 4 / 6 -> EVET
- Y2 b (bilgi): liste kol 1 781 > beklemek 1 312 ? ; kol >= beklemek yıl sayısı 2 / 6 -> HAYIR

İşlem düzeyi (D1; kapanan işlemler; % sütunları kapanan üzerinden, 200 gün / 60 gün payları bütün girişler):
| kol | nüfus | işlem | açık | kârlı % | ort % | ortanca % | en kötü %5 | <= -%20 % | >= +%20 % | >= +%50 % | tutma ortancası (gün) | girişte 200 gün ort. altında % | girişte 60 günde -%20'den çok düşmüş % | x3 atılan |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TABAN | liste | 558 | 5 | 64,0 | 1,68 | 3,90 | -23,6 | 7,1 | 5,8 | 0,0 | 17 | 62,9 | 19,0 | 0 |
| TABAN | havuz | 8132 | 145 | 64,6 | 1,56 | 3,91 | -31,9 | 10,1 | 8,0 | 0,6 | 18 | 52,9 | 19,2 | 2 |
| TABAN | isaretli | 863 | 18 | 65,1 | 2,21 | 4,04 | -35,1 | 12,8 | 13,6 | 0,9 | 19 | 58,2 | 25,5 | 1 |
| Y1 | liste | 931 | 11 | 66,1 | 1,04 | 3,05 | -22,6 | 7,0 | 4,1 | 0,0 | 10 | 51,1 | 13,5 | 0 |
| Y1 | havuz | 13865 | 215 | 65,6 | 1,08 | 2,98 | -28,2 | 8,1 | 5,1 | 0,3 | 11 | 44,3 | 13,9 | 3 |
| Y1 | isaretli | 1434 | 32 | 66,1 | 1,71 | 3,70 | -32,9 | 10,6 | 8,7 | 0,5 | 13 | 49,2 | 19,7 | 1 |
| Y2 | liste | 555 | 10 | 49,4 | 1,78 | -0,06 | -26,1 | 8,4 | 11,9 | 1,8 | 28 | 63,1 | 19,3 | 0 |
| Y2 | havuz | 8056 | 202 | 51,3 | 1,77 | 0,44 | -35,6 | 12,5 | 13,2 | 3,0 | 31 | 53,1 | 19,5 | 2 |
| Y2 | isaretli | 859 | 29 | 50,4 | 1,99 | 0,19 | -40,5 | 15,8 | 16,6 | 4,7 | 30 | 58,3 | 25,5 | 1 |

Yalnız Y1 kaynaklı işlemler (kapanan):
| nüfus | Y1 işlem payı % | işlem | kârlı % | ort % | ortanca % | en kötü %5 |
|---|---|---|---|---|---|---|
| liste | 61,3 | 571 | 67,5 | 0,67 | 2,67 | -21,7 |
| havuz | 62,3 | 8637 | 66,5 | 0,84 | 2,63 | -25,0 |
| isaretli | 58,2 | 834 | 67,0 | 1,47 | 3,71 | -29,8 |

Y2 'rastgele giriş, aynı çıkış' (bilgi; havuz; 50 çekim; açık kalan 8776 ve x3 / çıkışı geçersiz 227 sayılmadı):
| | işlem | kârlı % | ort % | ortanca % | en kötü %5 |
|---|---|---|---|---|---|
| Y2 (kural girişi) | 7854 | 51,3 | 1,77 | 0,44 | -35,6 |
| rastgele giriş + Y2 çıkışı | 393797 | 48,9 | 1,48 | -0,20 | -34,1 |
- Y2 açık işlemler: liste silahsız 5 / silahlı 5; havuz silahsız 144 / silahlı 58.

## D2 (2015 - 2020): süren hesap
| kol | nüfus | süren ortanca [5; 95] | beklemek | en derin düşüş (beklemek) | en kötü yıl | yuva doluluğu | tabanı geçen sıra payı |
|---|---|---|---|---|---|---|---|
| TABAN | puanlı liste | 1 499 [1 449; 1 567] | 1 573 | %37,3 (%57,5) | 2020: 935 | %61 | - |
| TABAN | uygun havuz | 1 376 [911; 1 944] | 2 313 | %51,0 (%50,9) | 2015: 855 | %85 | - |
| TABAN | işaretli (bilgi) | 970 [960; 1 018] | 5 292 | %36,5 (%49,5) | 2015: 854 | %38 | - |
| Y1 | puanlı liste | 1 306 [1 161; 1 494] | 1 573 | %48,2 (%57,5) | 2018: 849 | %73 | %4 |
| Y1 | uygun havuz | 1 877 [1 153; 2 562] | 2 313 | %49,0 (%50,9) | 2018: 839 | %87 | %81 |
| Y1 | işaretli (bilgi) | 824 [693; 938] | 5 292 | %52,7 (%49,5) | 2015: 839 | %45 | - |
| Y2 | puanlı liste | 1 713 [1 487; 1 950] | 1 573 | %40,2 (%57,5) | 2015: 911 | %80 | %93 |
| Y2 | uygun havuz | 1 551 [764; 2 251] | 2 313 | %46,8 (%50,9) | 2015: 743 | %84 | %64 |
| Y2 | işaretli (bilgi) | 2 134 [2 061; 2 182] | 5 292 | %45,0 (%49,5) | 2015: 788 | %55 | - |

Her yıl baştan (ortanca; liste kolu / havuz):
| yıl | liste TABAN | liste Y1 | liste Y2 | listeyi beklemek | havuz TABAN | havuz Y1 | havuz Y2 | havuzu beklemek |
|---|---|---|---|---|---|---|---|---|
| 2015 | 1 051 | 949 | 911 | 767 | 855 | 872 | 743 | 818 |
| 2016 | 1 408 | 1 430 | 1 379 | 1 153 | 1 163 | 1 353 | 1 297 | 1 286 |
| 2017 | 1 071 | 1 025 | 1 125 | 1 362 | 1 080 | 1 060 | 946 | 1 174 |
| 2018 | 1 068 | 849 | 1 007 | 798 | 856 | 839 | 918 | 925 |
| 2019 | 981 | 921 | 1 117 | 1 100 | 1 224 | 1 195 | 1 251 | 1 300 |
| 2020 | 935 | 1 285 | 1 444 | 1 488 | 1 257 | 1 578 | 1 598 | 1 558 |
- Y1 b (bilgi): liste kol 1 306 > beklemek 1 573 ? ; kol >= beklemek yıl sayısı 3 / 6 -> HAYIR
- Y2 b (bilgi): liste kol 1 713 > beklemek 1 573 ? ; kol >= beklemek yıl sayısı 4 / 6 -> EVET

İşlem düzeyi (D2; kapanan işlemler; % sütunları kapanan üzerinden, 200 gün / 60 gün payları bütün girişler):
| kol | nüfus | işlem | açık | kârlı % | ort % | ortanca % | en kötü %5 | <= -%20 % | >= +%20 % | >= +%50 % | tutma ortancası (gün) | girişte 200 gün ort. altında % | girişte 60 günde -%20'den çok düşmüş % | x3 atılan |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TABAN | liste | 571 | 0 | 66,0 | 1,55 | 3,60 | -26,9 | 8,4 | 6,5 | 0,4 | 19 | 58,8 | 18,6 | 0 |
| TABAN | havuz | 3813 | 0 | 68,3 | 2,22 | 4,35 | -28,5 | 8,5 | 7,1 | 0,7 | 17 | 57,0 | 17,7 | 1 |
| TABAN | isaretli | 272 | 0 | 64,0 | 0,81 | 3,53 | -28,7 | 9,6 | 5,1 | 0,4 | 19 | 54,4 | 18,0 | 0 |
| Y1 | liste | 945 | 0 | 65,5 | 1,04 | 2,46 | -24,8 | 6,6 | 3,5 | 0,3 | 12 | 46,2 | 13,0 | 0 |
| Y1 | havuz | 6562 | 0 | 69,0 | 1,71 | 3,05 | -24,3 | 6,5 | 4,4 | 0,4 | 11 | 48,1 | 13,5 | 1 |
| Y1 | isaretli | 446 | 0 | 65,9 | 0,64 | 2,68 | -24,4 | 7,4 | 3,6 | 0,2 | 12 | 47,3 | 13,9 | 0 |
| Y2 | liste | 566 | 0 | 56,0 | 2,93 | 1,24 | -34,0 | 11,0 | 14,7 | 2,3 | 34 | 58,8 | 18,6 | 0 |
| Y2 | havuz | 3767 | 0 | 57,2 | 4,03 | 1,85 | -31,2 | 10,1 | 15,4 | 3,3 | 32 | 57,1 | 17,9 | 2 |
| Y2 | isaretli | 269 | 0 | 58,0 | 6,37 | 1,70 | -33,3 | 11,2 | 18,6 | 4,8 | 32 | 55,0 | 18,2 | 0 |

Yalnız Y1 kaynaklı işlemler (kapanan):
| nüfus | Y1 işlem payı % | işlem | kârlı % | ort % | ortanca % | en kötü %5 |
|---|---|---|---|---|---|---|
| liste | 60,7 | 574 | 66,6 | 0,83 | 2,31 | -20,5 |
| havuz | 62,1 | 4073 | 69,8 | 1,37 | 2,60 | -20,8 |
| isaretli | 60,1 | 268 | 66,0 | 0,11 | 2,10 | -20,5 |

Y2 'rastgele giriş, aynı çıkış' (bilgi; havuz; 50 çekim; açık kalan 0 ve x3 / çıkışı geçersiz 89 sayılmadı):
| | işlem | kârlı % | ort % | ortanca % | en kötü %5 |
|---|---|---|---|---|---|
| Y2 (kural girişi) | 3767 | 57,2 | 4,03 | 1,85 | -31,2 |
| rastgele giriş + Y2 çıkışı | 188261 | 54,1 | 4,09 | 1,01 | -30,1 |
- Y2 açık işlemler: liste silahsız 0 / silahlı 0; havuz silahsız 0 / silahlı 0.

## CORT 2026 (liste kolu; CORT listede 2022 ve 2026)
| kol | alış (sinyal) | alış fiyatı | satış (çıkış sinyali) | satış fiyatı | % |
|---|---|---|---|---|---|
| TABAN (TABAN) | 2026-01-07 (2026-01-06) | 36,30 | 2026-03-26 (2026-03-25) | 38,76 | 6,8 |
| Y1 (TABAN) | 2026-01-07 (2026-01-06) | 36,30 | 2026-03-26 (2026-03-25) | 38,76 | 6,8 |
| Y1 (Y1) | 2026-07-15 (2026-07-14) | 90,30 | 2026-07-24 (2026-07-23) | 96,76 | 7,2 |
| Y1 (Y1) | 2026-07-29 (2026-07-28) | 94,84 | 2026-07-31 (2026-07-30) | 118,11 | 24,5 |
| Y2 (TABAN) | 2026-01-07 (2026-01-06) | 36,30 | 2026-07-14 (2026-07-13) | 86,40 | 138,0 |
| beklemek (yıl başı açılış -> 31 Ağustos kapanışı 113,35) | | | | | 217,0 |
- Y2'de silahlanma günü 2026-03-25; Y1 ilk ek sinyal 2026-07-14 (beklenen 2026-07-14: EVET); Y2 7 Ocak alımının çıkış sinyali 2026-07-13 (beklenen 2026-07-13: EVET).

## MEKANİK DENETİMLER (para hesabından önce; `ek3kuru`, sonra `ek3` içinde yeniden)
- Sentetik test: EVET (C1_gunleri, W_gunleri, Y1_zincir, Y1_izin, TABAN_esit, TABAN_zincir, Y2_A_silah_gunu, Y2_B, Y2_B_getiri, Y2_C_silahsiz, C1_bilesenler); sınır mumları: u günü (t = u+1, pencere boş; u günündeki Lf <= ORTA sayılmıyor), pencerenin u'ya denk gelen günü, kırmızı mum, alt temasla Y1'in kapanması, liste izni, silahlanma günü kapanışı ORTA altında (k = u1), silahlanmadan önceki ORTA altı kapanış sayılmıyor, hiç silahlanmayan pozisyon AÇIK.
- ORTA = (ALT + ÜST) / 2 göreli fark en çok 0.0; sonluluk deseni aynı.
- TABAN modu (yeni makine) = eski makine (yeni=True), bütün hisseler, 2015 - son: 110090 işlemde hisse farkı 0.
- Değişikliksiz koşu D1: liste 1 487 [1 278; 1 574], havuz 2 007; ana sonuçla en büyük fark 0.0, işlem sayısı farkı 0 / 0: EVET.
- Değişikliksiz koşu D2: liste 1 499 [1 449; 1 567], havuz 1 376; ana sonuçla en büyük fark 0.0, işlem sayısı farkı 0 / 0: EVET.
- Kesme denetimi (veri t'de fiziksel kesik, bant / ORTA / alt temas döngüyle bağımsız yazım): Y1 400 karar (200 makine olayı + 200 rastgele; 212 EVET) fark 0; Y2 400 karar (200 olay + 200 rastgele; 213 EVET) fark 0: EVET.
- CORT sağlaması: iki beklenen tarih de tuttu.
- Eski komutlar: makine_hisse / Makine / ek / ek2 / kos kodu değişmedi (git diff yalnız ekleme + komut listesi).

## KONTROL LİSTESİ
- K1 kontrol grubu: EVET — taban kural aynı liste, aynı havuz, aynı 200 kura tohumu; beklemek aynı liste / havuz.
- K2 geleceğe bakma: EVET — Y1 sinyali ve Y2 çıkışı yalnız t'ye kadarki bant / ORTA; kesme denetimi 800 kararda fark 0; liste karar günü verisiyle (ana iş A0.3).
- K3 geçerli bar: EVET — C1 ve ORTA altı kapanış geçerli bar ve tam pencere ister; giriş günü geçerli bar; çıkışı geçersiz işlem atılır (ana işle aynı).
- K4 tekilleştirme: EVET — hisse başına aynı anda tek işlem; yeniden giriş kilidi ana işle aynı.
- K5 giriş fiyatı: EVET — giriş t+1 açılış, satış ertesi açılış.
- K6 veri birimi: EVET — düzeltilmiş fiyatla yalnız oran; x3 temizliği ana işle aynı.
- K7 hayatta kalma: HAYIR değil, SINIR — veride batan şirket yok (yazıldı); Y2 dönmeyen hisseyi daha uzun tutar, etkisi eksik ölçülür.
- K8 örneklem / dönem: EVET — iki dönem; D1 2026-08-31'de kesik.
- K9 ön kayıt: EVET — ef4cb4c ölçümden önce; tanım / eşik değişmedi; yeni kol eklenmedi.
- K10 ayrıştırma: UYGULANMAZ (yeni ayrıştırma yok).
- K11 yeniden üretim: EVET — taban sayıları birebir; rapor tabloları sonuç dosyasından üretildi.
- K12 ifade: EVET — etiketler ön kayıt cümleleriyle; öneri dili yok.
- K13 süreç: EVET — mekanik denetimler geçmeden para hesabı koşmadı (`ek3` `ek3kuru` sonucunu ister ve denetimleri yeniden koşar).
- K14 boyut: UYGULANMAZ (para kurgusu ana işle aynı).

## HATA
- Kod sırasında bulunan ve koşudan önce düzeltilen: sentetik testte kırmızı mum günü ilk yazımda 'kapanış > önceki' şartını da bozuyordu (tek şartı sınamıyordu); kapanış 10,85 yapılarak yalnız 'kapanış > açılış' bozuldu. Sonuca etkisi yok.
- Ölçümde hata bulunmadı. Not: Y2'de D1 sonunda 202 havuz işlemi açık (144'ü hiç silahlanmadı); açık işlemler ana iş kuralıyla (kâğıt değer) hesaba girer.
