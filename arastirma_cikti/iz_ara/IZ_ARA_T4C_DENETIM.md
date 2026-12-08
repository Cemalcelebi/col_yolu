# İZ ARA T4c — BAĞIMSIZ DENETİM (Devir 1d; kriptoda rüzgâr + hacim, SAĞ KUYRUK; 8 Aralık 2026)

Kapsam: ek ön kayıt `IZ_ARA_EK3_KRIPTO_SAG_KUYRUK_ON_KAYIT_2026-12-08.md` ("Çıktılar" / Denetçi) ve `IZ_ARA_IS_TANIMI_2026-12-07.md` ortak kuralları.
Bağımsızlık: `IZ_ARA_T4C_RAPOR.md`, `iz_ara_t4c.py`, `iz_ara_t4.py` okunmadı ve çağrılmadı. Panel ham zip dosyalarından (data.binance.vision, 773 USDT paritesi, 2019-01-01 .. 2026-11-30), kategori üyeliği CoinGecko ham dosyalarından yeniden kuruldu. Ajanın olay dosyasından hesaptan önce YALNIZ `sembol` ve `t` sütunları okundu (25 olay doğrulamasında `giris_gunu`, `giris`); getiri sütunları ve `iz_ara_t4c_sonuc.json` en son (karşılaştırma) adımında açıldı. Kod: `iz_ara_t4c_denetim.py` (komutlar `veri`, `uyelik`, `olay`, `test`, `dogrula25`, `plasebo`, `kos`, `karsilastir`, `slot_duyarlilik`). Ara çıktılar: `IA_SCR/t4c_denetim/`.

## 1. HÜKÜM

| | Yeniden üretildi mi | Denetçi | Ajan | Geleceğe bakma |
|---|---|---|---|---|
| S1 D2X (90 günde ikiye katlama payı farkı) | EVET | +4,50 puan [+2,14; +7,15], n 1.073 | +4,73 [+2,29; +7,21], n 1.053 | yok |
| D05 (yarıya inme payı farkı) | EVET | +0,50 [-2,06; +3,19] | +0,79 [-1,77; +3,53] | yok |
| 90. gün kapanışıyla ikiye katlama farkı | EVET | +2,20 [+0,28; +4,42] | +2,22 [+0,37; +4,23] | — |
| 90. gün kapanışıyla yarıya inme farkı | EVET | +0,96 [-1,21; +3,15] | +1,07 [-1,11; +3,34] | — |
| Ham 90 günlük getiri farkı (ortalama) | EVET | +1,9 puan [-7,9; +11,8] | +2,4 [-8,3; +12,0] | — |
| Slot portföyü (10 yuva, 90 gün, %0,3) | HÜKÜM EVET, SAYI HAYIR | 1 lira -> 0,52 (-%48); rastgele 200 portföyün ortancası 0,64, 90. yüzdeliği 3,45; olay portföyü rastgelelerin %46'sının üstünde | +%18,9; rastgele ortanca -%27,5, 90. yüzdelik +%237; %32,5'in üstünde | yok |

Mutlak paylar (denetçi): olaylarda 90 gün içinde ikiye katlama %22,0, eşlerde %17,5; yarıya inme %25,9 / %25,4; olayların ortalama 90 günlük getirisi +%24,7, ortancası -%19,0 (eş ortalaması +%22,8). Ajan: %21,7 / %16,9; %26,4 / %25,6; +%19,6 / -%19,2 / +%17,2.

Karar şartları (ek ön kayıt) tek tek:

| Şart | Denetçi | Ajan |
|---|---|---|
| (a) D2X alt uç > 0 | SAĞLANIYOR (+2,14) | sağlanıyor (+2,29) |
| (b) D05 üst uç <= +2 puan | SAĞLANMIYOR (+3,19) | sağlanmıyor (+3,53) |
| (c) gerçek - PL2 alt uç > 0 | SAĞLANIYOR: +4,36 [+1,02; +7,80]; PL2 ortalaması +0,14, 50 tekrarın hiçbiri gerçeğe ulaşmadı | sağlanıyor: +4,26 [+0,95; +7,62] |
| (d) PL1 temiz (pay <= %10, yanlılık <= 1 puan) | SAĞLANIYOR: pay %4 (50 tekrar), yanlılık -0,26 | sağlanıyor: %4, +0,07 (200 tekrar) |
| (e) anlamlı ters hücre yok | SAĞLANIYOR | sağlanıyor |
| (f) en kalabalık rüzgâr başlangıcı hariç işaret aynı | SAĞLANIYOR (2024-11-24 layer-1, 34 olay; +4,52 [+2,08; +7,20]) | sağlanıyor (aynı başlangıç; +4,75) |
| (g) ham getiri farkı alt uç > 0 VE slot > rastgelelerin %90'ı | SAĞLANMIYOR (iki parçası da) | sağlanmıyor |

