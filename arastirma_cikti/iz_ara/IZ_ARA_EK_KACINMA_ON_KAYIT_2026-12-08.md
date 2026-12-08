# İZ ARAMA DEVRİ 1b — EK ÖN KAYIT (8 Aralık 2026): KAÇINMA İŞARETLERİ (ters bölünme, geç bildirim)

Bu ek, IZ_ARA_IS_TANIMI_2026-12-07.md'nin devamıdır; oradaki ORTAK KURALLAR (yasaklar, ağ, sıra, kontrol kapısı K1-K14, dil) aynen geçerlidir. Ölçümden ÖNCE commit edilir; eşikler sonuca göre değişmez.

## Neden (adı konmuş yöntem kusuru; gerekçe "sonuç tutmadı" değildir)
Devir 1'de E2 (ters bölünme) 60 günde eşlerinden -19,0 puan [-26,1; -10,8] geride (bağımsız denetimde bütün çürütme kollarında anlamlı), S2 (geç bildirim) -6,0 puan [-9,2; -2,7]. Ön kayıtlı PL2 şartı (aynı şirket, olaysız gün) E2'de sağlanmadı (gerçek - PL2 = -7,0 [-14,7; +2,5]); S2'de sınırda sağlandı.
KUSUR: PL2 olaydan ÖNCEKİ günleri de örnekliyor. Ters bölünme fiyat çöktükten sonra yapılır; olay öncesi günler "sonradan çökeceği bilinen" günlerdir (plaseboda geleceğe bakma). O günlerdeki geri kalış karar anında bilinemez, kullanılabilir kuralın karşı-olgusu değildir. Ayrıca kaçınma kuralının sorusu "olayın GÜNÜ mü önemli" değil, "işareti taşıyan şirket, taşımayan benzerinden kötü mü"dür. Soru bu yüzden DURUM testi olarak yeniden yazılır.
Devir 1 kayıtları aynen kalır: E2 = "ham etki büyük; olay etkisi şirket türünden ayrılamadı (ön kayıtlı PL2 şartı sağlanmadı)"; S2 = ADAY (sınırda). Bu ek o iki konuda 2. YÖNTEMDİR; geçen sonuç ADAY'dır (iz değil).

