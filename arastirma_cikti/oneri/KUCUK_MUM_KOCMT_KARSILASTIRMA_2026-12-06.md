# KOCMT 1. / 2. kutu karşılaştırması (6 Aralık 2026)

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_IS_TANIMI_2026-12-06.md İŞ A. Kod: kucuk_mum_yatay.py `kocmt` (bölüm 5d). Veri: düzeltilmemiş OHLC, yalnız oran; geçerli gün hacim > 0 ve en yüksek > en düşük. BETİMLEME: kural, eşik, getiri yok.

Kutular: K1 = 2026-03-02 .. 2026-06-12; K1S = 2026-05-04 .. 2026-06-12; K1G = 2025-12-01 .. 2026-06-12; K2 = 2026-10-26 .. 2026-12-04. KOD cetveli = kutudan önceki 26 hafta (günlükte 120 gün); YIL = kutu sonuna kadar 52 hafta (günlükte 250 gün; kutu dahil); GRAFİK = 4 Aralık 2026'ya kadar 52 hafta (250 gün; dört kutu için aynı).

## Düz dille (yalnız sayı)

- ÖLÇEK: haftalık boy ortancası K1 %6,3 (0,160 TL), K2 %10,8 (0,240 TL); 4 Aralık grafiğinde doğrusal eksende görünen yükseklik K1 0,036, K2 0,055 (grafik yüksekliğinin payı); log eksende K1 0,055, K2 0,091.
- PERSPEKTİF: K2'nin haftalık boyu KOD cetveline göre 0,58 (cetvel %18,5), GRAFİK cetveline göre 1,19 (cetvel %9,1); K1'in boyu KOD cetveline göre 0,69 (cetvel %9,1), GRAFİK cetveline göre 0,69.
- UZUNLUK: K1 15 hafta, K1G 28 hafta, K2 6 hafta.

## Farkı en çok taşıyan 5 ölçü (K1 / K2 oranı; |ln oran| büyükten; uzunluk ve konum hariç)

| # | Periyot | Ölçü | K1 | K2 | K1 / K2 |
|---|---|---|---|---|---|
| 1 | gunluk | Küçük mum payı (GRAFİK) | 0,706 | 0,069 | 10,24 |
| 2 | gunluk | Küçük mum payı (YIL) | 0,338 | 0,069 | 4,90 |
| 3 | haftalik | Önceki 26 hafta tepe-dip % | -23,463 | -65,884 | 0,36 |
| 4 | haftalik | Gövde ortanca % | 2,273 | 5,740 | 0,40 |
| 5 | haftalik | En büyük boy % | 12,451 | 26,154 | 0,48 |

Sayı satırları (küçük mum sayısı, zıplama sayısı) sıralamaya girmez (kutu uzunluğuyla büyür; payları girer). Oranı tanımsız (bir kutuda sıfır) ölçüler: haftalik Küçük mum payı (YIL): K1 0,40, K2 0,00; haftalik Küçük mum payı (GRAFİK): K1 0,53, K2 0,00.

## Tablo: haftalık

