# PARA TAKİBİ: RAPOR (27 Aralık 2026)
Ön kayıt: PARA_TAKIBI_ON_KAYIT_2026-12-27.md (3fa7331). Kontrol listesi ve belirsiz noktaların seçimi, getiriler okunmadan (test ve say'dan sonra, kalibre ve olc'tan önce) yazıldı.

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Karşı grup aynı bağlamdan: düşmüş piyasanın PARA dönmemiş haftaları; `kaydirma_p` PARA'nın kümelenmesini koruyarak takvimde kaydırır; dönem içi fark ayrı satır. Mekanik pay notu: DÖNÜŞ tanım gereği oranlar 4 haftadır yükselirken ateşler |
| K2 | geleceğe bakma | EVET | `k_test` kesme: günlük veri 1.029 haftanın her birinde Cuma'da kesilip baştan kuruldu, fark 0; bir hafta ileri sızıntılı kopyada 182 haftada fark. Dönem dibi (yan tablo 1) ve VIX üçte bir sınırları geriye bakıştır, yalnız betimleme |
| K3 | geçerli bar | EVET | `gunluk`: fiyatsız ve H < L satır atılır; son tamamlanmış hafta 25.12.2026; en uzun boşluk 7 gün |
| K4 | tekilleştirme | EVET | haftalar çakışır: kaydırma, 26 haftalık blok, dönem sayımı ve 'ilk DÖNDÜ' (dönem başına tek olay) satırı; medyan yanında |
| K5 | giriş fiyatı | EVET | `getiri`: sonraki haftanın ilk işlem günü açılışı -> 15. hafta kapanışı |
| K6 | veri birimi | EVET | açılış ve kapanış aynı temettü + bölünme düzeltmesiyle; en büyük günlük hareketler tarihleriyle denetlendi (2008, 2020; bölünme kırığı yok) |
| K7 | hayatta kalma | EVET | Fonlarda sorun yok; V_ABD evren ortancası ve dip sepeti yalnız yaşayan hisseler: yukarı yanlı, yazılı |
| K8 | örneklem ve dönem | EVET | `say` getirisiz: 10 dönem, 8'i iki tür hafta içeriyor (şart 6); düşmüş + döndü 43 hafta; iki yarı şartı; tek birincil |
| K9 | ön kayıt | EVET | commit 3fa7331 kod ve indirmeden önce; eşikler kodda sabit; sapma yok |
| K10 | ayrıştırma | EVET | FINRA xlsx ilk ve son üç satır gözle; Yahoo json son üç satır ve tarih aralığı denetlendi; metin / haber yok |
| K11 | yeniden üretim | EVET | birincil ve iki satır, satır dosyasından / fiyat tablosundan ayrı kodla yeniden hesaplanır (bölüm 9) |
| K12 | ifade | EVET | etiket ön kayıt sözlüğüyle; sayı ve okuma ayrı; oranlar akışın vekili diye yazılır; öneri dili yok |
| K13 | süreç | EVET | defter / üretim dosyasına dokunulmadı; commit yok; ücretsiz kaynak; kişisel bilgi gönderilmedi |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil, piyasa ölçümü |

