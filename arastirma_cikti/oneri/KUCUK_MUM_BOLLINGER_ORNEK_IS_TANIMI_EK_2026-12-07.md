# EK 1 (7 Aralık 2026): VERİ DÜZELTMESİ (düzeltilmemiş sermaye işlemi) + YAKIN PLAN SAYFALARI + VERİ TARAMASI

Bu dosya KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_2026-12-07.md'nin ekidir; ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Tanım (§3) DEĞİŞMEZ. Yazan: ana model. Koşan: alt ajan (opus).

## E1. Adı konmuş kusur (veri)
TEHOL günlük serisinde 2025-10-13'te kapanıştan kapanışa ln -0,66 (50,95 -> 26,31). BIST'te günlük fiyat sınırı ±%10 olduğundan gerçek hareket olamaz: 13 Ekim ve sonrası kesirli (sonraki bir sermaye işlemi için düzeltilmiş), öncesi düzeltilmemiş. Sonuç: grafikte sahte çöküş; 20 mumluk bant sonraki 20 mumda şişiyor (haftalıkta Şubat 2026 sonuna kadar: Cemal'in 2026 kutusunun haftalık sonucu bozuk). Cemal'in ekranındaki grafik düzeltilmiş fiyatlıdır. Bulan: alt ajan (levhaya bakarken); ana model ham satırlarla doğruladı (2025-10-10 kapanış 50,95; 2025-10-13 açılış 25,7524, kapanış 26,3111; seride |ln| > 0,25 olan tek gün).

## E2. Düzeltme kuralı (sabit; sonuç görülmeden yazıldı)
- BIST hissesinde kapanıştan kapanışa |ln(C_t / C_{t-1})| > 0,25 olan her gün t "düzeltilmemiş sermaye işlemi"dir.
- t'den ÖNCEKİ bütün günlerin Open, High, Low, Close, Adj Close değerleri f_t = Open_t / Close_{t-1} ile çarpılır (açılış sürekliliği varsayımı; hata en çok günlük sınır kadar, ±%10). Birden çok gün varsa sondan başa zincirlenir. Hacim DEĞİŞMEZ (yalnız > 0 şartında kullanılıyor).
- fiyat_uzun.pkl DEĞİŞTİRİLMEZ; düzeltme kucuk_mum_bollinger.py içinde yüklemeden hemen sonra, yeni bir işlevle uygulanır; log'a ve rapora her düzeltmenin tarihi ve f değeri yazılır. Haftalık seri düzeltilmiş günlükten kurulur.
- ÇAPRAZ DENETİM (yalnız bilgi; kuralı değiştirmez): Yahoo'nun TEHOL.IS sermaye işlemi kaydı (yfinance splits / actions) alınabilirse rapora yazılır (tarih, oran, f ile fark); alınamazsa "alınamadı". Ağ engeli dolanılmaz; tek deneme yeter.
- YAPAY TEST (iii): (i) serisinde 200. mumdan önceki bütün O / H / L / C 2 ile çarpılır. Beklenti: işlev tek gün bulur (200. mum), f = 0,5 (± 1e-9), düzeltilmiş seri (i) serisine eşit (göreli fark < 1e-9), bölge sonucu (i) ile aynı. Ayrıca işlev (i) serisinin kendisinde hiçbir gün bulmamalı.

## E3. Yeniden koşu
test -> kos -> kesme (§4.3) -> pdf; aynı dosya adlarının üstüne. Raporda "DÜZELTME ÖNCESİ / SONRASI" tablosu: periyot başına sıkışık payı, bölge sayısı, Cemal'in iki kutusuyla kesişim. Bölge listesi yeniden numaralanır (H1.., G1..).

## E4. Gösterim (tanım değişmez; yalnız okunaklılık)
KUSUR: genel sayfalarda fiyat aralığı çok geniş olduğu için dipteki bölgelerde mumlar görünmüyor (H3 düz çizgi, Cemal'in 2024 kutusu ince şerit); Bollinger bandı ekseni büyütüyor.
PDF sırası:
1. Kapak (aynı soru; tanım üç satır; "çalışma örneğidir, onay seti değildir"; ek satır: "Önce her bölgenin yakın planı (bölgenin bittiği güne kadar), sonra bütün geçmiş (kodun işaretlemediği yerleri görmen için).").
2. YAKIN PLAN, bölge başına bir sayfa: haftalık bölgelerin hepsi; sonra Cemal'in iki tarihli kutusu HAFTALIK (mavi kesik çerçeve; kod orada bölge bulduysa turuncu da çizilir; bulmadıysa başlıkta "senin kutun: kod burada haftalıkta bölge bulmadı"); sonra günlük bölgeler (yalnız ilk mumu 2024-01-01 ve sonrası olanlar; Cemal'in kutusuyla kesişende mavi kesik çerçeve de çizilir). Pencere: bölgenin (ya da kutunun) ilk mumundan önceki 60 geçerli mum (günlükte 90) .. bölgenin (kutunun) SON mumu (sonrası çizilmez). Başlık: "H2 · haftalık · 16 mum"; tarih aralığı küçük yazıyla altında. Büyük numara bölgenin üstünde.
3. BÜTÜN GEÇMİŞ sayfaları (önceki gibi: haftalık bütün geçmiş, günlük 2024'ten bugüne).
Bütün sayfalarda: doğrusal eksen; y sınırı sayfadaki MUMLARIN en düşük L / en yüksek H değerinden (± %5 pay) kurulur, Bollinger bandı eksen dışına taşabilir (kırpılır); mum gövdeleri ve fitiller telefonda seçilecek kalınlıkta.
Levhalar yeniden: <KM_SCR>/boll/levha_BOLL_NN.png (4'er sayfa; eski levhalar silinir).

## E5. Veri taraması (aynı kusur başka yerde var mı; yalnız sayım; kural / sonuç değişmez)
Aynı |ln| > 0,25 kuralıyla (yalnız BIST hisseleri): (a) <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl; (b) kör set 1, 2, 3 ve seçki setinin fiyat dosyaları. Her dosya için: BIST hisse sayısı, böyle günü olan hisse sayısı, gün sayısı. Kör set 1 için (anahtarı Cemal'in işaretlerinden sonra açılmıştı): 32 sayfadan hangilerinin GÖSTERİLEN penceresinde ya da şerit inceliği ölçüsünün baktığı önceki 104 haftada böyle bir gün var: sayfa no, kol, Cemal'in işareti (✓ / ✗), günün yeri (gösterilen pencerede / yalnız önceki 104 haftada); ad ve tarih YAZILMAZ. Set 2, set 3 ve seçki anahtarları AÇILMAZ (yalnız dosya düzeyi sayım). ABD hisseleri için yalnız bilgi: |ln| > 0,69 gün sayısı (gerçek hareket olabilir; hüküm yok).
Çıktı: <KM_SCR>/boll/VERI_TARAMA.md (repoya konmaz; ad içerebilir) ve rapora adsız özet.

## E6. Bitiş
<KM_SCR>/boll/BITTI_BOLL2.md (EN SON yazılır): EXIT kodları, sha256'lar, düzeltme (tarih, f, Yahoo çapraz denetimi), öncesi / sonrası tablosu, yeni bölge listesi, Cemal'in iki kutusuyla kesişim, PDF sayfa listesi (sayfa no -> içerik), levha yolları, E5 özeti; en fazla 50 satır. Yasaklar §6 aynen (defter dosyaları, .claude/, kucuk_mum_ornekler.json, mevcut modüller ve iş tanımları DEĞİŞTİRİLMEZ; commit / push / dosya gönderme yok; getiri / sonrası ölçülmez; e-posta yazılmaz; bulunan her hata HATA başlığında).