| Ölçü | K1 | K1S | K1G | K2 |
|---|---|---|---|---|
| Uzunluk: hafta | 15 | 6 | 28 | 6 |
| Uzunluk: geçerli gün | 68 | 26 | 132 | 29 |
| Boy ortanca % | 6,27 | 6,59 | 6,45 | 10,77 |
| Boy ortalama % | 6,53 | 7,23 | 6,91 | 12,73 |
| En büyük boy % | 12,45 | 12,45 | 12,45 | 26,15 |
| 2. büyük boy % | 10,31 | 10,31 | 12,12 | 13,56 |
| Gövde ortanca % | 2,27 | 2,67 | 2,44 | 5,74 |
| Doji payı (<= %0,5) | - | - | - | - |
| Küçük gövde payı (<= %1) | - | - | - | - |
| Boy ortanca TL | 0,160 | 0,175 | 0,170 | 0,240 |
| Görünen yükseklik (doğrusal) | 0,036 | 0,040 | 0,039 | 0,055 |
| Görünen yükseklik (log) | 0,055 | 0,057 | 0,055 | 0,091 |
| Cetvel KOD % | 9,10 | 6,78 | 10,17 | 18,51 |
| Cetvel YIL % | 7,66 | 7,66 | 7,66 | 9,07 |
| Cetvel GRAFİK % | 9,07 | 9,07 | 9,07 | 9,07 |
| Boy / KOD | 0,69 | 0,97 | 0,63 | 0,58 |
| Boy / YIL | 0,82 | 0,86 | 0,84 | 1,19 |
| Boy / GRAFİK | 0,69 | 0,73 | 0,71 | 1,19 |
| Küçük mum sayısı (KOD) | 8 | 1 | 18 | 5 |
| Küçük mum payı (KOD) | 0,53 | 0,17 | 0,64 | 0,83 |
| Küçük mum sayısı (YIL) | 6 | 3 | 10 | 0 |
| Küçük mum payı (YIL) | 0,40 | 0,50 | 0,36 | 0,00 |
| Küçük mum sayısı (GRAFİK) | 8 | 3 | 15 | 0 |
| Küçük mum payı (GRAFİK) | 0,53 | 0,50 | 0,54 | 0,00 |
| Bant % | 20,0 | 19,3 | 26,7 | 30,0 |
| Bant / KOD | 2,20 | 2,84 | 2,63 | 1,62 |
| Bant / YIL | 2,61 | 2,51 | 3,49 | 3,31 |
| Bant / GRAFİK | 2,21 | 2,13 | 2,95 | 3,31 |
| Net kayma % | 6,7 | -2,3 | -9,2 | -3,9 |
| Net / KOD | 0,73 | -0,34 | -0,90 | -0,21 |
| Net / YIL | 0,87 | -0,30 | -1,20 | -0,43 |
| Net / GRAFİK | 0,74 | -0,26 | -1,01 | -0,43 |
| Eğim % / hafta | 0,42 | -1,42 | -0,29 | -1,43 |
| Adım verimi | 0,17 | 0,12 | 0,11 | 0,10 |
| Zıplama mumu (>= 1,5 x GRAFİK) | 0 | 0 | 0 | 1 |
| Kırpılmış boy / GRAFİK | 0,64 | 0,57 | 0,72 | 1,01 |
| Konum (52 hafta, kutu sonu) | 0,39 | 0,43 | 0,45 | 0,07 |
| Konum (4 Ara grafiği) | 0,13 | 0,14 | 0,14 | 0,07 |
| Önceki 26 hafta tepe-dip % | -23,5 | -26,3 | -22,5 | -65,9 |
| Öncesi haftalık boy ortanca % | 9,10 | 6,78 | 10,17 | 18,51 |

## Tablo: günlük

| Ölçü | K1 | K1S | K1G | K2 |
|---|---|---|---|---|
| Uzunluk: hafta | 15 | 6 | 28 | 6 |
| Uzunluk: geçerli gün | 68 | 26 | 132 | 29 |
| Boy ortanca % | 2,63 | 2,65 | 2,60 | 4,98 |
| Boy ortalama % | 3,02 | 3,26 | 3,10 | 5,62 |
| En büyük boy % | 8,95 | 8,95 | 8,95 | 13,27 |
| 2. büyük boy % | 8,16 | 8,16 | 8,42 | 10,38 |
| Gövde ortanca % | 1,15 | 1,15 | 1,15 | 2,34 |
| Doji payı (<= %0,5) | 0,26 | 0,19 | 0,26 | 0,14 |
| Küçük gövde payı (<= %1) | 0,43 | 0,35 | 0,41 | 0,21 |
| Boy ortanca TL | 0,070 | 0,070 | 0,070 | 0,120 |
| Görünen yükseklik (doğrusal) | 0,016 | 0,016 | 0,016 | 0,027 |
| Görünen yükseklik (log) | 0,023 | 0,023 | 0,022 | 0,042 |
| Cetvel KOD % | 3,37 | 2,62 | 3,84 | 6,97 |
| Cetvel YIL % | 3,10 | 3,10 | 3,10 | 4,42 |
| Cetvel GRAFİK % | 4,42 | 4,42 | 4,42 | 4,42 |
| Boy / KOD | 0,78 | 1,01 | 0,68 | 0,71 |
| Boy / YIL | 0,85 | 0,85 | 0,84 | 1,13 |
| Boy / GRAFİK | 0,60 | 0,60 | 0,59 | 1,13 |
| Küçük mum sayısı (KOD) | 31 | 5 | 82 | 17 |
| Küçük mum payı (KOD) | 0,46 | 0,19 | 0,62 | 0,59 |
| Küçük mum sayısı (YIL) | 23 | 9 | 48 | 2 |
| Küçük mum payı (YIL) | 0,34 | 0,35 | 0,36 | 0,07 |
| Küçük mum sayısı (GRAFİK) | 48 | 18 | 92 | 2 |
| Küçük mum payı (GRAFİK) | 0,71 | 0,69 | 0,70 | 0,07 |
| Bant % | 20,1 | 19,1 | 26,6 | 29,7 |
| Bant / KOD | 5,97 | 7,29 | 6,93 | 4,27 |
| Bant / YIL | 6,49 | 6,17 | 8,58 | 6,73 |
| Bant / GRAFİK | 4,55 | 4,33 | 6,02 | 6,73 |
| Net kayma % | 6,7 | -2,3 | -9,1 | -3,9 |
| Net / KOD | 1,99 | -0,88 | -2,38 | -0,56 |
| Net / YIL | 2,16 | -0,74 | -2,94 | -0,88 |
| Net / GRAFİK | 1,52 | -0,52 | -2,07 | -0,88 |
| Eğim % / hafta | 0,54 | -1,63 | -0,34 | -1,07 |
| Adım verimi | 0,06 | 0,05 | 0,04 | 0,05 |
| Zıplama mumu (>= 1,5 x GRAFİK) | 2 | 2 | 5 | 6 |
| Kırpılmış boy / GRAFİK | 0,64 | 0,64 | 0,68 | 1,17 |
| En büyük günlük değişim % | 7,9 | 7,9 | 7,9 | 7,3 |
| |değişim| >= %9 gün | 0 | 0 | 0 | 0 |
| Konum (52 hafta, kutu sonu) | 0,37 | 0,45 | 0,46 | 0,07 |
| Konum (4 Ara grafiği) | 0,12 | 0,14 | 0,14 | 0,07 |
| Önceki 26 hafta tepe-dip % | -23,5 | -26,3 | -22,5 | -65,9 |
| Öncesi haftalık boy ortanca % | 9,10 | 6,78 | 10,17 | 18,51 |
| Hacim kutu / önceki 120 gün | 0,63 | 1,10 | 0,97 | 0,39 |
| En büyük hacim / kutu ortanca | 3,80 | 2,61 | 4,11 | 2,08 |

