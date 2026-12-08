# İZ ARA T4B — BAĞIMSIZ DENETİM (kriptoda kısa vadeli dönüş, R1 + R6; 8 Aralık 2026)

Kapsam: ek ön kayıt `IZ_ARA_EK2_KRIPTO_DONUS_ON_KAYIT_2026-12-08.md` ("Çıktılar", Denetçi maddesi) ve iş tanımı `IZ_ARA_IS_TANIMI_2026-12-07.md` ortak kuralları.
Bağımsızlık: `iz_ara_t4b.py`, `iz_ara_t4.py`, `IZ_ARA_T4B_RAPOR.md` okunmadı / çağrılmadı. Panel ham zip dosyalarından (IA_SCR/t4/ham/spot; 773 USDT paritesi, 44.112 zip, 2019-01-01 .. 2026-11-30) denetçinin kodu `iz_ara_t4b_denetim.py` ile kuruldu (komutlar `veri`, `olay`, `test`, `dogrula25`, `plasebo`, `kos`, `karsilastir`). Ajanın satır dosyalarından hesapta yalnız (sembol, t) kullanıldı; ajanın `iz_ara_t4b_sonuc.json`'u ve getiri sütunları en son `karsilastir` adımında açıldı (küçük ihlal: HATA 1). Ara çıktılar: IA_SCR/t4b_denetim/.
Ön kayıt sırası: ek ön kayıt commit eb4dfce 2026-12-08 01:51:12 UTC; ajanın ilk çıktısı 01:57:23 (ön kayıt önce). `IZ_KARNE.ik_kontrol_kapisi(IZ_ARA_T4B_KONTROL.md)` geçti (14 / 14).

## 1. HÜKÜM

| | Yeniden üretildi mi | Denetçi | Ajan | Geleceğe bakma | Çürütmede ayakta mı | Kullanılabilirlik | Denetçi kararı |
|---|---|---|---|---|---|---|---|
| R1 dip beşte bir (sıra) | EVET | +0,0143 [+0,0046; +0,0244], n 14.745, p 0,002 | +0,0149 [+0,0053; +0,0240], n 15.052, p 0,001 | YOK | 7 çürütmenin 5'inde alt uç > 0; tek hücre hariçte 2019-21 hariç ve 2022-23 hariç alt uç sıfırın biraz altında | SAĞLANMIYOR: net (ham fark - %0,3) -0,0057 [-0,0106; -0,0013] (ajan -0,0057 [-0,0106; -0,0012]) | GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL; DÖNEMSEL (2024-26'da yok) |
| R6 sepet | EVET | dip sepeti bileşik -%86,5 (maliyetli -%96,0); evren +%23,7; BTC +%1.505 | dip -%83,4 (maliyetli -%95,1); evren +%21,8; BTC +%1.505 | YOK | — | SAĞLANMIYOR: dip - evren haftalık -0,0041 [-0,0084; -0,0003] | KULLANILABİLİR DEĞİL |

Ajanın önerdiği karar ("GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL") denetçinin sayılarıyla aynı çıkıyor. Ek: dönemler birbirinden anlamlı farklı (2019-21 +0,0324 ile 2024-26 +0,0015 arası z 2,44 >= 1,96): CLAUDE.md 2 Aralık kuralına göre etiket "dönemsel"; etki 2019-23'te var, 2024-26'da sıfır.

## 2. R1 AYRINTI

Hücreler (sıra ort. [%95], n): denetçi / ajan
- 2019-21: +0,0324 [+0,0091; +0,0515] n 2.787 / +0,0325 [+0,0097; +0,0532] n 2.917
- 2022-23: +0,0247 [+0,0094; +0,0391] n 4.462 / +0,0255 [+0,0106; +0,0396] n 4.540
- 2024-26: +0,0015 [-0,0119; +0,0140] n 7.496 / +0,0018 [-0,0121; +0,0145] n 7.595
- Anlamlı ters hücre: yok (iki tarafta).

Medyan sıra +0,0246; en büyük 10 satırın payı %2,4 (ajan %2,2); onlar çıkınca +0,0140 (işaret aynı).
Ham 7 günlük getiri: olay ort. -%0,28, ortanca -%1,52, artı payı %44,6; eş ort. -%0,01; fark -0,0027 [-0,0076; +0,0017] (ajan -0,0027 [-0,0076; +0,0020]); fark ortancası -0,0130. Ham farkta toplam eksi; en büyük 10 satır çıkınca -0,0045.
Listeden çıkan satır: 55, ortalama getiri -%29,1 (ajan 57, -%29,9). Oynaklık şartı düşen satır 42.

