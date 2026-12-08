# İZ ARAMA DEVRİ 1 — T1 (ŞİRKET EYLEMLERİ) BAĞIMSIZ DENETİM (7 Aralık 2026)

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md` bölüm 4, Denetçi maddesi (beş adım). Kod: `arastirma_cikti/iz_ara/iz_ara_t1_denetim.py` (önek `dn_`, çakışma kapısı; komutlar `panel`, `olay`, `dogrula`, `test`, `kos`, `karsilastir`, `ozet`). Sonuç: `iz_ara_t1_denetim.json`. Ara dosyalar `IA_SCR/t1_denetim/` altında.

Bağımsızlık: ölçüm ajanının raporu (`IZ_ARA_T1_RAPOR.md`), kodu (`iz_ara_t1.py`) ve ortak cetvel modülü (`iz_ara_cetvel.py`) okunmadı, çağrılmadı. Cetvel iş tanımının metninden yeniden yazıldı. T0a'nın kalibrasyonla eklediği x3 sıçrama kuralı (cetvel 1.1) `IZ_ARA_CETVEL_RAPOR.md` metninden okunup ayrıca yazıldı (iş tanımı "T1-T3 kalibre edilmiş sürümü kullanır" diyor). Ölçüm ajanının olay dosyasından yeniden hesaplamada yalnız `sembol` ve `t` kullanıldı; getiri sütunları, `IZ_ARA_T1_KONTROL.md` ve `iz_ara_t1_sonuc.json` en son, karşılaştırma adımında açıldı.

## 1. HÜKÜM (hipotez başına)

| | E1 İLERİ BÖLÜNME | E2 TERS BÖLÜNME | E3 TEMETTÜ BAŞLATMA | E4 TEMETTÜ KESİNTİSİ |
|---|---|---|---|---|
| yön | yukarı | kaçınma | yukarı | kaçınma |
| olay (denetçi / ajan / ortak) | 277 / 277 / 277 | 459 / 456 / 456 | 301 / 300 / 300 | 510 / 510 / 510 |
| ortalama FARK, puan (denetçi / ajan) | +1,37 / +1,36 | -18,87 / -18,95 | +1,05 / +1,22 | -1,65 / -1,69 |
| %95 aralık (denetçi) | [-1,47; +4,69] | [-25,58; -10,26] | [-2,05; +4,64] | [-3,54; +0,25] |
| %95 aralık (ajan) | [-1,54; +4,97] | [-26,12; -10,81] | [-2,05; +4,90] | [-3,59; +0,21] |
| medyan FARK (denetçi) | -1,03 | -27,40 | -2,58 | -1,62 |
| ortalama SIRA (denetçi / ajan) | +0,010 / +0,009 | -0,150 / -0,152 | -0,003 / -0,001 | +0,002 / +0,001 |
| yeniden üretildi | EVET | EVET | EVET | EVET |
| geleceğe bakma | yok | yok | yok | yok |
| PL1 (50 tekrar): pay / yanlılık puan | %0 / +0,08 | %10 / -0,06 | %4 / +0,20 | %8 / -0,06 |
| gerçek - PL2 (50 tekrar), puan | +0,36 [-2,26; +3,54] | -6,78 [-14,83; +1,83] | +1,54 [-1,96; +5,28] | -1,96 [-4,06; +0,07] |
| çürütmede ayakta mı | sonuç (etkisizlik) sınırda; bkz. 4 | ham fark her kolda anlamlı; PL2 geçmiyor | evet (etkisizlik); en büyük 10 hariç TERS yönde anlamlı | evet (etkisizlik) |
| ajanın önerisi | TUTMADI (sınırda) | ÖLÇÜLEMEDİ (BELİRSİZ: PL2) | TUTMADI | TUTMADI |
| **DENETÇİ KARARI** | **ÖLÇÜLEMEDİ** | **ÖLÇÜLEMEDİ** | **TUTMADI** | **TUTMADI** |

Kısa okuma (sayı ile yorum ayrı):
- E1: aralığın üst ucu 4,69 puan (ajanda 4,97), eşik 5 puan. 277 olayın 42'si ileri bölünme değil, Yahoo'nun bölünme alanına yazdığı ayrılma / birleşme düzeltmesi (kesirli oran: EBAY 2,376 PayPal, HPQ 2,202 HPE, RTX 1,589 Carrier-Otis, BAX 1,841 Baxalta, XRX 1,518 Conduent, DD 2,39 ...). Bu 42 çıkınca 235 olay, +1,53 puan [-1,52; +5,62]: üst uç 5'i geçiyor. TUTMADI hükmü bir veri kusuruna ve 0,3 puanlık paya dayanıyor; denetçi kararı ÖLÇÜLEMEDİ.
- E2: ters bölünme yapan hisse 60 günde eşlerinden ortalama 18,9 puan geri (medyan 27,4); her çürütme kolunda anlamlı. Ama aynı şirketler ters bölünmeden en az 120 gün uzak rastgele günlerde de eşlerinden 9,9 puan geri (PL2); olaya özgü kısım -6,8 puan ve aralığı sıfırı kesiyor. Etki şirket türünden ayrılamadı: ADAY değil, ÖLÇÜLEMEDİ (ajanla aynı).
- E3: etki yok; aralık sıfırı kesiyor, üst uç 4,64 puan. En büyük 10 olay çıkınca -2,3 puan [-4,6; -0,2] (ters yönde anlamlı): ortalamadaki artı, birkaç büyük kazanandan.
- E4: aralık sıfırı kesiyor, beklenen uç 3,5 puan. SIRA ters işaretli (+0,002). Sıçrama süzgeci kapatılırsa -2,40 puan [-5,02; -0,02] anlamlı çıkıyor, SIRA yine ters: sonuç süzgece duyarlı ama hiçbir yazımda ADAY şartlarını sağlamıyor.

## 2. ADIM 1 — HAM KAYNAKTAN 25 OLAY / HİPOTEZ (tohum 20261207)

Ölçüm ajanının olay dosyasından (yalnız sembol, t) her hipotezden 25 olay seçildi; Yahoo ham önbelleğinden (`IA_SCR/veri/eylem_ham/<sembol>.csv`) bağımsız okundu.

| | ham olay aynı gün | koşul tutuyor (oran / ilk temettü / %25 kesinti, 730 gün 6 ödeme, özel atlama) | t takvimde | giriş = t+1 açılışı (AO), gün ve fiyat aynı | t'den önceki 90 günde aynı şirketin 8-K'sı (5.03 / 8.01 / 3.03) |
|---|---|---|---|---|---|
| E1 | 25 / 25 | 25 / 25 | 25 / 25 | 25 / 25 | 22 / 25 (SHOP yabancı ihraççı, 6-K; TREX 2018, XRX 2017 daha eski duyuru) |
| E2 | 25 / 25 | 25 / 25 | 25 / 25 | 25 / 25 | 22 / 25 (ASBP, CSR, SITC) |
| E3 | 25 / 25 | 25 / 25 | 25 / 25 | 25 / 25 | uygulanmaz |
| E4 | 25 / 25 | 25 / 25 | 25 / 25 | 25 / 25 | uygulanmaz |

Geleceğe bakma: olay günü Yahoo'nun geçerlilik / hak düşüm günü; bilgi (bölünme ve temettü duyurusu) bu günden önce kamuya açık (bölünmelerde 44 / 50'de t öncesi 8-K bağımsız olarak görüldü). Kovalar ve evren yalnız t'ye kadarki veriyle: kesme testi (ham panel 8 olay gününde fiziksel kesilip türetilmiş seriler yeniden hesaplandı) evren / OYN / MOM / LİK farkı 0. Temettü tutarları bölünme düzeltmeli (gelecekteki bölünmeye göre), ama E4 yalnız ardışık ödemelerin oranını kullanıyor: oran düzeltmeden etkilenmez. Sızıntı bulgusu YOK.

## 3. ADIM 2 — BİRİNCİL İSTATİSTİĞİN YENİDEN HESABI

Olay listesi ham `eylem.parquet`'ten kuruldu (getiri okunmadan). Karşılaştırma:
- E1 ve E4: olay listesi birebir aynı (277 / 277, 510 / 510).
- E2: denetçide 3 fazla (CETX 2024-11-26, HSDT 2025-07-01, ONCO 2026-05-21). Üçünde de aynı hissenin 38-40 işlem günü önce, evren dışında kalmış bir ters bölünmesi var. Ajan 60 gün tekilleştirmesini HAM olaylarda (1.385 -> 1.355), denetçi ölçülebilir olaylarda yapmış: iş tanımında sıra yazılı değil, yorum farkı.
- E3: denetçide 1 fazla (VATE 2020-05-14). VATE'nin Yahoo kaydında 85 $ ve 38,9 $ "temettü" ve 2013-2020 arası NEGATİF Adj Close var (veri kusuru; HATA 3). Ajan bu olayı ham aşamada atmış.
- Ortak olaylarda: r 1.543 / 1.543, giriş fiyatı ve giriş günü 1.543 / 1.543 birebir aynı. Eş ortalaması birebir aynı olan satır az (E1 20, E2 9, E3 7, E4 24); denetçi ve ajan FARK'ının korelasyonu 0,993 - 0,9999, satır başına mutlak ayrım ortancası 0,24 - 0,41 puan. Neden: OYN tanımı (denetçi basit getiri, en az 60 gözlem; cetvel log getiri, en az 40), DV20 penceresinin dolu gün şartı (denetçi 20 / 20; cetvel 15 / 20) ve eşitlik kırma. Kova birebirliği %96 - %99,6.
- İstatistik farkı (denetçi - ajan): ortalama FARK +0,01 / +0,08 / -0,16 / +0,04 puan; aralık uçları en çok 0,55 puan; SIRA en çok 0,0015. Dört hipotezde de aralığın sıfıra göre konumu ve öneri kararı aynı.

Hücreler (denetçi; puan): E1 2013-17 +0,53 (127), 2018-22 -1,01 (84), 2023-26 +6,00 (66). E2 -9,01 [-20,05; +3,74] (53), -22,23 [-30,38; -13,47] (122), -19,27 [-29,45; -7,02] (284). E3 +2,54 (51), +1,41 (151), -0,25 (99). E4 -1,43 (124), -1,97 (226), -1,38 (160). Ters hücre: dördünde de yok (ajanla aynı).

Mutlak (denetçi): E1 olay r +4,24 %, eş +2,87 %, r > 0 payı %57. E2 -14,15 % / +4,72 % / %30,5. E3 +3,05 % / +2,00 % / %50,2. E4 +3,83 % / +5,49 % / %53,9 (ajanla 0,1 puan içinde).

Doz (Spearman): E1 +0,011 (ajan +0,007), E2 -0,294 (ajan -0,296; ikinci / üçüncü ters bölünme daha kötü), E4 -0,042 (ajan -0,039).

Olasılık tablosu (250 gün; bilgi; denetçi / ajan): E2 yarıya inme %64,0 / %63,8, eş %37,4 / %36,6, KAT 1,71 [1,58; 1,85] / 1,75 [1,61; 1,91]; ikiye katlama KAT 0,85 / 0,84. E4 ikiye katlama KAT 0,78 [0,60; 0,98] / 0,77. E1 ve E3'te KAT aralıkları 1'i kesiyor.

## 4. ADIM 3-4 — PLASEBO VE ÇÜRÜTME

PL1 (denetçi 50 tekrar; ayrıca 200 bilgi): E1 %0 / +0,08 puan (200: %3 / +0,12), E2 %10 / -0,06 (200: %5 / +0,25), E3 %4 / +0,20 (200: %2 / +0,06), E4 %8 / -0,06 (200: %5,5 / +0,05). Dördü de temiz (pay <= %10, |yanlılık| <= 0,5). Sıçrama süzgeci kapalıyken E4'te 50 tekrarlık yanlılık +1,48 puan çıktı (tekrar ortalamalarının ölçünlü sapması 11,8 puan; tek bir x3 sıçramalı hisse); 200 tekrarda +0,21: süzgeç olmadan PL1 50 tekrarla güvenilir değil.

PL2 (aynı şirket, aynı türden bütün olaylarından >= 120 işlem günü uzak rastgele gün, 50 tekrar; olay başına fark - PL2 ortalaması, ay kümeli bootstrap): E2 PL2 ortalaması -9,90 puan (ajan -9,82), gerçek - PL2 -6,78 [-14,83; +1,83] (ajan -6,96 [-14,65; +2,53]); E4 -1,96 [-4,06; +0,07] (ajan -1,84 [-3,69; +0,14]).

Çürütme (denetçi; ortalama FARK puan [aralık]):

| kol | E1 | E2 | E3 | E4 |
|---|---|---|---|---|
| en büyük 10 hariç | -0,01 [-1,56; +1,50] | -24,33 [-27,93; -20,36] | -2,34 [-4,55; -0,20] | -1,61 [-3,27; +0,20] |
| en kalabalık ay hariç | +1,20 [-1,53; +4,61] | -21,94 [-26,72; -16,90] | +1,33 [-1,89; +4,87] | -1,22 [-3,09; +0,63] |
| B evreni (DV20 >= 5 M$) | +1,35 [-1,59; +5,37] (243) | -19,78 [-26,56; -12,01] (76) | -0,35 [-3,28; +2,67] (216) | -1,51 [-3,85; +0,88] (365) |
| 2013-17 hariç | +2,08 [-2,61; +8,26] | -20,16 [-27,55; -11,06] | +0,75 [-3,04; +5,07] | -1,72 [-3,76; +0,52] |
| 2018-22 hariç | +2,40 [-1,46; +7,37] | -17,66 [-26,07; -6,83] | +0,70 [-3,94; +6,33] | -1,40 [-3,68; +0,94] |
| 2023-26 hariç | -0,08 [-1,86; +1,73] | -18,23 [-25,32; -10,73] | +1,69 [-1,73; +5,27] | -1,78 [-3,95; +0,93] |

Ek duyarlılıklar: (a) x3 sıçrama süzgeci kapalı (iş tanımının ham metni): E1 +1,35 [-1,49; +4,69], E2 -11,00 [-26,93; +5,61] (n 477; süzgecin attığı 19 ham olay ortalamayı oynatıyor), E3 +1,03, E4 -2,40 [-5,02; -0,02]. (b) Adj Close <= 0 üzerinden hesaplanan r atılınca: dördünde değişim <= 0,02 puan. (c) E3'te fiyatın %10'undan büyük tek seferlik dağıtımlar (25 olay) çıkınca +0,75 [-2,25; +3,61].

## 5. ADIM 5 — AJANIN JSON'U İLE KARŞILAŞTIRMA

Her sayı yukarıdaki tablolarda yan yana. Ayrışma büyüklükleri: n en çok 3 olay (E2), ortalama FARK en çok 0,16 puan (E3), aralık uçları en çok 0,55 puan (E2 alt uç), PL2 farkı en çok 0,18 puan. Öneri kararları dördünde de aynı yönde; tek fark E1'in yorumu: ajan "TUTMADI (sınırda: üst uç 4,97)" diyor, denetçi veri kusuru (ayrılma kayıtları) nedeniyle ÖLÇÜLEMEDİ öneriyor.

## 6. SINIRLAR

- Evren bugün yaşayan 3.748 ABD hissesi (ARI çıkarıldı): batan ve kottan çıkan şirket yok; E2 ve E4 gibi kaçınma hipotezlerinde etki küçülür.
- Olay günü duyuru değil geçerlilik / hak düşüm günü: ölçülen, herkesin bildiği günden sonrası.
- Yahoo'nun bölünme alanı ayrılma ve birleşme düzeltmelerini de taşıyor (E1'de 42 / 277; E2'de kesirli oran 14 / 459, sonucu değiştirmiyor: -18,89 [-25,95; -10,36]). Kesirli oran ayrımı denetçinin sezgisel kuralıdır (oran x k tam sayı, k = 1, 2, 3, 4, 5, 8, 10); GOOGL 2014 (1,998) gerçek bir pay dağıtımıdır ama kesirli sayıldı.
- PL2'nin denetçi yazımı ile cetvelin yazımı aynı değil (tekrar sayısı 50 / 200); sonuçlar 0,2 puan içinde.

## 7. KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler aynı t, aynı L (E2: DV20 >= 200 bin $) evreni, aynı OYN x MOM x LİK kovası, aynı giriş / çıkış günü, son 60 günde hipotez olayı yok; PL1 ve PL2 denetçi koduyla koşuldu |
| K2 | geleceğe bakma | EVET | kovalar geriye bakan pencereler; ham panel fiziksel kesilerek 8 günde yeniden kuruldu, fark 0 (`test`); 25 x 4 olay ham kaynaktan; 50 bölünmenin 44'ünde t öncesi 8-K |
| K3 | geçerli bar | EVET | geçerli = Volume > 0 ve High > Low; giriş barı geçersiz olay atıldı (E2'de 3) |
| K4 | tekilleştirme | EVET | aynı hissede 60 işlem günü içindeki ikinci olay atıldı (E1 1, E2 7, E4 17); ajanın ham-aşama tekilleştirmesiyle fark 3 olay, yazıldı |
| K5 | giriş fiyatı | EVET | giriş = t+1 açılışı x (AC / Close); 1.543 ortak olayda ajanla birebir |
| K6 | veri birimi | EVET | tek kip düzeltilmiş AC / AO; x3 sıçrama süzgeci; Adj Close <= 0 olan 6 sembol bulundu ve duyarlılığı ölçüldü (HATA 3); ayrılma kayıtları bulundu (HATA 1) |
| K7 | hayatta kalma | EVET | yalnız yaşayan hisseler; SINIRLAR'da |
| K8 | örneklem ve dönem | EVET | üç hücre ayrı; n >= 277; ters hücre denetlendi |
| K9 | ön kayıt | EVET | iş tanımı c68af18; denetçi tanım / eşik değiştirmedi; ajanın json'u en son açıldı |
| K10 | ayrıştırma | EVET | 100 olay ham Yahoo önbelleğinden; bölünme oranlarının dağılımı elle incelendi |
| K11 | yeniden üretim | EVET | birincil istatistik dört hipotezde bağımsız kodla; satır düzeyinde r / giriş birebir |
| K12 | ifade | EVET | karar ana modelin; rapor sayı ile yorumu ayırıyor |
| K13 | süreç | EVET | yasak dosyalara dokunulmadı; yeni dosyalar yalnız arastirma_cikti/iz_ara/ altında; ham veri IA_SCR'de; commit yok; e-posta / anahtar yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |

## 8. HATA

1. (VERİ / TANIM; ölçüm ajanında da var, ayrışma değil ortak kusur) E1 olaylarının 42 / 277'si ileri bölünme değil: Yahoo `bolunme_orani` alanı ayrılma (spin-off) ve birleşme fiyat düzeltmelerini de taşıyor (EBAY 2015 PayPal 2,376; HPQ 2015 HPE 2,202; RTX 2020 1,589; BAX 2015 1,841; XRX 2017 1,518; DD 2019 ve 2025; DELL 2018 ve 2021 ...). İş tanımının "bölünme oranı >= 1,5" şartı bunları içeriyor. Çıkınca E1 üst uç 4,69 -> 5,62 puan; TUTMADI hükmü ÖLÇÜLEMEDİ'ye döner. E2'de 14 kesirli oran var (DD, HLT, JCI ...), sonucu değiştirmiyor. T0b sağlaması yalnız tam sayılı dört bölünmeyi sınamıştı.
2. (AYRIŞMA, yorum) E2'de denetçi 459, ajan 456 olay: 60 gün tekilleştirmesinin sırası (ajan ham olaylarda, denetçi ölçülebilir olaylarda). Etki 0,08 puan.
3. (VERİ; ortak panelde) 6 sembolde Adj Close <= 0 (CBIO 2.189 gün, VATE 1.854, NFE 988, DEC 732, CODQL 50, RLYB 32). CBIO, NFE ve VATE DV20 >= 200 bin $ evreninde 4.000 hisse-günde eş adayı; bu günlerde r -10,06'ya kadar (imkânsız, < -1). Cetvel bunları ayıklamıyor. Etki T1'de <= 0,02 puan. E3'teki VATE 2020-05-14 olayı bu kusurlu seriden (ajan atmış, denetçi tutmuş).
4. (AYRIŞMA, küçük) Eş kümeleri satır düzeyinde çoğunlukla birebir değil (OYN log / basit getiri, DV20 dolu gün şartı, eşitlik kırma): satır başına ortanca 0,24 - 0,41 puan, en büyük 27,8 puan (E4). Toplam istatistikte <= 0,55 puan; karar değişmiyor.
5. (DENETÇİ, kendi hatam, düzeltildi) İlk koşuda x3 sıçrama süzgeci yoktu (iş tanımının ham metni); E2 -11,0 puan ve aralık sıfırı kesiyordu, E4 anlamlı görünüyordu. T0a'nın kalibre cetveli (1.1) metinden okunup eklendi; iki kol da raporda.
6. (DENETÇİ, kendi hatam, düzeltildi) İlk PL2 aralığı yalnız PL2 tekrarlarının dağılımından kuruluyordu (gerçek tek değer sayılmıştı); E2'yi yanlışlıkla ADAY'a geçiriyordu. Olay başına (fark - PL2 ortalaması) ay kümeli bootstrap ile değiştirildi.
7. (DENETÇİ, kendi hatam, düzeltildi) İlk kesme testi türetilmiş dizileri bozuyordu (geriye bakan pencereyi gerçekten sınamıyordu); ham panel t'de kesilip türetme yeniden koşulacak biçimde değiştirildi (fark 0).
8. (DENETÇİ, kendi hatam, düzeltildi) E2 doz sütunu ilk yazımda sıralama öncesi diziye yazılıyordu; sıralamadan sonra hesaplanacak biçimde düzeltildi (kos öncesi).
9. (BİLGİ) Sıçrama süzgeci kapalıyken PL1 50 tekrarla E4'te +1,48 puan yanlılık veriyor (gürültü; 200 tekrarda +0,21): 50 tekrarlık PL1 ağır kuyruklu panelde yetersiz.

Kod değişti: Colab'da çalıştırılırsa "çalışma zamanını yeniden başlat".
