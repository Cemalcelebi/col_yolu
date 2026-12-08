# IZ_ARA T4C — Kriptoda rüzgâr + hacim, sağ kuyruk (90 gün ikiye katlama payı): ölçüm raporu (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK3_KRIPTO_SAG_KUYRUK_ON_KAYIT_2026-12-08.md (6b830d0, 02:20:50 UTC) + IZ_ARA_IS_TANIMI_2026-12-07.md (c68af18); uygulama ayrıntıları IZ_ARA_T4C_KONTROL.md (U1-U17; 02:27'de yazıldı, c4902a1 ile 02:30:17'de commit edildi). Kod: iz_ara_t4c.py (komutlar olay, test, plasebo, kos, dogrula). Sonuç: iz_ara_t4c_sonuc.json. Ham satırlar IA_SCR/t4c/ (olay_S1_tablo.csv getirisiz, olay_S1.csv getirili).

Sıra (gerçekleşen, UTC): kontrol kapısı -> olay tablosu 02:31:01 (getirisiz) -> test 02:32:07 (GEÇTİ; HATA 1 düzeltmesinden sonraki ikinci koşu) -> plasebo + kalibrasyon 02:36:50 -> kos BİR KEZ 02:37:01 -> dogrula 02:37:19. Yeni indirme yok; T4 paneli ve üyelik dosyası yalnız okundu.

## OLAY TABLOSU (getiri okunmadan)

