# EK 4 ÖN KAYIT — YATAY DİP BÖLGESİNDE YALNIZ BOLLINGER AL-SAT + ORTA BANT TAKİBİ (10 Aralık 2026; ABD)

Ana iş tanımı: IZ_ARA7_LISTE_BOLL_IS_TANIMI_2026-12-10.md (7f28e1a); EK (c381b02), EK 2 (6f23c78), EK 3 (ef4cb4c). Bu EK 4, önceki sonuçlar görüldükten SONRA ama EK 4 kolları koşulmadan ÖNCE yazıldı.
Cemal'in sözü (10 Aralık 2026): "Peki yatay bölgeyi tespit edecek; yani bir piyasa çöl kuralları gereği düşüş yaşadı, bir dip oluştu, dip savunması; buradan sadece Bollinger bandın al satı yapılsa düşüşten bir nevi kurtuluş yapmış olur, çünkü burada hafif aşağı da sarksa bant gereği al sat kâr kesin olur; hem de yükseleni trend izleme kuralımız vardı: orta ve üst bant arasında kaldıkça tut, orta bandın altında kapanışta sat; bu fikri daha önce test etmiştik ama ani yükselen trende alt ve orta bandında kâr vardı; bunu takip eden Trail çalışması yapmıştık, tutmuştu".
Gerekçe (adı konmuş kusur; 'sonuç tutmadı' değil): Ç400'de kural girişlerinin %63'ü 200 günlük ortalamanın altındaydı (düşen hisse alınıyor); Cemal alımın yalnız düşüşü bitmiş, dibi savunulan YATAY bölgede yapılmasını istiyor. Kollardan Z2 bir BİRLEŞİMDİR (bölge süzgeci + orta bant takibi); 'birleşim yalnız tek başına geçen kollar için' kuralı ana modelindir, Cemal'in açık isteği önüne geçer (son yazılan geçerli).
Açık veri: sonuç en fazla ADAY. Veride batan şirket yok. Öneri değildir. Geçerli çöl dedektörü yok: sonuç 'tanımın bulduğu bölgelerde' diye okunur.

## ESKİ KAYIT (Cemal'in 'Trail çalışması tutmuştu' sözü; defterden)
- Eylül 2026 (Ç03; BIST çöl sistemi): çıkış varyantları içinde 'kapanış 20 günlük ortalamanın altına inince sat' (trail) en iyisiydi. DOĞRU.
- 25 Ekim 2026 (Ç91): aynı sistem (kırılımda gir + kutu dibi stop + trail) aynı gün rastgele hisseye aynı çıkışla karşı ölçüldü: 12 hücrenin hiçbirinde üstün değil; çıkış kuralı aynı girişlerde 120 gün tutmaktan ortalamada hep düşük; yatay piyasada ortancada ve büyük zararda iyi (BIST 2024-26: -%30 altı %11 -> %4). Yani 'trail en iyi çıkıştı' tuttu; 'trail + giriş kazandırıyor' tutmadı.
- 10 Aralık 2026 (Ç401; ABD): orta bant takibi puanlı listede iyi, bütün havuzda değil.

