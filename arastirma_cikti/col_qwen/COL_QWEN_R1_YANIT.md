# Qwen'in 1. tur yanıtı (Cemal iletti, 3 Aralık 2026 gece) — AYNEN

Not (ana model): Qwen dosyayı AÇAMADI (kod ortamı çalışmadı). Aşağıdaki kurallar ölçülmemiş tasarımdır. Metin Cemal'in yapıştırdığı haliyle saklanır; değiştirilmez.

---

**Önce engel: kod sandbox'ım şu an çalışmıyor.** `print("ping")` bile hata döndü — dosyayı açamadım, hiçbir ölçüm yapamadım. Bu yüzden **sayısal kanıt, kaplama/örtüşme oranı veya AUC veremiyorum**; uydurmayacağım. Aşağıdakiler *hesaplanmış sonuç değil, ön-kayıtlı tasarım*: Sandbox geri gelince ölçülüp reddedilecek hipotezler.

---

## D. UNWRITTEN RULES — 5 aday (TEST EDİLMEDİ)

KNOWN, W6–W11 ve P02–P57'yi taradım; aşağıdakilerin hiçbirini orada bulamadım. Her birinin eşiği **geçici**, ölçümden sonra değişecek.

**U1 — Bölge içinde kapanış-konumu kayması**
```
clv_t = (c_t - l_t) / (h_t - l_t)          # yalnız geçerli barlar (h>l, v>0)
Δclv  = mean(clv, son 1/3) - mean(clv, ilk 1/3)
GATE: Δclv >= +0.10  AND  mean(clv, son 1/3) >= 0.55
```
Gözle: *"Mumlar hep küçük ama baştakiler dibinden, sondakiler tepesinden kapanıyor."*
Neden yeni: KNOWN fitil kısalmasından söz ediyor, kapanış konumundan değil. W11 doji + alt fitil ölçüyor. P51 H2 tek gün kapanış konumu (olay günü), bölge-içi **kayma** değil.

**U2 — Dip dokunuşlarının seyrekleşmesi**
```
touch = { t : l_t <= min_low_zone + 0.5*ATR30 }
gaps  = ardışık touch indeksleri farkları
GATE: len(touch)>=3  AND  gaps[-1] >= 8  AND  gaps[-1] >= 1.5*median(gaps[:-1])
```
Gözle: *"Dibe dokunuşlar giderek seyrekleşiyor — tabana vuruşlar arası açılıyor."*
Neden yeni: W8 "retest sayısı" (eşik zaten kapalı), P32 "en derin dip ilk yarıda". İkisi de **zaman aralığı yapısını** ölçmüyor.

**U3 — Uçtaki son sıkışma**
```
GATE: median(TR, son 5 geçerli bar) / median(TR, tüm bölge) <= 0.70
  AND (max(high,son5) - min(low,son5)) <= 0.50 * zone_height
```
Gözle: *"Şeridin en sessiz yeri tam sonu — son hafta daha da daralıyor."*
Neden yeni: W7 küme **herhangi bir yerde**; P13 bölge/öncesi; P36 v5-v6 "narrowing **minimum mid-zone**" — orta, uç değil.

**U4 — Bölge içi hacmin yön bileşimi**
```
GATE: sum(v | c>o) / sum(v | c<o)  >= 1.20   (bölge içi)
  AND sum(v, bölge)/sum(v, önceki 30 bar) <= 1.00
```
Gözle: *"Hacim overall düşük ama var olan hacim yeşil mumlarda."*
Neden yeni: P52 kuruluk **seviyesi** (0.91/0.72), P06 "accumulation" ayrı olay seti. Bölge-içi yön bileşimi yok.

**U5 — Aşağı gap'ların geri alınması**
```
gapdown = { t in zone : o_t < c_{t-1} }
GATE: |gapdown| >= 3  AND  share( c_t >= o_t | gapdown ) >= 0.60
```
Gözle: *"Aşağı açıldığında gün içinde geri kapatıyor — aşağı gap'lar satın alınıyor."*
Neden yeni: P07/P08 "gap-down **share** <= %50" — oran, geri alma değil.

---

## F. ZONE FINDER (tasarım, çalıştırılmadı)