| | sayı |
|---|---|
| Rüzgâr başlangıcı (kategori x gün; sabit süzgeci ve eşleme düzeltmesiyle yeniden kuruldu) | 411 (90 günlük pencereye sığan 396; 2019-21 134, 2022-23 103, 2024-26 174) |
| K2 ham coin-gün (başlangıçta likit üye VE hacim oranı >= 1,5; t <= son gün - 90) | 1.640 |
| 90 gün tekilleştirmeden sonra | 1.061 |
| Giriş barı geçersiz | 0 |
| Ölçü dışı (5'ten az eş) | 8 |
| ÖLÇÜLEBİLİR (S1 n) | 1.053 (324 coin); hücreler 2019-21 274, 2022-23 290, 2024-26 489 |
| Yıl yıl | 2019 5, 2020 74, 2021 195, 2022 122, 2023 168, 2024 275, 2025 109, 2026 105 |
| Ortanca eş sayısı | 72 |
| Pencere içinde listeden çıkan (son kapanışla biten) | 5 |
| Bilgi: K1 (hacim şartsız, 90 gün tekil) | 1.925 tekil (ölçülebilir 1.902) |

Çıkarılan coinler (U2, 60 günlük oynaklık < %0,3, o günden itibaren kalıcı): PAX (2019-02-10'dan), USDSB (2019-08-28), KGST (2026-02-02), U (2026-02-22); evreni fiilen etkileyen PAX ve U (USDSB ve KGST evren şartını zaten sağlamıyordu).
Eşleme düzeltmesi (U3, üyelikten çıkarılan): BTG (smart-contract-platform, infrastructure, binance-alpha-spotlight), MOB (meme-token, dog-themed-coins), VANRY (infrastructure, artificial-intelligence), IRIS (artificial-intelligence). Karar kategorisi sayısı 39 (değişmedi).

## SENTETİK TEST (GEÇTİ)

- Kesme ve bozma testi (t sonrası veri silinince / x0,3-3 bozulunca t ve öncesi için evren, sabit süzgeci, oynaklık üçte biri, rüzgâr başlangıcı, W, hacim oranı, tekil olay kümesi aynı): sentetik 0 / 0 fark, gerçek panel 0 / 0 fark.
- Sentetik sabit coin evrene girmedi (süzgeç çalışıyor). Tekilleştirme: aynı coinde en kısa olay aralığı 90 gün.
- Boş sentetik veride (tohum 1, n 404) D2X +2,07 puan [-2,61; +6,12]: sıfırı kesiyor. Ek tohumlar 2-7: +2,1 / -0,2 / +2,9 / +2,6 / +7,1 [+2,6; +11,4] / -2,0 (6'da 1 anlamlı). 12 tohum ortalaması +1,6 puan (HATA 1 ve SINIRLAR).
- Gömülü etki (olay coinlerinin t+2..t+61 log fiyatına günde +0,012; olay ve havuz eski tespitten): D2X +38,8 puan [+34,5; +42,7]: yakalandı; ilk olay gününe kadar olay kümesi değişmedi.
- Eş payı kaba kuvvetle 40 olayda fark 0. Elle zip (K10): AR 2026-05-09 açılış 2,75, STX 2021-04-06 2,5483, ALGO 2025-10-14 0,2131: ham zip ile panel aynı.

## PLASEBO VE KALİBRASYON (gerçek sonuçtan ÖNCE)

| | sonuç | eşik | durum |
|---|---|---|---|
| PL1 (her olay yerine aynı gün, aynı oynaklık üçte birinden rüzgârda olmayan rastgele coin; 200) | alt uç > 0 payı %4,0; yanlılık +0,07 puan (sd 0,92) | <= %10; <= 1 puan | TEMİZ |
| PL2 (üyelik karıştırma; rüzgâr + hacim + 90 gün tekil aynen; 200) | ortalama D2X +0,47 puan (sd 1,17); ortalama n 747; alt uç > 0 payı %4,5; D05 ortalaması +2,32 puan | — | 200 tekrarın 0'ı gerçek D2X'e ulaştı |
| PL3 bilgi (rüzgârsız coin-günlerde yalnız hacim oranı >= 1,5; 90 gün tekil) | n 5.456; D2X +0,57 [-0,11; +1,25] (olay %15,5 / eş %14,9); D05 +2,41 [+1,64; +3,21]; ham 90g fark -6,8 [-23,0; +2,6] | — | bilgi |
| Kalibrasyon (PL1 yapısı, 500 boş çekiliş) | yanlış ADAY benzeri (alt uç > 0 ve ters hücre yok) %2,0; gömülü +5 puanı yakalama %98,6 (gerçekleşen kayma +4,96) | yanlış alarm <= %5 | GEÇTİ |

## BULGU TABLOSU (S1; giriş t+1 açılışı, ufuk 90 gün; eş = aynı gün, aynı oynaklık üçte biri, rüzgârda olmayan likit coin; ay kümeli bootstrap 2.000)

| Ölçü | Değer |
|---|---|
| Olay sayısı | 1.053 (tekil 1.061; 8 ölçü dışı) |
| D2X (pencerede en yüksek kapanış >= 2 x giriş; olay - eş) | +4,73 puan [+2,29; +7,21], p 0,0005 (bootstrap tabanı); olay %21,65, eş %16,92; olay başına medyan -0,038 |
| D05 (en düşük kapanış <= 0,5 x giriş) | +0,79 puan [-1,77; +3,53], p 0,55; olay %26,40, eş %25,61 |
| D2X, 90. gün kapanışına göre | +2,22 puan [+0,37; +4,23], p 0,022 (olay %10,73, eş %8,51) |
| D05, 90. gün kapanışına göre | +1,07 puan [-1,11; +3,34], p 0,36 (olay %18,99, eş %17,92) |
| Hücre 2019-21 (n 274) | D2X +5,74 [-0,02; +10,41]; olay %42,3 / eş %36,6; D05 +0,37 |
| Hücre 2022-23 (n 290) | D2X +4,57 [+0,24; +9,85]; olay %15,5 / eş %10,9; D05 +1,99 |
| Hücre 2024-26 (n 489) | D2X +4,26 [+0,38; +7,66]; olay %13,7 / eş %9,4; D05 +0,31 |
| Ham 90 günlük getiri | olay ortalaması +%19,60, ortancası -%19,19; eş ortalaması +%17,16; fark +2,43 puan [-8,34; +11,99], p 0,63; fark medyanı -6,93 puan; en büyük 10 olay farkın %333'ü, onlar çıkınca ortalama fark -5,72 puan |
| Gerçek - PL2 (D2X) | +4,26 puan [+0,95; +7,62] |
| PL1 | pay %4,0; yanlılık +0,07 puan (temiz) |
| En kalabalık rüzgâr başlangıcı (layer-1, 2024-11-24, 34 olay) hariç | D2X +4,75 [+2,07; +7,19] (n 1.019) |
| En kalabalık ay (2024-11, 107 olay) hariç (bilgi) | D2X +4,75 [+1,97; +7,31] |

| Karar şartı | Durum | Sayı |
|---|---|---|
| (a) D2X alt uç > 0 | EVET | +2,29 |
| (b) D05 üst uç <= +2 puan | HAYIR | +3,53 |
| (c) gerçek - PL2 alt uç > 0 | EVET | +0,95 |
| (d) PL1 temiz | EVET | %4,0; +0,07 puan |
| (e) anlamlı ters hücre yok | EVET | üç hücrenin üçü artı; en düşük alt uç -0,02 (2019-21) |
| (f) en kalabalık başlangıç hariç işaret aynı | EVET | +4,75 |
| (g) kullanılabilirlik | HAYIR | ham fark alt uç -8,34 (< 0); slot +%18,9 < rastgele %90 yüzdeliği +%237,2 |

ÖNERİLEN KARAR: ADAY DEĞİL (b ve g kalmadı). Sayı: rüzgâr + hacim coinlerinde 90 gün içinde ikiye katlama payı eşlerden 4,7 puan yüksek ve bu fark karıştırılmış kategorilerde çıkmıyor (PL2 +0,5). Yarıya inme payının eşten büyük olmadığı ön kayıtlı kesinlikle gösterilemedi (D05 üst uç +3,5 > +2) ve ham getiri / portföy düzeyinde kullanılabilir bir üstünlük yok. Ek ön kayıttaki etiketlerden hiçbirine birebir uymuyor: TUTMADI değil (D2X aralığı sıfırı kesmiyor), 'OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL' de değil ((b) kaldı). Çoklu sınama için p: 0,0005 (22. birincil test; BH ana modelde). Ön kayıt gereği bilgi tablosundan seçilmiş sayının yeniden sınanmasıdır: sonuç ne olursa en fazla EMARE / ADAY olabilirdi.

## SLOT PORTFÖYÜ (10 yuva, 90 gün, gidiş-dönüş %0,3; giriş sırasıyla)

| | sonuç |
|---|---|
| S1 olayları | +%18,9 bileşik (2019-06-25 .. 2026-11-26); 1.053 olaydan 220'si işlendi (yuva doluyken gelen 833 olay atlandı) |
| 200 rastgele eş portföyü (her olay yerine aynı gün eş havuzundan rastgele coin) | %10 yüzdelik -%74,5; ortanca -%27,5; %90 yüzdelik +%237,2; rastgelelerin %32,5'i gerçeğe eşit ya da üstünde |
| Şart (gerçek > %90 yüzdelik) | HAYIR |
| -%25 takip stopu kolu (bilgi) | +%87,8 (394 işlem) |
| Aynı dönemde BTC al-tut (bilgi) | +%447,9 |
| Aynı dönemde evrenin eş ağırlıklı günlük sepeti (bilgi; maliyetsiz) | -%37,9 |

## BİLGİ (karar yok)

- K1 (hacim şartsız, 90 gün tekil; n 1.902): D2X +2,55 [+0,85; +4,23] (olay %18,8 / eş %16,2); D05 -0,73 [-2,78; +1,28]; ham fark +1,79 [-4,42; +7,68].
- Ufuk 30 gün (S1 olay kuralı, n 1.095): D2X +3,28 [+1,80; +4,84] (olay %9,5 / eş %6,2); D05 +0,62 [-0,24; +1,61]; ham fark +4,37 [+1,18; +7,62] (olay ortalaması +%10,3, eş +%5,9; olay ortancası -%6,8).
- Ufuk 180 gün (n 1.022): D2X +4,57 [+2,19; +7,06] (olay %28,9 / eş %24,3); D05 +0,47 [-2,58; +4,00] (olay %52,6 / eş %52,2); ham fark +11,3 [-0,4; +29,3] (olay ortancası -%32,8).
- BTC 200 günlük ortalamasının üstünde (n 752): D2X +6,30 [+2,93; +9,65] (olay %25,7 / eş %19,4); altında-eşit (n 300): +0,86 [-2,70; +4,83] (%11,7 / %10,8).
- Yıl yıl D2X (n; olay / eş payı): 2019 +9,3 (5; %40 / %31), 2020 +5,8 (74; %52,7 / %46,9), 2021 +5,6 (195; %38,5 / %32,8), 2022 -0,2 (122; %2,5 / %2,7), 2023 +8,0 (168; %25,0 / %17,0), 2024 +3,9 (275; %15,3 / %11,4), 2025 +10,2 (109; %14,7 / %4,5), 2026 -0,9 (105; %8,6 / %9,5).
- Yorum (sayıdan ayrı): ikiye katlama farkı olay başına küçük bir payda yoğun (olay başına medyan farkı eksi); ham ortalama farkı birkaç büyük kazanana bağlı ve ortancada olaylar eşlerinden geride. Fark BTC'nin yükseliş rejiminde toplanıyor.

## DOĞRULAMA (K11)

dogrula komutu: D2X ve üç hücre olay satır dosyasından bağımsız döngüyle yeniden üretildi (fark < 1e-15); 20 rastgele olayın kendi ikiye katlaması ve eş payı panelden pandas ile ayrı kod yoluyla (evren, sabit süzgeci, rüzgâr, eş havuzu yeniden kurularak) yeniden kuruldu: en büyük sapma 1,1e-16.

## SINIRLAR

- Kategori üyeliği BUGÜNKÜ CoinGecko üyeliğidir ve karar kategorilerinin seçimi bugünkü piyasa değerine göredir (T4 ile aynı; geleceğe bakma niteliğinde seçim, iş tanımında kabul edilmiş). Ölmüş coinlerin bir kısmı eşlenemedi (kategori dışı kalır).
- Bu hipotez T4'ün plasebosuz bilgi tablosundan seçilmiş bir sayının yeniden sınanmasıdır (aynı veri, aynı dönem; tekilleştirme ve süzgeç farkıyla). Bağımsız yeni veri değildir; ileri test gerekir.
- Sentetik boş veride D2X 12 tohum ortalamasında +1,6 puan (bir tohumda anlamlı): sentetik tasarımın kalıntı yanlılığı mı, ölçünün mü ayrılamadı; gerçek panelde PL1 (yanlılık +0,07 puan) ve PL2 (+0,47 puan) bu büyüklükte bir cetvel yanlılığı göstermiyor.
- Slot portföyünde olayların %79'u yuva dolu olduğu için atlandı; sonuç sıraya ve aynı gün kümelenmesine çok bağlı (rastgele portföylerin %10-%90 aralığı -%74 .. +%237).
- Listeden çıkan coinde pencere son kapanışla bitiyor (5 olay); -%100 sayma çürütmesi denetçidedir. Evren eş ağırlıklı sepeti listeden çıkışın son kaybını görmez.
- Veri yalnız Binance spot USDT; hacim parite hacmi.

## KONTROL LİSTESİ

IZ_ARA_T4C_KONTROL.md: 13 EVET, 1 UYGULANMAZ (K14); olay, plasebo ve kos komutları ik_kontrol_kapisi'ni çağırdı ve geçti. Kos ayrıca plasebo.json ve 'test geçti' olmadan durur, kos_bitti.json varsa durur. Sızıntı taraması: kodda e-posta / anahtar yok; ağ kullanılmadı. git status: yalnız arastirma_cikti/iz_ara/ altında yeni dosyalar (iz_ara_t4c.py, iz_ara_t4c_sonuc.json, IZ_ARA_T4C_RAPOR.md; kontrol dosyası ana modelce commit edildi); defter dosyalarına dokunulmadı.

## HATA

1. (Ajan, sentetik test tasarımı; düzeltildi, gerçek ölçümden önce) İlk test koşusunda (T4'ün sentetik panelinden uyarlanan) 'boş' sentetik veri boş değildi: kategori şokları tekrarlandığı için kategori üyeliği gelecekteki sıçramaları taşıyordu, eşlerin çoğu kategorisiz coinlerdi; D2X +3,88 [+0,19; +7,85] çıktı. Üstelik test 'GEÇTİ' dedi, çünkü boş testin sıfırı kesmesi geçme şartında yoktu (test şartı eksikliği). Düzeltme: her coinin toplam sıçrama sayısı tek başına sıçramalarla eşitlendi, boş testin sıfırı kesmesi geçme şartına eklendi, 6 ek tohum bilgi olarak koşuldu. Kalan +1,6 puanlık ortalama SINIRLAR'da.
2. (Ajan, ölü kod; koşudan önce temizlendi) olay komutunda işlevsiz bir döngü ve test komutunda kullanılmayan bir değişken vardı; sonuçları etkilemedi.
3. (Ajan, gösterim) kos çıktısındaki oneri_karar metni yalnız (b)-(f) şartlarını sayıyordu: 'ADAY DEĞİL (kalan şart: b)'; (g) da kalmıştı (json'daki sart sözlüğünde HAYIR). kos sonrası yalnız metin düzeltildi: 'ADAY DEĞİL (kalan şart: b, g)'; kos metni oneri_karar_kos alanında duruyor; sayılar değişmedi. Kod düzeltildi (çalışma zamanı yeniden başlatılmalı: Colab'da kullanılırsa).
4. (Ek ön kayıt boşluğu) Karar etiketleri (a) geçip (b)-(f)'den biri kalan durumu tanımlamıyor; ajan 'ADAY DEĞİL (kalan şart: ...)' yazdı. Etiket ana modelin kararıdır.
5. (Uygulama seçimleri; ön kayıtta açık değildi, U listesinde ölçümden önce sabitlendi) 90 gün tekilleştirmesi hacim şartı uygulandıktan sonra K2 olayları arasında yapıldı (T4'te 15 gün tekil sonra hacim süzgeciydi); sabit süzgeci nedensel ve kalıcı (T4B ile aynı); PL1 çekilişi eş havuzundan, aynı gün x üçte bir içinde yerine koymadan; slot maliyeti yuva değerine (1 + r - 0,003) olarak; (f) için olay, o gün başlayan ve üyesi olduğu her başlangıca bağlandı.
6. (Ajan, test zamanlaması) test komutu iki kez koştu (ilki 02:31 civarı, HATA 1 düzeltmesinden önce); test getiriyi yalnız sentetik veride okur, gerçek panelde yalnız olay / evren karşılaştırır; gerçek S1 sonucu kos'tan önce okunmadı.