## BÖLGE TANIMI (yeni eşik YOK; Ç375 iz_ara3_sert.py işlevleri ve sabitleri DEĞİŞMEDEN)
- F4 DÜŞÜŞ / YER: kapanış <= 0,80 x son 250 barın en yüksek kapanışı.
- YATAY: |ln(C_d / C_d-20)| <= 2 x M120_d (M120 = hissenin önceki 120 barının mum boyu ortancası).
- F3 DİP SAVUNMASI: son 20 bar 10 / 10; ikinci yarının en dibi >= 0,99 x ilk yarının en dibi.
- B1 YATAY DİP (BİRİNCİL; Cemal'in bu sözde saydığı üç şey) = F4 VE YATAY VE F3.
- B2 TAM ÇÖL (BİLGİ; Ç375 ÇÖL_d) = B1 VE F1 (son 5 mum küçük) VE F2 (bant son 250 günün en dar çeyreğinde). B2 için bilinen: Cemal'in kör işaretleri 64 ✓ / 36 ✗; ana modelin gözü 12'de 6.
- BÖLGE AKTİF (gün t, hisse j): bayrak t-10 .. t günlerinin en az birinde doğru. Gerekçe (sonuç görülmeden): Bollinger sinyali alt banda temastan SONRA gelir; temas günü dip savunması şartı (%1) 'hafif sarkma'da bozulur; Cemal 'hafif aşağı sarksa da' dedi. Pencere 10 gün sabittir, oynatılmaz.
- Kesme: bayraklar yalnız <= d verisinden; 400 rastgele (hisse, gün) kararında veri fiziksel kesilerek fark 0 olmalı. Saklı ozellik_matris.npz ile F3 / F4 eşitliği (fark 0) sağlama olarak yazılır.

## KOLLAR (para kuralı, havuz, kura sıraları, maliyet, tarihler ana işle aynı; D1 = 2021 .. 31 Ağu 2026, D2 = 2015 .. 2020)
- TABAN: uygun havuz + düzeltilmiş Bollinger kuralı (bilinen: 2.007 / 1.376 $).
- Z1 (TEK değişiklik: giriş süzgeci): Bollinger alım sinyali yalnız B1 AKTİF ise geçerli; çıkış aynı (üst bant).
- Z2 (Z1 + çıkış = EK 3'teki Y2): giriş Z1; üst banda ilk temas satmaz, 'silahlandırır'; ondan sonra kapanış 20 günlük ortalamanın altına indiği ilk gün çıkış sinyali, ertesi açılış sat; silahlanmayan pozisyon açık kalır.
- Z1b / Z2b (BİLGİ): aynı iki kol B2 ile.
- Üç ayrıntı: yeniden giriş kilidi çıkış sinyali günü dahil (EK 3 ile aynı); beklemenin maliyeti ana işteki gibi (alımda ve sonda %0,2); yıllık hesapta makine yıl başında boş başlar (ana işle aynı).

## ÖNCE GETİRİSİZ SAYIM VE GÖZ (ölçümden ÖNCE; A aşaması)
- Sayım: havuzda dönem başına Bollinger sinyali, B1 aktif sinyal, B2 aktif sinyal (getiri okunmadan). Bir dönemde bölge sinyali < 200 ise o kolda o dönem para hesabı UYGULANAMADI (yalnız işlem düzeyi yazılır).
- Göz (8 Aralık kuralı 6): 24 hücrelik adsız, tarihsiz, sinyal gününde kesik levha (son 250 gün; doğrusal eksen; gri Bollinger bandı): 12 'B1 ama B2 değil' + 6 'B2' + 6 bölge dışı Bollinger sinyali; karışık, anahtar gizli. Ana model her hücreye 'düşüş sonrası yatay dip, dip savunuluyor mu' diye EVET / KISMEN / HAYIR yazar, yargı commit edilir, anahtar sonra açılır.
- Bölge hücrelerinde (18) EVET yarının altındaysa: adı konan kusur için EN ÇOK BİR düzeltme (ek ön kayıtla); ikinci bakışta da yarının altındaysa ölçüm yine koşar (Cemal'in doğrudan sorusu; limit) ama hüküm yalnız 'tanımın bulduğu bölgelerde' diye yazılır, tez için ÖLÇÜLEMEDİ.

## YAZILACAKLAR (B aşaması; her dönem ayrı)
1. İŞLEM DÜZEYİ (kapanan işlemler; açık kalan sayısı ayrıca): bölge içi (Z1), bölge dışı Bollinger işlemleri, aynı gün havuzdan rastgele hisse + aynı çıkış (50 çekim): işlem sayısı, kârlı pay ('kâr kesin' sözünün sayısı), ortalama, ortanca, en kötü %5, -%20 ve altı pay, +%20 ve üstü, +%50 ve üstü, tutma süresi, girişte 200 günlük ortalamanın altında pay, girişte 60 günde %20'den çok düşmüş pay. Z2 için aynı satır. Üç nüfus: uygun havuz (birincil), işaretli havuz (bilgi), bütün likit evren (bilgi; yalnız işlem düzeyi).
2. PARA (uygun havuz; 200 kura sırası; süren hesap + her yıl baştan): Z1, Z2 ortanca [5; 95]; TABAN'ı geçen eşli sıra payı; havuzu beklemek; en derin düşüş; en kötü yıl; yuva doluluğu.
3. KURAYLA SEYRELTME (seçim sınaması): havuzun bütün Bollinger sinyallerinden, yıl yıl bölge sinyali sayısı kadar sinyal kurayla bırakılır (200 çekim), aynı çıkış, aynı para kuralı; bölge kolunun ortancası bu 200 sonucun kaçıncı yüzdeliğinde.

## ETİKET (her kol; nüfus = uygun havuz; önceden yazılı)
- a = kol, TABAN'ı 200 eşli sıranın >= %90'ında geçiyor; r = kolun ortancası kurayla seyreltilmiş 200 sonucun %90'ından büyük; h (bilgi) = kol > havuzu beklemek.
- 1 'BÖLGE SÜZGECİ İYİLEŞTİRİYOR (ADAY)': iki dönemde de a VE r. 2 'DÖNEMSEL (BİLGİ)': yalnız bir dönemde a VE r. 3 'DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR': 1 / 2 değil ve iki dönemde de en derin düşüş TABAN'dan 5 puandan fazla sığ (yuva doluluğu yanında yazılır). 4 'İYİLEŞTİRMİYOR'. Z2 için a ayrıca 'Z1'i geçiyor mu' diye de yazılır (takibin eklediği).
- 'Kâr kesin' sözü: bölge içi işlemlerde -%20 ve altı pay ve en kötü %5 yazılır; kârlı pay bölge dışından ve rastgele girişten en az 5 puan yüksek değilse 'bölge girişi ayırmıyor' yazılır.

## SIRADAKİ 3 DENEME (sonuç görülmeden; iz çıkmazsa)
1. Aynı bölge + Bollinger kuralı AVRUPA'da (hiç bakılmamış kurgu; aynı sabitler).
2. Bölge tanımı HAFTALIK mumla (Cemal: ABD'de dar bölge haftalıkta net); alım yine günlük bantla.
3. Bölge + kaçınma kapısı + 2027 listesi ileri testi (31 Aralık 2026 kapanışıyla; taban / Z1 / Z2 yan yana).

## KONTROL LİSTESİ (K1 - K14)
Ana iş tanımındaki yanıtlarla aynı; değişenler: K1 kontrol = bölge dışı Bollinger işlemi + aynı gün rastgele hisse aynı çıkış + kurayla seyreltme (aynı havuz, aynı gün): EVET. K2 geleceğe bakma: bayrak <= t, kesme testi 400 karar: EVET. K4 tekilleştirme: makine hisse başına tek açık pozisyon: EVET. K7 hayatta kalma: yalnız yaşayan hisseler, her mesajda yazılır: EVET (sınır). K8 iki dönem ayrı: EVET. K9 ön kayıt bu dosya, ölçümden önce commit: EVET. K11 yeniden üretim: ana model satır dosyasından en az iki hücre: EVET. K12 ifade: 'tanımın bulduğu bölgelerde'; öneri dili yok: EVET. K14 boyut: UYGULANMAZ (öneri değil).

## YASAKLAR (alt model)
IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, skill ve örnek / işaret JSON dosyalarına dokunulmaz. iz_ara3_sert.py ve eski komutların çıktısı değişmez. Ham veri, parquet / npz, model dosyası repoya girmez. Anahtar / e-posta koda yazılmaz. Eşik sonuca göre oynatılmaz. Bulunan her hata raporda 'HATA' başlığında; 'KONTROL LİSTESİ' başlığı zorunlu. Levha anahtarı A aşaması raporunda ana modele söylenmez.
