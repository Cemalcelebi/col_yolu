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

# İZ ARAMA DEVRİ 6 EK 2 (9 Aralık 2026) — MAKİNE: 'BU HİSSE ŞU AN BANDA UYUYOR MU' ÖĞRENİLEBİLİR Mİ: İŞ TANIMI VE ÖN KAYIT

Gerekçe: Cemal (9 Aralık 2026, Bollinger ölçümü sürerken; sonuç kendisine yazılmadan önce): "Ama her hisse zaman periyodik bir düzen u k bazen günlük bazen 4 saatlik band takibi yaparken bazen haftalık bir kuralı baglanilirmi bunu listim makina öğrenmesi yaptirsaydik çöl şunu bunu yara çöl oluşunca bir periyodik bolinger salınımı var bence bu şekilde bir kurala baglasaydii şimdi bayağı bir ustalaşmıştik makina tam öğreneceği şey deyip mi?"
ANA MODELİN OKUMASI: (a) hisseler banda farklı periyotlarda uyar (günlük / 4 saatlik / haftalık) ve bu değişir; (b) çöl (dar, yatay bölge) oluşunca periyodik Bollinger salınımı başlar; (c) bunu makine (LSTM) öğrenebilir.
BU ÖN KAYIT BOLLINGER ÖLÇÜMÜNÜN (ön kayıt 44570aa) SONUCU GÖRÜLMEDEN YAZILDI. Girdi olarak o ölçümün işlem tablosunu kullanır.

SORU: Bollinger salınım işlemlerinde (C2 YAKIN yazımı), sinyal gününde bilinen özelliklerle işlemin iyi biteceği önceden ayırt edilebiliyor mu; makinenin seçtiği işlemler hiç görmediği dönemde benzer hisseden ve basit kuraldan iyi mi?
TEK BİRİNCİL: M-B (ağaç modeli). M-A (doğrusal taban) ve M-C (LSTM) aynı tabloda BİLGİ'dir; M-C geçip M-B geçmezse sonuç 'bilgi; ayrı ön kayıtla yeniden sınanır'. p'yi BH ailesine YALNIZ ana model koyar.

SIRA (değişmez): (1) `IZ_ARA7_MAKINE_KONTROL.md`; her komutun başında `IZ_KARNE.ik_kontrol_kapisi`. (2) Özellik tablosu (sınama dönemi sonuçları OKUNMADAN; özellik kesme testi). (3) Sentetik test. (4) Eğitim + eğitim içi doğrulama (yalnız 2014-19). (5) Karıştırma plasebosu ve kalibrasyon. (6) `kos` TEK KEZ: sınama dönemi (kos_yapildi.txt). (7) Rapor. Sınama dönemine ait hiçbir sonuç (6)'dan önce basılmaz; ayar sınama dönemine bakılarak yapılmaz.

ORTAK: SCR = /tmp/claude-0/s/332912054668/scratchpad; IA_SCR = $SCR/iz_ara; çıktı `$IA_SCR/t7m/`. Girdi: `$IA_SCR/t7b/islem_C2.parquet` (işlem: sembol, sinyal_gunu, giris_gunu, cikis_gunu, r, sure, acik, x3, k3, k2, es_ort, n_es, fark), `$IA_SCR/t7b/hl.npz` (Hf, Lf), cetvel paneli (`iz_ara_cetvel.py` 1.1; DEĞİŞTİRİLMEZ); bant ve sinyal işlevleri `iz_ara7_boll.py`'den içe aktarılır (değiştirilmez). Paket kurulumu (pip) serbest; başka ağ isteği yok. Bellek en çok 6 GB.

