# İZ ARAMA DEVRİ 7 EK — BÖLÜM A: BOLLINGER AYARI (U1, U3, U5, U6, U7) — RAPOR

Ön kayıt 05b2d8c + ek 28ca20b (U5) + ek 3 f84ae3c (U6) + ek 4 267b421 (U7). Mühür commit c95a33c (iz_ara7_ayar_muhur.json). AŞAMA 2 tek koşu: 2026-12-10 05:47:42 (396.7 sn); kod sürümü iz_ara7_ayar 1.1 (2026-12-10; ön kayıt 05b2d8c + ek 28ca20b + ek 3 f84ae3c + ek 4 267b421). Kural C1 SIKI (Ç386): alt bant teması + yeşil dönüş mumu -> ertesi açılış al; üst banda değince ertesi açılış sat; stopsuz. Taban ayar (20; 2,0). Sınama: ABD giriş 2021-01-04 .. 2026-05-29; Avrupa giriş 2017-01-02 .. 2026-05-29 (U3 2018-01-02 ..); fiyatlar 2026-08-31'de kesik. Birim: SEPET FARKI = iki kuralın günlük eşit ağırlıklı sepet getirisi farkı x 252, yıllık PUAN (+1,00 = yılda 1 puan). Aralıklar ay kümeli özyükleme %95 (10.000).

## BULGU TABLOSU (birincil kararlar)

| Kol | Birleşik (ABD + AVR) yıllık puan [%95] | p | ABD [%95] | AVRUPA [%95] | (a) | (c) | Etiket |
|---|---|---|---|---|---|---|---|
| U1 tek genel ayar A* = (20; 3.0) | +1,94 [+0,35; +3,57] | 0,010 | +3,86 [+0,91; +6,86] | +0,85 [-1,00; +2,71] | EVET | HAYIR | İYİLEŞTİRİYOR AMA KULLANILABİLİR DEĞİL |
| U3 hisseye özgü (iki yıl) | +0,34 [-1,08; +1,76] | 0,322 | +1,50 [-0,93; +4,11] | -0,40 [-2,15; +1,23] | HAYIR | HAYIR | TUTMADI |
| U5 oynaklık grubuna göre | +1,05 [-0,45; +2,52] | 0,087 | +2,56 [-0,01; +5,04] | +0,19 [-1,72; +2,00] | HAYIR | HAYIR | ÖLÇÜLEMEDİ |
| U6 bir yıllık ayar | -1,16 [-2,18; -0,16] | 0,987 | -0,69 [-2,22; +0,96] | -1,42 [-2,78; -0,18] | HAYIR | HAYIR | TUTMADI |
| U7 saygı (M15) grubuna göre | +1,06 [-0,43; +2,57] | 0,081 | +3,08 [+0,53; +5,57] | -0,08 [-1,97; +1,76] | HAYIR | HAYIR | ÖLÇÜLEMEDİ |

- U1: eğitimde en iyi tek ayar (20; 3.0), sınamada tabandan yılda +1,94 puan iyi ve aralığın alt ucu sıfırın üstünde. Ama kullanılabilirlik şartı (c) tutmadı: kural L evrenini hep tutmayı ve rastgele portföylerin %90'ını geçmiyor (aşağıda PORTFÖY). Etiket: İYİLEŞTİRİYOR AMA KULLANILABİLİR DEĞİL.
- U1'in üstünlüğü ABD'den geliyor (+3,86 puan); Avrupa'da +0,85 puan ve aralık sıfırı içeriyor.
- U3: hisseye özgü ayar tabandan ayrışmıyor (+0,34 puan); üst uç +1,76 puan, +2 puanın altında, bu yüzden TUTMADI. Rastgele ayar çekimlerinin (yüzdelik 0,98) iyi: hisseye özgü seçim rastgele ayardan iyi, tabandan değil.
- U5: oynaklık grubuna göre ayar +1,05 puan, aralık sıfırı içeriyor: ÖLÇÜLEMEDİ. Tek genel ayara (A*) göre -0,89 [-2,17; +0,34] puan: gruplara ayırmak tek ayardan iyi değil.
- U7: saygı grubuna göre ayar +1,06 puan, aralık sıfırı içeriyor: ÖLÇÜLEMEDİ. ABD'de +3,08 puan (alt uç sıfırın üstünde), Avrupa'da -0,08. A*'a göre -0,87 [-1,95; +0,03]: saygı grubu tek ayardan iyi değil. Karışık atama: seçilen beş ayar gruplara rastgele dağıtılınca SG'nin çekimler arasındaki yüzdeliği 0,26 (birleşik); eşleşmenin kendisi bilgi taşımıyor.
- U6: bir yıllık ayar tabandan KÖTÜ: -1,16 [-2,18; -0,16] puan; Avrupa'da anlamlı ters (-1,42 [-2,78; -0,18]). Etiket TUTMADI. Rastgele ayar çekimleri arasındaki yüzdeliği 0,00: geçen yıl en iyi oturan ayarı seçmek rastgele ayar seçmekten bile kötü.