DENETÇİ KARARI: ADAY DEĞİL. (b) ve (g) sağlanmıyor. Ön kayıttaki "TUTMADI" tanımına da girmiyor (D2X aralığı sıfırı kesmiyor). Ajanın kararıyla aynı ("ADAY DEĞİL, kalan şart: b, g").

Sayıyla okuma: rüzgâr + hacim olaylarında 90 gün içinde ikiye katlama payı eşlerden 4,5 puan yüksek ve bu fark karışık kategorilerde çıkmıyor (PL2 +0,1). Ama yarıya inme payı da eşlerden düşük değil (aralığın üst ucu +3,2 puan) ve ortalama getiri farkı sıfırdan ayrılmıyor; 10 yuvalı portföy rastgele coin portföylerinden iyi değil.

## 2. OLAY LİSTESİ (getiri okunmadan)

| | Denetçi | Ajan |
|---|---|---|
| Karar kategorisi | 39 | 39 |
| Rüzgâr başlangıcı | 413 | 411 |
| K2 ham coin-gün | 1.758 | 1.640 |
| Tekil (90 gün) | 1.120 | 1.061 |
| Ölçülen | 1.073 | 1.053 |
| Ortak (sembol, t) | 1.031 | |
| Yalnız denetçi / yalnız ajan | 89 / 22 | |

- Denetçinin 1.120 tekil olayının 42'si penceresi veri sonunu (2026-11-30) aşıyor ve ölçülmedi; 5'inde eş sayısı 5'ten az. Ajanın 8 olayı eş azlığından ölçülmedi.
- Kalan fark rüzgâr başlangıç günlerinden: aynı kategoride başlangıç birkaç gün kayıyor (ör. alleged-sec-securities denetçide 2023-11-14, ajanda 2023-12-14; yield-farming 2026-08-23 / 2026-08-26; proof-of-work-pow 2019-06-27 yalnız denetçide; decentralized-perpetuals 2024-02-25 yalnız ajanda). Evren tanımında iki oynama (20 günlük hacim ortancası en az 15 / 20 gün; 60 günlük oynaklık şartı) sonucu değiştirmedi; kalan neden büyük olasılıkla dışlama listesi farkı (aşağıda HATA 3).
- Ortak 1.031 olayda olay getirisi r ve ikiye katlama işareti iki tarafta %100 aynı; eşlerin ikiye katlama payında ortalama mutlak fark 0,0034; eş sayısı olayların %50'sinde aynı (eş havuzu dışlama farkı).

## 3. DOĞRULAMA (ajanın olay dosyasından tohumlu 25 olay, ham zipten)

| Kontrol | Sonuç |
|---|---|
| giriş günü = t + 1 | 25 / 25 |
| giriş = t+1 açılışı (ham zip) | 25 / 25 |
| giriş barı geçerli (hacim > 0, H > L) | 25 / 25 |
| hacim oranı (son 5 gün / önceki 20 gün, ham zipten) >= 1,5 | 25 / 25 |
| denetçinin ham K2 listesinde | 25 / 25 |
| denetçinin tekil (90 gün) listesinde | 25 / 25 |

Bilgi zamanı: rüzgâr ve hacim şartı t günü kapanışına (UTC) kadarki veriyle; giriş t+1 00:00 UTC açılışı. Sentetik test: 2024-06-01 sonrası fiyat ve hacim rastgele bozulunca o günden önceki olaylar (684), oynaklık üçte birleri ve rüzgâr başlangıçları aynı kaldı. Kalibrasyon (20 tekrar, PL1 tipi olaysız kümeler): gömülü +5 puanlık ikiye katlama üstünlüğü 20 / 20 yakalandı; üstünlük yokken (a) şartı 0 / 20 (ajan 500 tekrarda %2 yanlış alarm, %98,6 yakalama).

## 4. ÇÜRÜTME (D2X, puan [%95])

