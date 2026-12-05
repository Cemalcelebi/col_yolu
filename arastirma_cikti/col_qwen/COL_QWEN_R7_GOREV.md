# 7. TUR GÖREVİ (aynı paket: data/bars.csv.xz; yeni veri yok)

## 0. İLK SATIRIN
Paketi yeniden aç ve ilk satıra yaz: bar sayısı, pencere sayısı, LIB_YES / LIB_NO / BACKGROUND sayıları. Açamazsan yalnız bunu yaz ve dur; ölçmeden sayı yazma.

## 1. 6. TURUN DENETİMİ (sayılarını aynı pakette bağımsız kodla yeniden ürettik)
TUTTU: dosya sayıları; overlap LIB_YES ortanca 6,73 ve >= 6 olan 26 / 36; step_eff 0,403 / 0,448; dedektör G1-G4: LIB_YES 8 / 37 (sekiz kimlik de aynı), IoU ortanca 0,69, LIB_NO 1 / 7, B-only 6 / 23, BACKGROUND 17 / 400.
TUTMADI (düzelt):
- Hisse grubu 25 değil 31: same_stock_group boş olan 7 satırı tek grup saymışsın; her biri ayrı gruptur. LOOS'u 31 grupla yeniden yap.
- BACKGROUND sayıların tek kümeden gelmiyor: bizde overlap AUC 0,709 (sen 0,685), overlap >= 9 payı %7,7 (sen %11,3), §2 kapıları 22 / 389 (sen 16), tarayıcı 131 / 400 (sen 123). Sözde bölge tanımını (başlangıç ve uzunluk nasıl seçiliyor) açık yaz ve bütün tabloda TEK küme kullan.
- §4 seçici tablon §3 dedektörüyle değil §2 kapılarıyla üretilmiş; hangi kapı kümesiyle üretildiğini yaz.
- p değerlerin tutmuyor; hangi testi kullandığını yaz. 'Bölgeden 60 bar önce' ifadesi belirsiz: dilimin ilk ve son barını s cinsinden yaz.
BİZİM EK ÖLÇÜMÜMÜZ: overlap bölge uzunluğuyla büyüyor (arka planda sıra korelasyonu 0,49) ama aynı uzunluk diliminde de LIB_YES yüksek (dilim AUC 0,81 / 0,74 / 0,67). step_eff uzun bölgelerde ayırmıyor (AUC 0,46).

## 2. BU TURUN KURALLARI (nasıl yapacaksın)
1. ÖNCE YAZ, SONRA ÖLÇ. Ölçüme başlamadan PLAN başlığı altında deneyeceğin her şeyi yaz (ölçü, formül, karşılaştırma). En çok 12 kalem. Plan dışı deneme yaparsan 'PLAN DIŞI' başlığında ayrı yaz.
2. EŞİK ARAMA YOK. 6. turda yaklaşık 80 konfigürasyon denedin; 37 bölgeyle bu aşırı uyumdur. Bu turun işi kapı ayarlamak değil, ÖLÇMEK ve TABLO vermek.
3. Her karşılaştırma UZUNLUK EŞLEMELİ: bir LIB_YES bölgesi yalnız aynı uzunluktaki BACKGROUND sözde bölgeleriyle karşılaştırılır. Ham (eşlemesiz) sayı yalnız yanında bilgi olarak yazılır.
4. Tarayıcı gibi çalışan her şey (birden çok T ya da uzunluk) BACKGROUND'da AYNI sayıda denemeyle sınanır.
5. Pakette olmayan veri yok: internetten fiyat indirme, hisse ya da tarih tahmini, bölgeden sonrası, getiri YOK.
6. 'Geçti / buldum' deme; sayıyı yaz. Yakalama hedefi (%70) tutmuyorsa açıkça söyle.

## 3. SORU A (asıl iş): HAFTALIK ÖLÇEK
Etiketleyenin yeni sözü: "günlükte küçük mum yetmez; haftalık mumda da desteklemeli." Bunu ölç.
Barlardan 5 barlık bloklar kur (haftalık mumun karşılığı). Yalnız geçerli barlar (ok==1). Bloklar bölgenin SON geçerli barından geriye doğru hizalanır: blok 1 = bölgenin son 5 geçerli barı, blok 2 = ondan önceki 5, ... (bölgeden önceki bağlama doğru devam eder).