U6 bilgi satırları (karar değil):
- (i) 500 günlük sürüm: -0,75 [-1,93; +0,37] puan. Pencereyi uzatmak sonucu değiştirmiyor.
- (ii) yıllık genel ayar (her yıl tek ayar, bütün hisselere): +1,34 [-0,16; +2,84] puan (p 0,043). Bilgi satırıdır, çoklu sınama sayısına girmez; ayrı ön kayıtla sınanmadan sonuç değil.
- (iii) U6 - U3: -1,59 [-2,68; -0,55] puan. Bir yıllık ayar iki yıllık hisseye özgü ayardan kötü.

Okuma: beş kolun hiçbiri hem tabandan iyi hem kullanılabilir çıkmadı. Tabandan iyi çıkan tek kol (U1) geniş bant / uzun tutma ayarıdır ve getirisi L evrenini hep tutmanın altında kalıyor.

## MUTLAK TABLO (kural x dönem)

Sütunlar: işlem, kazanan payı, ortalama r, ortanca r, en kötü %5, r <= -%20 payı, ortanca süre (gün), 10 yuvalı maliyetli portföy yıllık getiri ortancası, portföy en büyük düşüş ortancası, sepet yıllık. Eğitim: ABD 2014-19 (U3 2016-19, U6 2015-19 bilgi yılları; 50 sıra); sınama 200 sıra. Hep tut = L evreni eşit ağırlık açılıştan açılışa.

### ABD EĞİTİM

| Kural | İşlem | Kazanan | Ortalama | Ortanca | En kötü %5 | r <= -%20 | Süre | Portföy yıllık | En büyük düşüş | Sepet yıllık | Rastgele portföy yüzdeliği |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Taban (20; 2,0) | 54389 | 68,4% | +1,2% | +1,9% | -14,5% | 3,2% | 15 | +7,0% | 36,5% | +10,2% | - |
| U1 A* (20; 3.0) | 15681 | 68,7% | +3,8% | +4,6% | -27,4% | 7,7% | 56 | +13,0% | 31,7% | +12,1% | - |
| U5 OG | 17595 | 69,4% | +3,5% | +4,8% | -27,6% | 7,8% | 44 | +13,1% | 32,7% | +11,5% | - |
| U7 SG | 19654 | 68,0% | +3,0% | +3,7% | -25,7% | 7,0% | 42 | +10,5% | 34,5% | +11,2% | - |
| U3 hisseye özgü | 25435 | 67,1% | +2,2% | +2,1% | -16,1% | 3,8% | 14 | +15,9% | 27,6% | +15,4% | - |
| U6 bir yıllık | 60036 | 64,8% | +0,9% | +1,1% | -12,0% | 2,4% | 7 | +6,5% | 34,2% | +10,5% | - |
| Hep tut L | - | - | - | - | - | - | - | +10,9% (toplam +86%) | - | - | - |

- ABD EĞİTİM: en yüksek portföy yıllığı U3 hisseye özgü (+15,9%); L evrenini hep tutmak yılda +10,9%. Hep tutmayı geçen: U1 A* (20; 3.0), U5 OG, U3 hisseye özgü. (Eğitimde U3 2016-19 ve U6 2015-19 dönemindedir, hep tut 2014-19: pencereler aynı değil.)
- ABD EĞİTİM: geniş bant ayarlarında (A*, OG, SG) ortalama getiri büyüyor ama en kötü %5 ve r <= -%20 payı da büyüyor (taban 3,2%, A* 7,7%): kazanç zarar kuyruğuyla geliyor.

### ABD SINAMA

| Kural | İşlem | Kazanan | Ortalama | Ortanca | En kötü %5 | r <= -%20 | Süre | Portföy yıllık | En büyük düşüş | Sepet yıllık | Rastgele portföy yüzdeliği |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Taban (20; 2,0) | 68644 | 64,3% | +0,9% | +2,1% | -23,3% | 6,2% | 16 | +3,7% | 47,3% | +7,6% | - |
| U1 A* (20; 3.0) | 18504 | 63,8% | +3,5% | +4,4% | -38,6% | 12,2% | 56 | +4,7% | 48,3% | +11,5% | 0,585 |
| U5 OG | 22104 | 63,9% | +2,8% | +4,8% | -41,6% | 12,9% | 46 | +5,4% | 49,1% | +10,2% | 0,640 |
| U7 SG | 24031 | 63,6% | +2,7% | +3,8% | -36,4% | 11,0% | 42 | +4,5% | 44,8% | +10,7% | 0,505 |
| U3 hisseye özgü | 55048 | 61,7% | +1,1% | +1,9% | -25,2% | 6,9% | 12 | +3,5% | 49,9% | +9,1% | 0,720 |
| U6 bir yıllık | 89957 | 61,7% | +0,6% | +1,3% | -19,0% | 4,7% | 7 | +1,4% | 51,4% | +6,9% | 0,500 |
| Hep tut L | - | - | - | - | - | - | - | +9,4% (toplam +66%) | - | - | - |

- ABD SINAMA: en yüksek portföy yıllığı U5 OG (+5,4%); L evrenini hep tutmak yılda +9,4%. Hiçbir ayar kuralı hep tutmayı geçmiyor.
- ABD SINAMA: geniş bant ayarlarında (A*, OG, SG) ortalama getiri büyüyor ama en kötü %5 ve r <= -%20 payı da büyüyor (taban 6,2%, A* 12,2%): kazanç zarar kuyruğuyla geliyor.

