## 0. Ön uçuş kontrol listesi (kod yazmadan önce oku; ön kayıtta doldur)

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

# KÜÇÜK MUM: "KENARINDAN BARİZ AYRILAN, 10 - 15 MUMLUK, ÇOĞU BARİZ KÜÇÜK MUMLU BÖLGE" BETİMLEMESİ, İŞ TANIMI (6 Aralık 2026 gece)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Yazan: ana model. Koşan: alt ajan (opus).

## 1. Soru ve bilinenler
Cemal'in sözleri (6 Aralık 2026 gece, art arda iki mesaj):
(1) "bir bölgedeki mumlar o hissenin mumlarının içindeki küçük mum bölgesi mi, değil mi; kenarında bariz şekilde ayrılmıyorsa ben küçük görmüyorum; sen 3 mum küçük, arada ikinci mum büyük tanımını bölge sayıyorsan yanlış; bir bölgede ben mumların büyük kısmını bariz küçük görmeliyim."
(2) "asıl problem: sen üç mum ya da bir ya da 5 küçük mum görünce kutu işaretliyorsun, olmuyor; bu bölge 10 - 15 mumun içinde küçük mumlar olmalı ki bölge anlamlı olsun."
ADI KONMUŞ KUSUR (değişiklikten önce yazılır): dedektör YK4 küçüklüğü hissenin 156 haftalık ortancasına (S) göre ölçer; Cemal'in gözü bölgenin YANINDAKİ (kenar) mumlara ve grafikteki öteki mumlara göre görür. YK4 "mumların >= %80'i <= 0,75 x S" ister ama bu "bariz küçük" değildir ve kenardan ayrılmayı hiç ölçmez; kutu 9 haftada da çizilir (Cemal: 10 - 15 mum).
Bilinen (Ç341, kör set 1): M5_KARSITLIK (kutu boy ortancası / önceki 26 hafta) AUC 0,70; M1 0,72; M3 0,71; M17 0,28; M9 şerit inceliği 0,93. "Mumların ÇOĞU kenara göre bariz küçük mü" ve "kenardan ayrılma" doğrudan ölçülmedi.
SORU: Cemal'in tanımını doğrudan yazan ölçüler, kör set 1'deki ✓ / ✗'leri eşiksiz SIRALAMA olarak ayırıyor mu? Kör sayfalarda Cemal'in gözüyle "bariz küçük" mum sayısı gerçekten 3 - 5 mi?
Bu bir BETİMLEMEDİR: kapı / eşik / kural YAZILMAZ (5 kör olumlu etiket; bu 32 sayfa daha önce Ç341 ve Ç345'te ölçü seçiminde kullanıldı: raporda açıkça yazılır). Kutudan sonraki fiyat OKUNMAZ; getiri / isabet ölçülmez ve yazılmaz.

## 2. Veri (hepsi yalnız okunur)
- Kör set 1: 32 sayfa (16 SIKI + 8 GEVŞEK + 8 rastgele); etiket kucuk_mum_ornekler.json `cemal_kor_set_2026_12_06` (✓: sayfa 2, 9, 13, 16, 19). Pencere = sayfada çizilen kutu (kodun ilk gördüğü haftadaki hali; rastgele kolda çizilen pencere). Fiyat / anahtar: <scratchpad>/oneri_kor; kucuk_mum_kor_betim.py (`kb_veri`, `kb_etiket`, `kb_kesik_w`) import edilir, DEĞİŞTİRİLMEZ. Her ölçü karar haftasında fiziksel kesik veriden hesaplanır.
- Cemal'in kendi çizdiği kutular (GERİYE BAKIŞLI etiket): `kb_ornek_liste()`'nin verdiği ölçülebilen haftalık kutular (olumlu; varsa olumsuz etiketliler ayrı satır). Pencere = Cemal'in kutusu; veri kutunun son haftasında kesilir.
- AÇILMAZ: <scratchpad>/oneri/yuruyen/anahtar.json; kucuk_mum_kor_secki_anahtar_2026-12-06.json; set 2 / set 3 anahtarları.

## 3. Ölçüler (ön kayıt; değişmez)
Geçerli hafta: hacim > 0 ve H > L. Pencere: n geçerli hafta. b_i = (H_i - L_i) / C_i; g_i = |C_i - O_i| / O_i.
KENAR = pencerenin ilk haftasından hemen önceki 26 geçerli hafta (26'dan az varsa ölçü boş). HİSSE = pencerenin ilk haftasından önceki 104 geçerli hafta (KENAR dahil; en az 52, yoksa boş). Q75 = numpy.percentile(x, 75) (doğrusal). MW(A, B) = rastgele bir A elemanının rastgele bir B elemanından küçük olma olasılığı (eşitlik 0,5 sayılır).
- Y1 KENAR_Q75 = Q75(pencere b) / ortanca(KENAR b). Yön: KÜÇÜK. (Pencerenin dörtte üçü, kenardaki normal mumun bu katından küçük.)
- Y2 HISSE_Q75 = Q75(pencere b) / ortanca(HİSSE b). Yön: KÜÇÜK.
- Y3 BARIZ = max(Y1, Y2). Yön: KÜÇÜK. BİRİNCİL ÖLÇÜ (Cemal'in tanımı: hem hissenin mumlarına hem kenara göre, mumların büyük kısmı küçük).
- Y5 AYRISMA = min(MW(pencere b, KENAR b), MW(pencere b, HİSSE b)). Yön: BÜYÜK.
- Y6 KENAR_ADIM = ortanca(pencereden hemen önceki 4 geçerli haftanın b) / ortanca(pencerenin ilk 4 haftasının b). Yön: BÜYÜK.
- G3 GOVDE_BARIZ = max(Q75(pencere g) / ortanca(KENAR g), Q75(pencere g) / ortanca(HİSSE g)); payda 0 ise boş. Yön: KÜÇÜK.
BİLGİ sütunları (sıralama / karar değil; Cemal'e düz dille yazılacak sayılar): L (pencere mum sayısı); BARIZ_050 = pencerede b_i <= 0,50 x ortanca(KENAR b) olan mum sayısı; BARIZ_067 = aynı, 0,67 ile; Y3_12 ve Y5_12 = aynı ölçüler, pencere = karar haftasında biten son 12 geçerli hafta (kutudan bağımsız, tek uzunluk).
Referans satırları (yeniden yazılmaz; kucuk_mum_kor_betim_2026-12-06.csv'den): M5_KARSITLIK, M1_KUCUKLUK, M9_INCELIK.
Başka ölçü EKLENMEZ; tanım sonuca göre değiştirilmez. Ek fikir raporda "ÖNERİ" başlığına yazılır, koşulmaz.

## 4. Sıra
4.1 YAPAY TEST (önce; tutmazsa koşu yok, EXIT 1). Gürültüsüz beş pencere (n = 12; HİSSE 104 hafta; değerler ölçü tanımından elle hesaplandı; tolerans ± 0,005):
 (i) bariz küçük bölge: önceki 104 haftanın hepsi b = 0,06; pencerenin hepsi 0,02. Beklenti: Y1 = Y2 = Y3 = 0,333; Y5 = 1,000; Y6 = 3,000; BARIZ_050 = 12.
 (ii) "3 küçük + gerisi normal": önceki 104 hafta 0,06; pencere 5., 6., 7. mum 0,02, öteki dokuzu 0,06. Beklenti: Y3 = 1,000; Y5 = 0,625; Y6 = 1,000; BARIZ_050 = 3.
 (iii) çöküş sonrası sakinlik: önceki 104 haftanın ilk 78'i 0,03, son 26'sı (KENAR) 0,12; pencerenin hepsi 0,04. Beklenti: Y1 = 0,333; Y2 = 1,333; Y3 = 1,333; Y5 = 0,250.
 (iv) kenardan ayrılmıyor: önceki 104 haftanın ilk 78'i 0,06, son 26'sı 0,02; pencerenin hepsi 0,02. Beklenti: Y1 = 1,000; Y2 = 0,333; Y3 = 1,000; Y5 = 0,500; Y6 = 1,000.
 (v) bir iki uzun mum bozmaz: önceki 104 hafta 0,06; pencerede on mum 0,02, iki mum 0,10. Beklenti: Y3 = 0,333; Y5 = 0,833; BARIZ_050 = 10.
 Sıra beklentisi: Y3'te (i) = (v) < (ii) = (iv) < (iii); Y5'te (i) > (v) > (ii) > (iv) > (iii).
4.2 A: KÖR SET 1 (asıl sonuç). Her ölçü için: ✓ sayfaların beş değeri tek tek; ✗ ortanca [Q25; Q75]; AUC (ön kayıtlı yönde) 32 sayfada (5 / 27) ve yalnız SIKI kolda (4 / 12); sınıf içi bootstrap %95 aralığı (2.000; tohum 20261212). Y3 için etiket permütasyonu p'si (5.000). Y1, Y2, Y5, Y6, G3 için "beş ölçünün en büyüğü" permütasyon p'si (5.000). Y3'e göre 32 sayfanın sıralaması (sayfa no + kol + etiket). Referans satırları aynı tabloda.
4.3 D: BİLGİ TABLOSU (Cemal'e yazılacak düz sayılar): sayfa sayfa L, BARIZ_050, BARIZ_067, Y1, Y2 (✓ sayfalar ve ✗ sayfalar ayrı); kol başına ortanca; L < 10 olan sayfa sayısı; "kutudaki mumların en az yarısı BARIZ_050" olan sayfa sayısı (✓ ve ✗ ayrı).
4.4 B: Cemal'in kendi kutuları (geriye bakışlı): Y1, Y2, Y3, Y5, L, BARIZ_050 dağılımı (ortanca [Q25; Q75]; kutu kutu satır); yanında kör ✗ sayfaların ortancası. Hüküm yazılmaz.
4.5 C: RASTGELE TABAN: kör set 1 havuzundaki hisselerde hisse başına 25 rastgele 12 haftalık pencere (tohum 20261212; 2016'dan sonra; ölçü hesaplanabilen): Y3 ve Y5 dağılımı; beş ✓ sayfanın (Y3_12 ve Y5_12 ile) bu dağılımdaki yüzdelik sırası.

## 5. Karar etiketi (ön kayıt)
Y3 "ADAY SIRALAMA ÖLÇÜSÜ" sayılır, eğer A'da (32 sayfa): AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE permütasyon p < 0,05. Değilse "BU ETİKETLERLE AYIRMIYOR" (AUC 0,70 - 0,80 ise "sınırda" notu). Öteki ölçüler yalnız çoklu deneme düzeltmeli p ile raporlanır. Hiçbir durumda kapı / eşik yazılmaz.

## 6. Çıktı
- Kod (YENİ dosya; tek dosya; çakışma kapısı; hata yakalama; log): arastirma_cikti/oneri/kucuk_mum_kenar_betim.py; komutlar `test`, `kos`. Ortam: KM_SCR=<scratchpad>/oneri_kenar (çıktı kökü; alt klasör kenar/); kör veri yolu önceki işlerdeki gibi çözülür (raporda yaz).
- arastirma_cikti/oneri/KUCUK_MUM_KENAR_BETIM_2026-12-06.md (yapay test; A; D; B; C; karar etiketi; KONTROL LİSTESİ (K1-K14 EVET / UYGULANMAZ + kanıt); HATA; ÖNERİ). Getiri / isabet / sonrası sayısı OLMAZ. Kör sayfalarda hisse adı ve tarih yazılmaz.
- arastirma_cikti/oneri/kucuk_mum_kenar_betim_2026-12-06.csv (sayfa no x ölçü + bilgi sütunları; ad / tarih yok).
- <scratchpad>/oneri_kenar/kenar/BITTI_KENAR.md (en son yazılır: EXIT kodları, sha256'lar, karar etiketi, Y3 satırı, D tablosunun kol özeti; en fazla 20 satır).

## 7. Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json: DOKUNMA. Önerdiğin kayıt metnini raporuna yaz.
- Mevcut modüller (kucuk_mum_yuruyen.py, kucuk_mum_kor_set*.py, kucuk_mum_kor_betim.py, kucuk_mum_kor_secki.py, kucuk_mum_iki_gorunum.py, kucuk_mum_duzen_betim.py) ve commit'li iş tanımları DEĞİŞTİRİLMEZ.
- commit / push / dosya gönderme / Artifact YOK. Komut günlüğünü silme.
- Pencereden sonraki bar okunmaz (kesik veri); ağ isteği yok; hesap e-postası hiçbir yere yazılmaz.
- Bulduğun her hatayı raporda HATA başlığında ayrı listele. Yapay test beklentisi tutmazsa beklentiyi DEĞİŞTİRME: dur, farkı raporla.
