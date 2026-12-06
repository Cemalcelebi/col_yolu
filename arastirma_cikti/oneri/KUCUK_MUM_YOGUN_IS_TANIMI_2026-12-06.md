# İŞ TANIMI — KÜÇÜK MUM YOĞUNLUĞU (bölgede küçük mum çokluğu; bir iki uzun mum bozmaz), 6 Aralık 2026 (1. tur: betimleme + panel)

Yazan: ana model; ölçümden ÖNCE. Bu turda kural / eşik YOK: ölçüler Cemal'in tarihli örneklerinde ve havuzda betimlenir; kuralı ana model ayrı EK ile yazar.

## 1. Cemal'in sözü (6 Aralık 2026, yatay bant PDF'inden sonra; temizlenmiş alıntı)
"Defalarca dedim: arada bir iki mum uzun olur. Biz dip bölgesindeki küçük mumları arıyoruz. Bu, o bölgenin ortalamasını bozacak bir iki mumu ortalamaya almadan da yapılır. Çünkü gözüm o bölgede, diğer bölgelerde olmadığı kadar fazla küçük mum görürse, fiyat o bölgeden çıkınca sert bir sıçrama yapar, yukarı veya aşağı."

## 2. Neyi neden yanlış bulduk (somut kusur)
- "En büyük" şartları (v2 K4_MAX <= 1,50; v3 G5_MAX <= 1,50; gövde en büyük <= %2,00) TEK uzun mumla bölgeyi eliyor. Cemal'in kendi TEHOL 13 Aralık 2024 örneği gövde şartından bu yüzden kalmıştı (5 Aralık'ta görüldü, Cemal'e sorulmadı).
- Günlük ölçü yalnız SON 5 GÜNÜN ortancasına bakıyor. Cemal'in gözü BÖLGEDEKİ küçük mum ÇOKLUĞUNA ve bunun hissenin öteki bölgelerine göre fazlalığına bakıyor ("diğer bölgelerde olmadığı kadar").
- Yer: Cemal "dip bölgesi" diyor; kodda yer ölçüsü yok (5 Aralık: 'yer şart değil'; 6 Aralık sözü daha yeni).
- Tez yönsüz: "çıkınca sert sıçrama, yukarı veya aşağı"; liste yön söylemez.

