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

# KÜÇÜK MUM: "AYNI KUTU YÜKSEKLİĞİNDE ÇOK MUM + EN AZ 5 KÜÇÜK MUM" (BANT) ÇALIŞMA ÖRNEĞİ, İŞ TANIMI (6 Aralık 2026 gece)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Yazan: ana model. Koşan: alt ajan (opus).

## 1. Soru ve bilinenler
Cemal'in sözleri (6 Aralık 2026 gece; son üçü ardı ardına, sonuncusu düzen levhası üstüne çizimle):
(1) "asıl problem: sen üç mum ya da bir ya da 5 küçük mum görünce kutu işaretliyorsun; bu bölge 10 - 15 mumun içinde küçük mumlar olmalı ki anlamlı olsun"; (2) "yani küçük mum sayısı fazla olmalı"; (3) levhada 1. hücre (D1 sıra 1 / 32): kodun 9 mumluk kutusunu değil, dipteki bütün tabanı (yaklaşık 20 mum) daire içine aldı: "burada aynı kutu yüksekliği içinde çok sayıda mum var ve en azından 5 tane küçük mum gözüküyor"; 2. hücre (D1 sıra 4 / 32; tepede aşağı basamaklı 9 mum) ✗: "çok anlamsız; 3 - 5 mum, ne küçük ne de mumların yükseklikleri eşit; rastgele".
ADI KONMUŞ KUSUR (değişiklikten önce yazılır): YK4 kutuyu "ilk haftası küçük, >= %80'i <= 0,75 x S" olan EN KISA uygun pencerede (9 mum) çizer; Cemal'in gözü kutuyu YÜKSEKLİKTEN kurar: aynı (alçak) kutu yüksekliğinin içine sığan mumların HEPSİ bölgedir ve bölge ancak çok mum (10 - 15+) içerip içinde en az 5 küçük mum varsa anlamlıdır. Kenar betimi (yüzde) ve piksel betimi (fiyat birimi) kör ✓ / ✗'leri ayırmadı (AUC 0,73 ve 0,67): kusur "küçüklüğün birimi"nde değil, kutunun KURULUŞUNDA aranır.
SORU: kutu yükseklikten kurulunca (BANT), Cemal'in bildiği aynı kesik sayfalarda (kör set 1) çizilen yeni kutu onun çizdiği bölgeyle örtüşüyor mu; ✗ verdiği basamak türü kutular düşüyor mu?
Bu bir ÇALIŞMA ÖRNEĞİDİR: onay seti DEĞİL (sayfalar Cemal'in daha önce gördüğü sayfalar), kural / kapı kesinleşmez; kutudan sonraki fiyat OKUNMAZ ve gösterilmez; getiri / isabet yazılmaz.

## 2. Veri (yalnız okunur)
Kör set 1'in 32 sayfası, her biri kendi karar haftasında (T) fiziksel kesik (kucuk_mum_kor_betim `kb_veri`, `kb_kesik_w`; kör veri yolu önceki işlerdeki gibi). Düzen levhasındaki sıra -> sayfa eşlemesi: arastirma_cikti/oneri/kucuk_mum_duzen_betim_2026-12-06.csv (D1'e göre artan sıra: sıra 1, sıra 4 ve sıra 27 Cemal'in işaretlediği üç hücredir; sayfa numaralarını oradan bul ve rapora yaz).

## 3. BANT tanımı (ön kayıt; değişmez)
Geçerli hafta: hacim > 0 ve H > L. Karar haftası t (kesik serinin son geçerli haftası). b_i = (H_i - L_i) / C_i.
- S_t = t dahil son 156 geçerli haftanın b ortancası (en az 52; yoksa tanımsız).
- BANT: n = şu şartı sağlayan EN BÜYÜK mum sayısı (1 <= n <= 52): son n geçerli haftada (en yüksek max(O, C) - en düşük min(O, C)) / (o n haftanın kapanış ortancası) <= 2,50 x S_t. (Gövdeden kutu yüksekliği; 2,50 x S yürürlükteki 'kutu yüksekliği şart' eşiğidir, yeni eşik değildir.) Bant kutusu: x = bu n hafta; y = [en düşük min(O, C); en yüksek max(O, C)].
- KÜÇÜK MUM: b_i <= REF_Q25; REF_Q25 = bandın ilk haftasından önceki 104 geçerli haftanın b'lerinin 25. yüzdeliği (en az 52 hafta; yoksa tanımsız) ("hissenin mumlarının en küçük çeyreği").
- K = banttaki küçük mum sayısı. ORAN = K / n. Z = (K - 0,25 n) / karekök(n x 0,25 x 0,75) (şansa göre fazlalık; yalnız sıralama / bilgi).
- BÖLGE (çalışma tanımı; sayılar Cemal'in sözünden): n >= 10 VE K >= 5.
BİLGİ: gövde yüksekliği / S_t; net = ln(son kapanış / ilk açılış) / S_t; KONUM = (bant ortası - son 104 haftanın en düşüğü) / (son 104 haftanın en yükseği - en düşüğü).
Başka şart EKLENMEZ; sonuç görülünce eşik oynatılmaz. Gördüğün kusurları raporda "ÖNERİ" başlığına yaz.

## 4. Sıra
4.1 YAPAY TEST (önce; tutmazsa dur, beklentiyi DEĞİŞTİRME). S = 0,06 olacak biçimde 156 haftalık geçmiş (b = 0,06; fiyat 100 çevresinde, gövde ortası sabit), sonra:
 (i) uzun düz taban: 20 hafta, gövdeler [99; 101] içinde (gövde yüksekliği 2 / 100 = 0,02 <= 0,15), 8 mumun b'si 0,02, 12 mumun b'si 0,06. Beklenti: n >= 20; K = 8; BÖLGE = evet.
 (ii) kısa basamak: 9 hafta her hafta gövde ortası 2 puan aşağı (100 -> 84; b = 0,06). Beklenti: n < 10 (9 mumluk basamağın gövde yüksekliği >= 0,16 > 0,15); BÖLGE = hayır.
 (iii) uzun bant ama küçük mum yok: 20 hafta gövdeler [99; 101], hepsinin b'si 0,06. Beklenti: n >= 20; K = 0 (eşitlik: b = REF_Q25 = 0,06 küçük sayılır mı? HAYIR sayılmasın diye geçmişe ± %10 tekdüze gürültü (tohum 1) ekle ve banttaki b'yi 0,07 yap; beklenti K = 0); BÖLGE = hayır.
 (iv) 5 küçük mum ama bant kısa: 6 hafta gövdeler [99; 101], 5'i b = 0,02; ondan önceki 10 hafta gövde ortası 120'den 102'ye iniyor. Beklenti: n < 10; BÖLGE = hayır.
 Kesme: her kurguda seriye t'den sonra 10 rastgele bar eklenip işlev t ile çağrılınca sonuç aynı olmalı; bilerek sızıntılı kopyada (S_t'yi t + 10'a kadar hesaplayan) en az bir kurguda fark çıkmalı.
4.2 KOŞU: 32 sayfanın her biri için n, K, ORAN, Z, BÖLGE, bilgi sütunları; eski kutunun (sayfada çizili) L'si ile yan yana. Özet: BÖLGE = evet olan sayfa sayısı (✓ ve ✗ ayrı; kol ayrı); ✓ sayfaların beşi tek tek (n, K); Cemal'in işaretlediği üç hücre (sıra 1, 4, 27) tek tek.
4.3 KESME DENETİMİ: (a) 4.1'deki kesme testi; (b) 32 sayfada: kesik seriyle hesap = aynı serinin t'den sonrası eklenmiş haliyle hesap (fark 0 olmalı); (c) mevcut denetim `python -I arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py kos` (ortamı önceki gibi) EXIT kodu rapora.
4.4 GÖSTERİM (çalışma PDF'i; Cemal işaretleyecek): sayfa başına bir kesik grafik, kör set 1 sayfalarıyla AYNI görünüm (aynı hafta aralığı, aynı eksen, adsız, tarihsiz, sonrası yok). Üstünde: eski kod kutusu İNCE KESİK MAVİ çizgi; yeni BANT kutusu KALIN TURUNCU; bant içindeki küçük mumların altında küçük nokta. Başlık: "Sayfa k · yeni kutu: n mum, K küçük" (BÖLGE = hayır ise "yeni kural: bölge yok (n mum, K küçük)" ve turuncu kutu KESİK çizilir). Köşede ✓ / ✗ kutucuğu. ✓ / ✗ etiketi, kol, D1 YAZILMAZ.
 Sayfa seçimi: önce Cemal'in işaretlediği üç hücrenin sayfaları (sıra 1, 4, 27), sonra kör ✓ sayfaların kalanı, sonra BÖLGE = evet olan öteki sayfalar Z'ye göre azalan; toplam en çok 12 sayfa. Kapak (1 sayfa): tek cümle soru "Turuncu kutu, senin gözünle küçük mum bölgesi mi? (✓ / ✗; değilse doğrusunu çiz)", "çalışma örneğidir, onay seti değildir; sayfalar daha önce gördüğün sayfalardır; sonrası gösterilmez", kural üç satır (aynı kutu yüksekliğine sığan mumların hepsi; en az 10 mum; en az 5 küçük mum).
 Dosyalar: arastirma_cikti/oneri/KUCUK_MUM_BANT_ORNEK_2026-12-06.pdf; levhalar (6'şar sayfa) <scratchpad>/oneri_bant/bant/levha_BANT_NN.png (ana model bakacak).

## 5. Çıktı
- Kod (YENİ dosya; tek dosya; çakışma kapısı; hata yakalama; log): arastirma_cikti/oneri/kucuk_mum_bant.py; komutlar `test`, `kos`, `pdf`. KM_SCR=<scratchpad>/oneri_bant (alt klasör bant/).
- arastirma_cikti/oneri/KUCUK_MUM_BANT_ORNEK_2026-12-06.md (yapay test; 32 sayfalık tablo [ad / tarih yok]; özet; kesme denetimi; KONTROL LİSTESİ; HATA; ÖNERİ) ve kucuk_mum_bant_ornek_2026-12-06.csv.
- <scratchpad>/oneri_bant/bant/BITTI_BANT.md (en son: EXIT kodları, sha256'lar, özet satırları, PDF sayfa listesi [sayfa no -> kör sayfa no], levha yolları; en fazla 20 satır).
- PDF metninde hisse adı / tarih / e-posta olmadığını tara ve rapora yaz.

## 6. Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json: DOKUNMA.
- Mevcut modüller ve commit'li iş tanımları DEĞİŞTİRİLMEZ (import edilebilir).
- commit / push / dosya gönderme / Artifact YOK. Pencereden sonraki bar okunmaz; açılmayacak anahtarlar (yuruyen/anahtar.json, seçki ve set 2 / 3 anahtarları) açılmaz; ağ isteği yok; e-posta yazılmaz.
- Bulduğun her hatayı raporda HATA başlığında ayrı listele.
