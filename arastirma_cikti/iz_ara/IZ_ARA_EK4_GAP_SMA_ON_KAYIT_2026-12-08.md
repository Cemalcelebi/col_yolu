# İZ ARAMA DEVRİ 1e — EK ÖN KAYIT 4 (8 Aralık 2026): ORTALAMANIN (SMA) ÜSTÜNE BOŞLUKLU (GAP'Lİ) AÇILIŞ

Bu ek IZ_ARA_IS_TANIMI_2026-12-07.md'nin devamıdır; oradaki ORTAK KURALLAR (yasaklar, ağ, sıra, kontrol kapısı K1-K14, dil) aynen geçerlidir. Ölçümden ÖNCE commit edilir; tanım, eşik ve yön sonuca göre değişmez. Uygulanamayan şey "UYGULANAMADI + neden" diye yazılır.

## Neden
Cemal, 8 Aralık 2026, iki BBIO günlük grafiğiyle (imleç 30 Ekim 2026 ve 15 Ekim 2026): "Burdaki SMA üstüne GAP li açılış bir sinyal bence". Bu ölçülmemiş bir tezdir; defterde boşluk + ortalama ölçümü yok (Ç03, Ç151, Ç318 başka sorulardı). Soru: önceki gün ortalamanın altında kapatan hisse, ertesi gün boşlukla ortalamanın ÜSTÜNDE açarsa, sonraki 15 mumda aynı bağlamdaki benzer hisselerden iyi gidiyor mu? Devrin 23. birincil sınamasıdır (çoklu sınama sayısına girer).

## Cemal'in örneği (ana model ölçtü; Yahoo, düzeltilmemiş; BİLİNEN CEVAP)
- BBIO 2026-10-30: önceki kapanış 70,73; açılış 72,85 (boşluk +%3,0); 200 günlük ortalama (önceki güne kadar) 72,76; 50 günlük 70,43; 20 günlük 67,19. Önceki kapanış yalnız 200 günlüğün altında: A200 ATEŞLER; A50 ve A20 ATEŞLEMEZ. Önceki günün en yükseği 73,05 > açılış: bu yüzden "açılış önceki en yükseğin üstünde" şartı KONMADI (örnek kapıdan kalırdı).
- BBIO 2026-10-15: önceki kapanış 64,94; açılış 65,67 (boşluk +%1,1); 20 günlük ortalama 66,19; kapanış 67,13. Açılış ortalamanın altında, kapanış üstünde: K20 ATEŞLER; A20 ATEŞLEMEZ.
- Kapı: kod, ayrı indirilen BBIO serisinde (Yahoo, 2025-06-01 .. 2026-12-08; IA_SCR/gap/bbio.csv) bu dört cevabı vermezse ölçüm KOŞMAZ; sayılar raporlanır. BBIO örneği kriz kesiğinden (2026-08-31) sonradır, ölçüm örneklemine girmez.

## Sabit tanımlar
- Seriler: bölünme ve temettü düzeltmeli açılış / en yüksek / en düşük / kapanış (geriye düzeltme; iki geçmiş gün arasındaki oran yalnız aradaki olaylara bağlıdır). Geçerli bar: hacim > 0 ve en yüksek > en düşük. SMA_N(t-1) = t-1 dahil son N geçerli kapanışın ortalaması (N dolmadan olay yok). Boşluk g = açılış(t) / kapanış(t-1) - 1.
- BİRİNCİL OLAY A200: kapanış(t-1) < SMA200(t-1) VE g >= +%1,0 VE açılış(t) > SMA200(t-1). İKİNCİL: A50, A20 (aynı tanım, N = 50, 20).
- Evren ve dönem: ABD = SCR/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl (3.749 yaşayan hisse; 2013 .. 2026-08-31); AVRUPA = /tmp/veri/V_AVR.pkl (581 hisse; yerel para; işlem değeri Kur ile EUR; 2026-08-31'de kesilir). Likidite (t-1'de): son 20 günün işlem değeri ortancası >= 1 M$ (AVR: 1 M EUR) ve kapanış >= 1 (yerel birim). Hücreler: ABD 2014-17, 2018-22, 2023-26; AVR 2016-19, 2020-22, 2023-26. BIST ölçülmez (temiz günlük panel yok; V_BIST kusurlu).
- Tekilleştirme: aynı hissede, aynı olay ailesinde önceki olaydan sonraki 15 işlem günü içinde gelen olay atılır. t+16. geçerli bar yoksa olay ölçülmez (sayısı yazılır).
- Giriş = t+1 açılışı. KARAR ÖLÇÜSÜ M2r (yapı ölçümü, 15 mum): z = ln(kapanış(t+15) / açılış(t+1)) / (s60 x kök 15); s60 = t-1'e kadar son 60 günlük getirinin standart sapması; M2r = z'nin kendi eşleri içindeki yüzdelik sırası - 0,50. Yön: YUKARI. Anlamlı etki +0,10.
- Eş (aynı bağlamdaki ikiz): aynı pazar, aynı gün, likit, kapanış(t-1) < SMA_N(t-1), aynı s60 beşte biri, aynı uzaklık dilimi (d = kapanış(t-1) / SMA_N(t-1) - 1: d >= -%5; -%5 > d >= -%10; d < -%10), o gün ve önceki 15 günde hiçbir A olayı yok. En az 5 eş; yoksa önce uzaklık dilimi, sonra oynaklık dilimi (komşu) gevşetilir; yine yoksa olay atılır (sayısı yazılır).
- İstatistik: küme = giriş ayı; bootstrap 2.000; birleşik = bütün hücreler, olay ağırlıklı.