Not: günlük satırlarda cetvel KOD = önceki 120 geçerli gün, YIL = kutu sonuna kadar 250 gün, GRAFİK = 4 Aralık'a kadar 250 gün; eğim günlükte gün eğimi x 5 (% / hafta). Haftalık mum yalnız geçerli günlerden; 2026-05-29 haftası 2 gün (bayram).

## KONTROL LİSTESİ

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 | UYGULANMAZ | betimleme; getiri, eş, plasebo yok; 'öteki bölgeler' hissenin kendi geçmiş pencereleri; rastgele seri tabanı yogun-test T1 |
| K2 | EVET | ky_kes karar sonrası barı atar, kalırsa durur; km_veri_yukle 2026-12-04 sonrasını atar; yogun-test T4 (karar sonrası barlar değişince ölçü aynı) |
| K3 | EVET | geçerli gün V>0, H>L, sonlu ve > 0; yogun-test T6 (hacimsiz / H=L gün eklenince sonuç o günler atılmış seriyle birebir) |
| K4 | UYGULANMAZ | olay sayımı yok; her hisse / karar günü bir satır |
| K5 | UYGULANMAZ | giriş / getiri hesaplanmaz |
| K6 | EVET | ham OHLC, yalnız oran; KOCMT Adj Close / Close 2024-12 - 2026-12 boyunca 1,00 (bölünme / düzeltme yok, denetlendi) |
| K7 | UYGULANMAZ | tek hisse, iki kutu; evren yok |
| K8 | UYGULANMAZ | bir hisse, iki kutu (n = 2 kutu): betimleme; kural çıkarılmaz |
| K9 | EVET | iş tanımı commit 9d06c93 koşudan önce; ön kayıt KM_SCR/kucuk/yogun/ONKAYIT_YOGUN.md kod ve ölçümden önce; eşik arama yok |
| K10 | EVET | kutu hafta sayıları iş tanımıyla (15 / 6 / 28 / 6) mekanik denetlenir (kk_hesap durur); haftalık mumlar ham günlükten yeniden kuruldu |
| K11 | EVET | K1 ve K2 haftalık boy ortancası, bant ve küçük mum sayısı (GRAFİK) bağımsız kısa betikle (yogun/bagimsiz_kocmt.py) aynı |
| K12 | EVET | rapor yalnız sayı; kural, eşik önerisi, 'al / öneri' yok; düz dil bölümü yalnız 'şu sayı çıktı' |
| K13 | EVET | çakışma kapısı + e-posta sızıntı kapısı + kontrol kapısı (iki dosya); commit'li çıktı kapısı; yasak dosyalara dokunulmadı; commit yok |
| K14 | UYGULANMAZ | öneri / boyut yok |

## HATA

- (koşu sırasında yok)