### AVRUPA

| Kural | İşlem | Kazanan | Ortalama | Ortanca | En kötü %5 | r <= -%20 | Süre | Portföy yıllık | En büyük düşüş | Sepet yıllık | Rastgele portföy yüzdeliği |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Taban (20; 2,0) | 20214 | 67,1% | +1,4% | +1,7% | -13,0% | 2,5% | 16 | +5,3% | 40,0% | +9,3% | - |
| U1 A* (20; 3.0) | 5787 | 67,0% | +4,6% | +3,8% | -24,3% | 6,7% | 77 | +6,8% | 36,0% | +10,1% | 0,440 |
| U5 OG | 5914 | 69,0% | +4,9% | +4,2% | -24,9% | 6,8% | 68 | +8,5% | 38,7% | +9,4% | 0,670 |
| U7 SG | 7063 | 66,0% | +3,7% | +3,1% | -22,2% | 5,8% | 58 | +5,2% | 37,9% | +9,2% | 0,465 |
| U3 hisseye özgü | 16719 | 64,0% | +1,5% | +1,3% | -14,0% | 2,9% | 12 | +4,4% | 39,4% | +7,6% | 0,705 |
| U6 bir yıllık | 31784 | 63,3% | +0,8% | +0,9% | -9,7% | 1,7% | 6 | +2,8% | 41,3% | +7,8% | 0,510 |
| Hep tut L | - | - | - | - | - | - | - | +9,7% (toplam +145%) | - | - | - |

- AVRUPA: en yüksek portföy yıllığı U5 OG (+8,5%); L evrenini hep tutmak yılda +9,7%. Hiçbir ayar kuralı hep tutmayı geçmiyor.
- AVRUPA: geniş bant ayarlarında (A*, OG, SG) ortalama getiri büyüyor ama en kötü %5 ve r <= -%20 payı da büyüyor (taban 2,5%, A* 6,7%): kazanç zarar kuyruğuyla geliyor.

Rastgele portföy yüzdeliği: kuralın maliyetli portföy ortancası, aynı işlem günlerinde aynı kovadan rastgele hisse alan 200 portföyün kaçta kaçından iyi (şart 0,90); eşi olmayan işlem atılır. Taban kuralın (c) satırı Ç386'dadır, burada yeniden ölçülmedi.

- (c) ABD U1: kural maliyetli toplam ortanca +38,8%, hep tut L +65,8%, rastgele portföy %90'lık +123,7%, yüzdelik 0,585; eşli işlem 18436, eşsiz atılan 68. Geçti: HAYIR.
- (c) ABD U3: kural maliyetli toplam ortanca +28,7%, hep tut L +65,8%, rastgele portföy %90'lık +77,3%, yüzdelik 0,720; eşli işlem 55002, eşsiz atılan 46. Geçti: HAYIR.
- (c) ABD U5: kural maliyetli toplam ortanca +20,6%, hep tut L +65,8%, rastgele portföy %90'lık +101,1%, yüzdelik 0,640; eşli işlem 22075, eşsiz atılan 29. Geçti: HAYIR.
- (c) ABD U6: kural maliyetli toplam ortanca -3,1%, hep tut L +65,8%, rastgele portföy %90'lık +87,8%, yüzdelik 0,500; eşli işlem 89633, eşsiz atılan 324. Geçti: HAYIR.
- (c) ABD U7: kural maliyetli toplam ortanca +22,2%, hep tut L +65,8%, rastgele portföy %90'lık +133,1%, yüzdelik 0,505; eşli işlem 24007, eşsiz atılan 24. Geçti: HAYIR.
- (c) AVR U1: kural maliyetli toplam ortanca +81,4%, hep tut L +144,6%, rastgele portföy %90'lık +182,1%, yüzdelik 0,440; eşli işlem 5115, eşsiz atılan 672. Geçti: HAYIR.
- (c) AVR U3: kural maliyetli toplam ortanca +50,3%, hep tut L +100,1%, rastgele portföy %90'lık +96,2%, yüzdelik 0,705; eşli işlem 14550, eşsiz atılan 2169. Geçti: HAYIR.
- (c) AVR U5: kural maliyetli toplam ortanca +91,2%, hep tut L +144,6%, rastgele portföy %90'lık +156,2%, yüzdelik 0,670; eşli işlem 5001, eşsiz atılan 913. Geçti: HAYIR.
- (c) AVR U6: kural maliyetli toplam ortanca +33,6%, hep tut L +144,6%, rastgele portföy %90'lık +108,5%, yüzdelik 0,510; eşli işlem 25089, eşsiz atılan 6695. Geçti: HAYIR.
- (c) AVR U7: kural maliyetli toplam ortanca +60,8%, hep tut L +144,6%, rastgele portföy %90'lık +115,0%, yüzdelik 0,465; eşli işlem 6416, eşsiz atılan 647. Geçti: HAYIR.

## 16 AYAR (üç dönem)

