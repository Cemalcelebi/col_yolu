# KÜÇÜK MUM YOĞUNLUĞU: EK İŞ TANIMI (6 Aralık 2026; koşudan önce yazıldı, değiştirilmez)

Ana iş tanımı: KUCUK_MUM_YOGUN_IS_TANIMI_2026-12-06.md (K1-K14 kontrol listesi, yasaklar ve betimleme kuralları AYNEN geçerli). Bu EK ona iki iş ekler. Kural / eşik önerisi ve getiri ölçümü YOK; yalnız betimleme.

## Cemal'in yeni sözleri (6 Aralık 2026; KOCMT haftalık grafiği, iki daire)
1. "Benim çizdiğim 1. kutu ile senin kodunun çizdiği 2. kutu arasında gözümde çok fark var; birincide sanki enerji biriktirip zıplama yapacak ve mumlar küçük, bu bariz gözüküyor; ikide senin çizdiğin: bir zorlama veya pay alım, bir iki zıplama ama mum küçük değil, eğim yukarı değil."
2. "Bu kutu uzun olmalı, yani çok sayıda mum içermeli."
3. "Kod ile 1. ve 2. kutuların karşılaştırmasını göreyim; belki de farklı şeyler işin içinde; ölçek mi, perspektif mi olabilir; yani her şey."

Örnekler (tek kaynak arastirma_cikti/oneri/kucuk_mum_ornekler.json; alt ajan değiştirmez): KOCMT_K1 (olumlu; 2026-03-02 .. 2026-06-12; 15 hafta; kırılım haftası 2026-06-19) ve KOCMT_K2 (olumsuz; 2026-10-26 .. 2026-12-04; kodun v4 penceresi, 6 hafta).

## Neyi neden yanlış bulduk (ana model; ölçümden önce)
- v4'ün cetveli YEREL: "normal haftalık mum" (NH) pencereden hemen önceki 26 haftadan alınıyor. KOCMT'de o 26 hafta ralli + çöküş (haftalık boy %17-50); bu yüzden boyu %8-26 olan haftalar "küçük" çıkıyor (bant 1,78 normal mum). Cemal iki kutuya AYNI grafikte, bugünden bakıyor; kod her kutuyu kendi karar gününde, kendi yakın geçmişiyle ölçüyor (perspektif farkı adayı).
- Pencere KISA: 6 hafta; Cemal "kutu uzun olmalı, çok sayıda mum" diyor.
- Ölçek: doğrusal eksende, tepesi 6,39 olan grafikte 2,5 TL'deki mum olduğundan küçük görünebilir; iki kutu aynı fiyat düzeyinde (2,2-2,9) olduğu için ölçek tek başına farkı açıklamayabilir; SAYIYLA gösterilecek.
Bunlar ADAY açıklamalardır; hangisinin farkı taşıdığını aşağıdaki tablo gösterir.