## 3. Ölçüler (karar gününe kadar; geçerli gün = hacim > 0 ve en yüksek > en düşük; karar gününden sonraki bar atılır)
boy = (en yüksek - en düşük) / kapanış. gövde = |kapanış - açılış| / açılış.
YIL = karar gününe kadar son 250 geçerli gün (en az 150 + N gün yoksa ölçülmez). NORM = YIL'ın boy ortancası (TEK sabit cetvel: bölgeler aynı cetvelle karşılaştırılır). NORMG = YIL'ın gövde ortancası.
Küçük mum (boy) = boy <= 0,75 x NORM. Küçük gövde (mutlak) = gövde <= %1,0 (Cemal'in doji ölçüsü); (göreli) = gövde <= 0,75 x NORMG.
Pencere = karar gününe kadar son N geçerli gün; N = 30 ana ölçü (v4'ün 6 haftasıyla aynı bölge), N = 20 ve 40 duyarlılık.
- KY_N = pencerede küçük mum (boy) sayısı / N. KYG_N = gövdesi <= %1,0 olanların payı. KYGR_N = göreli gövde payı.
- Öteki bölgeler = YIL içinde, son günü şimdiki pencerenin ilk gününden ÖNCE olan bütün kayan N günlük pencereler (adım 1 gün). ONCEKI_MAX_N = bunların KY en büyüğü; SIRA_N = bunlar içinde KY'si şimdiki KY_N'den KÜÇÜK olanların payı (0-1); EN_COK_N = (KY_N >= ONCEKI_MAX_N).
- KIRP_N = pencerenin en büyük 2 boyu atıldıktan sonra kalanların ortalaması / NORM ("bir iki mumu ortalamaya almadan"). ORT_N = kırpmasız ortalama / NORM; MED_N = ortanca / NORM; EB1_N, EB2_N = en büyük iki mumun boyu / NORM.
- DIZI_N = pencerede art arda küçük mumların en uzun dizisi (bilgi).
- KONUM = (pencerenin kapanış ortancası - YIL'ın en düşüğü) / (YIL'ın en yükseği - en düşüğü) (0 = dip, 1 = tepe). DUSUS = pencerenin kapanış ortancası / pencereden önceki 60 geçerli günün en yüksek kapanışı - 1.
- Mevcut ölçüler aynı satırda: BANT_6, NET_6, v4; G5_MED, G5_MAX, v3; V3M = yalnız G5_MED <= 0,75 (G5_MAX şartsız).

## 4. Çıktılar
(a) ÖRNEKLER: arastirma_cikti/oneri/kucuk_mum_ornekler.json'daki her kayıt, her karar günü; N = 20 / 30 / 40 tabloları (yukarıdaki bütün ölçüler). TEHOL verisi KM_SCR/kucuk/tehol_gunluk.pkl.
(b) PROFİL: ESAB her Cuma 2026-09-11 .. 2026-12-04 ve TEHOL her Cuma 2024-11-01 .. 2024-12-20: KY_30, SIRA_30, EN_COK_30, KIRP_30, EB1_30, KONUM, BANT_6, NET_6.
(c) TABAN (karar 2026-12-04; havuz BIST 429, ABD 2.270; pazar pazar): KY_30, SIRA_30, KIRP_30, KYG_30, KONUM yüzdelikleri (%5, 10, 25, 50, 75, 90, 95). Sayılar: KY_30 >= 0,40 / 0,50 / 0,60 / 0,70; SIRA_30 >= 0,90 / 0,95; EN_COK_30. Çapraz: v4 ile (KY_30 >= 0,50), v4 ile EN_COK_30, v4 ile (SIRA_30 >= 0,90); her birinin KONUM <= 0,33 alt kümesi. G5_MAX şartı kalkarsa: v4 ile V3M sayısı ve bugünkü B grubundan A'ya geçecek adlar.
(d) BUGÜNKÜ v4 LİSTESİ: kucuk_mum_yatay_2026-12-06.csv'de v4 geçen ve ayıklanmamış her ad + dünkü 20 ad + ESAB + DGXX, QMLS, YEOTK (havuzda yoksa 'havuzda yok') için bütün ölçüler: arastirma_cikti/oneri/kucuk_mum_yogun_2026-12-06.csv (ham fiyat serisi yok; satır başına bir hisse).
(e) Panel (scratch): KM_SCR/kucuk/yogun/panel_yogun_2026-12-04.pkl (bütün havuz, bütün ölçüler).
(f) Rapor: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_BETIM_2026-12-06.md: başta düz dille 8-10 satır (örneklerde ne çıktı; hangi ölçü olumluları olumsuzlardan ayırıyor, hangisi ayırmıyor; 'bir iki uzun mum' örneklerde ne kadar büyük: EB1, EB2), sonra tablolar, KONTROL LİSTESİ, HATA. Kural / eşik önerisi YAZILMAZ; getiri hesaplanmaz.
(g) KM_SCR/kucuk/yogun/BITTI_YOGUN.md (düz yanıt, sayılar, dosya yolları, KONTROL LİSTESİ, HATA, git status).

## 5. Kod ve test
kucuk_mum_yatay.py'ye yeni bölüm (çalışan test / betim / tara / pdf kısmına DOKUNMA; çakışma kapısını koru): komutlar `yogun-test` ve `yogun-betim --karar [--etiket] [--cikti]`. Mevcut `test` EXIT 0 kalmalı.
Sentetik testler (yogun-test): (1) sabit oynaklıklı rastgele seri (en az 200 tekrar): EN_COK_30 payı ve SIRA_30 >= 0,90 payı SAYIYLA raporlanır (dedektörün rastgele seride ne sıklıkta çıktığı; taban); (2) son 30 günde oynaklığı yarıya inen seri: KY_30 yüksek, EN_COK_30 evet; (3) aynı seriye 2 dev mum (5 x NORM) eklenince KY_30 en çok 2 / 30 düşer, KIRP_30 değişmez (tolerans içinde), EN_COK_30 hâlâ evet ("bir iki uzun mum bozmaz"); ORT_N ise belirgin büyür; (4) karar gününden sonraki barlar değişince sonuç değişmez; (5) YIL kısa seride 'ölçülemedi'.
Bağımsız sağlama: en az 3 hücre (ESAB 2026-10-23, TEHOL 2024-12-13, bir havuz hissesi) kucuk_mum_yatay'ı içe aktarmayan kısa kodla yeniden üretilir.

## 6. Yasaklar
Ana iş tanımlarındaki yasaklar aynen (KUCUK_MUM_YATAY_IS_TANIMI_2026-12-06.md): defter dosyaları, .claude/, CEMAL_BOLGELER.json, kucuk_mum_ornekler.json, kucuk_mum_haftalik.py, kucuk_mum_sirala.py, bütün iş tanımı dosyaları ve 2026-12-05 / 2026-12-06 etiketli mevcut çıktılar (kucuk_mum_yatay_2026-12-06.csv, KUCUK_MUM_YATAY_*.md / .pdf) DEĞİŞTİRİLMEZ. Commit / push / dosya gönderme yok. E-posta, anahtar yok. Ham fiyat repoya yazılmaz. Getiri / sonrası hesabı yok. Eşik önerisi yok.