## ÖN KAYITTA BELİRSİZ KALAN (en sade okuma getiriden önce sabitlendi; öteki okuma bilgi satırı)
1. 'Son 8 hafta içinde 26 haftalık en düşük kapanışını görmüş': son 8 haftanın birinde oran, O HAFTADA biten 26 haftanın en düşüğündeydi (okuma A; DÜŞMÜŞ'ün yazımıyla aynı kurgu). Öteki okuma B: bugün biten 26 haftanın en düşüğü son 8 haftanın içinde.
2. 'Son 8 hafta' karar haftasını içerir; eşitlik dip sayılır, 'yüksek' kesin büyüktür.
3. Takvim: HYG'nin ilk haftasından itibaren PARA'nın bütün pencereleri dolu olduğu hafta (23.11.2007). DÜŞMÜŞ'ün 52 haftalık tepesi IWM'in kendi geçmişinden (2000+).
4. Veri sonu: 'veri sonuna' yazıldığı için 25.12.2026 (son ölçülen karar haftası 11.09.2026). 31.08.2026'da kesik hali bilgi satırı.
5. Kaydırma: bütün takvim (son 15 ölçülmeyen hafta dahil) dairesel; 26 .. N-26 arasından 1.000 çekiliş (tekrarlı; ayrı kaydırma sayısı 946). Bütün ayrı kaydırmaların payı da yazılır.
6. 26 haftalık blok: bütün takvimden dairesel bloklar, 2.000 çekiliş; öteki okuma: yalnız düşmüş haftaların dizisinden.
7. Yarılar: ölçülebilir takvimin ortası (14.04.2017); kullanılabilirlik aynı sınırla, yarılar 1'den başlar.
8. Kullanılabilirlik kuralı 'PARA DÖNDÜ olduğu hafta' dediği için düşmüş piyasa şartı YOK; 'yalnız düşmüş piyasada DÖNDÜ' bilgi satırı.
9. 'Aynı sayıda haftayı rastgele seçen 500 kural': tek tek haftalar. Aynı sinyalin kaydırılmış hali (15 haftalık blokları koruyan) bilgi satırı.
10. FINRA gecikmesi: M ayının verisi M+2 ayının sonunda biliniyor sayıldı. Yıllık değişim = 12 ay öncesine göre borç bakiyesi.
11. VIX üçte birleri: düşmüş haftaların bütün dönem dağılımından (geriye bakış; bilgi).

## SONUÇ
**Ön kayıtlı etiket: ÖLÇÜLEMEDİ.** Dönem şartı sağlandı (8 >= 6), birincil kural tutmadı, ama güç yetersiz (+5 puanın ancak %21'i yakalanıyor); bu yüzden 'TUTMADI' yazılamaz. **Kullanılabilir değil** (iki yarıda da). Karar ufku 15 hafta. Öneri değildir.

### 1. Veri ve kapılar
| Seri | İlk - son | Gün |
|---|---|---|
| SPY | 29.01.1993 - 24.12.2026 | 8.535 |
| IWM | 26.05.2000 - 24.12.2026 | 6.685 |
| HYG | 11.04.2007 - 24.12.2026 | 4.960 |
| LQD, IEF, TLT, SHY | 30.07.2002 - 24.12.2026 | 6.142 (her biri) |
| XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU, XLB | 22.12.1998 - 24.12.2026 | 7.045 (her biri) |
| ^VIX | 02.01.1990 - 24.12.2026 | 9.317 |
| FINRA kredili alım | 01.1997 - 11.2026 | 359 ay |

Kaynak: Yahoo (temettü + bölünme düzeltmeli), FINRA'nın açık xlsx dosyası; ikisi de ücretsiz.
- Takvim: 23.11.2007 - 25.12.2026, 997 hafta; 982'si ölçülebilir. PARA 0 / 1 / 2 / 3: 787 / 140 / 43 / 27 hafta. DÖNDÜ 70 hafta (%7).
- Düşmüş piyasa 289 hafta, ölçülen 283: DÖNDÜ 43, öteki 240. 10 dönem; ikisi (2023 sonu; Kasım 2026'da başlayan, henüz ölçülmeyen) iki tür ölçülmüş hafta içermiyor: 8 dönem.
- Sentetik 17 / 17 (beklenenler elle). Kesme (yan tablo 7): 1.029 haftada fark 0.

### 2. Kalibrasyon (gerçek hizadan önce; 473 kaydırılmış seri)
| Gömülü etki | kural geçti | yalnız kaydırma p < 0,05 | yalnız blok alt ucu > 0 | iki yarı artı |
|---|---|---|---|---|
| 0 | %5,3 (yanlış alarm) | %6,1 | %11,6 | %27 |
| +5 puan | %21 | %23 | %35 | %55 |
| +10 puan | %52 | %60 | %63 | %78 |
| +15 puan (ek satır) | %76 | %84 | %82 | %88 |
| +20 puan (ek satır) | %86 | %95 | %91 | %93 |

Etki yokken kaydırılmış serilerin farkının yayılımı (standart sapma) 6,0 puan. Yani bu veriyle ancak +15 - 20 puanlık fark görülebilirdi.

### 3. Birincil ve bilgi satırları (düşmüş haftalar; sonraki 15 hafta, %)
| Satır | n DÖNDÜ / öteki | ortalama | medyan | fark (puan) | kaydırma p | blok %90 | iki yarı |
|---|---|---|---|---|---|---|---|
| **BİRİNCİL: IWM** | 43 / 240 | +8,3 / +5,2 | +9,1 / +7,5 | **+3,0** | **0,34** | [-1,2; +7,1] | +2,2 / +4,8 |
| SPY | 43 / 240 | +5,4 / +4,6 | +6,3 / +7,7 | +0,9 | 0,49 | [-2,6; +4,4] | +0,2 / +2,9 |
| V_ABD evren ortancası (2016+; yalnız yaşayanlar) | 20 / 126 | +8,0 / +5,1 | +8,4 / +5,8 | +2,8 | 0,39 | [-2,3; +6,6] | -1,1 / +0,5 |
| IWM, aynı 2016+ takvim | 20 / 126 | +10,0 / +6,5 | +9,6 / +8,0 | +3,5 | 0,37 | [-2,5; +7,7] | -0,8 / +2,0 |
| okuma B (dip tanımının öteki okuması; 11 hafta değişiyor) | 46 / 237 | +7,1 / +5,4 | +7,1 / +7,7 | +1,6 | 0,43 | [-2,9; +6,2] | +2,2 / +1,1 |
| blok ve kaydırma yalnız düşmüş haftalar dizisinde | 43 / 240 | aynı | aynı | +3,0 | 0,24 | [-0,7; +6,9] | +2,2 / +4,8 |
| 31.08.2026'da kesik | 43 / 240 | aynı | aynı | +3,0 | 0,34 | aynı | aynı |

DÖNEM İÇİ FARK (ön kayıtsız bilgi): aynı dönemin DÖNDÜ haftaları eksi öteki haftaları 8 dönemin yalnız 3'ünde artı; ortalama -0,5, ortanca -1,1 puan. OKUMA (hüküm değil): +3 puan, PARA'nın dönem içinde iyi haftayı seçmesinden değil, DÖNDÜ haftalarının hangi dönemde yoğunlaştığından geliyor; dip görüldükten sonra beklenen haftalarda yükselişin bir kısmı geçmiş oluyor. 2020 yılı çıkınca fark +2,1 puan.

### 4. Kullanılabilirlik (IWM, başlangıç 1,00; nakit 0; maliyet yok)
| | 30.11.2007 - 14.04.2017 | 21.04.2017 - 25.12.2026 |
|---|---|---|
| kural: son para (hep tut) | 1,24 (2,04) | 1,40 (2,26) |
| en derin düşüş (hep tut) | -%34 (-%54) | -%27 (-%40) |
| piyasada kalınan hafta payı; giriş sayısı | %43; 8 | %21; 7 |
| aynı sayıda rastgele hafta, 500 kural: ortanca; %90'lık; kuralın geçtiği pay | 1,34; 2,12; %42 | 1,09; 1,57; %80 |
| kaydırılmış sinyal, 500: ortanca; geçtiği pay (bilgi) | 1,29; %46 | 1,27; %63 |
| bilgi: yalnız düşmüş piyasada DÖNDÜ: son para; en derin düşüş; pay | 1,77; -%31; %25 | 1,27; -%27; %18 |
| bilgi: PARA'ya bakmadan bütün düşmüş haftalar | 1,45; -%53; %43 | 2,94; -%20; %41 |

Şart 1 (son para >= 0,8 x hep tut VE en az 10 puan sığ): HAYIR / HAYIR (düşüş sığ, para şartı kalıyor). Şart 2 (son para > hep tut): HAYIR / HAYIR. Son satır ikinci yarıda hep tutmayı geçti, ilk yarıda geçmedi: kural değil.

### 5. Yan tablo 1: dönem dönem (dip sonradan bilinir; K / Z / T = dönüşte mi)
IWM15 = o haftadan sonraki 15 haftanın getirisi (%).

| Dönem | hafta (DÖNDÜ) | dip; PARA; IWM15 | dipten 4 hafta sonra PARA (K Z T); IWM15 | ort. DÖNDÜ / öteki | yığılma no |
|---|---|---|---|---|---|
| 11.01.2008 - 30.10.2009 | 94 (16) | 06.03.2009; 0; +48,2 | 3 (1 1 1); +15,8 | +4,5 / -0,1 | - |
| 02.07.2010 - 15.10.2010 | 16 (1) | 02.07.2010; 1 (K); +15,8 | 1 (0 0 1); +9,1 | +13,3 / +17,3 | - |
| 05.08.2011 - 03.02.2012 | 27 (6) | 30.09.2011; 0; +20,3 | 3 (1 1 1); +9,1 | +11,5 / +8,8 | - |
| 08.01.2016 - 15.04.2016 | 15 (4) | 12.02.2016; 0; +17,5 | 3 (1 1 1); +4,5 | +6,6 / +11,5 | - |
| 07.12.2018 - 01.03.2019 | 13 (4) | 21.12.2018; 0; +23,5 | 3 (1 1 1); +9,9 | +5,2 / +7,3 | 1 |
| 13.03.2020 - 28.08.2020 | 25 (5) | 20.03.2020; 0; +40,8 | 2 (1 0 1); +23,6 | +23,2 / +16,9 | 2 |
| 21.01.2022 - 12.05.2023 | 67 (3) | 17.06.2022; 0; -1,3 | 1 (0 0 1); +5,1 | -6,6 / -0,4 | 3, 4, 5 |
| 27.10.2023 - 15.12.2023 | 8 (0) | 27.10.2023; 0; +22,2 | 0; +16,3 | - / +14,6 | 6 |
| 14.03.2025 - 11.07.2025 | 18 (4) | 04.04.2025; 1 (Z); +27,9 | 2 (1 0 1); +14,7 | +14,4 / +14,5 | 7 |
| 20.11.2026 - sürüyor | 6 (3) | 20.11.2026; 1 (Z) | 2 (1 0 1) | ölçülmedi | - |

DÖNDÜ dipte hiç yanmıyor (tanım gereği 4 haftalık yükseliş ister); ölçülen 9 dönemin 6'sında dipten 4 hafta sonra yanık. Dipten sonraki 15 haftanın kazancı ile 4 hafta sonrasınınki arasındaki fark, beklemenin bedelidir (betimleme).

**8 yığılma dönemi (dip sepeti raporu):**
| No | Dönem | haftalık PARA | DÖNDÜ hafta | IWM15 ortalama (%) | evren ortancası (%) |
|---|---|---|---|---|---|
| 1 | 14.12.2018 - 25.01.2019 | 0000133 | 2 / 7 | +13,4 | +13,5 |
| 2 | 13.03.2020 - 08.05.2020 | 000032232 | 5 / 9 | +27,0 | +23,3 |
| **3 (yanıltan)** | 21.01.2022 - 04.03.2022 | 0000111 | 0 / 7 | -9,2 | -9,8 |
| **4 (yanıltan)** | 06.05.2022 - 05.08.2022 | 10010000001022 | 2 / 14 | +0,3 | -3,3 |
| 5 | 07.10.2022 - 18.11.2022 | 0000000 | 0 / 7 | +7,9 | +8,8 |
| 6 | 20.10.2023 - 01.12.2023 | 0000101 | 0 / 7 | +16,8 | +13,8 |
| 7 | 28.03.2025 - 16.05.2025 | 01001232 | 3 / 8 | +16,5 | +9,9 |
| 8 | 03.04.2026 - 01.05.2026 (IWM'e göre düşmüş piyasa değil) | 01111 | 0 / 5 | +11,0 | +6,5 |

PARA yanıltan iki dönemi AYIRMIYOR: 2022 başında yanmadı (doğru; ama iki hafta sonra, 18.03.2022'de yandı ve IWM -%16,9), 2022 ortasında son iki hafta yandı (yanlış; o iki haftadan sonra -%1,4). İyi çıkan 6 dönemin 3'ünde (Ekim 2022, Ekim 2023, Nisan 2026) hiç yanmadı.

### 6. Yan tablo 2: dip sepeti olayları (ABD, 2.817), karar haftasındaki PARA'ya göre
| Kol | PARA | olay / hafta / ay | 15 hafta ortancası | önce +%20 / önce -%20 | evren ortancası | hafta eşit ağırlıklı ortanca |
|---|---|---|---|---|---|---|
| bütün | 0 - 1 | 2.471 / 356 / 110 | +5,0 | 51 / 35 | +5,1 | +4,4 |
| bütün | 2 - 3 | 346 / 17 / 8 | +15,6 | 68 / 18 | +12,9 | +0,5 |
| Nisan 2020 hariç | 0 - 1 | 2.234 / 355 / 109 | +1,3 | 46 / 39 | +2,3 | +4,3 |
| Nisan 2020 hariç | 2 - 3 | 151 / 15 / 7 | +6,1 | 44 / 33 | +3,9 | -2,1 |
| düşmüş piyasa | 0 - 1 | 1.378 / 90 / 33 | +12,9 | 59 / 28 | +8,4 | +4,1 |
| düşmüş piyasa | 2 - 3 | 311 / 13 / 7 | +16,2 | 71 / 18 | +13,6 | -0,9 |
| yalnız 2022 | 0 - 1 | 644 / 43 / 12 | -3,8 | 44 / 44 | -1,9 | -6,2 |
| yalnız 2022 | 2 - 3 | 51 / 3 / 3 | -6,6 | 35 / 47 | -6,6 | -1,6 |

PARA 2 - 3 satırındaki 346 olayın 195'i Nisan 2020'dendir; haftalar eşit sayılınca üstünlük yok. Oynaklık eşli ölçü (p - 0,50) iki kolda aynı (-0,013 / -0,015). Yalnız yaşayan hisseler: getiriler yukarı yanlı.

### 7. Yan tablo 3, 5, 6 ve rastgele oranlar (IWM, puan)
| Kol | n | fark | kaydırma p | blok %90 | iki yarı |
|---|---|---|---|---|---|
| K tek başına (HYG / IEF) | 55 / 228 | +1,1 | 0,46 | [-3,4; +5,7] | +3,5 / -1,9 |
| Z tek başına (IWM / SPY) | 48 / 235 | +3,6 | 0,19 | [-1,7; +9,0] | +6,0 / +0,7 |
| T tek başına (SPY / IEF) | 50 / 233 | -0,2 | 0,58 | [-5,1; +4,7] | -3,3 / +6,4 |
| PARA = 3 | 20 / 263 | +5,6 | 0,26 | [+0,7; +10,8] | +5,5 / +6,9 |
| rastgele oran XLP / XLU | 36 / 247 | +4,5 | 0,14 | [-0,5; +11,1] | +7,3 / +2,0 |
| rastgele oran LQD / IEF | 59 / 224 | -1,6 | 0,64 | [-6,3; +3,3] | +0,5 / -3,9 |
| rastgele iki orandan en az biri | 86 / 197 | +1,1 | 0,41 | [-4,1; +7,0] | +3,0 / -1,2 |
| kredili alım yıllık artı iken | 22 / 112 | -1,3 | 0,64 | [-5,6; +1,7] | -2,1 / +0,2 |
| kredili alım yıllık eksi iken | 21 / 128 | +6,9 | 0,23 | [-1,2; +16,3] | +6,5 / +7,4 |
| VIX düşük (<= 22,2) / orta / yüksek (> 28,0) | 15 / 9 / 19 DÖNDÜ | +1,5 / +4,1 / +1,6 | 0,51 / 0,36 / 0,49 | hepsi sıfırı içeriyor | - |
| düşmemiş haftalar | 24 / 675 | -3,2 | 0,92 | [-8,4; +1,6] | -5,6 / +6,9 |
| bütün haftalar | 67 / 915 | +2,0 | 0,22 | [-1,4; +5,5] | -0,6 / +7,7 |

- Düzey (düşmüş haftalar), PARA 0 / 1 / 2 / 3 -> ortalama +5,9 / +2,7 / +6,0 / +10,9; medyan +7,5 / +8,5 / +4,2 / +10,8: düzenli artış yok, yalnız PARA = 3 yüksek (20 hafta, kaydırma p 0,26; bilgi).
- Anlamı PARA ile ilgisiz XLP / XLU oranı, PARA'dan büyük fark verdi (+4,5): 'oran dönüşü' bu veride paranın yönüne özgü değil.
- 'İlk DÖNDÜ haftası' (dönem başına tek olay; n = 8, örneklem yetersiz): +5,5 (15.02.2008), +13,3 (23.07.2010), +6,1 (16.09.2011), +6,7 (04.03.2016), +9,9 (18.01.2019), +19,3 (10.04.2020), -16,9 (18.03.2022), +14,7 (02.05.2025); ortalama +7,3, medyan +8,3. Bütün düşmüş haftalar +5,7; bütün haftalar +3,0 (medyan +3,9). 8'in 4'ünde kendi döneminin ortalamasının altında. Onuncu dönemin ilki 04.12.2026 (ölçülmedi).

### 8. Yan tablo 4: sektörler (son 4 haftada IWM'e göre ilk üç / son üç sektörde bulunma, haftaların %'si; şans %33)
| Fon | düşmüş + DÖNDÜ (46 hafta) | düşmüş, öteki (243) | bütün haftalar (997) |
|---|---|---|---|
| XLE enerji | 52 / 33 | 35 / 43 | 36 / 45 |
| XLI sanayi | 52 / 17 | 28 / 28 | 28 / 26 |
| XLY tüketim (isteğe bağlı) | 52 / 13 | 30 / 30 | 35 / 28 |
| XLF finans | 41 / 30 | 23 / 47 | 33 / 34 |
| XLB hammadde | 35 / 13 | 27 / 30 | 26 / 32 |
| XLK teknoloji | 33 / 13 | 35 / 33 | 39 / 27 |
| XLU kamu hizmeti | 17 / 50 | 43 / 33 | 36 / 41 |
| XLV sağlık | 13 / 61 | 36 / 28 | 36 / 30 |
| XLP temel tüketim | 4 / 70 | 45 / 27 | 31 / 36 |

Dönüş haftalarında para sanayi, isteğe bağlı tüketim, enerji ve finansa gidiyor; temel tüketim, sağlık ve kamu hizmeti geride. Kısmen tanım gereğidir (riskli oranlar yükselirken savunma sektörleri geride kalır); dönüşten SONRASINI anlatmaz.

### 9. Yeniden üretim (K11)
Ayrı kod (para_takibi.py içe aktarılmadan; döngüyle, repodaki haftalık fiyat tablosundan): 997 haftada PARA farkı 0, DÜŞMÜŞ farkı 0; birincil +3,01 (43 / 240), SPY +0,87, PARA = 3 +5,57; kuralın ikinci yarısı 1,396, -%27,0, %21,1: hepsi aynı. Aynı yazarın ikinci yazımıdır, bağımsız denetçi değildir.

### 10. Bugünkü durum (bilgi; ileri izleme için)
20.11.2026'dan beri düşmüş piyasa; PARA haftalık 1, 1, 2, 0, 2, 2: 04.12, 18.12 ve 25.12.2026 haftaları DÖNDÜ. İlk DÖNDÜ haftasının (04.12.2026) 15 haftası 19.03.2027'de dolar. Yön tahmini ya da öneri değildir.

## SINIRLAR
Tek pazar; 8 bağımsız dönem; çakışan pencereler; güç düşük (+5 puan %21, +10 puan %52). Fon fiyat oranı akışın kendisi değil, vekilidir. DÖNÜŞ tanımı 4 haftalık yükselişi beklediği için dibin ilk sıçramasını dışarıda bırakır. Evren ve dip sepeti yalnız yaşayan hisseler. Açık veri.

## HATA
1. Ön kayıtta KONTROL LİSTESİ tablosu yok (14 Kasım kuralı; dip sepetindeki eksiğin tekrarı). Ön kayıt değiştirilmedi; tablo getiri okunmadan rapora yazıldı, `olc` kapıyı buradan geçti.
2. `say` ilk koşuda okuma B karşılaştırmasında durdu (iki serinin başlangıç haftası farklıydı); hizalama eklendi. Dönem sayımı değişmedi, getiri okunmamıştı.
3. Tasarım kusuru (ön kayıtta görülebilirdi): güç, sonuçtan bağımsız olarak +5 puan için %21; 'TUTMADI' etiketi bu veriyle baştan ulaşılamazdı.
4. Kaydırma sayısı 1.000 yazılmış, takvimde 946 ayrı kaydırma var; çekiliş tekrarlı yapıldı, bütün ayrı kaydırmaların payı aynı sonucu veriyor (0,340).
5. Kalibrasyondaki +15 / +20 puan satırları, dönem içi fark ve '2020 hariç' ön kayıtta yok; bilgi satırıdır, etikete girmez.
6. Ölçüm kodunda sonucu değiştiren hata bulunmadı.