## İŞ A: KOCMT kutu karşılaştırması (Cemal'e gidecek; önce bu)
Kutular: K1 = 2026-03-02 .. 2026-06-12 (15 hafta); K1S = K1'in son 6 haftası (2026-05-04 .. 2026-06-12; K2 ile eşit uzunluk); K1G = geniş okuma 2025-12-01 .. 2026-06-12 (28 hafta); K2 = 2026-10-26 .. 2026-12-04 (6 hafta). Haftalık = W-FRI; geçerli bar = hacim > 0 ve en yüksek > en düşük; veri KM_SCR/bist/fiyat.pkl (düzeltilmemiş OHLC; yalnız oran).
Her kutu için (haftalık VE günlük ayrı satır):
1. UZUNLUK: hafta sayısı, geçerli gün sayısı.
2. MUTLAK MUM: boy = (H-L)/C ortanca, ortalama, en büyük iki değer; gövde = |C-O|/O ortanca; günlükte doji payı (gövde <= %0,5) ve küçük gövde payı (<= %1,0).
3. ÖLÇEK: boy ortancası TL; grafikte görünen yükseklik = boy_TL / (4 Aralık 2026'da görünen 52 haftanın en yükseği - en düşüğü) [doğrusal eksen] ve ln(H/L) ortancası / ln(yıl en yüksek / yıl en düşük) [log eksen].
4. PERSPEKTİF (aynı mum, üç cetvel): boy ortancası / (a) KOD cetveli = kutunun ilk haftasından önceki 26 geçerli haftanın boy ortancası; (b) YIL cetveli = kutunun son haftasına kadar son 52 geçerli haftanın boy ortancası (kutu dahil); (c) GRAFİK cetveli = 4 Aralık 2026'ya kadar son 52 haftanın boy ortancası (dört kutu için aynı sayı). Cetvellerin kendisi de (mutlak %) yazılır.
5. KÜÇÜK MUM YOĞUNLUĞU: boy <= 0,75 x cetvel olan mum sayısı ve payı; (a), (b), (c) için ayrı; haftalık ve günlük (günlükte cetvel: önceki 120 gün / son 250 gün / 4 Aralık'a kadar 250 gün).
6. BANT VE EĞİM: (en yüksek - en düşük) / kapanış ortancası (mutlak % ve üç cetvel birimiyle); net kayma (son kapanış - ilk açılış; aynı birimler); kapanışların doğrusal eğimi (% / hafta); adım verimi = |net| / mutlak haftalık değişimlerin toplamı.
7. ZIPLAMA: boy >= 1,5 x GRAFİK cetveli olan hafta ve gün sayısı; en büyük günlük |kapanış değişimi|; |değişim| >= %9 gün sayısı; en büyük iki mum atılınca ortalama boy (kırpılmış) / GRAFİK cetveli.
8. YER: kutu kapanış ortancasının, kutunun son gününe kadar 52 haftalık en düşük - en yüksek aralığındaki konumu (0 = dip, 1 = tepe) ve 4 Aralık grafiğindeki konumu; kutudan önceki 26 haftada tepe-dip düşüşü (%).
9. HACİM: kutu içi günlük hacim ortancası / kutudan önceki 120 günün ortancası; kutu içi en büyük hacim / kutu ortancası.
10. ÖNCESİ: kutudan önceki 26 haftanın haftalık boy ortancası (mutlak %): "öncesi sakin mi, fırtınalı mı".
Çıktılar:
- arastirma_cikti/oneri/KUCUK_MUM_KOCMT_KARSILASTIRMA_2026-12-06.md: tablo (satır = ölçü, sütun = K1, K1S, K1G, K2) + "farkı en çok taşıyan 5 ölçü" (K1 / K2 oranına göre sıralı; yorum yok, yalnız sayı) + ölçek / perspektif satırlarının düz dille birer cümlelik okuması.
- arastirma_cikti/oneri/KUCUK_MUM_KOCMT_KARSILASTIRMA_2026-12-06.pdf (2-3 sayfa, mobilde okunur; Türkçe karakter): s1 = KOCMT haftalık mum grafiği Aralık 2025 - 4 Aralık 2026, doğrusal eksen, K1 ve K2 kutuları çizili + altında AYNI grafik log eksende; s2 = K1S ve K2 yan yana, AYNI yüzde ölçeğinde (y ekseni kapanış ortancasının ±%20'si), üstte haftalık, altta günlük mumlar; s3 = tablonun 12-15 satırlık özeti büyük puntoyla. Öneri / al / getiri dili yok.
- PNG kopyaları KM_SCR/kucuk/yogun/kocmt_s1.png, kocmt_s2.png, kocmt_s3.png (ana model bakacak).

## İŞ B: uzun kutu + yıllık cetvel ölçüleri (bütün havuz; betimleme)
Karar günü 2026-12-04 (havuz: BIST + ABD) ve örneklerin karar günleri (KOCMT_K1: 2026-05-15, 06-05, 06-12; KOCMT_K2: 2026-12-04; ESAB, TEHOL, RKLB, OZYSR: json'daki günler; veri yetmeyen örnek 'VERİ YETMİYOR' diye yazılır, uydurulmaz).
CY = karar gününe kadar son 52 geçerli haftanın haftalık boy ortancası (pencere dahil; en az 40 hafta). Küçük hafta = boy <= 0,75 x CY.
- HKY_M (M = 8, 12, 16, 20): son M haftada küçük hafta sayısı ve payı.
- HKIRP_M: son M haftanın en büyük 2 boyu atılıp ortalama / CY. HMED_M: ortanca / CY.
- HBANT_M: (en yüksek - en düşük) / kapanış ortancası, mutlak % ve / CY. HNET_M: net kayma / CY. HEGIM_M: kapanış eğimi % / hafta.
- HSIRA_M: şimdiki pencerenin HKY_M değerinin, son 52 haftada onunla örtüşmeyen öteki M haftalık kayan pencerelere göre sırası (0-1) ve EN_COK (evet / hayır).
- UZUN70_H: karar haftasından geriye, içindeki haftaların en az %70'i küçük olan EN UZUN pencere (L = 4 .. 40 hafta; yoksa 0). UZUN70_G: aynısı günlükte (N = 10 .. 150 gün; küçük gün = boy <= 0,75 x son 250 günün ortancası).
- Günlük yoğunluk ölçüleri (ana iş tanımındaki KY_N, KIRP_N, SIRA_N) N = 60 ve 90 için de.
- BANTY_6, NETY_6 ve BANTY_12, NETY_12: v4 ölçüleri ama cetvel CY.
- KONUM ve DUSUS (ana iş tanımındaki gibi).
Çıktılar: (a) örnek tablosu (satır = örnek x karar günü; olumlu / olumsuz işaretli); (b) KOCMT Cuma profili 2026-01-02 .. 2026-12-04 (HKY_12, HKIRP_12, UZUN70_H, UZUN70_G, BANTY_12, v4 BANT_6, v4 geçer / kalır); (c) havuz yüzdelikleri (p5, p10, p25, p50, p75, p90) ve v4 çaprazı: 4 Aralık'ta v4'ten geçen 168 adın bu ölçülerdeki dağılımı, UZUN70_H >= 8 / 12 / 16 olan ad sayıları (pazar pazar); (d) arastirma_cikti/oneri/kucuk_mum_yogun_ek_2026-12-06.csv; (e) KM_SCR/kucuk/yogun/panel_yogun_ek_2026-12-04.pkl; (f) rapor arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_BETIM_2026-12-06.md (KONTROL LİSTESİ ve HATA başlıklı).
Sentetik test (ek): düz oynaklıklı rastgele seride UZUN70_H >= 12 payı sayıyla; son 15 haftası yarı oynaklıklı seride UZUN70_H 12-18 arası; içine 2 dev hafta eklenince UZUN70_H en çok 3 hafta kısalır; karar sonrası bar değişince hiçbir ölçü değişmez.

## Teslim
Önce İŞ A (bitince KM_SCR/kucuk/yogun/BITTI_A.md: çıktı yolları + tablo özeti), sonra ana iş tanımının betimlemesi ve İŞ B (bitince KM_SCR/kucuk/yogun/BITTI_YOGUN.md, içinde EK'in özeti de). `python arastirma_cikti/oneri/kucuk_mum_yatay.py test` EXIT 0 kalmalı (yeni json satırları mevcut sekiz bilinen cevabı bozmamalı). Yasaklar aynen: defter dosyaları, .claude/, kucuk_mum_ornekler.json, commit / push / dosya gönderme yok; ham fiyat repoya girmez.