## Sıra (değişmez)
1. Kontrol kapısı (K1-K14 tablosu; IZ_ARA_GAP_KONTROL.md). 2. BBIO bilinen cevap kapısı. 3. Olay tablosu (getiri okunmadan; aile x pazar x hücre sayıları; atılan olay sayıları) + kimlik kopyaları (IA_SCR/gap/olay_<aile>_kimlik.csv: yalnız pazar, sembol, t). 4. Sentetik test: gömülü olay yakalanır; üç negatif (boşluk var geçiş yok; geçiş var boşluk < %1; önceki kapanış zaten üstte) yakalanmaz; kesme testi (rastgele 200 olayda t'den sonrası silinince olay aynı). 5. PL1: her olay yerine aynı gün kendi eş havuzundan rastgele bir hisse, aynı ölçü, 200 tekrar; TEMİZ = |ortalama M2r| <= 0,005 VE "alt uç > 0" payı <= %10. 6. Kalibrasyon: PL1 olaylarının 15 mum getirisine +%3 ve +%5 gömülür (yakalama oranı) ve etkisiz kol (yanlış alarm). 7. PL2: aynı hisse, olaysız rastgele gün (kapanış(t-1) < SMA_N; hissenin her olayından en az 30 gün uzak), aynı ölçü; "gerçek - PL2". 8. Gerçek ölçüm BİR KEZ. 9. Olasılık tablosu, portföy, bilgi kolları. 10. Rapor.

## Karar şartları (A200; ajan önerir, ana model verir)
(a) birleşik M2r'nin ay kümeli %95 alt ucu > 0; (b) n >= 30 olan hiçbir hücrede üst uç < 0; (c) PL1 temiz; (d) gerçek - PL2 farkının alt ucu > 0; (e) KULLANILABİLİRLİK: ham 15 mum getirisinde (olay - eş ortalaması) farkının ay kümeli alt ucu > 0 VE olay ortancası > 0 VE 10 yuvalı portföy (giriş t+1 açılış, 15 mum tut; yuva doluysa olay atlanır) toplam getirisi, her olay yerine aynı gün eş havuzundan rastgele hisse alınan 200 portföyün %90'ından büyük (portföy ayrıca olay sırası karıştırmalı aralıkla yazılır); (f) en kalabalık takvim ayı çıkınca birleşik M2r işareti aynı VE en büyük 10 olay çıkınca ham fark işareti aynı.

| Durum | Etiket |
|---|---|
| (c) HAYIR | ÖLÇÜLEMEDİ (CETVEL KUSURLU); öteki şartlara bakılmaz |
| (a), (b), (d), (e), (f) hepsi EVET | ADAY (Avrupa ölçülemediyse ABD-ADAY); iz için ileri test |
| (a) ve (b) EVET; (d), (e), (f)'den en az biri HAYIR | GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL (kalan şart yazılır) |
| (a) EVET; (b) HAYIR | TUTMADI (bir dönemde açıkça ters) |
| (a) HAYIR; birleşik üst uç < 0 | TERS (yeni iddia; ayrı ön kayıt ister) |
| (a) HAYIR; 0 <= üst uç < +0,10 | TUTMADI (o büyüklükte üstünlük yok) |
| (a) HAYIR; üst uç >= +0,10 | ÖLÇÜLEMEDİ |

A50 ve A20 aynı tabloyla ayrı ayrı etiketlenir; birincil A200 tutmaz da ikincil tutarsa sonuç BİLGİ'dir (çoklu sınama; ayrı ön kayıtla yeniden sınanır).

## Olasılık tablosu (A200, A50, A20; olay / eş yan yana; mutlak paylar)
15 mumda: önce +%10 gören, önce -%10 gören, hiçbiri; 15. mum getirisinin ortalaması, ortancası, artıda biten pay. 60 günde: +%20 gören, -%20 gören; 60. gün ham fark ve aralığı. 250 günde (verisi yeten olaylar): +%100 gören, -%50 gören.

## Bilgi kolları (karar değil; her biri n, M2r ve aralığı, ham 15 mum olay / eş)
B1 HEPSİ: açılış üç ortalamanın da üstünde, önceki kapanış en az birinin altında. B2 KAPANIŞ biçimi K20 / K50 / K200: g >= +%1, açılış(t) <= SMA_N(t-1), kapanış(t) > SMA_N(t-1). B3 ayrıştırma: KS200 = boşluksuz geçiş (g < %1; kapanış(t-1) < SMA200; kapanış(t) > SMA200) ve KG200 = geçişsiz boşluk (g >= %1; kapanış(t-1) < SMA200; açılış ve kapanış(t) < SMA200), her biri kendi eşlerine karşı (boşluğun ve geçişin ayrı katkısı). B4 doz: g %1-2, %2-5, > %5; g / s60 < 0,5, 0,5-1, 1-2, > 2. B5 gün t hacmi / önceki 20 gün ortalaması >= 1,5 olan / olmayan. B6 bilanço günü (ABD; [t-1, t] içinde 8-K kalem 2.02; IA_SCR/veri/sec_bildirim.parquet uygunsa) olan / olmayan. B7 gün t kapanışı SMA200'ün üstünde kalan / altına dönen; yeşil / kırmızı mum. B8 açılış üst Bollinger bandının (20; 2; t-1) üstünde olan / olmayan. B9 SMA200 yükselen / düşen (t-1 ile t-21 karşılaştırması). B10 işlem değeri >= 5 M$. B11 giriş = gün t kapanışı (aynı ölçü). Bilgi kolundan seçilen sayı sonuç değildir.

## Çıktılar
- Ölçüm: arastirma_cikti/iz_ara/iz_ara_gap.py (tek dosya; test / kos komutları; ortak cetvel modülü DEĞİŞTİRİLMEZ, bu ölçü 15 mumluk olduğu için cetveli kendi dosyanda yaz), IZ_ARA_GAP_KONTROL.md, IZ_ARA_GAP_RAPOR.md (BULGU TABLOSU: aile x pazar x hücre n; birleşik M2r ve aralık, p; hücreler; PL1; kalibrasyon; gerçek - PL2; ham 15 mum olay ortalama / ortanca, eş ortalaması, fark ve aralık; portföy; şartlar (a)-(f) tek tek EVET / HAYIR; önerilen etiket; olasılık tablosu; bilgi kolları; BBIO kapısı; SINIRLAR; HATA), iz_ara_gap_sonuc.json. Satır dosyaları IA_SCR/gap/ (repoya girmez).
- Denetçi (bağımsız; raporu ve ölçüm kodunu OKUMAZ; yalnız bu ön kayıt, iş tanımı, ham paneller ve kimlik kopyaları): kendi koduyla (iz_ara_gap_denetim.py) (1) BBIO dört cevabı; (2) A200 / A50 / A20 olay listesini ham veriden kendisi kurar, kimlik kopyasıyla karşılaştırır (ortak / fazla / eksik); (3) birleşik M2r, hücreler ve ham 15 mum farkını yeniden hesaplar; (4) geleceğe bakma: SMA ve s60 yalnız t-1'e kadar mı, giriş t+1 açılış mı, kesme testi; (5) çürütme: en kalabalık ay hariç, en büyük 10 olay hariç, yalnız >= 5 M$ evren, bölünme günlerinde sahte boşluk var mı (|g| > %40 olayların listesi); (6) şartlar (a)-(f) ve etiket; sonuç json'u EN SON açılır. Çıktı: IZ_ARA_GAP_DENETIM.md, iz_ara_gap_denetim.json. Ayrıştığı her sayı HATA başlığında.

## Sınırlar (rapora aynen yazılır)
ABD evreni yalnız yaşayan hisselerdir (batanlar yok; 15 mumluk ufukta etkisi küçük ama var). Avrupa yalnız bugünün endeks üyeleri. Açılış fiyatı tek baskıdır; gerçek alım t+1 açılışında kayma taşır (maliyet düşülmedi; ayrıca yazılır). Düzeltilmiş seride ortalama, o gün ekranda görülen düzeltilmemiş ortalamadan temettü kadar farklı olabilir. Sonuç bir olasılık tablosudur; öneri değildir.