## Sabit tanımlar (ABD; aynı panel ve ortak veri; ortak cetvel modülü kullanılabilir ama DEĞİŞTİRİLMEZ)
- Karar günleri: her ayın ilk işlem günü, 2015-01 .. 2026-05 (60 günlük pencere 2026-08-31'i aşmaz). Giriş = sonraki açılış. Evren: DV20 >= 200 bin $ ve en az 120 geçerli bar. Hücreler: 2015-17, 2018-22, 2023-26.
- İŞARETLER (yalnız karar gününe kadar bilinen): TB = son 500 işlem gününde en az bir ters bölünme (oran < 1; geçerlilik günü <= t). TB2 = son 500 işlem gününde 2 ya da daha çok ters bölünme (doz). GB = son 250 işlem gününde karar günü <= t olan NT 10-K / NT 10-Q bildirimi. KS = TB ya da GB (birleşik kaçınma süzgeci). Bilgi işaretleri: GZ = son 250 günde 8-K 4.02; RS = son 250 günde 424B5; KU = son 250 günde 8-K 3.01.
- KONTROL 1 (kova eşi): aynı gün, aynı OYN x MOM x LİK kovasında, KS = 0 olan hisseler; en az 15 (yoksa LİK, sonra MOM düşer).
- KONTROL 2 (en yakın komşu): aynı gün, evrende KS = 0 olan hisseler içinde (OYN, MOM, DV20 ve kapanış fiyatının o günkü yüzdelik sıraları) uzayında Öklid uzaklığına göre en yakın 20 hisse. (Fiyat düzeyi ve kova içi uç oynaklık ayrılsın diye.)
- Ölçü: r60 (giriş -> 60. kapanış); FARK1 = r - Kontrol 1 ortalaması; FARK2 = r - Kontrol 2 ortalaması. Satır = hisse-ay. 60 günlük pencerede bir günde x3'ten çok artış olan satır cetvel kuralıyla atılır (sayısı yazılır; duyarlılık kolu: atılmadan).
- Belirsizlik: ay kümeli bootstrap VE şirket kümeli bootstrap (aynı şirket ardışık aylarda yinelenir); ikisi de yazılır.
- BİRİNCİL (3 test): D1 = TB, D2 = GB, D3 = KS. KARAR (ADAY): FARK1 ve FARK2'nin ikisinde de ay kümeli VE şirket kümeli %95 üst uç < 0; n >= 30 olan hiçbir hücre anlamlı ters değil; en büyük 10 satır çıkınca işaret aynı; medyan < 0; B evreninde (DV20 >= 5 M$) fark <= 0 (işaret yeter); plasebo temiz. TUTMADI = aralık sıfırı kesiyor ve alt ucu -5 puanın üstünde. ÖLÇÜLEMEDİ = n < 100 ya da aralık geniş ya da cetvel kusurlu. Doz (bilgi): TB2 / yalnız bir ters bölünme; son ters bölünmeden bu yana geçen süre (0-125, 126-250, 251-500 gün).
- PLASEBO (gerçek sonuçtan ÖNCE): PL1 = işaretli hisse-ay yerine aynı gün aynı evrenden KS = 0 rastgele hisse (200 tekrar): "üst uç < 0" payı <= %10 ve |yanlılık| <= 0,5 puan. PL-ŞİRKET = işaret şirket düzeyinde karıştırılır (işaretli şirketlerin işaret takvimleri rastgele başka şirketlere, aynı takvim aylarıyla taşınır; 200 tekrar): aynı sınırlar. PL-ZAMAN (bilgi; kusurun sınaması): TB şirketlerinde ilk ters bölünmeden en az 120 gün ÖNCEKİ aylar ve son ters bölünmeden 500 günden çok SONRAKİ aylar ayrı ayrı FARK1.
- KALİBRASYON: aynı yapıda (hisse-ay; şirket içi yineleme; gerçek işaret süreleri) sahte işaretle üstünlük yokken yanlış "ADAY" payı (<= %5) ve gömülü -3 / -5 puanı yakalama.
- OLASILIK TABLOSU (250 işlem günü; karar günleri 2015-01 .. 2025-08): işaretli / Kontrol 1 / Kontrol 2 için "yarıya indi", "ikiye katladı" (pencere içi ve 250. gün kapanışı), 250 günlük ortanca getiri; KAT ve ay kümeli aralık. Bilgi tablosu "TEMİZ PİYANGO HAVUZU": OYN en üst beşte birde KS = 0 olanlar ile KS = 1 olanlar yan yana (aynı paylar).
- YAYGINLIK: yıl yıl, evrenin ve OYN en üst beşte birinin yüzde kaçı TB / GB / KS taşıyor.
- Sınır (rapora): yalnız bugün yaşayan hisseler; batan / kottan çıkan şirket yok: kaçınma etkisi olduğundan KÜÇÜK ölçülür.

## İLERİ TEST (yeni veri; aynı kural, aynı eşik; sıra bağlayıcı)
Yukarıdaki ölçüm bitip sonuç json'u yazıldıktan SONRA ve ileri test komutu kodda yazılı ve sentetik testten geçmişken: 2026-09-01 .. 2026-12-04 günlük fiyatları (panelin sembolleri; yfinance; ham veri IA_SCR/kacinma/ileri/) ve 2026-06-01 .. 2026-09-15 eylemleri indirilir. Bu veriyi daha önce hiçbir ajan görmedi.
(i) OLAY ileri testi: Devir 1'in E2 ve S2 olay tanımları ve cetveli AYNEN (kod değişmeden), karar günü 2026-06-04 .. 2026-09-08 arasındaki, 60 günlük penceresi 2026-12-04'e kadar tamamlanan olaylar. (ii) DURUM ileri testi: 2026-06, 2026-07, 2026-08, 2026-09 ay başları; D1, D2, D3.
Küçük n önceden biliniyor; ön kayıtlı okuma: "YÖN TUTTU" = ortalama FARK < 0 VE medyan FARK < 0 (anlamlılık aranmaz; aralık yine yazılır). İleri test BİR KEZ koşulur. Fon krizi bir BIST olayıdır; bu ABD ileri testidir; 31.08.2026 sonrası veri kullandığı raporda açıkça yazılır.

## CEMAL'İN ADLARI (bilgi; öneri değildir)
DGXX, QMLS, LMB, DCTH, EMPD, COLL, ASPN, ALGT, ECHO, PLOW, JANX için 2026-12-04 itibarıyla TB / TB2 / GB / GZ / RS / KU işaretleri ve işaretin son tarihi (eylem + SEC verisinden; panelde olmayan ad için "veri yok"). Yorum yazılmaz; yalnız tablo.

## Çıktılar
Ölçüm: kod arastirma_cikti/iz_ara/iz_ara_kacinma.py (komutlar test, isaret, plasebo, kos, ileri, adlar); IZ_ARA_KACINMA_KONTROL.md; IZ_ARA_KACINMA_RAPOR.md (BULGU TABLOSU, OLASILIK TABLOSU, PLASEBO, İLERİ TEST, CEMAL'İN ADLARI, SINIRLAR, KONTROL LİSTESİ, HATA); iz_ara_kacinma_sonuc.json; satırlar IA_SCR/kacinma/.
Denetçi (ölçüm ajanının raporunu ve kodunu okumaz; ortak cetvel modülünü çağırmaz): işaretleri ham veriden kendisi kurar (25 işaretli hisse-ayı elle doğrular), Kontrol 1 ve 2'yi kendi koduyla kurar, D1-D3'ü ve olasılık tablosunu yeniden hesaplar, PL1'i 50 tekrarla koşar, ileri testi aynı indirilmiş veriyle kendi koduyla yeniden hesaplar, EN SON json'la karşılaştırır. Çıktı IZ_ARA_KACINMA_DENETIM.md + iz_ara_kacinma_denetim.json.