```
GIRDİ: bars[0..T], yalnız T'ye kadar. ÇIKTI: (is_desert, start) veya NONE
ÖN: >=120 geçerli bar geçmişi; ATR30 = mean(TR, [d-30,d-1])

for n in [20,24,28,32,40,48,64,80,96,128]:        # kütüphane uzunlukları 16..128
    Z = [T-n+1 .. T]
    # --- yer (KNOWN 1 / P24 K1) ---
    pos120 = (median(close,Z)-min(low,120)) / (max(high,120)-min(low,120))
    if pos120 > 0.35: continue
    if max(high, önceki 120) < 2.0 * max(high,Z): continue
    # --- boy / sakinlik (W9, P13) ---
    if (max(high,Z)-min(low,Z)) > 6*ATR30: continue
    if median(TR,Z) / median(TR, önceki 60) > 0.70: continue
    # --- dip erken + savunma (KNOWN 3,4 / P32) ---
    if argmin(low,Z) > 0.5*n: continue
    if min(low, Z ikinci yarı) < 0.95 * min(low, Z ilk yarı): continue
    if min(low, son 10) <= min(low,Z)*1.001: continue      # hâlâ yeni dip = düşen bıçak
    # --- yuvarlaklaşma (W6) ---
    fit low/low_min-1 ~ a*x^2+b*x+c, x∈[0,1];  a>0 ve 2a+b>0 değilse continue
    # --- UNWRITTEN kapılar ---
    score = U1+U2+U3+U4+U5   (her biri 0/1)
    if score >= 3: aday.append((n, score, start=T-n+1))

if aday: en yüksek score, eşitlikte en uzun n → döndür
else NONE
```
**Ölçeceğim örtüşme (henüz yok):** LIB_YES 37 pencerede `IoU = |benim ∩ onun| / |benim ∪ onun|`, `start` hatası (bar), recall@IoU≥0.5; ayrı ayrı **tüm LIB_YES** ve **yalnız reader2_view = B**. Onun bölgesi breakout/raf içeriyorsa sessiz şeridin bittiği barı `max(high, ilk yarı)`'nın ilk kez kapanışla aşıldığı bar olarak raporlayacağım.

**Kritik tasarım kısıtı (kendi verinizden):** LIB_NO sadece **7** pencere — özgüllük bununla ölçülemez. Doğru havuz BACKGROUND 400. Analistin rastgele sayfa tabanı **1/28 ≈ %3.6**. Yani bulucuyu **BACKGROUND'da %2–5 ateşleme** oranına sabitleyip LIB_YES recall'u o noktada raporlamak gerekir; aksi halde P32/P33'teki "yüksek recall, işe yaramaz özgüllük" tuzağı tekrarlanır.

---

## G. HONESTY LOG

- **Hesaplanan özellik: 0. Denenen eşik: 0. Reddedilen: 0.** Sandbox üç çağrıda da hata verdi; dosya açılmadı.
- Yukarıdaki 5 kural **ön-kayıt**, kanıt değil. Kendi geçmişinizde (P20: 40 sayfada 70 kural → overfit; P33: karıştırılmış etiket %95'lik 56, en iyi aile şanstan ayırt edilemedi) tam olarak bu tür listelerin çöktüğü görünüyor. Bu yüzden eşikleri şimdi sabitledim, ölçümden sonra **değiştirmeyeceğim** — sadece geçip geçmediğini raporlayacağım.
- **Örneklem uyarısı:** 37 LIB_YES / 7 LIB_NO. U2 ve U5 en az 3 dokunuş / 3 gap istiyor; kısa bölgelerde (16–22 bar) bu koşul hiç oluşmayabilir → o kurallar için etkin örneklem 37'den de küçük. `same_stock_group` ile gruplu bölme şart, yoksa aynı hissenin pencereleri sızar.
- **Tavan uyarısı:** P39'da analistin kendi tekrar tutarlılığı %75 (kappa 0.5). Hedef kappa 0.60 **onun kendi kendine uyumunun üstünde**; bu teknik olarak ulaşılamaz olabilir — ölçümde bunu ayrı raporlarım.
- Kütüphane uzunlukları 16–128 bar ve reader2_view B/R/S/X → **tek desen değil**. B-only ve tümü ayrı raporlanacak; S (yükseliş sonrası raf) muhtemelen ayrı bir sınıf.

**Yapabilmem için:** sandbox'ın tekrar çalışması yeterli — dosya zaten yüklü. Açıldığı an sırayla: (1) şema + geçerli bar sayımı, (2) 5 kuralın LIB_YES / LIB_NO / BACKGROUND dağılımı ve ateşleme oranları, (3) zone finder IoU + start hatası, (4) B-only kırılım, (5) reddedilenler listesi. Sonuçları tek indirilebilir dosya olarak veririm.
