# İŞ TANIMI — KÜÇÜK MUM BÖLGESİ: GÜNLÜK + HAFTALIK SINAMA VE GÖRSEL ONAY DOSYASI, 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + koşu). Bu dosya koşudan ÖNCE yazıldı.

Cemal (5 Ara 2026, v2 listesinden sonra): "Hepsini; tek istediğim gerçekten mumları küçük olanı bulsun kod, başka sorun yok; bir de haftalık mumlardan da küçük görünmesi nasıl olacaktır bilmiyorum."
Okuma: (1) yer ayrımı (dip / raf / tepe) şart DEĞİL, hepsi kalır; (2) tek ölçüt mumların gerçekten küçük olması; (3) 'günlükte küçük VE haftalıkta küçük' şartının nasıl kurulduğu Cemal'e sayıyla ve grafikle gösterilir. Bu iş ÖLÇÜM DEĞİL: sonrası getirisi hesaplanmaz, hüküm yok, 'al / öneri' dili yok. v2 tanımı ve listesi (KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md; kucuk_mum_bolge_2026-12-05.csv) DEĞİŞMEZ.

## 0. ÖNCE OKU
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt`.
- v2 iş tanımı, kodu (arastirma_cikti/oneri/kucuk_mum_haftalik.py; `bolge` komutu ve levha çizimi), raporu, csv'si; scratchpad `oneri/kucuk/BITTI_BOLGE.md`.
- Veri: aynı hazır günlük fiyatlar (scratchpad `oneri/bist/fiyat.pkl`, `oneri/abd/fiyat/fiyat.pkl`); 4 Aralık 2026'dan sonraki bar yok.

## 1. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, arastirma_cikti/col_qwen/ altı, iş tanımları, v1 / v2 rapor ve csv'leri, kucuk_mum_haftalik.py DIŞINDAKİ .py dosyaları. git commit / push yok. Kullanıcıya dosya gönderme / yayın yok (ana model gönderir).
- E-posta, anahtar, kullanıcı / proje adı hiçbir yere yazılmaz. Ağ gerekmez. Sonrası getirisi hesaplanmaz.
- PDF'te ve raporda 'al', 'öneri', 'kesin' yok.

## 2. GÜNLÜK ÖLÇÜ (bilgi; eşik önceden sabit)
- GEÇERLİ GÜN: V > 0 ve H > L. Günlük boy = (H − L) / C (düzeltilmiş fiyat).
- GUNLUK_ORAN = son 20 geçerli günün boy ortancası / ondan önceki 120 geçerli günün boy ortancası (önceki pencerede en az 100 geçerli gün; yoksa NA).
- GÜNLÜK KÜÇÜK = GUNLUK_ORAN <= 0,75.
- Evren: v2 havuzu (şartı geçen, süzgece takılmayan; BIST 429, ABD 2.270).
- ÇAPRAZ TABLO (her pazar): GÜNLÜK KÜÇÜK (evet / hayır / NA) x haftalık BÖLGE (evet / hayır). Ayrıca: BÖLGE = evet olanlarda GUNLUK_ORAN ortancası, en küçük, en büyük ve kaçı GÜNLÜK KÜÇÜK; GÜNLÜK KÜÇÜK olup BÖLGE olmayanların sayısı ve bunların K4_SAY dağılımı (0, 1, 2, 3+), KUTU4 ortancası (neden bölge değil: hangi şarttan kaldıkları: K4_SAY < 3, K4_MAX > 1,50, KUTU4 > 1,50 ayrı ayrı sayı).
- Tek tek değerler: OZYSR, KTB, RKLB (4 Ara 2026), ve RKLB 13 Mart 2026, TEHOL 13 Aralık 2024 (kalibrasyon örnekleri; TEHOL verisi scratchpad `oneri/kucuk/tehol_gunluk.pkl`).

## 3. GÖRSEL ONAY DOSYASI (Cemal işaretleyecek)
- Dosya: arastirma_cikti/oneri/KUCUK_MUM_BOLGE_GRAFIK_2026-12-05.pdf (tek PDF; en çok 8 MB; telefon için dikey sayfa, yaklaşık 6 x 9 inç; yazılar telefonda okunacak büyüklükte, en küçük yazı 9 punto; Türkçe karakterler doğru).
- KAPAK (1 sayfa): başlık 'Haftalık küçük mum bölgesi — 30 Kas – 4 Ara 2026'; 'Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin.'; KURAL üç satırda düz dille (son 4 haftanın en az 3'ünde haftalık mum, hissenin önceki 26 haftalık normalinin en çok 0,75 katı; arada normalin 1,5 katından büyük mum yok; dört haftalık kutu en çok 1,5 normal mum); NASIL BAKILIR (üstte haftalık 1 yıl, altta günlük 6 ay; gri alan = ölçülen dönem; her sayfada ✓ / ✗ kutusu: 'mumlar gerçekten küçük mü'); sayılar (BIST kaç, ABD kaç; çıkarılan devralmalar adlarıyla: MG, VRNS, QGEN, CART, LNTH 'fiyatı teklif fiyatına sabitlenmiş'); §2 çapraz tablonun tek cümlelik özeti; İÇİNDEKİLER (sıra, hisse, sayfa).
- HER HİSSE BİR SAYFA. Sıra: önce BIST BÖLGE listesi (15; v2 sırası), sonra ABD BÖLGE listesi (37'den teyitli 5 devralma çıkarılır: 32; v2 sırası). Toplam 47 hisse sayfası.
  - Başlık satırı: pazar, sıra, HİSSE (büyük), kapanış. İkinci satır: 'Haftalık: 4 haftanın K4_SAY'i küçük; ortanca oran K4_MED' · 'Günlük oran GUNLUK_ORAN' · 'Stop çizgisi stop_aday_b (uzaklık %)'.
  - ÜST PANEL: son 52 haftanın HAFTALIK mumları (pazartesi – cuma; ham fiyat ekseni DOĞRUSAL; yeşil / kırmızı), 20 haftalık Bollinger bandı, 50 haftalık ortalama; pencerenin 4 haftası gri gölgeli; stop çizgisi yatay kesikli çizgi.
  - ALT PANEL: son 126 işlem gününün GÜNLÜK mumları (doğrusal eksen), 20 günlük Bollinger; son 20 gün gri gölgeli; altında ince hacim çubuğu.
  - Sayfa altı: '☐ ✓ gerçekten küçük    ☐ ✗ değil' (işaretlenebilir boş kutular; düz çizim yeter) ve sayfa numarası.
- Aynı çizimle scratchpad `oneri/kucuk/levha/` altına ABD BÖLGE #25-#37 için levhalar (v2 levha düzeni: 2 x 3, haftalık; dosya adları levha_ABD_BOLGE_05.., ana modelin göz kapısı için).

## 4. ÇIKTI
- Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py dosyasına `goster` komutu EKLENİR (yeni dosya açılmaz; `test`, `kos`, `bolge` davranışı ve mevcut çıktılar değişmez; `goster` v2 csv'sini ve fiyat verisini okur, §2 tablosunu ve §3 PDF'ini üretir; eşik aynı sözlükte ayrı anahtar).
- Rapor: arastirma_cikti/oneri/KUCUK_MUM_GUNLUK_HAFTALIK_2026-12-05.md (§2 tabloları; tek tek değerler; KONTROL LİSTESİ; HATA).
- Öz denetim: PDF sayfa sayısı 48 (kapak + 47); 3 rastgele sayfada başlıktaki sayılar csv ile aynı; haftalık panelin son 4 mumu csv'deki hafta_O / H / L / C ile aynı (v2 csv'sinde varsa) ya da bağımsız yeniden hesapla aynı; PDF boyutu; Türkçe karakter denetimi (bir sayfayı PNG'ye çevirip bak).
- Bitince scratchpad `oneri/kucuk/BITTI_GOSTER.md` (çapraz tablolar, tek tek değerler, PDF yolu ve boyutu, levha yolları, HATA).
