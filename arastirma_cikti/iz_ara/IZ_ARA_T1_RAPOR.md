# İZ ARAMA DEVRİ 1 — T1 ŞİRKET EYLEMLERİ RAPORU (7 Aralık 2026)

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md` (c68af18), bölüm 3 T1. Uygulama ayrıntıları ölçümden önce `IZ_ARA_T1_KONTROL.md` (U1-U14). Kod `iz_ara_t1.py` (komutlar `olay`, `test`, `plasebo`, `kos`, `dogrula`); ölçüm ortak cetvelle (`iz_ara_cetvel.py` 1.1, değiştirilmedi) ve ortak veriyle (`IA_SCR/veri/eylem.parquet`). Sonuç `iz_ara_t1_sonuc.json`; olay satırları `IA_SCR/t1/olay_E1..E4.csv`; ara dosyalar `IA_SCR/t1/` (olay_ozet.json, test.json, plasebo.json, dogrula.json, k10.json).

Sıra uygulandı: kontrol kapısı (her komutta) -> olay tablosu (getiri okunmadan) -> sentetik test (geçti) -> plasebo (PL1 / PL2; gerçek sonuçtan önce) -> gerçek ölçüm bir kez (`kos`, tek koşu) -> olasılık tablosu -> bağımsız yeniden üretim (`dogrula`).

Ufuk 60 işlem günü; anlamlı etki 5 puan; FARK = olayın 60 günlük getirisi - aynı gün, aynı OYN x MOM x LİK kovasındaki eşlerin ortalaması. Aralık: giriş ayı kümeli bootstrap 2.000.

## BULGU TABLOSU

| | E1 İLERİ BÖLÜNME (yukarı) | E2 TERS BÖLÜNME (kaçınma) | E3 TEMETTÜ BAŞLATMA (yukarı) | E4 TEMETTÜ KESİNTİSİ (kaçınma) |
|---|---|---|---|---|
| ham / tekil olay | 348 / 347 | 1.385 / 1.355 | 398 / 398 | 599 / 581 |
| ölçülen n (ay kümesi) | 277 (122) | 456 (120) | 300 (105) | 510 (133) |
| birleşik fark (puan) [%95] | +1,36 [-1,54; +4,97] | -18,95 [-26,12; -10,81] | +1,22 [-2,05; +4,90] | -1,69 [-3,59; +0,21] |
| p (iki yanlı) | 0,384 | 0,001 | 0,502 | 0,086 |
| medyan fark | -1,04 | -28,09 | -2,64 | -1,85 |
| ortalama SIRA | +0,009 | -0,152 | -0,001 | +0,001 |
| en büyük 10 olayın payı / onlarsız ortalama | 2,12 / -1,58 (işaret döner) | 0,13 / -16,85 | 2,72 / -2,17 (işaret döner) | 0,64 / -0,63 |
| hücre 2013-17 | n 127: +0,44 [-2,00; +2,61] | n 53: -8,97 [-20,51; +3,59] | n 51: +2,58 [-2,30; +7,93] | n 124: -1,65 [-5,21; +1,94] |
| hücre 2018-22 | n 84: -0,95 [-3,96; +2,41] | n 122: -22,25 [-30,97; -13,91] | n 150: +1,73 [-2,99; +6,39] | n 226: -1,82 [-4,64; +1,55] |
| hücre 2023-26 | n 66: +6,07 [-4,16; +19,98] | n 281: -19,40 [-29,39; -7,59] | n 99: -0,27 [-6,62; +8,44] | n 160: -1,55 [-4,37; +1,00] |
| ters hücre | yok | yok | yok | yok |
| PL1 (anlamlı pay / yanlılık) | %0,5 / +0,02 puan: temiz | %4,5 / -0,04: temiz | %0,5 / +0,03: temiz | %4,0 / +0,06: temiz |
| PL2 (aynı şirket olaysız gün, ort. fark) | +1,39 puan | -9,82 puan | -0,22 puan | +0,15 puan |
| PL2 sonrası etki (gerçek - PL2) [%95] | +0,12 [-2,52; +3,26] | -6,96 [-14,65; +2,53] (p 0,14) | +1,43 [-1,86; +5,40] | -1,84 [-3,69; +0,14] |
| doz (Spearman) | oran: rho +0,01 (p 0,91) | 1. / 2.+ ters bölünme: rho -0,30 (p 1e-10) | UYGULANMAZ | kesinti oranı: rho -0,04 (p 0,38) |
| mutlak: olay r / eş r / olay r > 0 | +4,24 / +2,88 / %57,0 | -14,20 / +4,75 / %30,5 | +2,96 / +1,75 / %50,0 | +3,83 / +5,53 / %53,9 |
| B kolu (DV20 >= 5 M$; bilgi) | n 243: +1,36 [-1,61; +5,30] | n 76: -19,87 [-27,02; -12,50] | n 216: -0,57 [-3,55; +2,56] | n 365: -1,39 [-3,74; +1,00] |
| cetvelin mekanik önerisi | TUTMADI (üst uç 4,97 < 5) | BELİRSİZ (gerçek - PL2 anlamlı değil) | TUTMADI (üst uç 4,90 < 5) | TUTMADI (beklenen uç 3,59 < 5) |
| ÖNERDİĞİM KARAR | TUTMADI (sınırda: üst uç 5 puanın 0,03 puan altında) | ADAY DEĞİL; olay etkisi ÖLÇÜLEMEDİ (aşağıda) | TUTMADI | TUTMADI |

E2 açıklaması (sayı ile yorum ayrı): ters bölünme yapan hisseler 60 günde eşlerinden ortalama 19,0 puan geride (aralık sıfırı kesmiyor, üç hücrenin ikisinde de aralık sıfırın altında, ilk hücre n 53 sıfırı kesiyor). Aynı şirketler ters bölünmeden en az 120 işlem günü uzak rastgele günlerde de eşlerinden ortalama 9,8 puan geride (PL2; tekrarların %87,5'inde aralık sıfırın altında). Olay gününe özgü fark (gerçek - PL2) -7,0 puan, aralığı [-14,7; +2,5] sıfırı kesiyor. Yorum: geri kalışın büyük kısmı ŞİRKET TÜRÜNDEN (ters bölünme yapan şirket olaysız günlerinde de geri kalıyor); ters bölünme gününün bu türün üstüne ek bilgi taşıdığı bu n ile ayrılamadı. İş tanımında bu durumun adı yok (aralık anlamlı ama PL2 şartı sağlanmıyor): ADAY değildir; olay etkisinin beklenen ucu (-14,7) anlamlı etkinin (5 puan) ötesinde olduğu için "TUTMADI" da yazılamaz; önerim "ÖLÇÜLEMEDİ (olay etkisi şirket türünden ayrılamadı)". Doz güçlü: 500 işlem günü içinde 2. ya da sonraki ters bölünme n 110: -45,1 puan [-52,4; -37,9]; ilk ters bölünme n 346: -10,6 [-19,2; -0,3] (bilgi; PL2 alt gruplarda ayrı ölçülmedi).

BH için p değerleri (ana model; 17 birincil içinde): E1 0,384; E2 0,001; E3 0,502; E4 0,086.

Bilgi alt grupları (kos çıktısında; karar değil): E3 "ilk temettü" n 208: +3,20 [-0,99; +7,96]; "500 gün aradan sonra" n 92: -3,27 [-7,43; +1,49].

## OLASILIK TABLOSU (ufuk 250 işlem günü; eş = aynı gün, aynı eşik evreni, aynı OYN beşte biri)

| | n | pencerede ikiye katladı: olay / eş / KAT [%95] | pencerede yarıya indi: olay / eş / KAT [%95] | 250. gün >= 2x: olay / eş / KAT | 250. gün <= 0,5x: olay / eş / KAT |
|---|---|---|---|---|---|
| E1 | 262 | %5,0 / %5,1 / 0,98 [0,49; 1,55] | %6,5 / %9,1 / 0,71 [0,43; 1,02] | %1,9 / %2,7 / 0,71 [0,16; 1,45] | %2,7 / %5,0 / 0,53 [0,18; 0,91] |
| E2 | 351 | %22,8 / %27,0 / 0,84 [0,70; 0,99] | %63,8 / %36,6 / 1,75 [1,61; 1,91] | %9,4 / %13,0 / 0,72 [0,50; 0,96] | %48,7 / %21,7 / 2,24 [1,98; 2,53] |
| E3 | 285 | %7,7 / %7,9 / 0,98 [0,61; 1,45] | %11,2 / %15,3 / 0,73 [0,52; 0,99] | %3,9 / %4,1 / 0,94 [0,38; 1,68] | %5,3 / %8,1 / 0,65 [0,41; 0,95] |
| E4 | 478 | %12,1 / %15,8 / 0,77 [0,60; 0,95] | %10,3 / %12,7 / 0,81 [0,62; 1,01] | %8,6 / %9,9 / 0,86 [0,65; 1,08] | %5,6 / %6,0 / 0,93 [0,62; 1,25] |

E2'de bir yılda yarıya inme payı eşlerin 1,75 katı (pencere) ve 2,24 katı (250. gün); olasılık tablosunun eşi yalnız OYN beşte biridir (MOM / LİK yok) ve PL2'ye karşı sınanmadı (bilgi). Kesik ya da evren dışı nedeniyle atılan: E1 85, E2 979, E3 113, E4 102; sıçrama penceresi nedeniyle atılan: E2 25, E4 1.

## PLASEBO

- PL1 (her olay yerine aynı gün evrenden olaysız rastgele hisse, 200 tekrar): dört hipotezde de temiz ("aralık beklenen yönde sıfırı kesmiyor" payı %0,5 - %4,5 <= %10; yanlılık |.| <= 0,06 puan <= 0,5). CETVEL KUSURU YOK.
- PL2 (aynı şirket, bütün olaylarından en az 120 işlem günü uzak rastgele gün, 200 tekrar): E1 +1,39 puan (tekrarların %23'ünde aralık sıfırın üstünde), E2 -9,82 puan (%87,5'inde sıfırın altında), E3 -0,22, E4 +0,15. PL2'si kurulamayan olay: E1 1, E2 29 (şirketin bütün günleri bir olayın 120 günü içinde ya da evren dışı), E3 0, E4 0.
- Plasebolar gerçek sonuçtan önce koşuldu (`plasebo` komutu; satır tablosu kuruldu ama getiri alanları ekrana / dosyaya yalnız `kos`ta yazıldı; "gerçek - PL2" alanı ayrı dosyada saklanıp ilk kez `kos`ta okundu).
- Sentetik test (`test`, geçti): (a) bilinen cevaplı yapay eylem tablosu: dört hipotezin olayları, E2 dozu, E4'te özel temettünün kıyas dışı kalması ve tekilleştirme birebir; (b) gerçek eylem tablosu 2016-06-30, 2020-03-16, 2024-11-29'da kesilip kesim sonrası geçerli bar sayıları bozulunca kesime kadarki olaylar dört hipotezde birebir aynı (ör. 2024-11-29: 302 / 955 / 338 / 498); (c) gömülü etki: her hipotezin ölçülebilir olay sayısı kadar OLAYSIZ rastgele olayda +10 puan (kaçınmada -10) dördünde de beklenen yönde anlamlı yakalandı (E1 +11,3 [+8,1; +16,1]; E2 -10,6 [-12,8; -8,7]; E3 +12,5 [+9,0; +17,4]; E4 -8,6 [-10,2; -6,7]); etkisiz kümelerde aralık sıfırı kesti (dördünde).
- Bağımsız yeniden üretim (`dogrula`): olay satır dosyalarından ayrı kodla 12 hücrenin 12'si ve dört birleşik ortalama birebir; ham fiyat dosyasından rastgele 20 olayın r'si ve girişi birebir; 8 olayın eş ortalaması, eş adayları yalnız-t listesinden alınıp getirileri ham fiyat dosyasından hesaplanarak birebir (eş sayıları da aynı: 96, 58, 236, 206, 110, 73, 101, 69).

## SINIRLAR

1. Evren yalnız bugün yaşayan 3.749 ABD hissesi (hayatta kalma yanlılığı). Kaçınma hipotezlerinde (E2, E4) ölçülen etki KÜÇÜLÜR: ters bölünme sonrası batan / kottan çıkan şirketler yok; E2'nin geri kalışı gerçekte daha büyük olabilir. Olasılık tablosunda "yarıya indi" payları olduğundan düşük.
2. Bildirim günü değil geçerlilik / hak düşüm günü ölçüldü (bildirim 2-4 hafta öncedir; ölçülen, herkesin bildiği günden sonrası).
3. Yahoo eylem kaydı bugünkü kayıttır. Yahoo bazı bölünme dışı dağıtımları (spin-off) "bölünme" olarak kaydediyor: E1'in 347 tekil olayının 52'si standart dışı oranlı (ör. RTX 2020-04-03 1,589 = Carrier / Otis ayrılması; ALLY 2014 310:1 kayıt düzenlemesi, ölçülmedi); ölçülen 277'nin 43'ü. Bilgi (kos sonrası, karar değil): standart oranlı 234 olay +1,49 [-1,73; +5,24], standart dışı 43 olay +0,67 [-4,55; +5,85].
4. E4 tanımı değişken temettü ödeyenleri, royalty trust'ları ve döviz cinsinden ödeyen ADR'leri "kesinti" sayar (aynı sembolde 3 ve üstü E4 olayı olan 51 sembol, 254 ham olay: RGR 11, COR 10, DMLP 10, UVE 10, FULT 9, MSB 9, NRT 9 ...); ayrı günde ödenen küçük ek / özel temettü de "kesinti" görünür (FULT). Tanım değiştirilmedi. Bilgi (kos sonrası, ön kayıtsız; karar değil, EMARE bile değil): aynı sembolde 3'ten az olayı olan 289 olay -3,05 [-5,45; -0,43], 3 ve üstü olan 221 olay +0,09 [-2,27; +2,47]. Bu ayrım sonuç görüldükten sonra yapıldı; ancak ayrı ön kayıtla ve yeni veride sınanırsa anlamı olur.
5. E3: panel 2013'te başladığı için "ilk temettü" ancak 500 geçerli bardan sonra (2015 başından itibaren) olay olabilir; 2013 öncesi temettü geçmişi bilinmiyor ("ilk" olarak sayılan bir kısmı aslında yeniden başlatma olabilir; her iki durum da iş tanımının E3'ünde yer alıyor).
6. E2 evren eşiği DV20 >= 200 bin $: 1.355 tekil olayın 787'si evren dışı (çok küçük / az işlem gören hisse), 92'si kesiği aşıyor; ölçülen 456. 60 günlük penceresinde bir günde x3'ten fazla artış olan 18 E2 olayı cetvel kuralıyla atıldı (bir kısmı düzeltilmemiş ters bölünme olabilir); pencerede x3 ya da /3 günü taşıyan ölçülmüş 8 olay hariç tutulunca E2 -17,70 [-24,40; -9,39].
7. E2'nin 2013-17 hücresi n 53 (< 100): tek başına ölçülemez düzeyde; birleşik karara girer.
8. ARI çıkarıldı (Yahoo eylem kaydı panel serisiyle uyumsuz): olay ve eş olamaz.
9. E1 ve E3'te sonuç birkaç büyük kazanana dayanıyor: en büyük 10 olay çıkarılınca ortalama işaret dönüyor (E1 -1,58; E3 -2,17), medyanlar negatif (-1,04; -2,64).

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler cetvelden (aynı t, OYN x MOM x LİK, aynı giriş / çıkış günü, son 60 günde hipotez olayı yok; LİK düşen E1 1, E4 2; MOM düşen E4 2); PL1 ve PL2 200 tekrar |
| K2 | geleceğe bakma | EVET | olay kurucu yalnız t ve öncesi; test (b) üç kesimde fark 0; cetvel kesme testi; karar günü Yahoo eylem günü (bilinen gün) |
| K3 | geçerli bar | EVET | giriş barı geçersiz olay atıldı (E2 2); E3 geçmişi geçerli bar sayısıyla |
| K4 | tekilleştirme | EVET | 60 işlem günü içinde tek olay (E1 348 -> 347, E2 1.385 -> 1.355, E4 599 -> 581); medyan ve en büyük 10 yanında |
| K5 | giriş fiyatı | EVET | giriş = t+1 açılışı (AO); 20 olayda ham dosyadan birebir |
| K6 | veri birimi | EVET | düzeltilmiş AC / AO; temettü bölünme düzeltmeli; 6 temettü olayında Adj Close / Close basamağı tutarla uyumlu (CAKE, CCL, HST, SGC, FULT, ACR) |
| K7 | hayatta kalma | EVET | yalnız yaşayan hisseler; SINIR 1 |
| K8 | örneklem ve dönem | EVET | üç hücre ayrı; ters hücre yok; E2 2013-17 n 53 işaretli; BH ana modelde |
| K9 | ön kayıt | EVET | iş tanımı c68af18 ölçümden önce; IZ_ARA_T1_KONTROL.md olay tablosundan önce yazıldı; kos bir kez koşuldu (IA_SCR/t1/kos_yapildi.txt) |
| K10 | ayrıştırma | EVET | 12 rastgele olay ham Yahoo önbelleğiyle (`k10.json`) birebir; 6 temettü olayı fiyat dosyasının Adj Close / Close basamağıyla ayrıca doğrulandı |
| K11 | yeniden üretim | EVET | `dogrula`: 12 hücre, 20 olay r'si, 8 eş ortalaması bağımsız kodla birebir |
| K12 | ifade | EVET | sayı ile yorum ayrı; karar öneri olarak; "kesin" dili yok |
| K13 | süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/t1/; defter dosyalarına ve cetvele dokunulmadı (git status); commit yok; ağ kullanılmadı; e-posta / anahtar taraması temiz; çakışma kapısı (t1_) |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |

## HATA

1. (iş tanımı boşluğu) E2'nin durumu (ham aralık beklenen yönde anlamlı, PL2 şartı sağlanmıyor) iş tanımının ADAY / TUTMADI / ÖLÇÜLEMEDİ / TERS tanımlarından hiçbirine tam uymuyor; cetvel "BELİRSİZ" döndürüyor. Önerim "ÖLÇÜLEMEDİ (olay etkisi şirket türünden ayrılamadı)"; karar ana modelin.
2. (veri; tanım düzeyinde, düzeltilmedi) Yahoo spin-off'ları bölünme olarak kaydediyor: E1'de 52 tekil olay standart dışı oranlı (SINIR 3). İş tanımı "bölünme oranı >= 1,5" dediği için ayıklanmadı.
3. (veri; tanım düzeyinde, düzeltilmedi) E4 tanımı değişken temettü ödeyen / royalty trust / ADR döviz dalgalanmasını ve ayrı günde ödenen küçük özel temettüyü "kesinti" sayıyor (SINIR 4).
4. (kendi hatam; koşudan önce düzeltildi) Olay kurucunun ilk yazımında hipotez tablolarının sütun kümesi ve tipi veriye göre değişebiliyordu (ör. E3'te bir türün olmadığı kesimde sütun eksik): kesme testinde yanlış "fark" verirdi. Sabit sütun ve tip listesiyle (`t1_EK_SUTUN`) düzeltildi; test ilk koşusunda geçti.
5. (süreç notu) Cetvelin PL1 / PL2 işlevleri getiri içeren satır tablosunu istediği için `plasebo` adımında satır tablosu kuruldu; getiri alanları o adımda yazdırılmadı / okunmadı. PL2'nin "gerçek - PL2" alanı bu adımda hesaplandı ama ayrı dosyada saklanıp ilk kez `kos`ta okundu.
6. (süreç notu) SINIR 3 ve 4'teki alt grup sayıları ve bilgi alt grupları gerçek ölçümden SONRA hesaplandı; karar değildir, ön kayıtsızdır.
7. Cetvelde kusur bulunmadı; cetvel ve veri dosyaları değiştirilmedi.
