ÖN UÇUŞ KONTROLÜ (zorunlu; hata defterinden): kod yazmaya başlamadan önce oku, ön kayıt dosyasına KONTROL LİSTESİ tablosunu (`python IZ_KARNE.py kontrol`) doldurarak koy, raporunda 'HATA' başlığıyla bulduğun her hatayı ayrı listele.
- K1 kontrol grubu: Eşler aynı giriş günü, aynı momentum x likidite hücresi, aynı giriş / çıkış geometrisi mi; taban rastgele olay sağlamasıyla (200 eş portföy) mi? Mekanik üstünlük (sinyal tanımının kendiliğinden ürettiği fark) dışlandı mı? [geçmiş: 22 kez (H005, H006, H026-H032, H055, H064, H100...)]
- K2 geleceğe bakma: Her girdi alanının bilgi tarihi <= karar günü ve bu KODDA mekanik denetleniyor mu? Satır tarihi mi (sayfa / haber tarihi değil)? Etiket, evren listesi, sektör karar günündeki haliyle mi? [geçmiş: 12 kez (H003, H016, H034, H051, H130...)]
- K3 geçerli bar: H>L ve V>0 olmayan bar sinyal ya da ölçü üretmiyor mu; hacim 0 gün fiyatı bayat sayılıyor mu; seans açıkken yarım bar atılıyor mu? [geçmiş: 2 kez aynı hata (H004, H037), H134, H141]
- K4 tekilleştirme: Aynı hissede olay 60 günde bir mi; n bağımsız olay sayısı mı; aynı işlem bir kez mi sayılıyor; ortalama yanında medyan var mı? [geçmiş: H006 (n 4-5 kat şişkin), H014]
- K5 giriş fiyatı: Giriş = sinyalden (yayın saatinden) sonraki ilk işlem fiyatı mı (ertesi açılış), sinyal günü kapanışı değil mi? [geçmiş: H005, 60 gün ufuk itirazı]
- K6 veri birimi: Fiyat tek kipte mi (ekran fiyatı ya da düzeltilmiş, karışık değil); birim (lot / TL, peni / sterlin, 100x), bölünme marjı (12.03.2020 öncesi +-%20), bedelsiz denetlendi mi; yeni pazar birim denetiminden geçti mi? [geçmiş: veri 34 satır (H007, H017, H060...)]
- K7 hayatta kalma: Evren bugünün listesi mi? Batanlar / kottan çıkanlar yoksa raporda yazılı ve sonuç 'yukarı yanlı' okunuyor mu? [geçmiş: 8 kez (H008, H057, H142...)]
- K8 örneklem ve dönem: n < 30 'örneklem yetersiz' ve olaylar tek tek listeli mi; iki alt dönem aynı yönde mi; çoklu karşılaştırma BH ile mi; küçük örneklemden 'bulgu' denmiyor mu? [geçmiş: H010, Ç169 n 11, K1 / K2 n < 30]
- K9 ön kayıt: Tanım + eşik sözlüğü + kod sha ön kayıtta; ön kayıt commit zamanı < koşu zamanı; sonuçtan sonra yalnız gösterim değişti, aksi SAPMA; eşik sonuca göre oynanmadı mı? [geçmiş: H079, H097 (ön kayıt geç commit)]
- K10 ayrıştırma: Ham kaynaktan rastgele >= 3 satır elle doğrulandı mı; haber türü (günlük / aylık / dönemsel), kurum etiketi (çok kurumlu haber), kenar kuşağı çöpü, güncelleme damgası, kurum adı hisse satırı dört ayrı denetim maddesi olarak kontrol edildi mi? [geçmiş: 5 kez tek günde (H128-H132, H136)]
- K11 yeniden üretim: Raporlanan >= 2 hücre satır dosyasından bağımsız kodla yeniden üretildi mi; metindeki sıra / tarih / sayı ham kayıtla aynı mı? [geçmiş: H136 (PEKGY 1. / 4.), H137 (blok filtresi)]
- K12 ifade: Fiyat değişimi ile gerçekleşen kâr / zarar ayrı mı; aracı kurum akışı ile kurum pozisyonu ayrı mı; 'anlamlı / ters / iz / emare' sözü yalnız bu liste geçince mi; sayı ile yorum ayrı cümlede mi? [geçmiş: yanlış yorum 16 satır (H133, H135...)]
- K13 süreç: Çakışma kapısı korundu mu; kod değiştiyse 'çalışma zamanını yeniden başlat' yazıldı mı; e-posta / anahtar sızıntı taraması yapıldı mı; kota / ücret / yeni dal Cemal onayıyla mı; yasak defter dosyalarına dokunulmadı mı? [geçmiş: süreç 21 satır (H019, H021, H143...)]
- K14 boyut (gerçek para): Öneri işinde boyut tavanı, zarardaki isme ekleme yasağı, olay bazlı çıkış ve 2x kuralı alımdan önce yazılı mı; taban oranlar (10x ~%1) yazılı mı? [geçmiş: karar-boyut 6 satır (H012, H013)]

