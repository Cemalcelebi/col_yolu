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

# KÜÇÜK MUM: "GRAFİKTE GÖRÜNEN BOY" (FİYAT BİRİMİ, DOĞRUSAL EKSEN) BETİMLEMESİ, İŞ TANIMI (6 Aralık 2026 gece)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Yazan: ana model. Koşan: alt ajan (opus). KUCUK_MUM_KENAR_BETIM_IS_TANIMI_2026-12-06.md'nin devamıdır; oradaki tanımlar (geçerli hafta, KENAR, HİSSE, Q75, MW, Y1..Y5) aynen geçerlidir.

## 1. Soru ve bilinenler
ADI KONMUŞ KUSUR (değişiklikten önce yazılır; kanıt: Cemal'in 4 Aralık 2026'da gönderdiği TEHOL haftalık ekran görüntüsü, fiyat ekseni 0,00 - 0,10 - ... - 0,70 eşit aralıklı = DOĞRUSAL): Cemal mumları doğrusal eksenli grafikte görür; orada bir mumun boyu FİYAT BİRİMİYLE (H - L) orantılıdır. Kod mum boyunu YÜZDEYLE ((H - L) / C) ölçer; ana modelin Cemal'e gönderdiği bütün PDF'ler de LOGARİTMİK eksenlidir (mum boyu yüzdeyle orantılı çizilir). Sert düşüşten sonra dipteki mumlar yüzde olarak aynı kalsa da doğrusal grafikte küçücük görünür; logaritmik grafikte ve kodda öyle görünmez.
Kenar betiminin sonucu (yüzdeyle): Y3 AUC 0,73 (sınırda); Cemal'in kendi kutularında yüzdeyle Y3 ortancası 1,28, BARIZ_050 ortancası 1 (kendi kutuları da yüzdeyle, solundaki mumlara göre küçük değil).
SORU: aynı ölçüler FİYAT BİRİMİYLE yazılınca (a) kör set 1'deki ✓ / ✗'leri sıralıyor mu, (b) Cemal'in kendi kutuları "çoğu bariz küçük mumlu" çıkıyor mu, (c) şerit inceliğinin (M9; AUC 0,93) neden iyi ayırdığını açıklıyor mu (korelasyon)?
BETİMLEMEDİR: kapı / eşik / kural YAZILMAZ. Kutudan sonraki fiyat OKUNMAZ; getiri / isabet yazılmaz. SINIR (raporda açıkça yazılır): kör set 1 işaretleri LOGARİTMİK çizilmiş sayfalarda verildi; Cemal'in kendi çizdiği kutuların çoğu da logaritmik PDF'ler üstünde çizildi; yalnız ekran görüntüsüyle verdiği örnekler doğrusal grafiktendir. 32 sayfa daha önce ölçü seçiminde kullanıldı.

## 2. Veri
Kenar betimiyle aynı (kör set 1; `kb_ornek_liste()` kutuları). Kod kucuk_mum_kenar_betim.py import edilebilir (DEĞİŞTİRİLMEZ). Fiyat serisi sayfaların çizildiği haftalık serinin aynısıdır.

