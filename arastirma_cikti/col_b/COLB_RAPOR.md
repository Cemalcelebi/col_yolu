# ÇÖL-B2 / ÇÖL-B60 — TESPİT RAPORU (2 Aralık 2026; DEĞİŞİKLİK 1 + veri süzgeci)

DEDEKTÖRÜN BULDUĞU BÖLGELER (Cemal'in görsel onayı bekliyor; çöl hükmü değil; getiri / sonrası hesaplanmadı).

TANIM DEĞİŞİKLİĞİ (DEĞİŞİKLİK 1, ana modelin göz kapısı; ilk set GÖNDERİLMEDİ): ÇÖL-B2 = ÇÖL-B60 + İNCE ŞERİT (bölge yüksekliği / görünen pencere [s-120, t] yüksekliği <= 0.35) + DİPTE (bölgenin en yüksek kapanışı - pencere dibi <= 0.45 x pencere yüksekliği) + DÜŞÜŞ ÖNCE (pencerenin en yüksek High'ı s'den önce) + VERİ SÜZGECİ (ana model ek kararı: pencerede art arda iki kapanış arasında > 3 kat artış ya da < 1/3'e düşüş olan olay 'veri şüpheli', dışarıda). Kör set ÇÖL-B2 ile yeniden üretildi.

Kod sha (tarama): c3c1bc086fef / ayar sha: 065d218c4c22; olay dosyası sha: 34415250dec3; iş tanımı commit ad98933 + 39d2897.

## 1. Olay sayıları (ABD günlük; t 2016-01-01 .. 2022-12-31; süzgeçli: fiyat >= 1, likidite >= 500 bin $, t sonrası >= 20 bar)

**ÇÖL-B2: 533 olay, 455 hisse.** ÇÖL-B60: 1293 olay, 941 hisse (taranan hisse 4270; tarama hatası 0).

| yıl | ÇÖL-B2 olay | ÇÖL-B2 hisse | ÇÖL-B60 olay | ÇÖL-B60 hisse |
|---|---|---|---|---|
| 2016 | 53 | 52 | 155 | 146 |
| 2017 | 35 | 34 | 83 | 74 |
| 2018 | 33 | 31 | 78 | 76 |
| 2019 | 85 | 85 | 167 | 160 |
| 2020 | 175 | 169 | 545 | 497 |
| 2021 | 51 | 48 | 104 | 97 |
| 2022 | 101 | 99 | 161 | 157 |

VERİ SÜZGECİ: ÇÖL-B60'ın 1293 olayından **47**'i (41 hisse) veri şüpheli. Veri süzgeci olmadan ÇÖL-B2 569 olay (478 hisse; DEĞİŞİKLİK 1'deki ana model sayımı 569 / 478 ile BİREBİR); veri süzgeci bunlardan 36'ini attı -> 533.

Medyan ölçüler (t'de), ÇÖL-B2: gen_oran_t 0.195, mum_medyan 0.054, kapi_dd2 -0.760, kapi_r1y -0.609, wref 1.050, ince 0.238, dipte 0.250, hareket 0.078
Medyan ölçüler (t'de), ÇÖL-B60: gen_oran_t 0.212, mum_medyan 0.052, kapi_dd2 -0.700, kapi_r1y -0.545, wref 0.995, ince 0.353, dipte 0.420, hareket 0.159

## 2. Bölge içi fiyat değişimi (C[t] / C[s] - 1; yalnız <= t verisi; sonrası değil)

| tanım | n | %10 | %25 | ortanca | %75 | %90 | > +%20 payı | > +%40 payı |
|---|---|---|---|---|---|---|---|---|
| ÇÖL-B2 | 533 | %-9,9 | %-1,8 | **%7,8** | %19,9 | %34,4 | **%24,6** | %6,4 |
| ÇÖL-B60 | 1293 | %-4,7 | %3,5 | **%15,9** | %31,2 | %48,5 | **%42,4** | %15,4 |

## 3. Huni (bütün veri 2015-2022; her kapıdan sonra kalan)

| kapı | kalan |
|---|---|
| daralma başlangıcı (gen <= 0,50 x Wref; bölge) | 133750 |
| s'de büyük düşüş kapısı | 23245 |
| >= 60 bar | 2187 |
| t 2016-2022 | 2187 |
| C[t] >= 1 | 2129 |
| likidite >= 500 bin $ | 1350 |
| t sonrası >= 20 bar (= ÇÖL-B60) | 1293 |
| veri süzgeci (x3 / 1/3 sıçrama yok) | 1246 |
| İNCE ŞERİT <= 0.35 | 602 |
| DİPTE <= 0.45 | 533 |
| DÜŞÜŞ ÖNCE (= ÇÖL-B2) | 533 |

## 4. 40 bar tutarlılık denetimi (ÇÖL-B60 kuralı; taslak colb_sayim.py: 2.306 bölge)

- Bu kod, en az 40 bar, aynı süzgeç (t sonrası >= 20 bar dahil): **2238** olay (1312 hisse).
- Aynı, t sonrası şartı olmadan: 2312 (fark 74: son 20 barda t'si olanlar; taslakta bu şart yok).
- Taslak kipi (taramayı 270. bardan başlat, < 400 barlı hisseyi atla, t sonrası şartı yok): **2306** (1330 hisse) / taslak 2306 -> BİREBİR.
- Taslak kipi ile bu kod (sonrasız) arası fark 6: taramanın 0. yerine 270. bardan başlaması (270'te süren bir bölge taslakta yarıda başlatılır) ve < 400 barlı hisselerin atlanması.

| yıl | 40 bar (bu kod) | taslak kipi |
|---|---|---|
| 2016 | 245 | 246 |
| 2017 | 145 | 144 |
| 2018 | 140 | 142 |
| 2019 | 330 | 332 |
| 2020 | 754 | 763 |
| 2021 | 147 | 147 |
| 2022 | 477 | 532 |

## 5. Sentetik sınama (eşikler önceden: artı yakalama >= %80; eksi kabul <= %10; her tür 40 seri; karar ÇÖL-B2, ÇÖL-B60 bilgi)

| tür | ÇÖL-B2 bulundu / n | ÇÖL-B2 pay | şart | sonuç | ÇÖL-B60 pay (bilgi) |
|---|---|---|---|---|---|
| artı: -%60 düşüş (geniş bant) + 90-120 bar dar yatay taban, dip korunur | 40 / 40 | %100,0 | >= %80 | GEÇTİ | %100,0 |
| eksi a: büyük düşüş yok (yatay hissede aynı sıkışma) | 0 / 40 | %0,0 | <= %10 | GEÇTİ | %0,0 |
| eksi b: düşüş var, daralma yok (oynaklık sürer) | 1 / 40 | %2,5 | <= %10 | GEÇTİ | %5,0 |
| eksi c: daralma var, bölgenin 20-59. barında kapanış dibi kırar | 0 / 40 | %0,0 | <= %10 | GEÇTİ | %0,0 |
| eksi d: bant bölgenin 26-39. barından sonra açılır (< 60 bar) | 0 / 40 | %0,0 | <= %10 | GEÇTİ | %0,0 |
| eksi f: çöküş sonrası V dönüşü (-%50 çöküş + bar başına +%1,2 dar bantlı yükseliş) | 4 / 40 | %10,0 | <= %10 | GEÇTİ | %100,0 |
| eksi f1 (BİLGİ; ilk V kurgusu: -%30 çöküş + bar başına +%0,8; bkz. HATA) | 9 / 40 | %22,5 | <= %10 | KALDI | %75,0 |
| eksi g: yükseliş sonrası tepedeki raf (100 -> 20 -> 44, rafta dar bant) | 0 / 40 | %0,0 | <= %10 | GEÇTİ | %100,0 |
| eksi e: rastgele yürüyüş (120 bar pencere, gerçek düşmüş hisse oynaklığı) | 13 / 400 | %3,2 | <= %10 | GEÇTİ | %4,8 |

## 6. Rastgele yürüyüş - gerçek sıklık (kapıyı sağlayan bar başına olay; filtresiz)

| tanım | gerçek olay / kapılı bar | 1000 kapılı bar başına (gerçek) | rastgele olay / kapılı bar | 1000 kapılı bar başına (rastgele) | oran gerçek / rastgele |
|---|---|---|---|---|---|
| ÇÖL-B2 | 1025 / 857503 | 1.20 | 13 / 34766 | 0.37 | **3.20** |
| ÇÖL-B60 | 2187 / 857503 | 2.55 | 19 / 34766 | 0.55 | **4.67** |

- ÇÖL-B2: oran 3.20 (eşik 1.5: altındaysa 'ayırt etmiyor') -> gerçek veride rastgele yürüyüşten belirgin sık (bu ölçüde ayırt ediyor; sınama zayıf, bkz. kurgu sorunu 4).
- ÇÖL-B60: oran 4.67 (eşik 1.5: altındaysa 'ayırt etmiyor') -> gerçek veride rastgele yürüyüşten belirgin sık (bu ölçüde ayırt ediyor; sınama zayıf, bkz. kurgu sorunu 4).
Rastgele yürüyüş oynaklığı: kapılı barlarda hisse başına log getiri sapmasının dağılımından (2575 hisse; medyan 0.0531).

## 7. KONTROL LİSTESİ

| madde | durum | kanıt |
|---|---|---|
| K1 | UYGULANMAZ | getiri / eş karşılaştırması yok (yalnız tespit); ayırt etme sentetik eksi türleri ve rastgele yürüyüş sıklığıyla sınandı |
| K2 | EVET | bant ve Wref nedensel (rolling; Wref = gen[s-120..s-1]); bölge başı ve sürme kararı yalnız <= j; t = s + 59; set sayfası d.iloc[:t+1] (kapı); test: t sonrası barlar bozulunca tespit ve sayfa pikselleri aynı; olay sayfaları t'ye kadar kesik seride yeniden üretildi; 'sonra_*' sütunları sette kullanılmadı |
| K3 | EVET | H > L, Volume > 0, L > 0 olmayan bar atıldı (bt_veri) |
| K4 | EVET | bir bölge = bir olay; tarama bölge bitiminden sürer (çakışma yok, testte); set: hisse başına en çok 1 sayfa (olay / şartsız / rastgele arasında ortak hisse yok) |
| K5 | UYGULANMAZ | giriş / getiri yok |
| K6 | EVET | ABD tek kip (MUM_IZI açık kopya, USD, Kur = 1); likidite C x V x Kur; DEĞİŞİKLİK 1 veri süzgeci: görünen pencerede x3 / 1/3 kapanış sıçraması olan olay ÇÖL-B2 dışı (sayısı raporda) |
| K7 | EVET | evren bugün işlem gören ABD hisseleri: batanlar yok; yalnız tespit işi, sonuç yönü yorumlanmaz |
| K8 | EVET | sentetik her tür 40 seri (8 tür); rastgele yürüyüş 400 seri; kör set 24 sayfa (20 / 2 / 2); olay sayısı yıl yıl |
| K9 | EVET | iş tanımı (eşikler) koddan ve taramadan önce commit (ad98933; DEĞİŞİKLİK 1: 39d2897; veri süzgeci ana model mesajıyla); CB_AYAR sabit, sha raporda |
| K10 | UYGULANMAZ | metin ayrıştırma yok |
| K11 | EVET | sayım tablosu olay dosyasından testte yeniden üretildi; olay sayfaları kesik seriyle yeniden üretildi; bölge kuralı testte bağımsız kopyayla karşılaştırıldı |
| K12 | EVET | 'çöl' hükmü yok; 'dedektörün bulduğu bölgeler' (Cemal onayı bekliyor) |
| K13 | EVET | çakışma kapısı (_cakisma_kontrol_cb); yasak dosyalara dokunulmadı; commit yok (ana model atar); bt_yaz sızıntı taraması; kod değişirse çalışma zamanını yeniden başlat |
| K14 | UYGULANMAZ | öneri / gerçek para işi değil |

## 8. Uygulama notları (iş tanımını uygularken verilen kararlar)
1. Tarama her hissede 0. bardan başlar; bölge başı s = önceki bölge bitiminden sonraki ilk dar bar (gen <= 0,50 x Wref). Kapı YALNIZ s'de bakılır;
   kapıdan geçmeyen bölge de tüketilir (taslakla aynı).
2. Wref için gen[s-120 .. s-1] değerlerinin hepsi sonlu olmalı. Kapı 250 bar geçmiş ister: >= 60 barlık kapılı bölgelerin hepsinin t'si 2016-2022 içinde.
3. 'Dip kırıldı' ile biten bölgede kırılım barı yeni bir bölgenin başı olabilir (taslakla aynı). DİP s+19'da bilinir; s+20'den itibaren kapanış < DİP bölgeyi bitirir.
4. Likidite ortalaması t-19 .. t (t dahil; BOLLINGER_TOPARLANMA ile aynı), C x V x Kur. Ortanca mum boyu [s, t] üzerinden.
5. Sonradan bilinen bölge sonu ayrı sütunlarda (sonra_e, sonra_uz, sonra_bitis, sonra_e_tarih); anahtar ve PDF bunları içermez (testte denetlendi).
6. DEĞİŞİKLİK 1 ölçüleri (cb_b2_olcu; yalnız <= t): görünen pencere [s-120, t]; Y = en yüksek High - en düşük Low (pencere); ince = (en yüksek High[s..t] -
   en düşük Low[s..t]) / Y; dipte = (en yüksek Close[s..t] - pencere dibi) / Y; düşüş önce = pencerenin en yüksek High'ının İLK görüldüğü bar < s.
   Şartlar <= (eşit geçer). VERİ SÜZGECİ: pencere içindeki art arda iki kapanışın oranı > 3 ya da < 1/3 (pencerenin ilk barı ile ondan önceki bar
   arası sayılmaz). Huni sırası: ÇÖL-B60 -> veri -> ince -> dipte -> düşüş önce. colb_olay.pkl ÇÖL-B60 satırlarını tutar; ÇÖL-B2 = 'colb2' sütunu;
   'veri_supheli', 'colb2_verisiz' (süzgeçsiz B2), 'ince', 'dipte', 'dusus_once', 'hareket' sütunları var.
7. Kör set (tohum 2922): önce 20 ÇÖL-B2 olayı, sonra 2 'şartsız kalan' (ÇÖL-B60 olup ince > 0,35 ya da dipte > 0,45; veri temiz; düşüş önce şartına
   bakılmadı, iş tanımı yalnız ince / dipte diyor), sonra 2 rastgele pencere (eski kontrol tanımı + veri süzgeci: görünen pencerede sıçrama yok).
   Hisse başına 1 sayfa, üç tür arasında da ortak hisse yok; < 400 barlı hisse rastgele pencereye alınmaz. Anahtarda tür OLAY / SARTSIZ / RASTGELE.
8. Sayfa: y ekseni üst sınırı en çok Lwin + 8 x bölge yüksekliği (yüzde ekseninde); bt_ciz'in kendi sınırı (mumların en yükseği + pay) bundan
   yüksekse kesilir ve sol üst köşeye küçük 'üstü kesik' yazılır. Bantlar mum aralığını aşabilir (bt_ciz'de olduğu gibi, not yazılmaz).
   Çizim bt_ciz ile; 'soba / 1 / 2 / S' yazıları silinip 'çöl' yazılır. Kutular BT_ONAY ölçüleriyle. Ad süzgeci: kapak / sayfa sözcükleriyle aynı adlı semboller seçilmez.
9. Sentetik: ARTI ve EKSI a-d ilk raporla aynı. EKSI_f (V dönüşü): -%60 düşüş + 15 barda -%50 çöküş + dar bantlı düzenli yükseliş (+%1,2 / bar).
   EKSI_g (tepedeki raf): 300 bar sakin 100 + 120 barda 20'ye düşüş + 100 barda 44'e geniş bantlı yükseliş + 44'te 90-120 bar dar raf (kapı sağlanır).
   Karar ÇÖL-B2 ile; ÇÖL-B60 payı bilgi olarak yazılır. Rastgele yürüyüş - gerçek sıklık iki tanımla.
10. 'Gerçektekine yakın' ölçütü: gerçek / rastgele < 1,5 (BT_RAPOR ile aynı). Ek komutlar 'rapor' ve 'sha'.

## 9. Kurgu sorunları (tanım AYNEN uygulandı; ana modelin kararı için)
1. ÇÖL-B2 HÂLÂ YÜKSELEN BÖLGELERİ ALIYOR: bölge içi fiyat değişiminin ortancası +%7,8 (B60'ta +%15,9); olayların %24,6'sında +%20'den fazla
   yükseliş (B60'ta %42,4). 'İnce' ve 'dipte' ölçüleri GÖRÜNEN PENCEREYE göre: pencerede derin bir düşüş varsa (Y büyük), +%40-60'lık bir yükseliş
   bile 'ince / dipte' geçebiliyor. Sentetik kanıt: ilk V kurgusunda (-%30 çöküş, +%0,8 / bar yükseliş; bölge içinde +%41..+%60) ÇÖL-B2 kabulü
   %22,5 (eşik %10: KALDI). Öneri (ana model karar verir): bölgenin kendi yüksekliğini bölge dibine göre sınırlayan bir şart (ör. (en yüksek
   C[s..t] - en düşük L[s..t]) / en düşük L[s..t]) ya da bölge içi eğim şartı.
2. DÜŞÜŞ ÖNCE şartı gerçek veride hiçbir olayı elemedi (huni: dipte -> düşüş önce aynı sayı); ince + dipte geçen her olayda pencere zirvesi zaten s'den önce.
3. VERİ SÜZGECİ yalnız kapanıştan kapanışa sıçramayı görüyor: tek günlük High fitili sıçraması (kapanış normal) süzgeçten geçer; levhada fitille +%500'e
   çıkan bir sayfa var (y ekseni kesildiği için okunur kaldı).
4. Rastgele yürüyüş sınaması zayıf (sabit oynaklık; gerçek hisselerde oynaklık rejimi kendiliğinden daralma üretir): oranlar ÇÖL-B2 3,20 / ÇÖL-B60 4,67.
5. Rastgele pencere (eski kontrol) görsel olarak kolay ayırt edilir; 'şartsız kalan' sayfalar daha zor taban verir.
6. Evren bugün işlem gören hisseler (K7); yalnız tespit işi olduğu için yönü yorumlanmaz.

## 10. HATA
1. (kendi; süreç / SAPMA riski) Sentetik üretici kurgusu ölçüm görüldükten sonra değiştirildi (eşikler değişmedi):
   a) ilk rapor: ARTI (zirve düşüşün ortasına kayıyordu: %85 -> %100), EKSI_b (eğilim payı yok, tanım gereği daralıyordu: %22,5 -> %5),
      EKSI_d (patlama Wref'e göre küçük: %90 -> %0), EKSI_c / d (bölge başı ve kırılım barı kaydı yanlıştı; özellik testi yakaladı).
   b) DEĞİŞİKLİK 1: EKSI_f ilk kurgusu (-%30 çöküş, +%0,8 / bar) ÇÖL-B2'de %22,5 kabul verdi (KALDI). Kurgu daha belirgin V'ye (-%50 çöküş,
      +%1,2 / bar) çevrildi -> %10,0 (eşiğin TAM SINIRI). İlk kurgu EKSI_f1 adıyla raporda ve testte (strict xfail) duruyor; sonuç kurgu sorunu 1'in kanıtıdır.
   Bağımsız denetçinin üretici kurgusuna bakması önerilir.
2. (kendi) Eşik sınırında kalan sonuçlar: EKSI_f %10,0; rastgele yürüyüş testi sabit oynaklık 0,03'te ÇÖL-B60 %10,0.
3. (kendi) test_veri_supheli ilk sürümünde tam 3 kat sınamasında kayan nokta (3x / x > 3) hatası; 2,99 kat seviye kaymasıyla düzeltildi (kod değil test hatası).
4. (iş tanımı) Kurgu sorunları bölüm 9'da.