BİRİM: C2 işlemleri (x3 günü olmayan; eş ortalaması olan). HEDEF DEĞİŞKEN: y = işlemin EŞLİ FARKI (fark).
BÖLME: EĞİTİM = giriş günü 2014-01-02 .. 2019-12-31 ve çıkış günü <= 2020-06-30 (sonrası atılır); eğitim içi DOĞRULAMA = giriş 2018-01 .. 2019-12 (ayar yalnız burada seçilir; sonra model 2014-19'un tamamıyla yeniden eğitilir). AMBARGO = 2020 (kullanılmaz). SINAMA = giriş günü 2021-01-04 .. 2026-05-29.

ÖZELLİKLER (liste SABİT; hepsi sinyal günü t ve öncesinden; t'den sonra kapanan işlem bilgisi kullanılmaz):
- Günlük: bant genişliği (ÜST - ALT) / ORTA; genişliğin son 250 gündeki yüzdelik sırası; KONUM(C_t); ORTA'nın 20 günlük değişimi; C / 200 günlük ortalama - 1; 200 günlük ortalamanın 60 günlük değişimi; 250 günün en yüksek kapanışından düşüş; son 125 günün en düşük kapanışından uzaklık (% ve gün); oyn60; mom60; log(dv20); son 60 günün (en yüksek - en düşük kapanış) / ortanca (kutu yüksekliği); son 60 günün net değişimi; hacim oranı (son 5 gün / son 60 gün); sinyal mumunun gövdesi (%); son alt temas gününün alt fitili (%); alt temastan sinyale gün.
- BANDA UYMA GEÇMİŞİ (Cemal'in 'her hissenin düzeni' sözü; yalnız t'den ÖNCE KAPANMIŞ C2 işlemleri): son 250 günde kapanmış işlem sayısı; kazanan payı; ortalama getirisi; son işlemin getirisi ve süresi; alt temastan üst temasa geçen sürelerin ortancası ve değişim katsayısı (düzenlilik); işlem yoksa 'yok' göstergesi.
- Haftalık (t'den önce TAMAMLANMIŞ son hafta; haftalık kapanıştan Bollinger(20, 2)): haftalık KONUM; haftalık bant genişliği ve son 104 haftadaki yüzdelik sırası; son 52 haftada haftalık bantta alt -> üst salınım sayısı.
- 4 SAATLİK: UYGULANAMADI (uzun geçmişli saatlik veri elde yok; ücretsiz kaynak yalnız son iki yıl); ölçülmez, raporda yazılır.
- Piyasa: L evreni eşit ağırlıklı günlük getirisinin son 20 gün toplamı; L evreninde C > 200 günlük ortalama olan hisse payı; o gün L evreninde AL SİNYALİ veren hisse payı.
- ÇÖL İÇİ vekili (bilgi satırı için; özellik olarak da girer): kutu yüksekliği o günün L evreninde en dar beşte birde VE 250 günün tepesinden düşüş <= -%25.

MODELLER (tohum sabit):
- M-A: standartlaştırılmış özelliklerle ridge regresyon (alpha 1,0).
- M-B: sklearn HistGradientBoostingRegressor; ızgara SABİT: max_depth {3, 5} x max_iter {200, 400}; learning_rate 0,05; min_samples_leaf 200; seçim eğitim içi doğrulamada ortalama kare hata.
- M-C: LSTM (torch kurulabilirse): son 60 günün dizisi [günlük getiri, KONUM, bant genişliği, hacim / 60 günlük ortalama hacim] + yukarıdaki sabit özellikler; tek katman 32 birim; en çok 8 tur; doğrulamada erken durdurma; 3 tohum ortalaması; hedef ve özellikler eğitim dönemi istatistikleriyle ölçeklenir. Kurulamaz ya da eğitim 45 dakikayı aşarsa UYGULANAMADI yazılır (eğitim örneklemi tohumlu rastgele 200 bin işleme indirilebilir; yazılır).
SEÇİLEN: modelin tahmini, EĞİTİM dönemindeki kendi tahminlerinin 80. yüzdeliğini aşan sınama işlemleri (eşik eğitimden; sınamadan seçilmez).

KARAR (sınama döneminde; M-B; ay kümeli özyükleme B = 10.000):
- ADAY = (a) SEÇİLEN n >= 100; (b) SEÇİLEN işlemlerin ortalama eşli farkının %95 alt ucu > 0; (c) medyanı > 0; (d) AYIRMA: SEÇİLEN - SEÇİLMEYEN ortalama eşli fark farkının alt ucu > 0; (e) en büyük 10 işlem çıkınca (b) noktası > 0; (f) SEÇİLEN işlemlerle 10 yuvalı portföyün toplam getirisi rastgele portföylerin (aynı gün, aynı kova, sinyalsiz rastgele hisse, aynı tarihler; 200) %90'ından büyük VE bütün C2 işlemleriyle kurulan portföyden büyük; (g) karıştırma plasebosu temiz.
- (d) HAYIR: 'MAKİNE AYIRMIYOR' (farkın üst ucu < +1,0 puan ise TUTMADI; değilse ÖLÇÜLEMEDİ).
- (d) EVET ama (b) ya da (f) HAYIR: 'AYIRIYOR AMA KULLANILABİLİR DEĞİL' ((b) HAYIR ise: seçilen işlemler de benzer hisseyi geçmiyor).
- (d) EVET, (b) EVET, (c) / (e) HAYIR: ÖLÇÜLEMEDİ (çarpıklık / tek işlem). (g) HAYIR: ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- p (BH için): (d) farkı için tek yanlı özyükleme p'si.
MUTLAK TABLO (kararın yanında): SEÇİLEN / SEÇİLMEYEN / TÜMÜ için işlem sayısı, kazanan payı, ortalama ve ortanca getiri, en kötü %5, r <= -%20 payı, ortanca süre; yıllara göre.

KARIŞTIRMA PLASEBOSU: eğitimde y, aynı giriş ayı içinde işlemler arasında karıştırılır; model yeniden eğitilir; sınamada (d) ölçülür (M-B 20 tekrar; M-A 20; M-C 3): '(d) alt ucu > 0' payı <= %10 olmalı.
KALİBRASYON (M-B; 5 tekrar): eğitim ve sınama y'sine, ÇÖL İÇİ vekili = 1 olan işlemlerde +2 puan gömülür (başka her şey karıştırma plasebosundaki gibi): (d)'nin yakalanma sayısı >= 4 / 5 değilse tutmayan sonuç ÖLÇÜLEMEDİ okunur.
SENTETİK TEST: yapay işlem tablosunda y yalnız bir özelliğe bağlıyken M-B'nin SEÇİLEN'i o özelliği buluyor; y saf gürültüyken (d) sıfıra yakın; özellik işlevleri elle kurulmuş 3 seride beklenen değeri veriyor; banda uyma geçmişi yalnız kapanmış işlemleri sayıyor (açık işlem sızmıyor).
ÖZELLİK KESME TESTİ: 3 kesim (2019-06-28, 2021-12-31, 2024-11-29); kesimden sonraki günler fiziksel silinince, sinyal günü kesimden önce olan rastgele 500 işlemin bütün özellikleri aynı (fark 0).

BİLGİ SATIRLARI (karar değil; sınama döneminde): M-A ve M-C için aynı karar tablosu; özellik önemi (M-B; sınamada permütasyon; ilk 10); BASİT KURALLAR (makinesiz; eşikleri burada sabit): (i) son 250 günde en az 3 kapanmış işlemi olup kazanan payı >= 2 / 3 olan hisselerin sıradaki işlemi / ötekiler; (ii) ÇÖL İÇİ vekili = 1 işlemler / ötekiler; (iii) haftalık KONUM <= 0,25 iken günlük sinyal / ötekiler; (iv) salınım süresi düzenli (değişim katsayısı <= 0,5; en az 4 salınım) hisseler / ötekiler: her biri için eşli fark + %95, mutlak pay; M-B'nin SEÇİLEN'i bu basit kurallardan iyi mi (aynı tablo); eğitim döneminde (2014-19) aynı tablolar (ezber göstergesi: eğitimde ayırıp sınamada ayırmıyorsa yazılır).
GÖZ KAPISI: UYGULANMAZ. HAYATTA KALMA: yalnız yaşayan hisseler; rapora yazılır. AYNI VERİ UYARISI: özellik listesi sonuç görülmeden yazıldı; sınama dönemi tek kez açılır; geçen sonuç en çok ADAY'dır (iz için yeni veride ileri test).

TESLİM: kod `arastirma_cikti/iz_ara/iz_ara7_makine.py` (tek dosya; önek m7_; çakışma kapısı; komutlar `ozellik`, `test`, `egit`, `plasebo`, `kalibrasyon`, `kos`), `test_iz_ara7_makine.py`, `IZ_ARA7_MAKINE_KONTROL.md`, `IZ_ARA7_MAKINE_RAPOR.md`, `iz_ara7_makine_sonuc.json`; `$IA_SCR/t7m/ozellik.parquet`, `tahmin.parquet` (işlem kimliği, bölme, y, üç modelin tahmini, SEÇİLEN göstergeleri).
Rapor başlıkları: BULGU TABLOSU (M-B, M-A, M-C: SEÇİLEN n, eşli fark + %95, AYIRMA farkı + %95, p, portföy yüzdeliği, karar), MUTLAK TABLO, BASİT KURALLAR, ÖZELLİK ÖNEMİ, EĞİTİM / SINAMA KARŞILAŞTIRMASI, PLASEBO, KALİBRASYON, SINIRLAR (4 saatlik veri yok dahil), KONTROL LİSTESİ, HATA (her hata ayrı madde), ÖNERİLEN DEFTER KAYDI (taslak).
YASAK: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, iz_ara_cetvel.py ve mevcut iz_ara*.py dosyaları (iz_ara7_boll.py ve iz_ara7_dip.py dahil) değişmez; commit / push yok; e-posta / anahtar / model adı yazılmaz; ham veri ve model dosyası repoya girmez. Eşik, ızgara, özellik listesi, bölme sonuca göre değiştirilmez; uygulanamayan satır 'UYGULANAMADI' yazılır. Dil: Türkçe, düz sayı; "kesin", "garanti" yok; tutmayan sonuç gizlenmez.