## 3. Ölçüler (ön kayıt; değişmez)
a_i = H_i - L_i (fiyat birimi). KENAR ve HİSSE kenar betimindeki gibi.
- P1 PIKSEL_KENAR_Q75 = Q75(pencere a) / ortanca(KENAR a). Yön: KÜÇÜK.
- P2 PIKSEL_HISSE_Q75 = Q75(pencere a) / ortanca(HİSSE a). Yön: KÜÇÜK.
- P3 PIKSEL_BARIZ = max(P1, P2). Yön: KÜÇÜK. BİRİNCİL ÖLÇÜ.
- P4 PIKSEL_BOY = ortanca(pencere a) / (HİSSE + pencere haftalarında en yüksek H - en düşük L). Yön: KÜÇÜK. (Tipik mumun grafik yüksekliğine oranı.)
- P5 PIKSEL_AYRISMA = min(MW(pencere a, KENAR a), MW(pencere a, HİSSE a)). Yön: BÜYÜK.
BİLGİ: BARIZ_P050 = pencerede a_i <= 0,50 x ortanca(HİSSE a) olan mum sayısı; BARIZ_P033 = aynı, 0,33 ile; L; P3_12 = P3, pencere = karar haftasında biten son 12 geçerli hafta.
Referans (yeniden yazılmaz): Y3_BARIZ, BARIZ_050, M9_INCELIK (mevcut csv'lerden).

## 4. Sıra
4.1 YAPAY TEST (önce; tutmazsa koşu yok, EXIT 1; beklentiyi DEĞİŞTİRME, dur ve raporla). Gürültüsüz üç kurgu (n = 12; önceki 104 hafta; a = b x C; tolerans ± 0,01):
 (i) aynı seviyede bariz küçük: önceki 104 hafta fiyat 100, b = 0,06 (a = 6); pencere fiyat 100, b = 0,02 (a = 2). Beklenti: P3 = 0,333; Y3 = 0,333.
 (ii) düşüş sonrası AYNI YÜZDE: önceki 104 hafta fiyat 100, b = 0,06 (a = 6); pencere fiyat 25, b = 0,06 (a = 1,5). Beklenti: P3 = 0,250; Y3 = 1,000 (kusurun gösterimi: yüzdeyle küçük değil, grafikte dörtte bir).
 (iii) tepe rafı: önceki 104 hafta fiyat 25, b = 0,06 (a = 1,5); pencere fiyat 100, b = 0,03 (a = 3). Beklenti: P3 = 2,000; Y3 = 0,500.
 Sıra: P3'te (ii) < (i) < (iii); Y3'te (i) < (iii) < (ii); P4'te (ii) < (i).
4.2 A: KÖR SET 1: P1..P5 için ✓ beş değer tek tek; ✗ ortanca [Q25; Q75]; AUC (32 sayfa 5 / 27; SIKI 4 / 12); bootstrap %95 (2.000; tohum 20261213). P3 için etiket permütasyonu p (5.000); P1, P2, P4, P5 için "dördün en büyüğü" permütasyon p. P3 sıralaması (sayfa + kol + etiket). Spearman: P3 ile M9_INCELIK, P3 ile Y3. Tabloda Y3 ve M9 referans satırı.
4.3 B: Cemal'in kutuları (geriye bakışlı): üç grup ayrı: (B1) Cemal'in KENDİ ÇİZDİĞİ / tarihle verdiği kutular (etiketinde "Cemal'in kutusu" ya da ekran görüntüsü örneği olanlar), (B2) ✓ koyduğu kod kutuları, (B3) ✗ koyduğu kod kutuları. Her grup: n, L, P1, P2, P3, P5, BARIZ_P050 ortanca [Q25; Q75]; yanında aynı kutuların Y3 ve BARIZ_050'si; kutu kutu satır (B1'de). Hüküm yazılmaz.
4.4 C: RASTGELE TABAN (kenar betimindeki aynı 1.000 pencere; tohum aynı): P3 ve P4 dağılımı; ✓ sayfaların (P3_12) ve B1 kutularının (kendi pencereleriyle P3) bu dağılımdaki yüzdelik sırası.

## 5. Karar etiketi (ön kayıt)
P3 "ADAY SIRALAMA ÖLÇÜSÜ" sayılır, eğer A'da: AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE permütasyon p < 0,05. Değilse "BU ETİKETLERLE AYIRMIYOR" (0,70 - 0,80 "sınırda"). EK SATIR (B1): B1 kutularının P3 ortancası rastgele pencerelerin Q25'inden küçükse "Cemal'in kendi kutuları fiyat birimiyle küçük mumlu (geriye bakışlı)", değilse "değil". Kapı / eşik yazılmaz.

## 6. Çıktı
- Kod (YENİ dosya): arastirma_cikti/oneri/kucuk_mum_piksel_betim.py; komutlar `test`, `kos`. KM_SCR=<scratchpad>/oneri_piksel (alt klasör piksel/).
- arastirma_cikti/oneri/KUCUK_MUM_PIKSEL_BETIM_2026-12-06.md (yapay test; A; B; C; karar etiketi + ek satır; SINIR notu; KONTROL LİSTESİ; HATA; ÖNERİ). Kör sayfalarda ad / tarih yok.
- arastirma_cikti/oneri/kucuk_mum_piksel_betim_2026-12-06.csv.
- <scratchpad>/oneri_piksel/piksel/BITTI_PIKSEL.md (en son; EXIT kodları, sha256'lar, karar etiketi, P3 satırı, B grup ortancaları, C yüzdelikleri; en fazla 20 satır).

## 7. Yasaklar
Kenar betimi iş tanımı §7 aynen (defter dosyaları, .claude/, kucuk_mum_ornekler.json, mevcut modüller ve iş tanımları DEĞİŞTİRİLMEZ; commit / push / dosya gönderme yok; pencereden sonraki bar okunmaz; açılmayacak anahtarlar açılmaz; ağ isteği yok; e-posta yazılmaz; bulunan her hata HATA başlığında).