# SERT YÜKSELİŞ: GERİYE VE İLERİYE (8 Aralık 2026) — İŞ TANIMI VE ÖN KAYIT

Cemal (8 Aralık 2026): "Bütün izleri ben görüyorum, sen ölçünce iz yok olur; bu nasıl? Bütün sert yükselişleri takip et. DIOD dönerken küçük mum, Bollinger sıkışması, dip savunması, her şey var mı yok mu?"

SORU: (G) GERİYE: bütün sert yükselişlerin öncesinde Cemal'in üç işareti (küçük mum, Bollinger sıkışması, dip savunması) ne sıklıkta var? (İ) İLERİYE: bu üç işaret varken sert yükseliş olasılığı, işaret yokken (aynı gün, aynı tür hisse) olasılıktan büyük mü; sert düşüş olasılığı ne? İki sayının farkı "göz görüyor, ölçüm kayboluyor" sorusunun yanıtıdır: geriye bakınca işaret çok yükselişin öncesinde görülür; aynı işaret yükselmeyen hisselerin öncesinde de aynı sıklıkta varsa ileriye bakınca ayırmaz.

TANIMLAR (Cemal'in üç sözü, DEFTERDE ZATEN YAZILI en basit yazımlarıyla; yeni eşik yok):
- F1 KÜÇÜK MUM (5 Aralık 2026, KÜÇÜK MUM v3 günlük şartı G5_MED): son 5 geçerli barın mum boyu (H - L) / C ortancası <= 0,75 x o 5 bardan önceki 120 geçerli barın ortancası.
- F2 BOLLINGER SIKIŞMASI (7 Aralık 2026, Ç348 tanımı): BW_t = 4 x std20(C) / SMA20(C); BW_t, son 250 barın (t dahil) BW değerlerinin en dar çeyreğinde (yüzdelik <= 0,25).
- F3 DİP SAVUNMASI (4 Aralık 2026, Ç328 ortak yazım adayı): son 20 geçerli bar 10 / 10 bölünür; ikinci yarının en düşük Low'u >= 0,99 x ilk yarının en düşük Low'u.
- ÜÇLÜ = F1 VE F2 VE F3 (birincil).
- BİLGİ: F4 YER (tepeden en az %20 aşağı: C_t <= 0,80 x son 250 barın en yüksek kapanışı); ÜÇLÜ VE F4; ARALIK (15 Aralık - 5 Ocak arası günler; tatil sakinliği) ve ÜÇLÜ ARALIK HARİÇ.
- ÖRNEK (tanım yazılmadan önce sayıya döküldü; ana model, 8 Aralık): DIOD 2025-12-31: F1 son 5 bar mum boyu / önceki 120 ortancası yaklaşık 0,44 (EVET); F2 BW %7,5, son 250 barın yüzdelik 0,004 (EVET; yılın en darı); F3 dipler 49,50 / 49,13 (oran 0,9925; EVET, sınırda); F4 49,34 / 65,74 = 0,75 (EVET). Sonrası: 60 barda en yüksek kapanış 78,00 (+%58). Asıl dipte (2025-11-20, 42,36) F3 EVET, F1 ve F2 HAYIR (bant 7 Kasım bilanço düşüşünden sonra yılın en geniş %10'unda). DIOD ölçüm örnekleminden ÇIKARILIR; ayrı satırda yazılır.

VERİ: ABD paneli `$SCR/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl` (sha 5b7d29c7; 2013 - 2026-08-31; yalnız yaşayan hisseler); ortak cetvel iz_ara_cetvel.py 1.1 kuralları (Adj Close oranları, geçerli bar Volume > 0 ve High > Low, x3 veri kuşkusu atılır). Evren t gününde: L evreni (DV20 >= 500 bin $), t'ye kadar en az 370 geçerli bar. KARAR GÜNLERİ: her hissenin her haftasının son geçerli barı, 2014-01-01 .. 2026-05-29 (60 bar ileri pencere 2026-08-31 içinde kalır). Özellikler yalnız t ve öncesinin verisinden.

SONUÇLAR (yalnız sonuç sütunu; baz = t+1 açılışı AO):
- Y50 (birincil yukarı): t+1 .. t+60 en yüksek kapanış >= 1,5 x AO.
- D33 (birincil aşağı; ayna): t+1 .. t+60 en düşük kapanış <= 0,667 x AO.
- BİLGİ: önce +%20 / önce -%20 (60 barda hangisi önce); Y100 (120 barda +%100); 60 bar getirisi.

ÖLÇÜLER:
- İLERİYE KAT (birincil): hücre = aynı karar günü x OYN beşte biri (250 bar günlük log getiri std'si, kesit) x LİK yarısı (DV20). KAT_Y = P(Y50 | ÜÇLÜ) / ağırlıklı P(Y50 | ÜÇLÜ değil, aynı hücre) (ağırlık = hücredeki ÜÇLÜ sayısı); KAT_D aynı biçimde D33 ile. Karar ayına göre kümeli bootstrap (2.000, tohum 1) %95 aralık. Aynı ölçü F1, F2, F3, ÜÇLÜ VE F4, ÜÇLÜ ARALIK HARİÇ için BİLGİ. Dönem kırılımı 2014-17 / 2018-22 / 2023-26.
- GERİYE PAY (betimleme): SERT YÜKSELİŞ OLAYI = Y50 tutan karar günlerinden her hissede bir öncekinden en az 13 hafta sonra gelen ilki; bu olayların ÜÇLÜ payı (ve F1, F2, F3 payları); aynı hücrelerdeki Y50 tutmayan karar günlerinin ÜÇLÜ payı; oran (olabilirlik oranı). Bütün karar günlerinde ÜÇLÜ payı (taban).
- BİLGİ: ÜÇLÜ olaylarının (hissede 60 barda bir) ortak cetvel 60 gün FARK'ı (ay kümeli bootstrap), karşılaştırma için.

KARAR (sonuç görülmeden; ÜÇLÜ, birincil):
| KAT_Y alt uç > 1 | KAT_D üst uç < 1,25 VE KAT_Y / KAT_D alt uç > 1 | dönemlerde KAT_Y üst uç < 1 olan yok | KARAR |
|---|---|---|---|
| EVET | EVET | EVET | YÖNLÜ YUKARI ADAY (İZ için ileri test) |
| EVET | HAYIR (KAT_D alt uç > 1) | | SERT HAREKET, YÖN YOK (Cemal 6 Aralık: "fiyat çıkınca sert sıçrar, yukarı veya aşağı") |
| HAYIR, KAT_Y üst uç < 1,25 | | | AYIRMIYOR (işaret sert yükselişten önce de, yükselmeyenden önce de aynı sıklıkta) |
| HAYIR, KAT_Y üst uç < 1 VE KAT_D üst uç < 1 | | | SAKİNLİK (işaret sonrası sert hareket DAHA AZ) |
| öteki | | | ÖLÇÜLEMEDİ |
Anlamlı etki: KAT 1,25. ÜÇLÜ olay (tekil) n < 300 ise ÖLÇÜLEMEDİ.

PLASEBO (gerçek sonuçtan önce): her hücrede ÜÇLÜ etiketi aynı sayıda rastgele karar gününe dağıtılır (200 tekrar); KAT_Y ve KAT_D ortalaması 1 ± 0,03 ve "alt uç > 1" payı <= %10 değilse ölçü kusurlu: ÖLÇÜLEMEDİ (CETVEL KUSURLU). SENTETİK TEST: yapay seride gömülü ÜÇLÜ + sonrasında +%60 yolu yakalanır; özellikler t'den sonraki fiyat değişince değişmez (kesme testi, gerçek veride 3 kesim, fark 0).

GÖZ KAPISI (25 Kasım ve 8 Aralık kuralı; SONUÇ OKUNMADAN): ajan tohumlu rastgele 12 ÜÇLÜ karar gününün ve 12 ÜÇLÜ VE F4 karar gününün adsız, tarihsiz, t gününde kesik grafiğini (son 120 bar; DOĞRUSAL eksen; gri Bollinger(20, 2); mum) levhaya koyar ve DURUR. Ana model bakar: Cemal'in tarifine (dip savunması olan, mumları küçülmüş, bandı daralmış bölge; DIOD Aralık rafı gibi) benzeyenler yarının altındaysa tanımın adı konmuş kusuru yazılır ve ÖLÇÜM ÖNCE EK ÖN KAYITLA DÜZELTİLİR; yarı ya da üstündeyse ölçüm koşar. Ana modelin yargısı commit edilir.

GÖSTERİM (7 Aralık kuralı; ölçümden sonra): ÜÇLÜ olaylarından tohumlu rastgele 100 (60 sayfa düzeni); 1. bölüm adsız, sonrasız, t'de kesik, ✓ / ✗ kutulu ("bölge Cemal'in üç işareti mi"); 2. bölüm aynı numarayla sol = t'ye kadar, sağ = sonrası (gösterimdir, ölçüm değildir). Grafikler doğrusal eksen + gri Bollinger. Anahtar ayrı json.

DIOD (ayrı; ölçüm örnekleminde yok): (a) yukarıdaki sayıların koddan yeniden üretimi; (b) DIOD'un 2014 - 2026 geçmişinde ÜÇLÜ'nün kaç kez tuttuğu ve her birinden sonra Y50 / D33; (c) Cemal'in ekranı gibi grafik (Ekim 2025 - Haziran 2026 yakın plan; doğrusal eksen; gri Bollinger; raf ve dip işaretli; "gösterim, sonrası görünür" notlu) PNG. (d) TATİL KONTROLÜ: her yılın 31 Aralık'ında (ya da son işlem gününde) L evreninde F2 ve F1 tutan hisse payı, yılın öteki karar günlerinin ortalama payıyla yan yana.

TESLİM: kod `arastirma_cikti/iz_ara/iz_ara3_sert.py` (tek dosya; çakışma kapısı; komutlar `test`, `ozellik`, `levha`, `plasebo`, `kos`, `diod`, `goster`), `test_iz_ara3_sert.py`, `IZ_ARA3_SERT_KONTROL.md` (kontrol tablosu, EVET / UYGULANMAZ + kanıt; ölçüm başında `IZ_KARNE.ik_kontrol_kapisi`), rapor `IZ_ARA3_SERT_RAPOR.md` (BULGU, GERİYE, İLERİYE, DÖNEMLER, PLASEBO, DIOD, TATİL, SINIRLAR, KONTROL LİSTESİ, HATA), `iz_ara3_sert_sonuc.json`, levha ve gösterim dosyaları `arastirma_cikti/iz_ara/sert/` altında (PNG / PDF; ham veri yok).
YASAK: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, iz_ara_cetvel.py değişmez; commit / push yok; e-posta / anahtar yazılmaz. Ara sonuca bakıp tanım / eşik değiştirmek yasak.
Dil: Türkçe, düz sayı; "kesin", "garanti" yok.