| | Denetçi |
|---|---|
| Tam | +4,50 [+2,14; +7,15], n 1.073 |
| En büyük 10 olay hariç | +3,61 [+1,24; +6,19] |
| En kalabalık rüzgâr başlangıcı hariç (2024-11-24 layer-1, 34 olay) | +4,52 [+2,08; +7,20] |
| En kalabalık ay hariç (2024-11) | +4,50 [+1,48; +7,35] |
| B evreni (20 günlük hacim ortancası >= 5 M$; olay ve eş) | +2,78 [-0,24; +5,94], n 533: ANLAMLILIK KAYBOLUYOR |
| 2019-21 hariç | +4,32 [+1,55; +7,44] |
| 2022-23 hariç | +4,58 [+1,35; +7,64] |
| 2024-26 hariç | +4,65 [+0,66; +8,48] |
| Listeden çıkan coin -%100 (olay ve eş) | D2X +4,50 [+2,14; +7,15]; D05 +0,02 [-2,50; +2,54]; ham fark +2,8 [-6,8; +12,6]; erken biten olay 5 |

Hücreler: 2019-21 +5,01 [-1,98; +10,16] (n 287; ajan +5,74 [-0,02; +10,41]); 2022-23 +4,29 [+0,07; +10,10] (ajan +4,57); 2024-26 +4,33 [+0,33; +7,99] (ajan +4,26). Yıl yıl (bilgi): 2022 -0,2, 2026 -0,9; öteki yıllar +4 .. +9 puan. PL3 (bilgi; yalnız hacim şartı, rüzgârsız coin, 5.443 olay): +0,55 [-0,13; +1,21] (ajan +0,57).

D2X ayakta: en büyük olaylar, en kalabalık başlangıç / ay, tek dönem çıkarılınca ve listeden çıkan -%100 sayılınca. Yüksek hacimli coinlerde (B evreni) aralık sıfırı kesiyor. (b) listeden çıkan -%100 sayılınca da sağlanmıyor (+2,54).

Slot portföyü duyarlılığı (karşılaştırmadan sonra, bilgi): aynı günün olay sırası rastgele değiştirilince bileşik çarpan 0,21 .. 1,10 (10. - 90. yüzdelik; ortanca 0,42); olayların rastgele %5'i atılınca 0,30 .. 0,78; yalnız ortak 1.031 olayla 0,57. Ajanın +%18,9'u (çarpan 1,19) bu aralığın üst ucunun hemen dışında: fark sıra ve olay listesi farkından. Her durumda rastgele portföylerin 90. yüzdeliğinin (3,45) çok altında; (g) hükmü sağlam. -%25 takip stopu kolu (bilgi; denetçide stop sonrası yuva pencere sonuna kadar dolu) 1,15; ajanda stoptan sonra yuva boşalıyor, +%87,8 (394 işlem): tanım farkı.

## 5. SINIRLAR

- Kategori üyeliği bugünkü (7 Aralık 2026) CoinGecko üyeliği: geçmiş rüzgârlar bugünün etiketleriyle kuruluyor (geleceğe bakma riski; iki tarafta aynı, ölçülemedi).
- Listeden çıkan coinlerin CoinGecko eşlemesi sembol eşleşmesine dayanıyor; 44 panel coini eşlenemedi.
- PL1 ve PL2 50'şer tekrar (ajan 200); kalibrasyon 20 tekrar.
- Bilgi tablosundan seçilmiş bir sayının yeniden sınanması (ek ön kayıt "Neden"): (a) sağlansa bile en fazla EMARE / ADAY olurdu.

## KONTROL LİSTESİ

| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eş = aynı gün, aynı oynaklık üçte biri, rüzgârda olmayan likit coin (en az 5); PL1 olaysız rastgele; PL2 üyelik karıştırma; slot için 200 rastgele eş portföy |
| K2 geleceğe bakma | EVET (sınırlı) | kesme testi geçti; 25 / 25 giriş t+1 açılışı; SINIR: üyelik bugünkü |
| K3 geçerli bar | EVET | hacim 0 ya da H <= L bar sinyal serisinde boş; geçersiz giriş barlı olay olay sayılmadı |
| K4 tekilleştirme | EVET | aynı coin 90 günde bir (girişten); ortalama yanında medyan ve mutlak paylar |
| K5 giriş fiyatı | EVET | 25 / 25 t+1 açılışı ham zip ile aynı |
| K6 veri birimi | EVET | tek kip (USDT spot ham fiyat); 2025 sonrası mikro saniye zaman damgası milisaniyeye çevrildi |
| K7 hayatta kalma | EVET | listeden çıkanlar dahil; -%100 çürütmesi koşuldu |
| K8 örneklem / dönem | EVET | üç hücre ayrı; her hücrede n >= 287 |
| K9 ön kayıt | UYGULANMAZ | denetçi tanım üretmedi; belirsiz noktalar HATA'da |
| K10 ayrıştırma | EVET | 25 satır ham zipten (giriş, hacim oranı) |
| K11 yeniden üretim | EVET | S1, hücreler, plasebolar, çürütme ve slot bağımsız kodla |
| K12 ifade | EVET | sayı ile yorum ayrı; "iz" denmedi |
| K13 süreç | EVET | defter dosyalarına dokunulmadı; commit yok; e-posta / anahtar yazılmadı; çakışma kapısı (d4c_ öneki) |
| K14 boyut | UYGULANMAZ | öneri işi değil |

