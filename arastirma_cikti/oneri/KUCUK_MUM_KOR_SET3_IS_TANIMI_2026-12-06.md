# KÖR ONAY SETİ 3 (dedektör YK6 ADAYI): İŞ TANIMI (6 Aralık 2026 gece)

## 0. Ön uçuş kontrol listesi (python IZ_KARNE.py kontrol istanimi)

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

## 1. Neyi neden değiştiriyoruz (set 2 Cemal'e GÖNDERİLMEDİ)
Set 2 (YK5 = YK4 SIKI + KS + KI; 80 yeni hisse; 28 sayfa) ana modelce anahtar açılmadan etiketlendi (KUCUK_MUM_KOR_SET2_GOZ_2026-12-06.md; commit c3e23e0), sonra anahtar açıldı: YK5 kutularının (Y kolu) 6 / 16'sı ana modelin gözünde KUTU (7 KISMEN, 3 DEĞİL); 'YK4 geçer, YK5 eler' kolunun 8 / 8'i DEĞİL (KS ve KI doğru yeri eliyor); rastgele 3 DEĞİL, 1 KISMEN. İş tanımındaki kural gereği (Y'nin çoğu kutu değilse gönderilmez) set gönderilmedi. Ana modelin gözü Cemal'in gözü değildir (set 1'de uyum %87,5; kappa 0,59): aşağıdaki kusurlar Cemal'in SÖZÜNE dayanan kapılarla giderilir, eşikler set 2 ölçüleri görülmeden ŞİMDİ sabitlenir.
Somut kusurlar (Y kolunda görülen):
- K-DIP: KI düşüşü iki yıllık tepeden ölçüyor; fiyat o düşüşün çoğunu geri almış olsa da kapı geçiliyor (set 2 sayfa 1, 18, 22): kutu dipte değil, toparlanmanın üstünde. Cemal: "dip bölgesindeki küçük mumları arıyoruz"; "tepede oluşan sıkışma dağıtımdır".
- K-COKUS: sert çöküşün hemen ardındaki kısa sakinlik geçiyor (set 2 sayfa 2, 27). Cemal (6 Aralık): "çöküş sonrası kısa sakinlik aday değil".
- K-BARIZ: mumları hemen öncesinden küçük olmayan şerit geçiyor (set 2 sayfa 6). Cemal: "mumlar bariz diğer bölgelere göre küçük".
- K-VERI: seyrek / boşluklu veri (set 2 sayfa 23; rastgele 20).

## 2. Dedektör YK6 (ADAY) = YK5 (KUCUK_MUM_KOR_SET2_IS_TANIMI §2, aynen) + dört kapı (eşikler sabit)
- KD (DİP): GERI_ALMA = ln(P / DIP_ARA) / ln(TEPE104 / DIP_ARA) <= 0,50. TEPE104 = pencere başından önceki 104 geçerli haftanın en yüksek H'si (birden çoksa en sonuncusu), haftası i_tepe; DIP_ARA = i_tepe'den (dahil) pencereden önceki son haftaya kadar en düşük L; P = pencere kapanış ortancası. P <= DIP_ARA ise geçer. (Anlamı: kutu, tepeden sonraki düşüşün alt yarısında.)
- KB (BARİZ KÜÇÜK): KARSITLIK = pencere b ortancası / pencereden hemen önceki 26 geçerli haftanın b ortancası <= 0,75 (kor_betim M5 tanımı).
- KC (ÇÖKÜŞ ARDI DEĞİL): ONCE8_S = ln(pencereden önceki son kapanış / ondan 8 geçerli hafta önceki kapanış) / S >= -2,00 (kor_betim M12 tanımı).
- KV (VERİ): t'de biten son 104 takvim haftasında (hissenin ilk barından önceye taşmaz) geçerli haftalık bar payı >= 0,90.
- KUTU(T), dönem, ▲: aynı (bütün kapıları geçen en uzun pencere; her karar yalnız <= T barlarıyla).
DÜŞÜRME KURALI (deterministik; sonuca göre ayar değil): kör set 1'in Cemal'in ✓ dediği S sayfalarından (2, 13, 16, 19) biri kendi t haftasında KD / KB / KC / KV'den kalıyorsa O KAPI YK6'ya GİRMEZ (örnek kapıdan kalıyorsa kusur kapıdadır); hangi kapının düştüğü rapora yazılır, iş kalan kapılarla sürer. KS ve KI değişmez.

## 3. İş
Model: opus. Yeni kod: arastirma_cikti/oneri/kucuk_mum_kor_set3.py (komutlar insample / indir / kos / kesme / pdf; set2 ile aynı düzen; kucuk_mum_kor_set2.py dahil mevcut modüller DEĞİŞTİRİLMEZ, içe aktarılır). Kökler: eski <scratchpad>/oneri_kor ve <scratchpad>/oneri_kor2 yalnız okunur; YENİ KM_SCR = <scratchpad>/oneri_kor3 (kor3/).

### 3.1 `insample` (yalnız okuma; önce bu)
(a) Set 1'in 32 sayfası: GERI_ALMA, KARSITLIK, ONCE8_S, geçerli bar payı; KD / KB / KC / KV geçer mi; düşürme kuralının sonucu; YK6 (kalan kapılarla) t'de aktif mi; Cemal'in ✓ / ✗'siyle çapraz tablo (kol kol).
(b) Set 2'nin 28 sayfası: aynı ölçüler ve YK6 t'de aktif mi; ana modelin etiketiyle (KUCUK_MUM_KOR_SET2_GOZ_2026-12-06.md) çapraz tablo (kol kol). Bu tablo ana modelin gözüdür, Cemal'in onayı değildir (raporda öyle yazılır).
(c) Sıklık: set 1'in 40 ve set 2'nin 80 hissesinde YK6 dönem sayısı (pazar, ayrı hisse), aktif hafta payı; karıştırılmış seride pay (200 tekrar).

### 3.2 `indir`
Tohum 20261208. Dışlananlar: set 2'nin bütün dışlamaları + set 2'de denenmiş / indirilmiş bütün adlar (BIST 61, ABD 45). Kalan havuz rapora (beklenen: BIST yaklaşık 384, ABD yaklaşık 1.113; %10'dan fazla saparsa dur). Karıştırılmış sırayla UYGUN hisse: BIST 60, ABD 150 (uygunluk aynı). Yahoo başarısı bir pazarda < %80 ise dur.

### 3.3 `kos`
Set 2 §3.3 ile aynı düzen, şu farklarla:
- KOL Y (16): YK6 dönemleri; pazar başına 8, hisse başına 1; bir pazarda 8 ayrı hisse çıkmazsa eksik öteki pazardan tamamlanır; toplam Y < 12 ise DUR ve raporla.
- KOL E (8; 4 + 4): YK5 dönemi olup o dönemin hiçbir haftasında ve 13 hafta öncesi / sonrasında YK6 aktif OLMAYAN dönemler (yeni kapıların elediği); sayfa = YK5 ▲ haftası. Yetmezse YK4 SIKI olup YK5 olmayanlarla tamamlanır (not düşülür).
- KOL R (4; 2 + 2): rastgele; [T - 13, T]'de YK6, YK5, YK4 SIKI ve GEVŞEK kutu yok; KV'yi geçen hafta (bozuk veri sayfası olmasın).
- Sayfa biçimi, kapak, anahtar (KM_SCR/kor3/anahtar_kor3.json; ölçüler: S, YON_S, YUK_S, DUSUS_S, INCELIK, GERI_ALMA, KARSITLIK, ONCE8_S, geçerli bar payı), seçim günlüğü: set 2 ile aynı.

### 3.4 `kesme` ve `pdf`
Set 2 §3.4 (i) - (iv) aynen, YK6 için (bağımsız yazım bu dosyanın 2. bölümünden). EXIT 0 olmadan pdf yok. Çıktı: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_2026-12-06.pdf (kapak + 28 sayfa), levhalar KM_SCR/kor3/kor3_levha_01..07.png.

## 4. Ölçüt (şimdi yazıldı; değişmez)
- Y kolunda ✓ >= 13 / 16 (n < 16 ise ✓ >= tavan(0,80 x n)) -> TESPİT GEÇERLİ (YK6). Değilse GEÇERSİZ; sonrası ölçülmez.
- R kolunda ✓ >= 2 / 4 -> set ÖLÇÜLEMEDİ. E kolu bilgi: ✓ >= 4 / 8 ise yeni kapılar dar.
- İşaretsiz sayfa ✓ sayılmaz.
- Ana model levhalara ANAHTAR AÇILMADAN bakar, ön etiketini commit eder; sonra anahtarı açar; Y sayfalarının yarıdan fazlası ana modelin gözünde KUTU değilse set GÖNDERİLMEZ.

## 5. Yasaklar ve teslim
Set 2 §5 aynen (defter dosyaları, .claude/, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json, commit'li iş tanımları ve mevcut modüller değişmez; commit / push / dosya gönderme yok; anahtar ve ham fiyat repoya yazılmaz; sayfa haftasından sonraki bar hiçbir çıktıya girmez; eşik değişmez; sayfa seçimi görüntüye bakılarak değiştirilmez). Teslim: kucuk_mum_kor_set3.py, KUCUK_MUM_KOR_SET3_2026-12-06.pdf / .md, KUCUK_MUM_KOR_SET3_KONTROL.md ve EN SON KM_SCR/kor3/BITTI_KOR3.md (insample (a) (b) (c) tabloları; düşen kapı var mı; havuz / indirme; dönem sayıları; kol başına sayfa; kesme; KONTROL LİSTESİ; HATA; komutlar ve EXIT; set 3 için sayfa-kol eşlemesi YAZILMAZ).