Her hücre: işlem / ortalama r / r <= -%20 / portföy toplam ortancası (maliyetli). Eğitim 2014-19 (50 sıra); sınama ABD 2021-26 ve Avrupa 2017-26 (200 sıra).

| Ayar | ABD eğitim | ABD sınama | AVRUPA | Sepet yıllık ABD sınama | Sepet yıllık AVRUPA |
|---|---|---|---|---|---|
| (10; 1.5) | 209641 / +0,3% / 0,8% / -14% | 265458 / +0,2% / 1,9% / -40% | 84350 / +0,2% / 0,7% / -9% | +6,5% | +2,6% |
| (10; 2.0) | 122035 / +0,5% / 1,5% / +33% | 153752 / +0,4% / 3,3% / -13% | 50642 / +0,5% / 1,2% / +38% | +4,9% | +6,3% |
| (10; 2.5) | 60285 / +1,0% / 3,1% / +53% | 73555 / +0,9% / 5,8% / +17% | 25658 / +0,9% / 2,3% / +66% | +9,4% | +7,6% |
| (10; 3.0) | 25734 / +2,2% / 6,0% / +71% | 29411 / +1,9% / 10,1% / +37% | 11069 / +2,1% / 4,4% / +94% | +10,4% | +9,1% |
| (20; 1.5) | 88694 / +0,7% / 2,0% / +17% | 113369 / +0,4% / 4,2% / -2% | 32751 / +0,7% / 1,5% / +34% | +1,2% | +7,2% |
| (20; 2.0) (taban) | 54389 / +1,2% / 3,2% / +50% | 68644 / +0,9% / 6,2% / +22% | 20214 / +1,4% / 2,5% / +64% | +7,6% | +9,3% |
| (20; 2.5) | 31414 / +2,1% / 4,9% / +69% | 38785 / +1,8% / 8,5% / +23% | 11713 / +2,5% / 4,2% / +104% | +9,8% | +9,5% |
| (20; 3.0) (A*) | 15681 / +3,8% / 7,7% / +108% | 18504 / +3,5% / 12,2% / +30% | 5787 / +4,6% / 6,7% / +89% | +11,5% | +10,1% |
| (30; 1.5) | 53544 / +1,2% / 3,0% / +24% | 69026 / +0,8% / 5,9% / -7% | 17996 / +1,5% / 2,5% / +51% | +5,8% | +7,5% |
| (30; 2.0) | 34018 / +1,9% / 4,6% / +69% | 43884 / +1,5% / 7,9% / +9% | 11530 / +2,5% / 4,0% / +52% | +8,4% | +9,1% |
| (30; 2.5) | 20917 / +2,9% / 6,5% / +47% | 26447 / +2,7% / 10,1% / +37% | 7087 / +3,9% / 5,9% / +50% | +11,4% | +8,8% |
| (30; 3.0) | 11449 / +5,2% / 9,2% / +57% | 13585 / +4,7% / 14,1% / +18% | 3820 / +7,2% / 8,8% / +148% | +12,5% | +9,6% |
| (50; 1.5) | 28912 / +1,9% / 4,7% / +40% | 37356 / +1,5% / 8,4% / +10% | 7774 / +3,8% / 4,8% / +58% | +7,0% | +8,0% |
| (50; 2.0) | 19119 / +3,0% / 6,5% / +28% | 24945 / +2,6% / 10,5% / +5% | 5219 / +6,6% / 6,3% / +63% | +8,7% | +9,0% |
| (50; 2.5) | 12525 / +4,7% / 8,7% / +29% | 15822 / +4,0% / 13,2% / +9% | 3358 / +11,0% / 8,1% / +169% | +10,2% | +9,4% |
| (50; 3.0) | 7408 / +7,2% / 11,4% / +71% | 8735 / +6,1% / 16,5% / +35% | 1900 / +18,0% / 10,2% / +51% | +13,7% | +10,3% |

- Eğitim sırası ile sınama sırası arasındaki sıra korelasyonu (16 ayar, portföy toplam ortancası): ABD 0,79, Avrupa 0,51. Ayarların sırası dönemden döneme büyük ölçüde korunuyor (ABD'de daha çok).
- Bant katı büyüdükçe işlem sayısı düşüyor, işlem başına ortalama ve süre büyüyor, r <= -%20 payı büyüyor; bu, üç dönemde aynı.

## OYNAKLIĞA GÖRE AYAR (U5; 5 x 16)

Eğitimde seçilen ayarlar (G1 .. G5): (30; 3.0), (30; 2.5), (30; 3.0), (30; 3.0), (30; 2.0).

| Grup | A* (eğitim) | A*'ın sınama sırası ABD / AVR (16'da) | Dönemin en iyisi ABD / AVR | Taban r <= -%20 eğitim / ABD / AVR | Taban portföy en büyük düşüş eğitim / ABD / AVR |
|---|---|---|---|---|---|
| G1 | (30; 3.0) | 2 / 6 | (30; 2.5) / (10; 3.0) | 0,5% / 1,3% / 0,8% | 18,0% / 21,5% / 30,6% |
| G2 | (30; 2.5) | 8 / 11 | (50; 3.0) / (20; 2.0) | 1,3% / 2,5% / 1,7% | 28,3% / 27,6% / 29,3% |
| G3 | (30; 3.0) | 5 / 6 | (30; 2.5) / (20; 2.5) | 2,5% / 4,7% / 2,1% | 32,0% / 41,0% / 37,2% |
| G4 | (30; 3.0) | 15 / 1 | (20; 2.0) / (30; 3.0) | 3,9% / 8,3% / 3,1% | 38,5% / 52,3% / 35,9% |
| G5 | (30; 2.0) | 8 / 12 | (20; 2.5) / (50; 2.5) | 8,0% / 15,0% / 5,1% | 56,0% / 73,8% / 54,9% |

