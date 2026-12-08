# İZ ARAMA DEVRİ 1 — T3 BAĞIMSIZ DENETİM (takvim ve davranış; 7 Aralık 2026)

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md`, bölüm 4 "Denetçi". Kod: `arastirma_cikti/iz_ara/iz_ara_t3_denetim.py` (önek `dt3_`, çakışma kapısı; komutlar `hazirla`, `kos`, `dogrula`, `karsilastir`; kollar ortam değişkeniyle: `DT3_SICRAMA=1`, `DT3_NPL=200`, `DT3_P1PL=E`). Makine çıktısı: `iz_ara_t3_denetim.json`. Ara dosyalar `IA_SCR/t3_denetim/` (repoda yok).

Bağımsızlık: ölçüm ajanının raporu (`IZ_ARA_T3_RAPOR.md`), kodu (`iz_ara_t3.py`), kontrol dosyası ve ortak cetvel modülü (`iz_ara_cetvel.py`) OKUNMADI, çağrılmadı. Takvim, geçerli bar, AO / AC, OYN / MOM / LİK kovaları, eş havuzu, iniş sırası (LİK sonra MOM), ay kümeli bootstrap (2.000), plasebolar ve olay listeleri ham veriden (fiyat_2013.pkl, sec_bildirim.parquet, ham SEC JSON, V_AVR.pkl) yeniden yazıldı. Ajanın olay dosyalarından yalnız (sembol, t) ve adım 1 için giriş günü / giriş fiyatı okundu; getiri sütunları ve `iz_ara_t3_sonuc.json` en son, karşılaştırma adımında açıldı.

Birim: fark puan (yüzde puanı); aralık ay kümeli %95; "ayıklı kol" = denetçinin duyarlılık kolu (pencerede tek gün kapanış oranı > 3 ya da < 1/3 olan getiri, olay ve eş için atılır; iş tanımında yazılı değil, ajanın cetvel 1.1 "sıçrama düzeltmesi"nin karşılığı olarak ayrı kol).

## SONUÇ (hipotez başına hüküm)

| | yeniden üretildi mi (denetçi / ajan) | geleceğe bakma | çürütmede ayakta mı | ajan önerisi | DENETÇİ KARARI |
|---|---|---|---|---|---|
| P1 bilanço haftası primi | EVET: +0,179 [+0,085; +0,279] (ayıklı +0,183 [+0,096; +0,275]) / +0,186 [+0,098; +0,274]; n 93.152 / 93.109 | YOK (25 / 25) | ilk 10, en kalabalık ay, her hücre hariç AYAKTA; B evreninde DÜŞÜYOR (+0,067 [-0,034; +0,172]) | ÖLÇÜLEMEDİ (PL1 kusurlu, pay 0,32) | ADAY (zayıf); PL1 temiz (0,005 - 0,08); büyüklük anlamlı etkinin altında |
| P2 vergi satışı dönüşü | ham kolda HAYIR (+7,79 / +1,09; 4 veri hatası olay), ayıklı kolda EVET: Aralık +1,12 [-1,34; +4,17] / +1,09 [-1,32; +4,03]; takvim farkı +1,95 [-0,86; +5,49] / +1,84 [-1,13; +5,72] | YOK (25 / 25) | sonuç zaten anlamsız; her çıkarmada sıfırı kesiyor | ÖLÇÜLEMEDİ | ÖLÇÜLEMEDİ (üst uç 5,5 puan; 13 yıl) |
| P3 yeni kote gençliği | EVET: -2,22 [-4,64; +0,16] / -2,14 [-4,35; +0,20]; n 943 / 935 | YOK (25 / 25) | hiçbir kolda beklenen yönde anlamlı değil | TUTMADI | TUTMADI (beklenen uç 4,6 < 5 puan; sınırda) |
| P4 aynı ay mevsimselliği | EVET: -0,07 [-0,39; +0,27] / +0,004 [-0,34; +0,34] puan / ay; 228 / 216 pazar-ay, korelasyon 0,97 | YOK | ilk 10 hariç -0,28 [-0,57; -0,004] (ters yönde) | ÖLÇÜLEMEDİ (PL1 0,11) | ÖLÇÜLEMEDİ (CETVEL KUSURLU, sınırda: PL1 200 tekrarda 0,105); cetvel temiz sayılsa TUTMADI |

Ajanla ayrışılan tek karar P1'dir: ajanın "PL1 kusurlu" hükmü (pay 0,32) bu denetimde üç ayrı koşuda yeniden üretilemedi (pay 0,06 / 0,005 / 0,00; yanlılık ajanınkiyle aynı büyüklükte: +0,01 .. +0,04 puan). P1'in kararı ana modelindir.

## ADIM 1 — 25 OLAY HAM KAYNAKTAN (ajanın olay dosyasından tohumlu seçim; tohum 20261207)

| | sınama | sonuç |
|---|---|---|
| P1 | D = E* - 252 gününde 8-K items 2.02 HAM SEC submissions JSON'unda var | 25 / 25 |
| | bilgi t'den önce kamuya açık (kabul saati < t, 16:00 kuralıyla) | 25 / 25 |
| | geçmiş 2.02 sayısı >= 4 | 25 / 25 (en az 6) |
| | giriş günü = t'den sonraki ilk işlem günü, giriş = Open x AdjClose / Close (ham pkl), geçerli bar | 25 / 25 |
| P2 | t = 15 Aralık'tan sonraki ilk işlem günü; olay L evreninde | 25 / 25 |
| | YTD getirisi denetçi sıralamasında alt onda birde | 23 / 25 (kalan 2 tam eşikte: sıra 0,1000 ve 0,1001; kantil kesme farkı) |
| | giriş t+1 açılışı | 25 / 25 |
| P3 | ilk bar 2013-07-01 sonrası; t = ilk bardan sonraki 100. işlem günü (takvimde ve hissenin barında) | 25 / 25 |
| | SPAC deseni değil (60 gün 9,50 - 10,50 $ + boy < %0,5) | 25 / 25 |
| | giriş t+1 açılışı | 25 / 25 |
| P4 | olay satırı yok (pazar-ay serisi) | 216 ortak pazar-ay, ay ay korelasyon 0,97 |

P1'de denetçi karar günü kuralını kabul saatinden yeniden hesapladı: 144.813 2.02 satırının hiçbirinde veri dosyasının karar_gunu ile fark yok (0).

## ADIM 2 — OLAY LİSTESİ VE BİRİNCİL İSTATİSTİK

Olay listesi (ham veriden denetçi kurdu; ölçülen olaylar):

| | ajan | denetçi | ortak | ajan fazla | denetçi fazla | ortak olaylarda fark korelasyonu |
|---|---|---|---|---|---|---|
| P1 | 93.109 | 93.152 | 93.094 | 15 | 58 | 0,995 |
| P2 (Aralık) | 2.481 | 2.496 | 2.434 | 47 | 62 | 0,999 |
| P2 İngiltere (bilgi) | 293 | 294 | 282 | 11 | 12 | 0,999 |
| P3 | 935 | 943 | 882 | 53 | 61 | 0,973 (ayıklı 0,997) |
| P3 190. gün (bilgi) | 923 | 937 | 866 | 57 | 71 | 0,892 (ayıklı 0,998) |
| P4 (pazar-ay) | 216 | 228 | 216 | 0 | 12 | 0,970 |

Ayrışma nedenleri (denetçinin okuması): P1 eksik / fazlaların çoğu 2.02 tekilleştirmesi (denetçi: aynı hissede 20 işlem gününden yakın 2.02'lerden ilki) ve tek sembol (CBIO 58 olay denetçide fazla); P2 alt onda bir eşiği (kantil kesmesi, YTD tabanı); P3 t'si 1 - 3 gün kayık (100. gün sayımı: ilk bar / ilk geçerli bar ve takvim / hisse barı); P4 denetçi ABD'de 2016-01'den, AVR'de 2018-01'den başlıyor, ajan bir ay sonra (AVR 100 / 89 ay).

Birincil istatistik (puan; ayrıntı ve hücreler json'da):

| | denetçi ham | denetçi ayıklı | ajan |
|---|---|---|---|
| P1 fark | +0,179 [+0,085; +0,279], p 0,002 | +0,183 [+0,096; +0,275] | +0,186 [+0,098; +0,274], p 0,001 |
| P1 medyan / sıra | -0,066 / +0,0027 | -0,065 / +0,0028 | -0,064 / +0,0028 |
| P1 ilk 10 payı | 0,17 | 0,09 | 0,09 |
| P1 hücreler | 2013-17 +0,30; 2018-22 +0,08 [-0,10; +0,28]; 2023-26 +0,21 | | +0,30; +0,10; +0,20 |
| P1 bilgi: gerçek bilanço E* ± 3 gün | %75,5 | | %75,3 (ölçülende %77,3) |
| P2 takvim farkı (karar) | +5,56 [-1,04; +16,14] | +1,95 [-0,86; +5,49] | +1,84 [-1,13; +5,72] |
| P2 Aralık yalnız | +7,79 [-0,09; +19,52] | +1,12 [-1,34; +4,17] | +1,09 [-1,32; +4,03] |
| P2 İngiltere (bilgi) | +1,63 [-0,30; +3,94] | aynı | +1,91 [-0,37; +4,32] |
| P3 fark | -2,22 [-4,64; +0,16], medyan -2,87 | -1,62 [-3,82; +0,63] | -2,14 [-4,35; +0,20], medyan -2,93 |
| P3 hücreler | 2013-17 -1,49; 2018-22 -3,47 [-6,82; -0,49]; 2023-26 +0,11 | | -1,91; -3,81 [-7,02; -0,81]; +1,95 |
| P3 190. gün (bilgi) | -1,77 [-4,50; +0,68] | -0,76 [-2,65; +1,28] | -0,70 [-2,70; +1,41] |
| P4 fark (puan / ay) | -0,07 [-0,39; +0,27] | -0,06 [-0,38; +0,29] | +0,004 [-0,34; +0,34] |
| P4 pazar | ABD -0,22 [-0,62; +0,18]; AVR +0,13 [-0,30; +0,55] | | ABD -0,14; AVR +0,21 |

Olasılık tablosu (250 gün, bilgi; denetçi / ajan): P1 ikiye katlama KAT 1,007 / 1,007, yarıya inme 0,973 / 0,974; P2 1,26 / 1,25 ve 1,31 / 1,32; P3 1,18 / 1,17 ve 1,22 / 1,24 (yeni kote hem yükselişte hem düşüşte uç olasılığı büyük: oynaklık). Yeniden üretildi.

## ADIM 3 — PL1 (denetçi kendi koştu)

| | denetçi 50 tekrar | denetçi 200 tekrar | ajan | hüküm |
|---|---|---|---|---|
| P1 (aynı hisse, bilanço haftası dışı 7 gün) | pay 0,06, yanlılık +0,04 puan | 0,005, +0,01 | 0,32, +0,035 | denetçide TEMİZ; ajanın kusur hükmü yeniden üretilemedi. Yalnız beklenen haftayı dışlayan yazımla da 0,00. |
| P2 (rastgele L hissesi) | 0,04 (ayıklı 0,00), ~0 | | 0,04 | temiz |
| P3 (rastgele L hissesi) | 0,12 (ayıklı 0,02) | 0,09, -0,18 puan | 0,045, -0,07 | 200 tekrarda temiz; 50 tekrar %10 eşiğini ayıramıyor |
| P4 (başka takvim ayının geçmişi) | 0,10 (ayıklı 0,08) | 0,105, +0,07 puan | 0,11, +0,17 | sınırda KUSURLU (iki taraf da %10'un hemen üstünde) |

P2 takvim plasebosu (öteki 11 ay; zorunlu) karar istatistiğinin içinde: öteki ayların ortalama farkı denetçi ayıklı -0,80 puan, ajan -0,68 puan.

## ADIM 4 — ÇÜRÜTME (denetçi ham kol; puan)

| | ilk 10 hariç | en kalabalık ay hariç | hücre hariç (2013-17 / 2018-22 / 2023-26) | B evreni (DV20 >= 5 M$) |
|---|---|---|---|---|
| P1 | +0,148 [+0,058; +0,238] | 2022-04: +0,179 [+0,081; +0,278] | +0,141 [+0,027; +0,256] / +0,242 [+0,149; +0,337] / +0,163 [+0,035; +0,286] | +0,067 [-0,034; +0,172] (ajan B +0,080 [-0,029; +0,181]) |
| P2 (takvim farkı, ayıklı) | +0,37 [-4,09; +4,63] | 2025 yılı hariç +2,20 [-0,86; +5,79] | +2,52 / +1,16 / +2,08, hepsi sıfırı kesiyor | +0,53 [-3,20; +4,51] (yaklaşık: öteki aylar yalnız olay hissesiyle süzüldü) |
| P3 | -1,18 [-3,32; +1,01] | 2021-11: -2,35 [-4,73; +0,15] | -2,49 [-5,54; +0,47] / -0,81 [-4,32; +2,71] / -2,80 [-5,25; -0,60] | -3,19 [-7,81; +1,08] (ayıklı -1,64; ajan -1,94) |
| P4 | -0,28 [-0,57; -0,004] | uygulanmaz (ay başına en çok 2 satır) | 5 pazar x dönem hücresinin her biri hariç sıfırı kesiyor | -0,19 [-0,59; +0,23] (ayıklı -0,14 [-0,53; +0,28]) |

P1: dört çıkarmanın üçünde ayakta, büyük likit hisselerde (B) ayakta değil. Etki küçük: üst uç 0,28 puan, iş tanımındaki anlamlı etki (0,5 puan) altında; medyan eksi (prim az sayıda büyük pozitif haftadan). Yani "0,5 puanlık bilanço haftası primi" yok; 0,1 - 0,3 puanlık, küçük hisselerde duran bir prim var.

## SINIRLAR

1. Evren yalnız bugün yaşayan 3.749 ABD hissesi (hayatta kalma). P3 (kaçınma) için batan yeni kotelerin yokluğu etkiyi KÜÇÜLTÜR.
2. P3 "yeni kote": panelde ilk barı 2013-07-01 sonrası olan her hisse; 25 örnekte spin-off / birleşme sonrası yeni sembol de var (KN 2014, LIVN 2015). Kilit bitişi yalnız halka arzlarda vardır: sinyal sulanıyor (iki taraf için aynı).
3. P3 olay hissesi L evreninin "en az 120 geçerli bar" şartını 100. günde sağlayamaz: iki taraf da olay hissesi için bu şartı aramadı (DV20 >= 500 bin $ ve kova tanımlı); eşler L'den. İş tanımında çelişki.
4. P1 eş havuzu: penceresinde (t+1 .. t+7) BEKLENEN bilançosu olan hisseler dışlandı; gerçek bilançosu pencerede olan ama beklenen günü hesaplanamayan hisse eş olabilir (iş tanımının yazımı).
5. P2: 13 Aralık, güç düşük (iş tanımında önceden yazılı). Anlamlı etki iş tanımında P2 için ayrıca yazılı değil; iki taraf 5 puanı kullandı.
6. Fiyat paneli 2026-08-31'de kesik; pencere bunu aşan olay ölçülmedi.

## KONTROL LİSTESİ

| kod | yanıt | kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eşler aynı gün, aynı OYN x MOM x LİK kovası, aynı giriş / çıkış günleri; 15 eş altında LİK sonra MOM düşürüldü (P1: 1.636 / 85 olay); PL1 denetçi tarafından ayrıca koşuldu |
| K2 geleceğe bakma | EVET | P1 E* = geçmiş 2.02 + 252; karar günü kabul saatinden bağımsız yeniden hesaplandı (fark 0); 25 / 25 bilgi t öncesi; P4 sinyali yalnız karar gününden önce biten aylardan; kovalar t verisiyle |
| K3 geçerli bar | EVET | Volume > 0 ve High > Low; geçersiz giriş barlı olay ve eş atıldı; takvim >= 500 sembolde geçerli bar (3.436 gün, veri raporuyla aynı) |
| K4 tekilleştirme | EVET | P1 2.02'ler 20 işlem günü içinde tekilleştirildi; P3 hisse başına 1 olay; P2 yıl başına 1 |
| K5 giriş fiyatı | EVET | giriş = t+1 açılışı x AdjClose / Close; 25 / 25 ham pkl ile birebir |
| K6 veri birimi | EVET | Adj Close tek kip; panelde tek gün > 3 kat sıçrama 2.603 (571 hisse; 2026-01-02'de 10 hisse) bulundu, ayıklı kol ayrı raporlandı; İngiltere'de getiri yerel, likidite EUR |
| K7 hayatta kalma | EVET | SINIRLAR 1 |
| K8 örneklem ve dönem | EVET | hücreler ayrı; P2 13 yıl yazılı; ilk 10 / ay / hücre / B çıkarmaları |
| K9 ön kayıt | UYGULANMAZ | denetim ön kaydı iş tanımının kendisi; denetçi tanım / eşik değiştirmedi; ayıklı kol ve 200 tekrarlı PL1 ek kol olarak ayrı yazıldı |
| K10 ayrıştırma | EVET | 25 P1 olayı ham SEC submissions JSON'undan (ana + ek dosyalar) yeniden ayrıştırıldı |
| K11 yeniden üretim | EVET | dört hipotezin bütün hücreleri bağımsız kodla; sayı sayı karşılaştırma yukarıda |
| K12 ifade | EVET | ADAY / TUTMADI / ÖLÇÜLEMEDİ yalnız iş tanımı kuralıyla; P1'in büyüklüğü ayrı cümlede |
| K13 süreç | EVET | yasak dosyalara dokunulmadı; yeni dosyalar yalnız arastirma_cikti/iz_ara/ altında; e-posta / anahtar taraması temiz; commit yok; ağ kullanılmadı |
| K14 boyut | UYGULANMAZ | öneri işi değil |

## HATA

Ölçüm ajanıyla ayrışmalar:
1. P1 PL1: ajan pay 0,32 (CETVEL KUSURLU), denetçi 0,06 (50 tekrar), 0,005 (200 tekrar), 0,00 (yalnız beklenen hafta dışı). Plasebo ortalaması iki tarafta aynı büyüklükte (+0,01 .. +0,04 puan), yani fark "pay"ın hesabında (aralık genişliği, tekrar başına bootstrap ya da pay tanımı) olmalı; ajan kodu okunmadığı için neden bilinmiyor. P1'in ADAY / ÖLÇÜLEMEDİ kararı buna bağlı: ana model ajanın PL1 kodunu ayrıca sınamalı.
2. P2 ham kol: denetçinin ham ölçümü +7,79 puan (ajan +1,09); fark 2025 Aralık olaylarında panel verisinin 2026-01-02'deki düzeltilmemiş birleşmesinden (NFE 1,14 -> 55,50; OPTT 0,30 -> 9,60; BURU, MBRX; Yahoo eylemlerinde bölünme yok). Ajan bunları cetvel 1.1 sıçrama ayıklamasıyla atmış; ayıklı kolda iki taraf aynı. Veri hatası (K6): fiyat_2013.pkl'de tek gün > 3 kat kapanış sıçraması 2.603 kez, 571 hissede; ayıklama iş tanımında yazılı değil, T0a cetvel kararı.
3. P1 ilk 10 payı: denetçi ham 0,17, ajan 0,09; ayıklı kolda 0,09 (aynı neden).
4. P3 B evreni: denetçi ham -3,19 [-7,81; +1,08], ajan -1,94 [-5,02; +1,35]; ayıklı -1,64. Karar etkilenmiyor (hepsi sıfırı kesiyor).
5. P3 190. gün bilgisi: denetçi ham -1,77, ajan -0,70; ayıklı -0,76 (sıçrama).
6. P3 olay listesi: 53 / 61 olay ayrışıyor (100. gün sayımında 1 - 3 gün kayma); P4 12 pazar-ay fazla (başlangıç ayı). Karar etkilenmiyor.
7. P3 PL1 50 tekrarda 0,12 (eşik üstü), 200 tekrarda 0,09: 50 tekrar %10 eşiğini ayırmaya yetmiyor (iş tanımındaki denetçi tekrar sayısı); P4'te iki taraf 0,105 / 0,11 ile eşiğin hemen üstünde.

İş tanımı belirsizlikleri (uygulanan yazım raporda): P3 olay hissesi için 120 bar şartı; P1 "en az 4 geçmiş bilanço"nun sayım anı (denetçi: karar gününe kadar) ve 2.02 tekilleştirmesi (denetçi 20 işlem günü); P2 2013 YTD tabanı (denetçi ilk geçerli kapanış) ve anlamlı etki; P2 İngiltere sinyali (denetçi: önceki 6 Nisan sonrası ilk gün -> t); SPAC tanımı (bütün kapanışlar: 68 hisse; ortanca kapanış: 76).

Denetçinin kendi hataları (hepsi düzeltildi, sonuçlar düzeltilmiş koddan):
8. P2 "en kalabalık yıl hariç" sözlüğünde anahtar çakışması (TypeError); ilk koşuda P2 sonucu yoktu.
9. İngiltere kolunda giriş fiyatı EUR kapanışa bölünerek kuruldu (getiri -%99); getiri yerel paraya, likidite EUR'ya ayrıldı.
10. P3 B evreni olay maskesi L evrenine bağlıydı (olay 120 bar şartını sağlamadığı için n 0); olay için DV20 >= 5 M$ ve kova tanımlı yapıldı.
11. Duyarlılık kolları aynı olay dosyalarını eziyordu; dosya öneki eklendi ve ham + ayıklı kollar yeniden koşuldu.
12. P2 B evreni çürütmesinde öteki aylar eşleri yeniden kurulmadan yalnız olay hissesiyle süzüldü (yaklaşık; json'da not).
