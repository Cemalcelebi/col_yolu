# İŞ TANIMI — 7. tur sorularının kendi ölçümümüz (KEŞİF-7), 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + koşu). Bu dosya ölçümden ÖNCE yazıldı.

Durum: Cemal 7. tur görevini (COL_QWEN_R7_GOREV.md) Qwen'e verdi. Qwen'in yanıtı (5 Ara gece, Cemal'in yapıştırdığı): "Daha önce gönderdiğim sayılar bu paketten, kod aracı çalışırken hesaplandı; aynı paketi üç kez açıp doğruladım: 104.165 bar, 444 pencere, 37 / 7 / 400. Yeni ölçüm için kod aracının açık olduğu bir tur gerekiyor. Kendin çalıştırmak istersen yükleyici OKU sayfanda var." Yani sağlama tuttu, ölçüm YOK.
Karar (ana model): 7. turun soruları (A, B, C) aynı pakette kendi kodumuzla ölçülür. Sonuç dosyası Qwen'in olası yanıtından ÖNCE commit edilir; Qwen yanıtlarsa bu dosya ANAHTAR olur.

Amaç: BETİMLEME. 'kural / iz / tuttu' hükmü YOK; eşik arama YOK (bütün eşikler COL_QWEN_R7_GOREV.md'de ve KEŞİF-6'da sabit). Asıl soru: bugünkü haftalık BÖLGE kuralı (4 blok) Cemal'in kitaplık çöllerinde kaç kez tutuyor, arka planda kaç kez; günlük küçük mumla ilişkisi ne.

## 0. ÖNCE OKU
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt`.
- arastirma_cikti/col_qwen/: COL_QWEN_R7_GOREV.md (formüller §3-§5; BAĞLAYICI), COL_QWEN_R6_IS_TANIMI.md, COL_QWEN_R6_KESIF_ON_KAYIT.md (tanım okumaları: 'BACKGROUND sözde bölge', G1, G2, G3, overlap, step_eff; KEŞİF-6'da Qwen'in dedektör sayılarını birebir veren okuma kullanılır), col_qwen_kesif6.py (okunur / import edilir; DEĞİŞTİRİLMEZ), COL_QWEN_R6_KESIF_RAPOR.md, COL_QWEN_PAKET.json.

## 1. VERİ VE YASAKLAR
- Veri: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx (sha256 COL_QWEN_PAKET.json'da; önce doğrulanır; açma: zip içindeki data/bars.csv.xz + WINDOWS sayfası; sütunlar win_id, bar, o, h, l, c, v, in_region, ok). Aynı klasördeki paket_anahtar.pkl YALNIZ bellekte gruplama için (etiket kaynağı: kitaplık 12 / göz seti 25; aynı hisse grubu). Bu iki dosya dışında /root/.kasa altında hiçbir şey listelenmez / açılmaz.
- OKUNMAZ: saklı sınav (adı 'sinav' ile başlayan her dosya; COL_QWEN_BOLME.json'un sinav_* bölümleri), kasa anahtarı, KASA.py, GT / COLB / KOR anahtar dosyaları.
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, mevcut ön kayıt / yanıt / rapor / görev / iş tanımı dosyaları, mevcut .py dosyaları. git commit / push yok. Dış modele hiçbir şey gönderilmez; kullanıcıya dosya gönderilmez. Ham bar verisi repoya yazılmaz.
- Rapor ve json'da hisse adı, gerçek tarih, lib_key YOK (pencere kimliği win_id ile). E-posta, anahtar, kullanıcı / proje adı hiçbir yere yazılmaz. Ağ gerekmez.

## 2. ÖN KAYIT (ölçümden ÖNCE)
arastirma_cikti/col_qwen/COL_QWEN_R7_KESIF_ON_KAYIT.md: bu iş tanımının sha256'sı + yazım zamanı (UTC); `python IZ_KARNE.py kontrol` tablosu, her satır EVET / UYGULANMAZ + kanıt; aşağıdaki okuma kararları SONUÇ GÖRÜLMEDEN yazılır (belirsiz noktada en çok iki okuma; ikisi de raporlanır). Kod ölçüme başlamadan `IZ_KARNE.ik_kontrol_kapisi(onkayit_yolu)` çağırır.
Sabit okumalar (ana modelin):
- GEÇERLİ BAR: ok == 1. Bloklar T'den (dahil) geriye 5 geçerli barlık; blok 1 en yeni.
- BÖLGE (haftalık karşılık): R7 §3 formülü aynen; NORMAL = blok 5..30 boy ortancası, en az 20 blok yoksa NA (ölçülemedi diye ayrı sayılır).
- ARKA PLAN sözde bölgesi: KEŞİF-6 ön kaydındaki okuma (dedektör sayılarını birebir veren). T_bg = sözde bölgenin son geçerli barı.
- UZUNLUK EŞLEME: bir LIB_YES bölgesinin geçerli bar sayısı n ise karşılığı, her arka plan penceresinde T_bg'de biten n geçerli barlık dilimdir (yetmiyorsa o pencere atlanır). Eşlemeli AUC = LIB_YES bölgeleri üzerinden ortalama (eşlenmiş arka planda değeri daha küçük olanların payı; eşitlik 0,5). Ham AUC yanında yazılır.
- GÜNLÜK ORAN (bugünkü tarama ölçüsü): T'de biten son 20 geçerli barın (h - l) / c ortancası / ondan önceki 120 geçerli barın ortancası (en az 100; yoksa NA); GÜNLÜK KÜÇÜK = <= 0,75.

## 3. ÖLÇÜLECEKLER
A. HAFTALIK ÖLÇEK (R7 §3)
- A1. T = bölge sonu: BÖLGE = EVET sayısı / ölçülebilen; LIB_YES, LIB_NO, BACKGROUND (T_bg). Üç şartın her biri tek başına (K4_SAY >= 3; K4_MAX <= 1,50; KUTU4 <= 1,50).
- A2. Bölge içinde her blok sonunda (T = son bar, 5 geri, 10 geri, …; dört bloğun en az üçü bölge içinde kaldıkça): en az bir kez EVET olan LIB_YES ve LIB_NO sayısı; arka planda AYNI sayıda T ile (her LIB_YES'in T sayısı kadar; dağılım eşlenir). İlk EVET'in bölge içindeki yeri (baştan kaçıncı bar; bölge uzunluğunun yüzdesi) ortanca.
- A3. K4_MED, K4_MAX, KUTU4: LIB_YES ve BACKGROUND ortancaları, AUC.
- A4. Çapraz tablo: KEŞİF-6'daki G1 ve G2'yi (günlük) geçen / geçmeyen x BÖLGE EVET / HAYIR; LIB_YES ve BACKGROUND ayrı.
- A5. (ana modelin eki) GÜNLÜK ORAN: T = bölge sonunda ve bölge başından 20 geçerli bar sonra (bölge 20 bardan kısaysa bölge sonu); LIB_YES / LIB_NO / BACKGROUND ortancası, GÜNLÜK KÜÇÜK payı; GÜNLÜK KÜÇÜK x BÖLGE 2 x 2 (LIB_YES, BACKGROUND).
B. DÖRT SÖZ, BLOK ÖLÇEĞİNDE (R7 §4): B1 alt / üst fitil, B2 gövde payı, B3 blok ölçeğinde overlap ve step_eff, B4 dip savunması (ikinci yarının en dibi / ilk yarının en dibi; günlük barlarla). Her biri: LIB_YES ortanca, uzunluk eşlemeli BACKGROUND ortanca, eşlemeli AUC, n.
C. OVERLAP'IN TEMİZ HALİ (R7 §5): C1 overlap / n ve overlap / karekök(n): arka planda uzunlukla sıra korelasyonu ve AUC; C2 G1 ve G2'yi geçenler içinde overlap LIB_YES'i ayırıyor mu (ortancalar, AUC, n).
D. ETİKET KAYNAĞI AYRIMI: A1, A2, A5, B1 sonuçları LIB_YES içinde kitaplık 12 ve göz seti 25 için AYRI.
E. KİTAPLIK TABLOSU (44 satır; R7 §6 madde 3 sütunları + GUNLUK_ORAN + etiket kaynağı K / G) ve ARKA PLAN TABLOSU (%5, %25, %50, %75, %95; uzunluk üç dilim).

## 4. ÇIKTI
- arastirma_cikti/col_qwen/COL_QWEN_R7_KESIF_ON_KAYIT.md (önce), col_qwen_kesif7.py (tek dosya; kontrol kapısı; hata yakalama; loglama; çakışma kapısı; komutlar `test`, `kos`; sentetik birim testleri: blok kurma, NA koşulu, BÖLGE üç şartı, geçersiz bar atlama), COL_QWEN_R7_KESIF_RAPOR.md (başta düz dille 8-10 satırlık özet; sonra tablolar; KONTROL LİSTESİ; HATA), COL_QWEN_R7_KESIF_SONUC.json (Qwen yanıtı için anahtar: A-C'nin bütün sayıları + kitaplık tablosu).
- Öz denetim: A1 LIB_YES sayımı ve bir B ölçüsü ikinci, bağımsız yazılmış kısa kodla yeniden üretilir; dosya sağlaması (104.165 / 444 / 44 + 400 / 37 / 7); rapor ve json'da hisse adı / tarih taraması; `git status --short`.
- Bitince scratchpad `col_qwen_r7/BITTI.md` (özet sayılar, öz denetim, ön kayıt mühür zamanı, HATA, defter kayıt metni önerisi).
