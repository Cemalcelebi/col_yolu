# İZ ARAMA DEVRİ 4 — A AJANI: KİLİT SÜRESİ BİTİŞİ, 2. YÖNTEM (K1 = G2a, K2 = G2b) — RAPOR

Ön kayıt: `IZ_ARA5_IS_TANIMI_2026-12-09.md` (commit 872d930, değişmedi) + `IZ_ARA5_KILIT_KONTROL.md` (U1 - U22; getiri okunmadan yazıldı). Kod `iz_ara5_kilit.py` (sürüm 1.0), sonuç `iz_ara5_kilit_sonuc.json`. Satırlar `$IA_SCR/t5a/olay_K1.csv`, `olay_K2.csv`; kimlik kopyası `$IA_SCR/t5a/kimlik_K.csv` (IA_SCR = /tmp/claude-0/s/332912054668/scratchpad/iz_ara).
Sıra (zaman damgaları, 9 Aralık 2026): olay tablosu 09:58; `test` (düzeltmeden sonra) 10:00:17 - 10:00:52 GEÇTİ; kalibrasyon h20 ve h60 10:01 - 10:17 (yan yana; 916 ve 957 sn); plasebo 10:17:23 - 10:17:41; `kos` BİR KEZ 10:17:51 (işaret dosyası `t5a/kos_yapildi.txt`; 43 sn); `dogrula` 10:19 GEÇTİ. Gerçek olay getirisi `kos`tan önce hiçbir adımda okunmadı ya da basılmadı (plasebo adımı gerçek FARK'ı gizleyerek koştu).

Birimler: FARK = olayın h günlük getirisi (t+1 açılışından h. işlem günü kapanışına) eksi aynı gün, aynı OYN x MOM x LİK kovasındaki L evreni eşlerinin ortalaması; puan = yüzde puan. Yön: kaçınma (FARK < 0 beklenir). p iki yönlü (ay kümeli bootstrap, B 20.000, tohum 1); çoklu sınama düzeltmesi YAPILMADI (ana model kurar).

## BULGU

### K1 (G2a; ufuk 20 işlem günü; anlamlı etki 3 puan)
- n 547 olay (745 olaydan: kesik aşan 5, 100 bardan az geçmiş 23, DV20 < 500 bin $ 170; giriş geçersiz 0, x3 sıçrama 0, eş yetersiz 0; 540'ı tam kova, 7'si LİK düşürülmüş kova). 547'nin hepsi L evreni dışı (100 - 119 bar) olay.
- Birleşik ortalama FARK -0,23 puan, %95 [-2,05; +1,58], p = 0,8036. Medyan FARK -0,32 puan. Ortalama sıra (eşler içinde yüzdelik - 0,50) +0,008.
- Hücreler: 2013-17 n 150, -2,09 [-4,41; +0,17]; 2018-22 n 291, +0,85 [-2,02; +3,58]; 2023-26 n 106, -0,54 [-4,12; +3,59]. Anlamlı ters hücre yok.
- En büyük (en eksi) 10 olay: toplam FARK'ın 3,90 katı (toplam sıfıra yakın); onlar çıkınca ortalama +0,67 puan (işaret DÖNÜYOR).
- MUTLAK (20 gün): olay getirisi ortalama -0,83 %, ortanca -1,30 %; eşlerin ortalama getirisi (olay başına eş ortalaması) ortalama -0,61 %, ortanca +0,14 %; artıda biten olay %47,0. -%10'un altında biten: olay %29,6, eş %27,1. +%10'un üstünde biten: olay %24,9, eş %21,8 (eş payları cetvel havuzundan birebir kurulan eş kümelerinin olay başına payının ortalaması; üye ortalaması 547 / 547 olayda satırdaki eş ortalamasıyla aynı).

### K2 (G2b; ufuk 60 işlem günü; anlamlı etki 5 puan)
- n 535 olay (kesik aşan 18, bar < 100 23, DV20 alti 169; 528 tam kova, 7 LİK düşmüş).
- Birleşik ortalama FARK -0,12 puan, %95 [-2,50; +2,36], p = 0,9045. Medyan FARK -1,01 puan. Ortalama sıra +0,020.
- Hücreler: 2013-17 n 150, -0,17 [-4,19; +3,67]; 2018-22 n 291, -0,63 [-3,89; +2,93]; 2023-26 n 94, +1,53 [-4,37; +9,02]. Anlamlı ters hücre yok.
- En eksi 10 olay: toplam FARK'ın 10,87 katı; onlar çıkınca ortalama +1,22 puan (işaret DÖNÜYOR).
- MUTLAK (60 gün): olay getirisi ortalama -0,24 %, ortanca -2,64 %; eş ortalaması ortalama -0,12 %, ortanca +0,48 %; artıda biten olay %45,8. -%10'un altında biten: olay %40,0, eş %38,3. +%10'un üstünde biten: olay %31,4, eş %30,4.

### B çevresi eğrisi (BİLGİ; giriş t+1 açılışı çapalı, çıkış B gününden k işlem günü uzakta; birikimli eşli fark, puan, ay kümeli %95)
k = -10: -0,61 [-0,91; -0,32] (n 372; çıkış girişe çok yakın, birkaç günlük pencere; çıkış < giriş olan olaylar düşer); -9: -0,34 [-0,83; +0,32]; -5: -0,30 [-1,22; +0,64]; -1: -0,33 [-1,57; +0,92]; 0 (B günü): -0,20 [-1,54; +1,11] (n 549); +1: +0,04; +2: +0,18; +5: +0,21 [-1,43; +1,82]; +9: -0,18; +10: +0,06 [-1,81; +1,94] (n 546). Kilit bitişi çevresinde eşten ayrışan bir düşüş görülmüyor; yalnız ilk birkaç günlük pencere (k = -10) eksi ve aralığı sıfırı dışlıyor (21 noktadan biri, kısa pencere; karar değil).

### Halka arzdan t'ye getiri (BİLGİ)
- K1: t'ye kadar artıda olanlar n 242, -1,53 [-3,83; +0,92]; eksidekiler n 305, +0,81 [-1,82; +3,29].
- K2: artıda n 238, -2,48 [-5,69; +0,95]; eksidekiler n 297, +1,77 [-2,00; +5,63]. İki alt kümede de aralık sıfırı içeriyor.

### Olasılık tablosu (BİLGİ; 250 işlem günü; karar günü <= 2025-08-31; 679 olaydan 500'ü ölçüldü; eş = aynı gün, aynı OYN beşte biri)
- Yıl sonunda (250. bar) yarıda: olay %22,6, eş %21,4 (kat 1,06 [0,89; 1,21]).
- Yıl sonunda ikiye katlamış: olay %10,6, eş %7,1 (kat 1,49 [1,08; 1,98]).
- Pencere içinde en az bir kez yarıya inmiş: %34,8 / %33,4 (1,04 [0,91; 1,17]); en az bir kez ikiye katlamış: %16,2 / %14,0 (1,16 [0,91; 1,43]).
- Not: bilgi tablosu; ayrı ön kayıt ve plasebo olmadan sonuç değildir (7 Aralık kuralı 6). Kaçınma tezinin yönünde değil.

## KARAR

Kural (iş tanımı + U11 sırası): n < 100 -> ÖLÇÜLEMEDİ; yeni yol sınaması tutmazsa ölçüm yok; kalibrasyonda kaçınma yönünde yanlış ADAY > %5 ya da PL1 kusurlu -> ÖLÇÜLEMEDİ (CETVEL KUSURLU); ADAY şartlarının hepsi -> ADAY (PL2 kuralı tutarsa EMARE); değilse birleşik alt uç > -anlamlı etki -> TUTMADI (kalibrasyon yakalama >= %50 şartıyla), değilse ÖLÇÜLEMEDİ.

| Şart | K1 (h 20) | K2 (h 60) |
|---|---|---|
| n >= 100 | EVET (547) | EVET (535) |
| yeni yol sınaması tam | EVET | EVET |
| kalibrasyon yanlış ADAY (kaçınma) <= %5 | HAYIR (%6,0 = 18 / 300) | EVET (%4,7 = 14 / 300) |
| PL1 temiz | EVET | EVET |
| birleşik üst uç < 0 | HAYIR (+1,58) | HAYIR (+2,36) |
| ters hücre yok | EVET | EVET |
| medyan < 0 | EVET (-0,32) | EVET (-1,01) |
| en eksi 10 hariç hâlâ < 0 | HAYIR (+0,67) | HAYIR (+1,22) |
| PL2 "yeni halka arz etkisi" | hayır | evet (PL2 -0,54 > |olay| / 2; ADAY olmadığı için etkisiz) |
| kalibrasyon yakalama (gömülü etki) >= %50 | EVET (-3 puan: %98) | EVET (-5 puan: %95,3) |
| birleşik alt uç > -anlamlı etki | EVET (-2,05 > -3) | EVET (-2,50 > -5) |

- K1: **ÖLÇÜLEMEDİ (CETVEL KUSURLU)** — kural sırasında kalibrasyon şartı önce gelir: üstünlük yokken 300 sahte kümenin 18'i (%6,0) kaçınma yönünde ADAY şartlarını geçti (sınır %5). Bu etiket ön yazılı kuralın sonucudur; ayrıca yazılır: ADAY şartlarından ikisi (aralık, en eksi 10 hariç) zaten düşüyor ve birleşik alt uç (-2,05) anlamlı etkinin (-3) üstünde; kalibrasyon şartı sağlansaydı etiket TUTMADI olurdu. %6,0'ın 300 tekrardaki standart hatası yaklaşık 1,4 puan (%5'ten ayrışmıyor), ama eşik ve tekrar sayısı değiştirilmedi.
- K2: **TUTMADI** — birleşik aralık [-2,50; +2,36] sıfırı içeriyor, alt uç -5 puanın üstünde (60 günde 5 puanlık kaçınma etkisi yok); düşen ADAY şartları: aralık, en eksi 10 hariç. Kalibrasyon -5 puanı %95,3 yakalıyor (güç yeterli).

## PLASEBO

- PL1 (2.000 tekrar, tohum 11; her olay yerine aynı (t, çıkış) çiftinde L evreninden, son 60 barda G2 olayı olmayan rastgele hisse; eşleri kendi kovasından). K1: "üst uç < 0" payı %4,15 (sınır %10), ters yön payı %2,5, ortalama yanlılık +0,010 puan (sınır 0,5; yanlılık sd 0,583, standart hata 0,013 < 0,167: tekrar artırılmadı) -> TEMİZ. K2: pay %4,5, ters yön %1,65, yanlılık -0,046 puan (sd 1,072, se 0,024) -> TEMİZ.
- PL2 (aynı şirket, olaydan en az 120 geçerli bar SONRA, aynı hücre; 200 tekrar, tohum 22; olay başına aday gün ortancası 286). K1: PL2 FARK ortalaması -0,10 puan (tekrar ortalamalarının sd 0,76); PL2 bulunamayan olay 67 / 547; gerçek - PL2 = +0,22 [-2,39; +2,62], p 0,8767. K2: PL2 -0,54 puan (sd 1,28); PL2 yok 63 / 535; gerçek - PL2 = +1,07 [-1,72; +3,70], p 0,4486. PL2 değerleri plasebo adımında (gerçek FARK gizliyken) hesaplananla `kos`ta yeniden hesaplanan birebir aynı.
- YAŞ PLASEBOSU (BİLGİ; sahte bitiş filingDate + 270 gün). K1: n 545, yaş FARK +0,50 [-1,00; +2,15], medyan -0,94; gerçek - yaş (şirket eşli, n 512) -0,73 [-2,87; +1,38], p 0,5036. K2: n 537, yaş FARK +1,20 [-1,04; +3,52], medyan -0,94; gerçek - yaş (n 504) -1,66 [-5,14; +1,87], p 0,3567. Gerçek kilit bitişi penceresi, aynı şirketlerin 90 gün sonraki sahte penceresinden ayrışmıyor.

## KALİBRASYON (300 tekrar; gerçek olay günleri ve hücre yapısı; sahte olay = aynı gün rastgele L hissesi)

| | h 20 (K1) | h 60 (K2) |
|---|---|---|
| olay günü (n) | 547 | 535 |
| geçerli tekrar | 300 | 300 |
| sahte FARK ortalaması (puan; tekrarlar arası sd) | -0,01 (0,62) | +0,04 (1,12) |
| yanlış ADAY, kaçınma yönü (beklenen; sınır %5) | %6,0 | %4,7 |
| yanlış ADAY, yukarı yönü (ayna; bilgi) | %2,0 | %0,7 |
| yanlış aralık, kaçınma / yukarı | %6,0 / %2,3 | %4,7 / %4,0 |
| gömülü -3 puan ADAY yakalama | %98 | %76 |
| gömülü -5 puan ADAY yakalama | %100 | %95,3 |
| süre | 916 sn | 957 sn |

## SINIRLAR
- Yalnız ABD; yalnız bugün yaşayan halka arzlar (batan halka arz yok): kaçınma etkisi KÜÇÜK ölçülür (tutucu).
- 547 / 535 olayın hepsi L evreni dışı (100 - 119 bar): kova L evreninin kesim noktalarıyla atandı; OYN / MOM 100 - 119 barlık geçmişin son 60 gününden. Bilgi: L içindeki 2.000 hisse-günde bu kesim noktası kovası cetvel kovasıyla OYN'de %99,85, tam kovada %99,75 uyuşuyor.
- DV20 < 500 bin $ olan 170 olay (az işlem gören halka arzlar) ölçüme girmedi; sonuç likit halka arzlar içindir.
- Bu G2 için 2. yöntemdir (Devir 3'te 0 olay ölçülebilmişti: UYGULANAMADI).

## BELİRSİZLİK
- K1 etiketi kalibrasyon sınırına 1 puan (300 tekrarda 3 küme) farkla bağlı: %6,0 sınırın gürültüsü içinde. Ön yazılı kurala göre ÖLÇÜLEMEDİ (CETVEL KUSURLU); veri tarafında üst uç +1,58 ve en eksi 10 çıkınca işaret dönüyor: kaçınma etkisi işareti yok. En dar okuma: K1'de 20 günde 3 puanlık kaçınma etkisi gösterilemedi; cetvel bu olay günlerinde kaçınma yönünde hafif fazla yanlış alarm veriyor.
- K2'de PL2 kuralının "yeni halka arz etkisi" bayrağı kalktı (aynı şirketlerin 120+ bar sonraki günleri de eşinden -0,54 puan geride); olay FARK'ı -0,12 olduğu için etkisiz.
- B çevresi eğrisinde k = -10 noktası (n 372; çok kısa pencere) sıfırı dışlıyor; 21 noktalı eğride tek nokta, ön kayıtlı karar ölçüsü değil.
- Olasılık tablosunda "yıl sonunda ikiye katlamış" kat 1,49 [1,08; 1,98] tezin TERSİ yönde; bilgi satırı, çoklu bakış, ayrı ön kayıt yok.

## KONTROL LİSTESİ
| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eşler cetvel `_Havuz` (aynı t, aynı OYN x MOM x LİK kovası, aynı giriş / çıkış, son 60 satırda G2 yok); PL1 2.000 tekrar temiz; PL2; yaş plasebosu; kalibrasyon gerçek olay günleriyle |
| K2 geleceğe bakma | EVET | kesme testi 3 kesimde (2016-06-30, 2020-03-16, 2024-11-29) olay kümesi / bayrak / kova / 30 olayın eş adayı farkı 0; kesimden sonraki 1.446 bildirimin günü kaydırılınca kesime kadarki 312 olay aynı |
| K3 geçerli bar | EVET | geçerli bar sayısıyla olay şartı; giriş barı geçersiz 0 |
| K4 tekilleştirme | EVET | şirket başına tek halka arz; medyan, en büyük 10 payı ve hariç işaret yazıldı |
| K5 giriş fiyatı | EVET | t+1 açılışı; `dogrula` ham fiyattan 6 olayın r'si birebir |
| K6 veri birimi | EVET | düzeltilmiş AC / AO oranı; x3 pencere atma (0 olay) |
| K7 hayatta kalma | EVET | yalnız yaşayan hisseler; SINIRLAR'da yazılı, sonuç tutucu okunur |
| K8 örneklem / dönem | EVET | üç hücre ayrı; n >= 100; BH ana modelde |
| K9 ön kayıt | EVET | 872d930 ölçümden önce; KONTROL dosyası getirisiz; kos bir kez (işaret dosyası 10:17:51) |
| K10 ayrıştırma | EVET | 3 olay ham sec_tum + ham SEC JSON + ham fiyattan (olay adımı); 745 olay Devir 3 tablosuyla birebir |
| K11 yeniden üretim | EVET | `dogrula`: satır dosyalarından iki ufukta ortalama, medyan, 2013-17 ve 2023-26 hücreleri birebir; ham fiyattan 6 olayın r'si birebir; eş eşik payları için eş kümesi havuzdan yeniden kurulup es_ort ile 1.082 / 1.082 tuttu |
| K12 ifade | EVET | sayı ve yorum ayrı; etiketler iş tanımı kuralıyla; "kesin / garanti" yok |
| K13 süreç | EVET | defter dosyaları, cetvel ve eski kodlar değişmedi (`git status`: yalnız yeni iz_ara5_* dosyaları); B ajanının dosyalarına dokunulmadı; commit / push yok; ağ yok; e-posta / anahtar yok; bellek < 2 GB; çakışma kapısı korunmuş (önek k5_). Kod değişti: Colab'da kullanılırsa çalışma zamanı yeniden başlatılmalı |
| K14 boyut | UYGULANMAZ | araştırma ölçümü |

## HATA
1. (Önceki ajan; kod) `k5_test_kesme` içinde kesim döngüsünün değişkeni `ks`, kaydırma testinin kesimini tutan değişkenle aynı addaydı; döngü sonunda `ks` str kaldığı için `ks.date()` AttributeError verdi ve `test` son satırda çöktü. Düzeltme: kaydırma kesimi ayrı adla (`ks_kay`) tutuldu (satır 710 - 718, 754); ölçü mantığı değişmedi. Önceki ajan düzeltip `test`i yeniden koştu (10:00, GEÇTİ); bu ajan düzeltmenin yalnız ad değişikliği olduğunu okudu ve `pytest test_iz_ara5_kilit.py` 8 / 8 geçti.
2. (Teslim biçimi; bu ajan düzeltti) `kos`un yazdığı `kimlik_K.csv` yalnız hipotez, sembol, karar günü taşıyordu ve olay satır dosyalarında olay kimliği sütunu yoktu; ana modelin istediği biçime göre `kos` sonrası getirisiz olarak olay_id, giriş günü ve hücre eklendi (olay_K1/K2.csv'ye olay_id sütunu; kimlik_K.csv: hipotez, olay_id, sembol, karar_gunu, giris_gunu, hucre; getiri yok).
3. (Kapsam; bu ajan tamamladı) `kos` eşler için -%10 / +%10 paylarını üretmiyordu (yalnız olay ve eş ortalaması); `kos` sonrası ayrı betik (`$IA_SCR/t5a/es_esik_pay.py`) cetvel havuzunun eş kümelerini birebir yeniden kurarak üretti (BİLGİ). `kos` yeniden koşulmadı.
4. (Süreç; bilgi) Önceki ajan durdurulmadan kalibrasyonları başlatmıştı; bu ajan onları yeniden başlatmadı, bitmesini bekledi (çift koşu yok).

## ÖNERİLEN DEFTER KAYDI (taslak)
Devir 4 A (Ç…; ABD; kilit süresi bitişi, 2. yöntem: olay hissesi için en az 100 geçerli bar, kova L evreni kesim noktalarıyla): K1 (20 gün) n 547, eşli fark -0,23 puan [-2,05; +1,58], p 0,8036, medyan -0,32, en eksi 10 olay çıkınca +0,67; ön yazılı kurala göre ÖLÇÜLEMEDİ (CETVEL KUSURLU: kalibrasyonda kaçınma yönünde yanlış ADAY %6,0 > %5; şart sağlansaydı TUTMADI). K2 (60 gün) n 535, -0,12 puan [-2,50; +2,36], p 0,9045, medyan -1,01, en eksi 10 çıkınca +1,22: TUTMADI (60 günde 5 puanlık kaçınma etkisi yok; kalibrasyon -5 puanı %95 yakalar). Mutlak: 60 günde -%10 altı olay %40,0 / eş %38,3; +%10 üstü %31,4 / %30,4. PL1 temiz (pay %4,2 / %4,5; yanlılık +0,01 / -0,05 puan); PL2 ve yaş plasebosu farksız; kilit bitişi çevresinde eşten ayrışan düşüş yok. Yalnız yaşayan, likit (DV20 >= 500 bin $) halka arzlar. Kod iz_ara5_kilit.py, rapor IZ_ARA5_KILIT_RAPOR.md. HATA: kesme testinde değişken gölgeleme (düzeltildi, ölçü değişmedi).