- Karışık atama (seçilen beş ayar gruplara rastgele dağıtılınca; 50 çekim): ABD yüzdelik 0,10, Avrupa 0,40. Grup-ayar eşleşmesi doğru olsaydı yüzdelik yüksek olurdu; değil.
- Grup kuralının sepet yıllığı: ABD +10,2%, Avrupa +9,4% (taban ABD +7,6%, Avrupa +9,3%).
- Bant katı grup sırasıyla (sıra korelasyonu): eğitim -0,45, ABD sınama -0,45, Avrupa -0,05; pencere: eğitim -, ABD -0,79, Avrupa 0,97. Dönemden döneme işaret değişiyor: gruba göre tutarlı bir 'doğru ayar' yok.

## SAYGI GRUBUNA GÖRE AYAR (U7; 5 x 16) + ELDİVEN SORUSU

Eğitimde seçilen ayarlar (S1 .. S5): (10; 3.0), (20; 3.0), (30; 2.5), (30; 3.0), (30; 2.5).

| Grup | A* (eğitim) | A*'ın sınama sırası ABD / AVR (16'da) | Dönemin en iyisi ABD / AVR | Taban r <= -%20 eğitim / ABD / AVR | Taban portföy en büyük düşüş eğitim / ABD / AVR |
|---|---|---|---|---|---|
| S1 | (10; 3.0) | 2 / 3 | (30; 2.5) / (20; 2.5) | 3,3% / 7,1% / 2,8% | 38,4% / 54,1% / 39,4% |
| S2 | (20; 3.0) | 13 / 3 | (50; 3.0) / (50; 2.0) | 3,2% / 6,2% / 2,3% | 33,2% / 42,5% / 35,3% |
| S3 | (30; 2.5) | 1 / 10 | (30; 2.5) / (20; 3.0) | 3,0% / 5,6% / 2,4% | 35,9% / 46,0% / 44,5% |
| S4 | (30; 3.0) | 9 / 5 | (20; 2.5) / (20; 2.5) | 2,7% / 5,3% / 2,7% | 33,5% / 42,3% / 34,2% |
| S5 | (30; 2.5) | 1 / 10 | (30; 2.5) / (20; 2.5) | 3,1% / 5,5% / 2,3% | 35,1% / 54,3% / 36,7% |

- Karışık atama (seçilen beş ayar gruplara rastgele dağıtılınca; 50 çekim): ABD yüzdelik 0,28, Avrupa 0,26. Grup-ayar eşleşmesi doğru olsaydı yüzdelik yüksek olurdu; değil.
- Grup kuralının sepet yıllığı: ABD +10,7%, Avrupa +9,2% (taban ABD +7,6%, Avrupa +9,3%).
- Bant katı grup sırasıyla (sıra korelasyonu): eğitim -0,58, ABD sınama -0,35, Avrupa 0,22; pencere: eğitim 0,89, ABD -0,45, Avrupa -0,35. Dönemden döneme işaret değişiyor: gruba göre tutarlı bir 'doğru ayar' yok.