## HATA

1. (Ayrışan sayı, slot) Olay portföyünün bileşik sonucu denetçide 0,52 çarpan (-%48), ajanda +%18,9; rastgele portföy ortancası -%36 / -%27,5, 90. yüzdelik +%245 / +%237; olay portföyünün rastgeleleri geçme payı %46 / %32,5. Neden: slot sonucu aynı gün olay sırasına ve olay listesine çok duyarlı (bkz. bölüm 4); (g) hükmü değişmiyor. Ön kayıt aynı gün sırasını yazmıyor (iş tanımı belirsizliği).
2. (Ayrışan sayılar, küçük) n 1.073 / 1.053; D2X +4,50 / +4,73; D05 üst uç +3,19 / +3,53; ham fark +1,9 / +2,4; 2019-21 hücresi +5,01 / +5,74; rüzgâr başlangıcı 413 / 411; tekil olay 1.120 / 1.061 (denetçinin 42'si pencere veri sonunu aşan, ölçülmeyen olay); PL1 yanlılık -0,26 / +0,07. Hiçbiri şartları değiştirmiyor.
3. (Denetçi tanımı; iki taraf farkı) Denetçi ad listesine (sabit / fiat / sarılı / kaldıraçlı, 80 parite) ek olarak CoinGecko 'stablecoins' ve 'tokenized-products' (DeFi üyesi olmayan) üyelerini dışladı (2026 tokenlaşmış hisseler, PAXG, XAUT, USTC, KGST vb.), ayrıca ek ön kayıttaki oynaklık < %0,3 kuralını uyguladı (bu kural denetçinin evreninde ek coin-gün dışlamadı). Ajan yalnız oynaklık kuralı ve dört eşleme düzeltmesini bildiriyor. Eş havuzu ve kategori ortancaları bu yüzden 2025-26'da biraz farklı; ortak olayların yarısında eş sayısı farklı.
4. (İş tanımı belirsizliği) Ek ön kayıt, penceresi 2026-11-30'u aşan (coin hâlâ listede) olayı yazmıyor; denetçi ölçmedi (42 olay). Tekilleştirmenin geçersiz girişli olayı sayıp saymadığı yazmıyor; denetçi saymadı. (a) sağlanıp (b) sağlanmayınca hangi etiketin yazılacağı tanımlı değil; denetçi "ADAY DEĞİL" yazdı (ajan aynı).
5. (Ajan, süreç; json'dan) Ajanın `kos` anındaki karar metni "ADAY DEĞİL (kalan şart: b)" idi; (g) sonradan "yalnız gösterim" notuyla eklendi (`gosterim_notu`). Sayılar değişmemiş; karar metninin (g)'yi atlaması bir yazım hatası.
6. (Denetçi, kod; sonuç okunmadan düzeltildi) Çürütme sözlüğünde 'ay' anahtar çakışması (kos ilk koşusu hata verdi), anahtar adı değiştirildi. İlk olay kurulumunda tekilleştirme geçersiz girişli olayları da sayıyordu; olay listesi aşamasında (getiri okunmadan) geçerli girişli olaylarla sınırlandı, olay sayısı değişmedi (1.120).
7. (Denetçi, bağımsızlık) Ajanın olay dosyasından `baslangic` sütunu (kategori adı; getiri değil) rüzgâr başlangıcı farkını açıklamak için hesaptan önce okundu. Tanım ve eşik bundan sonra değiştirilmedi.
8. (Bulgu) Yüksek hacimli coinlerde (20 günlük hacim ortancası >= 5 M$, n 533) D2X +2,78 [-0,24; +5,94]: etki likit coinlerin hepsinde değil, daha az hacimli kısımda yoğun. Ajanın json'unda bu çürütme yok.