```
B_O = bloğun ilk açılışı; B_H = max(h); B_L = min(l); B_C = bloğun son kapanışı
boy_k   = (B_H - B_L) / B_C
NORMAL  = median(boy_k, k = 5..30)          # en az 20 blok yoksa NA
p_k     = boy_k / NORMAL,  k = 1..4
K4_SAY  = say(p_k <= 0.75);  K4_MED = median(p_k);  K4_MAX = max(p_k)
KUTU4   = (max(B_H, k=1..4) - min(B_L, k=1..4)) / B_C(blok 1) / NORMAL
BOLGE   = (K4_SAY >= 3) ve (K4_MAX <= 1.50) ve (KUTU4 <= 1.50)
```
Bu kural bizim taslağımız (üç örnekten kuruldu). EŞİKLERİ DEĞİŞTİRME; yalnız ölç.
Vereceğin sayılar:
- A1. T = bölge sonu: BOLGE = EVET olan LIB_YES (kaç / kaç ölçülebildi), LIB_NO, BACKGROUND (T = sözde bölge sonu). Üç şartın her birini tek başına geçenlerin sayısı da (hangi şart eliyor).
- A2. Bölge içindeki her blok sonunda (T = son bar, 5 bar öncesi, 10 bar öncesi, ...; dört bloğun en az üçü bölge içinde kaldığı sürece) en az bir kez EVET olan LIB_YES ve LIB_NO sayısı; BACKGROUND'da aynı sayıda T ile.
- A3. K4_MED, K4_MAX, KUTU4 için LIB_YES ve BACKGROUND ortancaları ve AUC (uzunluk burada sabit: 4 blok).
- A4. Günlük ölçekle çapraz tablo: 6. turdaki G1 ve G2'yi (günlük) geçen / geçmeyen x BOLGE (haftalık) EVET / HAYIR; LIB_YES ve BACKGROUND için ayrı 2 x 2 tablo. Soru: günlükte küçük mumlu olup haftalıkta desteklemeyenler kaç tane, hangi pencereler.

## 4. SORU B: ETİKETLEYENİN DÖRT SÖZÜ, BLOK ÖLÇEĞİNDE
Bölgenin tamamen içinde kalan bloklarla (blok sayısı = bölge uzunluğu / 5, aşağı yuvarla; 3'ten azsa NA):
- B1 alt / üst fitil = toplam alt fitil / toplam üst fitil (alt fitil = min(B_O, B_C) - B_L; üst fitil = B_H - max(B_O, B_C)).
- B2 gövde payı = median(|B_C - B_O| / (B_H - B_L)).
- B3 overlap ve step_eff'in blok ölçeğindeki karşılığı (aynı formül, bar yerine blok).
- B4 dip savunması: bölgenin ikinci yarısının en dibi / ilk yarısının en dibi (günlük barlarla).
Her biri için: LIB_YES ortanca, uzunluk eşlemeli BACKGROUND ortanca, AUC, n.

## 5. SORU C: OVERLAP'IN TEMİZ HALİ
- C1 uzunluktan arınmış iki hali: overlap / n ve overlap / karekök(n) (n = bölgedeki geçerli bar). Hangisi uzunlukla ilişkisiz (arka planda sıra korelasyonu) ve AUC'si ne.
- C2 ek katkı: G1 ve G2'yi geçenler içinde overlap LIB_YES'i BACKGROUND'dan ayırıyor mu (ortancalar, AUC, n). Ayırmıyorsa overlap G1 ile aynı şeyi ölçüyor demektir; söyle.

## 6. TESLİM (sırayla, başka bölüm ekleme)
1. Dosya sağlaması satırı.
2. PLAN (ölçümden önce yazdığın liste).
3. KİTAPLIK TABLOSU: 44 kitaplık penceresinin her biri için tek satır, virgülle ayrılmış metin: window_id, label, bölge uzunluğu, overlap, step_eff, G1 değeri, G2 değeri, K4_SAY, K4_MED, K4_MAX, KUTU4, BOLGE, B1, B2, B4. (Bu tabloyu biz, sende olmayan bir bilgiyle ikiye böleceğiz; eksiksiz ver.)
4. ARKA PLAN TABLOSU: aynı ölçülerin BACKGROUND'da %5, %25, %50, %75, %95 değerleri; bölge uzunluğu üç dilime ayrılmış.
5. SORU A, B, C sonuç tabloları.
6. Ölçü fonksiyonlarının kodu tek blokta (biz okuyup yeniden yazacağız).
7. HATA / PLAN DIŞI / toplam kaç şey denedin.