ELDİVEN SORUSU (Cemal'in 'el büyüklüğüne göre eldiven' sözü; bilgi):
- Bant katı daha derin delen gruba göre artıyor mu: eğitimde seçilen A*_s'de kat sıra korelasyonu -0,58 (artmıyor; pencere 0,89, daha derin delen gruba daha uzun pencere). Sınamada en iyi ayarların kat korelasyonu ABD -0,35, Avrupa 0,22. Eldivenin bant katıyla büyüdüğüne dair tutarlı iz yok.
- 'Zarar da azalır': SG - taban r <= -%20 payı eğitim +3,88, ABD +4,78, Avrupa +3,24 puan: büyük zararlı işlem payı ARTIYOR. Portföy en büyük düşüşü farkı eğitim -1,94, ABD -2,47, Avrupa -2,15 puan: portföy düşüşü biraz azalıyor (daha az, daha uzun işlem).
- Taban ayarda saygı grubu zararı ayırmıyor: grup içi r <= -%20 payı S1 .. S5 arasında düz (tablo yukarıda); ABD sınamada en saygılı grup S1'de en yüksek. Oynaklık grubu (U5) ise zararı güçlü ayırıyor (G1 -> G5 artıyor).
- M15 kalıcılığı (Aralık'tan Aralık'a aynı beşte birde kalma; şans %20): eğitim 36,1% (7789 hisse-yıl), ABD sınama 36,3% (8905), Avrupa 35,0% (3918). Banda dokunuş biçimi hisseye özgü ve yıldan yıla kısmen kalıcı; ama ayar seçimine dönüşmüyor.
- M15 dağılımı (eğitim): ay sonu başına M15'i olan L hissesi ortancası 1586; beşte bir sınırları 0,31, 0,37, 0,43, 0,51 (bant yarı genişliği birimi); ortanca 0,40.

## HİSSEYE ÖZGÜ AYAR (U3)

- Eğitim bilgi yılları 2016-19: sepet farkı +0,09 [-1,89; +2,20] puan; rastgele ayar yüzdeliği 0,48; kalıcılık (ilk 4'te kalma) 59,1% / şans 52,1%.
- ABD sınama: sepet yıllık +9,1%; rastgele ayar yüzdeliği 0,88; ilk 4'te kalma 59,1% / şans 55,6% (3379 hisse-yıl).
- AVR sınama: sepet yıllık +7,6%; rastgele ayar yüzdeliği 0,90; ilk 4'te kalma 63,5% / şans 60,6% (1126 hisse-yıl).
- Hisseye özgü en iyi ayar ertesi dönemde şanstan çok az fazla ilk dörtte kalıyor (3 - 4 puan): hissenin 'doğru ayarı' zayıf kalıcı.

## BİR YILLIK AYAR (U6) + KALICILIK

- Eğitim bilgi yılları 2015-19: sepet farkı -1,46 [-3,12; +0,00] puan; rastgele ayar yüzdeliği 0,10.
- ABD sınama: bir yıllık ayar sepet yıllık +6,9%, taban +7,6%; yıllara göre fark 2021 -1,55, 2022 +0,88, 2023 -0,95, 2024 -1,09, 2025 -2,89, 2026 +2,57; rastgele ayar yüzdeliği 0,00.
- AVR sınama: bir yıllık ayar sepet yıllık +7,8%, taban +9,3%; yıllara göre fark 2017 +1,41, 2018 -0,38, 2019 -4,46, 2020 -2,02, 2021 -2,47, 2022 -1,88, 2023 -0,96, 2024 -0,60, 2025 -0,65, 2026 -2,61; rastgele ayar yüzdeliği 0,02.

KALICILIK (taban ayarla; hisse x takvim yılı, yılda en az 200 geçerli gün; yıl N ile N+1 arası):

| Dönem | Yıl çifti | Bant genişliği rho | Salınım sayısı rho | Ortanca süre rho | En iyi ayar ilk 4'te | Aynı pencere | Aynı kat |
|---|---|---|---|---|---|---|---|
| ABD eğitim | 2014-2015 | 0,84 | 0,14 | 0,06 | 44,3% | 28,1% | 28,5% |
| ABD eğitim | 2015-2016 | 0,85 | 0,10 | 0,02 | 43,7% | 33,2% | 29,2% |
| ABD eğitim | 2016-2017 | 0,84 | 0,09 | 0,03 | 40,6% | 32,4% | 26,6% |
| ABD eğitim | 2017-2018 | 0,85 | 0,07 | -0,05 | 41,8% | 30,8% | 26,6% |
| ABD eğitim | 2018-2019 | 0,87 | 0,10 | -0,02 | 39,5% | 30,6% | 28,1% |
| ABD eğitim | TOPLAM | | | | 41,8% (şans 44,5%) | 31,0% (şans ~%25) | 27,8% (şans ~%25) |
| ABD sınama | 2021-2022 | 0,84 | 0,02 | -0,01 | 44,5% | 32,0% | 29,9% |
| ABD sınama | 2022-2023 | 0,85 | 0,06 | 0,03 | 41,5% | 31,2% | 31,0% |
| ABD sınama | 2023-2024 | 0,89 | 0,09 | 0,05 | 44,6% | 31,6% | 29,7% |
| ABD sınama | 2024-2025 | 0,90 | 0,04 | -0,01 | 43,7% | 31,7% | 30,2% |
| ABD sınama | TOPLAM | | | | 43,5% (şans 46,4%) | 31,6% (şans ~%25) | 30,2% (şans ~%25) |
| AVRUPA | 2017-2018 | 0,74 | 0,13 | 0,04 | 58,2% | 47,0% | 25,1% |
| AVRUPA | 2018-2019 | 0,77 | 0,13 | 0,11 | 59,8% | 43,0% | 33,6% |
| AVRUPA | 2019-2020 | 0,66 | 0,11 | 0,08 | 49,4% | 35,2% | 33,6% |
| AVRUPA | 2020-2021 | 0,73 | 0,05 | 0,00 | 52,0% | 30,6% | 31,6% |
| AVRUPA | 2021-2022 | 0,76 | 0,15 | 0,06 | 63,5% | 43,6% | 31,8% |
| AVRUPA | 2022-2023 | 0,77 | 0,12 | 0,06 | 51,6% | 38,7% | 30,5% |
| AVRUPA | 2023-2024 | 0,79 | 0,16 | 0,07 | 48,7% | 35,7% | 31,9% |
| AVRUPA | 2024-2025 | 0,83 | 0,13 | 0,09 | 47,1% | 34,8% | 32,0% |
| AVRUPA | TOPLAM | | | | 53,1% (şans 55,2%) | 38,4% (şans ~%25) | 31,3% (şans ~%25) |

- Bant genişliği yıldan yıla çok kalıcı (rho 0,66 - 0,90): oynak hisse oynak kalıyor.
- Salınım sayısı ve ortanca salınım süresi kalıcı değil (rho 0 - 0,16): bir hissenin banda 'ritmi' yıldan yıla taşınmıyor.
- Geçen yılın en iyi oturan ayarı ertesi yıl ilk 4'te şanstan sık değil (ABD'de şansın altında); aynı pencere / kat payı şansın biraz üstünde (%28 - %38).

## RASTGELE AYAR PLASEBOSU

- U3 (hisseye özgü yerine rastgele ayar; 50 çekim): ABD 0,88, Avrupa 0,90, birleşik 0,98 (şart 0,90). Hisseye özgü seçim rastgele ayardan iyi ama tabandan değil: rastgele ayar tabandan kötü.
- U6: ABD 0,00, Avrupa 0,02, birleşik 0,00. Bir yıllık seçim rastgele ayardan da kötü.
- U5 / U7 karışık atama: yukarıda (ABD 0,10 / 0,28; Avrupa 0,40 / 0,26).

## AVRUPA

- Panel: 3015 gün x 581 sembol (2015-01-01 .. 2026-08-31); L evren ortancası 2017 sonrası 520.
- Avrupa'da hiçbir kolun sepet farkının alt ucu sıfırın üstünde değil; U6 anlamlı ters (-1,42 [-2,78; -0,18]).
- Avrupa'da L evrenini hep tutmak yılda +9,7%; ayar kurallarının portföy yıllıkları +2,8% .. +8,5%.

## PORTFÖY

10 yuvalı, maliyetli (%0,2 her çıkışta), sınamada 200 dolum sırası ortancası (MUTLAK TABLO'da yıllık ve en büyük düşüş). (c) şartı: kural > hep tut L VE kural > rastgele portföylerin %90'ı. Beş kolun (c)'si iki pazarda da HAYIR. ABD sınamada hep tut L toplam +66%; en iyi kol (U1 A*) +39%.

## PLASEBO / YAKALAMA GÜCÜ (yalnız ABD eğitim serileri; AŞAMA 1)

| Seri | Ay | İşaret çevirmede 'alt uç > 0' payı | Gömülü +2 puan/yıl yakalama |
|---|---|---|---|
| U1 | 72 | 3,1% | 64,7% |
| U3 | 48 | 3,4% | 47,9% |
| U5 | 72 | 2,6% | 75,1% |
| U6 | 60 | 3,7% | 66,1% |
| U7 | 72 | 2,3% | 76,5% |
| beyaz_gurultu_kontrol | 72 | 2,2% | 17,5% |

- Yanlış alarm payı hepsinde %2 - %4 (şart <= %5): karar kuralı sıfır etkide temiz.
- +2 puanlık gerçek etki eğitim uzunluğunda %48 - %77 yakalanıyor: tek pazarda güç orta. Sınama birleşik (ABD + Avrupa, 184 ay) daha uzun; ÖLÇÜLEMEDİ çıkan U5 ve U7'de +2 puanlık etki ne gösterildi ne dışlandı.

## SINIRLAR

- İki pazar da bugün yaşayan hisseler (batan şirketler yok): mutlak getiriler yukarı yanlı; iki kural aynı evrende kıyaslandığı için fark daha az etkilenir.
- Avrupa verisinde 3813 geçerli hücrede günün en yükseği kapanışın altında (veri kusuru; üst temas biraz eksik görülebilir); 2 tek günlük x3 hareket (x3'lü işlemler atılır). Avrupa'da Adj Close yok, fiyatlar temettü düzeltmesiz.
- Fon krizi kesiği: fiyatlar 2026-08-31'de kesik; açık işlemler son gün kapanışıyla değerlenir.
- Seçimler yalnız ABD eğitimden; Avrupa ayrı sınama. U5 ve U7'de grup içi işlem sayısı 2.000 - 5.800 (eğitim A*), küçük gruplarda seçim gürültülü.
- Çoklu sınama: Devir 7 ailesinde 11 birincil; BH düzeltmesini ana model kurar. U1'in p'si (0,0096) düzeltmeden önce.

## KONTROL LİSTESİ

IZ_ARA7_AYAR_KONTROL.md (A1 - A26; K1 - K9, K11 - K13 EVET, K10 ve K14 UYGULANMAZ; kapı her komutta geçti). Test: sentetik 9 madde geçti; (20; 2,0) = islem_C1 fark 0; kesme 3 kesimde toplam fark 0, 0, 0.

## SAPMA

- U3 penceresi x <= D - 1 kapanmış işlemler; U6 penceresi x <= D (D dahil) (A8, A21; YORUM).
- Eğitim portföyü 2019 sonu değeriyle; sınama portföyü 2026-08-31 son gün değeriyle.
- Mutlak tablo ve sepet eş süzgeçsiz; eş > 0 süzgeci yalnız (c)'de (A12).
- U3 / U6 kalıcılığında şans = ortalama(4 / geçerli ayar sayısı) (A14, A22; YORUM).
- Plasebo / yakalama yalnız ABD eğitim serilerinde (AŞAMA 1); sınama verisinde koşulmadı.
- Avrupa Hf / Lf çarpanı 1 (Adj Close yok).
- M15: 'gün' hissenin geçerli günleri; 500 günden kısa geçmişte eldeki günler; pencere başında kesilen olay pencere içi günleriyle; yarı genişlik 0 temas değil (A24; YORUM).
- M16 bu kodda yok (BÖLÜM B'nin işi).
- MUTLAK TABLO'daki U3 / U5 / U6 / U7 portföy yıllıkları, en büyük düşüşleri ve hep tut satırları kos'tan SONRA, aynı işlevlerle ve mühürlü seçimlerle ayrı betikte (t7a/dok.py) hesaplandı; kos'un yazdığı sepet yıllıkları ve U1 portföy değerleriyle farkı 0 (dok.json 'sonuc_json_fark'). Karar bunlardan etkilenmez.
- Taban kuralın (c) satırı (rastgele portföy yüzdeliği) bu ölçümde yeniden koşulmadı (Ç386).

## HATA

- Sentetik test 8'de kendi beklentim yanlıştı (panelin ilk ayı grupsuz olmalıydı); beklenti düzeltildi, kod doğruydu (AŞAMA 1).
- Avrupa verisinde High < Close 3813 hücre ve 2 tek günlük x3 hareket (veri kusuru; düzeltilmedi, SINIRLAR'da).
- İlk `egit` koşusu ek 4 gelince durduruldu, sonucu kullanılmadı (AŞAMA 1).
- `a7_rastgele_panel` içinde kullanılmayan N değişkeni (sonucu etkilemiyor).
- AŞAMA 1'de kos'un mühürsüz reddini koşarak denemek istedim; izin denetimi engelledi, kod okumasıyla doğrulandı.
- kos tek koşuda hatasız bitti (kos_yapildi.txt: başladı ve bitti satırları var).

## ÖNERİLEN DEFTER KAYDI (taslak; yalnız ana model yazar)

Ç (Devir 7 BÖLÜM A, ayar): Bollinger C1 kuralında bant ayarını değiştirmek (16 ayar; tek genel, oynaklık grubu, saygı grubu, hisseye özgü iki yıl, bir yıl) ABD 2021-26 + Avrupa 2017-26 sınamasında. U1 tek ayar (20; 3.0): tabandan yılda +1,94 puan [+0,35; +3,57] iyi, ama L evrenini hep tutmayı ve rastgele portföyleri geçmiyor: İYİLEŞTİRİYOR AMA KULLANILABİLİR DEĞİL (üstünlük ABD'den; Avrupa'da sıfır). U5 ve U7 ÖLÇÜLEMEDİ (+1,05 ve +1,06 puan, aralık sıfırı içeriyor; tek ayardan iyi değil; karışık atama ayırmıyor). U3 TUTMADI (+0,34). U6 TUTMADI, Avrupa'da ters (-1,16). ELDİVEN: saygı (taşma derinliği) hisseye özgü ve kısmen kalıcı (aynı beşte birde kalma %35 - %36, şans %20), ama ne bant katını ne zararı ayırıyor; saygı grubuna göre ayar büyük zararlı işlem payını 3 - 5 puan artırıyor. Kalıcılık: bant genişliği çok kalıcı, salınım ritmi kalıcı değil. İleri test: ayar kolu için yok (kullanılabilir değil); U1 (20; 3,0) 'iyileştiriyor' satırı yeni veride aynı eşikle (2027 ikinci yarı).

## DENETİM İÇİN DOSYALAR

- Sonuç: arastirma_cikti/iz_ara/iz_ara7_ayar_sonuc.json (kos çıktısı); mühür: iz_ara7_ayar_muhur.json.
- Satır dosyaları (repoya girmez): /tmp/claude-0/s/332912054668/scratchpad/iz_ara/t7a/satir/
  - `{ABD|AVR}_sinama_{taban|Ayildiz|OG|SG|U3|U6}_islem.parquet` ve `ABD_egitim_*_islem.parquet`: sütunlar sembol, j, t, g, x, tarih_t, tarih_g, tarih_x, r, acik, sure, ayar (karma kurallarda) — yalnız GEÇERLİ ve girişi dönemde işlemler.
  - `{ABD|AVR}_{sinama|egitim}_sepet.csv`: tarih + kural başına günlük sepet getirisi (maliyetli); ortalama x 252 = sepet yıllık; iki sütunun farkının ortalaması x 252 = SEPET FARKI (U1, U5, U6, U7: taban sütunuyla). İSTİSNA: U3'ün farkında taban da girişi U3 başlangıcından (Avrupa 2018-01-02) olan işlemlerle kurulur; Avrupa'da csv'deki taban sütunu 2017 girişlerini de taşıdığı için U3 farkı işlem dosyasından (taban girişleri >= 2018-01-02) yeniden kurulmalı. ABD'de başlangıçlar aynı.
  - `*_portfoy_toplamlar.npy`: dolum sırası başına portföy toplam getirisi (ortanca = tablo değeri).
  - `dok.json`: mutlak satırlar + sonuç json'la fark (0).