Olay listesi (getiri okunmadan): denetçi 14.768 dip satırı (geçerli girişli 14.745), ajan 15.078; ortak 14.739. Ajanın fazla 339 satırının 313'ü denetçide evrende ama beşte bir sınırının hemen dışında (sınır okuması farkı: HATA 2), 18'i WNXM (HATA 3), 8'i denetçinin evreninde yok. Denetçinin fazla 29 satırı USTC (HATA 4). Beşte bir sınırı ajanın okumasıyla (sıra <= tavan(0,2 n)) kurulunca: 15.068 satır, +0,0150 [+0,0055; +0,0248], net -0,0057 [-0,0106; -0,0011]. USTC çıkarılınca +0,0146 [+0,0048; +0,0246].
Ortak 14.716 satırda: giriş günü %100 aynı, giriş fiyatı %100 aynı, 7 günlük getiri %100 aynı (fark < 1e-6), sıra korelasyonu 0,999, mutlak sıra farkı ortancası 0; eş sayısı %56 satırda aynı (sınır farkı eş havuzunu değiştiriyor).

## 3. GELECEĞE BAKMA

- Kesme testi: 2024-06-01 sonrası bütün fiyatlar rastgele 0,3-3 katla, hacim 7 katla bozuldu; 2024-05-24'e kadarki 43.539 evren satırında satır kümesi, dip etiketi, oynaklık üçte biri ve 8.593 sıranın hepsi aynı.
- 25 satır (tohum 20261208; ajanın listesiyle ortak satırlardan) ham zipten: sinyal (t ve t-20 kapanışı, yalnız t'ye kadarki veri) 25 / 25 aynı; giriş = t+1 açılışı 25 / 25; giriş barı geçerli 25 / 25. Ajanın giriş günü ve giriş fiyatı ortak satırların %100'ünde denetçininkiyle aynı (karşılaştırma adımı).
- Sinyal t günü kapanışıyla (UTC 23:59:59), giriş t+1 00:00 UTC açılışı. Bulgu: yok.

## 4. PLASEBO (denetçi, 50 tekrar; gerçek sonuçtan önce koşuldu)

| | alt uç > 0 payı | yanlılık | temiz | ajan (200 tekrar) |
|---|---|---|---|---|
| PL1 (aynı gün, aynı oynaklık üçte biri, dip beşte birde OLMAYAN rastgele coin) | 0 / 50 | -0,0005 | EVET | %2; -0,0006 |
| PL-KARIŞIK (sinyal gün içinde karıştırılır) | 1 / 50 | -0,0001 | EVET | %2; -0,0001 |

Gömülü etki (olaysız rastgele %20 kümesi, 10 tekrar): kayma yokken sıra -0,0009, yanlış alarm 0 / 10; M2r'ye +0,15 eklenince sıra +0,094, 10 / 10 yakalandı; +0,30 ile +0,179, 10 / 10.

## 5. ÇÜRÜTME (sıra ort. [%95]; R1)

| | Sıra | Net ham fark (maliyetli) |
|---|---|---|
| Tam | +0,0143 [+0,0046; +0,0244] | -0,0057 [-0,0106; -0,0013] |
| En büyük 10 satır hariç | +0,0140 [+0,0044; +0,0239] | -0,0075 [-0,0123; -0,0030] |
| En kalabalık ay (2024-12) hariç | +0,0134 [+0,0036; +0,0233] | -0,0060 [-0,0110; -0,0012] |
| Hacim >= 5 M$ (olay ve eş) | +0,0151 [+0,0026; +0,0279], n 6.736 | -0,0076 [-0,0145; -0,0017] |
| 2019-21 hariç | +0,0101 [-0,0006; +0,0202] | — |
| 2022-23 hariç | +0,0099 [-0,0019; +0,0215] | — |
| 2024-26 hariç | +0,0276 [+0,0145; +0,0397] | — |
| Listeden çıkan satırlar -%100 (olay ve eş) | +0,0138 [+0,0040; +0,0237] | -0,0081 [-0,0133; -0,0033] |

Sıra etkisi büyük kazanan, tek ay ve hacim çürütmesinde ayakta; tek hücre çıkarılınca (2019-21 ya da 2022-23) alt uç sıfırın biraz altına iniyor: etki 2024-26 dışındaki iki dönemden geliyor. Kullanılabilirlik hiçbir çürütmede sağlanmıyor (net hep eksi, üst uç < 0).

## 6. R6 SEPET (haftalık, eş ağırlıklı, 7 gün tutulur; 404 hafta)

| | Ort. | Ortanca | Artı hafta | En kötü hafta | En derin düşüş | Bileşik | Bileşik (haftada %0,3) |
|---|---|---|---|---|---|---|---|
| Dip beşte bir (denetçi) | +%0,32 | -%0,45 | %48,5 | -%47,0 | -%98,8 | -%86,5 | -%96,0 |
| Dip beşte bir (ajanın sınır okumasıyla) | +%0,37 | -%0,20 | %48,8 | -%45,9 | -%98,8 | -%82,9 | -%95,0 |
| Dip beşte bir (ajan) | +%0,36 | -%0,20 | %49,3 | -%45,9 | -%98,8 | -%83,4 | -%95,1 |
| Evren (denetçi / ajan) | +%0,73 / +%0,73 | +%0,54 / +%0,56 | %53,5 / %53,5 | -%43,7 / -%43,7 | -%95,6 / -%95,6 | +%23,7 / +%21,8 | -%63,6 / -%64,1 |
| BTC (denetçi / ajan) | +%1,06 / +%1,06 | — | %50,5 / %50,5 | -%36,6 / -%36,6 | -%76,6 / -%76,6 | +%1.505 / +%1.505 | +%379 / — |

Yıl yıl dip sepeti bileşik (denetçi; ajanın sınırıyla / ajan): 2019 +%7,8 (+%26,6 / +%26,6), 2020 +%26,2 (+%30,0 / +%28,2), 2021 +%541,8 (+%548,9 / +%552,2), 2022 -%79,8 (-%80,0 / -%80,1), 2023 +%87,9 (+%92,9 / +%89,5), 2024 -%12,5 (-%11,7 / -%11,5), 2025 -%78,0 (-%78,0 / -%77,9), 2026 -%78,7 (-%78,6 / -%78,7). Evren sepetiyle (denetçi): dip sepeti 6 yılda altında (2020 +%26 / +%163, 2021 +%542 / +%763, 2023 +%88 / +%114, 2024 -%12 / +%20, 2025 -%78 / -%74, 2026 -%79 / -%59), 2 yılda üstünde (2019 +%8 / +%2, 2022 -%79,8 / -%81,0). Ajanın haftalık dip serisiyle korelasyon 0,9986 (sınır aynı alınınca 0,9999; en büyük haftalık fark 0,018). 2019 farkı beşte bir sınırından (evren küçükken bir coin fark ediyor).

Olasılık (30 gün; bilgi): ikiye katlama dip %4,26 / dip olmayan %4,30 (ajan %4,24 / eş %4,60); yarıya inme %4,86 / %3,74 (ajan %4,88 / %4,24). Denetçinin eşi bütün dip olmayan satırlar, ajanınki aynı oynaklık üçte biri (HATA 7).

## 7. SINIRLAR

- Kalibrasyon tam yeniden üretilmedi: denetçi +0,03 / +0,06 sıra üstünlüğünü ayrıca gömmedi, M2r kaydırmasıyla (+0,15 / +0,30) 10 tekrar koştu; ajan 200 tekrarda yanlış alarm %3, yakalama %100 bildiriyor (okunan, sınanmayan).
- PL1 50 tekrar, her tekrarda 1.000 bootstrap (ajan 200 tekrar).
- Satır = coin-hafta (tekilleştirme yok, ön kayıt gereği): bitişik haftalarda aynı coin tekrar edebilir; ay kümeli aralık bunu kısmen karşılar.
- Ham getiri spot USDT; işlem ücreti dışında kayma ve fon / likidite maliyeti yok.
- Listeden çıkanlar panelde var (55 satır); listeden çıkış -%100 sayılınca karar değişmiyor.

## KONTROL LİSTESİ

| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eş = aynı gün, aynı 60 günlük oynaklık üçte biri, dip beşte birde olmayan likit coin, en az 5 (değilse oynaklık şartı düşer: 42 satır); PL1 olaysız havuzdan; PL-KARIŞIK |
| K2 geleceğe bakma | EVET | kesme testi 43.539 satır / 8.593 sıra aynı; 25 / 25 sinyal yalnız t'ye kadar; giriş t+1 açılışı |
| K3 geçerli bar | EVET | hacim 0 ya da H <= L bar sinyal ve oynaklık serisinde boş; geçersiz giriş barlı 23 satır atıldı; hacim ortancasında barsız gün 0 |
| K4 tekilleştirme | UYGULANMAZ | ön kayıt: satır = coin-hafta, tekilleştirme yok; ortalama yanında medyan yazıldı |
| K5 giriş fiyatı | EVET | t+1 açılışı; ortak 14.716 satırda ajanla %100 aynı |
| K6 veri birimi | EVET | tek kip (USDT spot ham fiyat); 2025 sonrası mikro saniye zaman damgası milisaniyeye çevrildi; günlük hacim = USDT (quote) hacmi |
| K7 hayatta kalma | EVET | listeden çıkanlar dahil; çıkış -%100 çürütmesi koşuldu |
| K8 örneklem / dönem | EVET | üç hücre ayrı, her biri n >= 2.787; dönemsel fark z 2,44 yazıldı |
| K9 ön kayıt | EVET | ek ön kayıt commit 01:51:12 < ajan çıktısı 01:57:23; denetçi tanım üretmedi, belirsiz noktalar HATA'da |
| K10 ayrıştırma | EVET | 25 satır ham zipten elle doğrulandı |
| K11 yeniden üretim | EVET | R1, üç hücre, kullanılabilirlik, R6 bağımsız kodla |
| K12 ifade | EVET | sayı ile yorum ayrı; "iz" denmedi |
| K13 süreç | EVET | defter dosyalarına dokunulmadı; commit yok; e-posta / anahtar yazılmadı; çakışma kapısı (d4b_ öneki) |
| K14 boyut | UYGULANMAZ | öneri işi değil |

## HATA

1. (Denetçi, bağımsızlık) Ham klasörü incelerken `olay_R1.csv`'nin başlığı ve İLK satırı (ADA 2019-03-04: r, es_ort, fark, sira dahil) ile `olay_R1_tablo.csv`'nin ilk iki satırı (sig20, oyn_ucte) hesaplamadan önce ekrana geldi; kontrol kapısı çıktısında ajanın K1 kanıt metninin başı göründü (sayı yok). Tek satır birincil istatistiği taşımıyor; tanım ve eşik bunlardan sonra değiştirilmedi, ama tam körlük yok. Önceki denetçinin `IZ_ARA_T4_DENETIM.md` raporu (K3 sonuçları dahil) veri tuzakları için okundu (yasak listesinde değil).
2. (İş tanımı belirsizliği; ayrışan sayı) Beşte bir sınırı: denetçi yüzdelik sıra <= 0,20 (14.768 dip satırı), ajan sıra <= tavan(0,2 n) / qcut ile uyumlu (15.078). Bu yüzden n 14.745 / 15.052, sıra +0,0143 / +0,0149, R6 bileşik -%86,5 / -%83,4, 2019 sepeti +%7,8 / +%26,6. Ajanın okumasıyla denetçi +0,0150 ve -%82,9 buluyor. Karar değişmiyor.
3. (Ajan, veri) WNXM (wrapped NXM, sarılı coin) ajanın evreninde: 18 dip satırı. İş tanımı sarılı coinleri dışlıyor. Etki çok küçük.
4. (Belirsizlik) USTC (eski UST, 2022'de çapası kopmuş sabit coin) denetçide evrende (29 dip satırı), ajanda yok. Çıkarılınca +0,0146: karar değişmiyor.
5. (Bilgi) Sabit coin oynaklık kuralı (< %0,3): denetçinin ad listesinden sonra ek parite yakalamadı; ad listesi olmadan USDC, TUSD, BUSD, FDUSD, PAX, USDP, XUSD, USD1, BFUSD, USDE, U, RLUSD, EUR, UST, EURI, GBP, AEUR yakalanıyor.
6. (Ayrışan sayı; R4 bilgi satırı) Hacim >= 5 M$: denetçi +0,0151 [+0,0026; +0,0279] n 6.736 (olay VE eşler >= 5 M$), ajan +0,0092 [-0,0043; +0,0213] n 6.856. Fark eş havuzu tanımından (ajanın kodu okunmadı; çıkarım). İki tarafta net ham fark eksi.
7. (Ayrışan sayı; bilgi) Olasılık (30 gün) eş payı: denetçi %4,30 / %3,74, ajan %4,60 / %4,24 (eş tanımı farkı: denetçi bütün dip olmayan satırlar, ajan aynı oynaklık üçte biri).
8. (Ayrışan sayı) Listeden çıkan satır 55 / 57; ortalama getiri -%29,1 / -%29,9. Oynaklık şartı düşen satır 42 / 68. Ortak satırların %44'ünde eş sayısı farklı (sınır farkı).
9. (Ajan, ifade; K12) Ajanın json'unda R1 "fark_ort" alanı sıra ortalamasını (+0,0149) taşıyor, ham getiri farkı (-0,0027) "ham.fark_ort"ta. İş tanımı şablonunda FARK ham getiri farkıdır; okuyan karıştırabilir. Ham farkta "ilk10_pay" -0,646: toplam eksiyken pay yorumlanamaz.
10. (Denetçi, kod; sonuç okunmadan düzeltildi) İlk sürümde olay tablosu satır satır kuruluyordu (yavaş); vektörel yazıldı. Gömülü etki testi 20 yerine 10 tekrar (süre). Kesme testi bozma ifadesi sadeleştirildi.
11. (Denetçi, kapsam) +0,03 / +0,06 sıra üstünlüğü kalibrasyonu ayrıca koşulmadı (SINIRLAR).
12. (Yorum) Sıra etkisi 2024-26'da sıfır (+0,0015 [-0,0119; +0,0140]) ve dönemler arası fark anlamlı (z 2,44): etki varsa son dönemde kaybolmuş; "dönemsel" etiketi ajanın json'unda yok.
