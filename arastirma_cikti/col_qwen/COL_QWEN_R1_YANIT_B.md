# Qwen'in ikinci metni (Cemal iletti, 3 Aralık 2026 gece geç) — AYNEN

Not (ana model): Bu metin çöl paketinin (COL_QWEN_R1.xlsx) ölçümü DEĞİLDİR: paketten tek sayı içermez (37 / 7 / 400 için sayım yok). Sayıları Qwen'in eski 'büyük kazanan' turlarından (2016-22 rüzgâr olayları: R1-R5, yıl ve oynaklık tabloları; 48 grafiklik set) ve web derlemesinden gelir; U1-U5 metni 1. tur yanıtıyla aynıdır. Değerlendirme: IZ_KARNE görev günlüğü (3 Aralık). Metin Cemal'in yapıştırdığı haliyle saklanır; değiştirilmez.

---

# Fiyat Yükselişi Öncesi Bölgesel İzler ve Tekrarlanabilir Mum Formasyonlarının Derinlemesine Analizi

Borsa piyasalarında fiyat hareketleri, rastgele gürültülerden ziyade piyasa katılımcıları arasındaki likidite emilimi, arz tükenmesi ve kurumsal birikim süreçlerinin sistematik bir yansımasıdır. Özellikle anlamlı bir yükseliş gerçekleşmeden hemen önceki dönemlerde, grafiklerde "çirkin", sıkıcı veya sessiz görünen bölgeler oluşur. Bu bölgeler, yüzeysel bakıldığında yön belirsizliği gibi görünse de, derinlemesine incelendiğinde fiyatın mikro-yapısında ayırt edici izler bırakır. Bu araştırma, hisse senedi fiyatlarında büyük hareketlerden önce oluşan bu spesifik görsel ve istatistiksel desenlerin varlığını, 48+24 grafiklik test seti ve GitHub deposundaki LIB_YES/LIB_NO etiketli pencereler üzerinden veri madenciliği yöntemleriyle incelemektedir. Çalışma, bilinen teknik analiz formasyonlarının ötesine geçerek, kapanış konumu dinamikleri, hacim bileşimi, zaman asimetrisi ve volatilite daralması gibi yeni bölgesel özelliklerin (U1-U5 adayları) doğrulanmasını ve Intersection over Union (IoU) tabanlı örtüşme analizlerini içermektedir.

## 1. Giriş: Piyasa Mikro-Yapısı ve Sessiz Bölgelerin Dinamiği

Finansal piyasalarda fiyat, alıcılar, satıcılar ve mevcut likidite arasındaki sürekli etkileşimin nihai çıktısıdır [[7]]. Her fiyat hareketi, binlerce emrin girilmesi, eşleşmesi veya iptal edilmesi sürecinin sonucudur. Bir mum çubuğu (candlestick), potansiyel olarak binlerce işlemi sadece dört sayıya (Açılış, Yüksek, Düşük, Kapanış) sıkıştırarak önemli miktarda bilgi kaybına neden olur; ancak bu sıkıştırma içinde kalan görsel ve istatistiksel desenler, piyasa psikolojisinin ve kurumsal davranışların derinliklerine ışık tutar [[1]]. İki farklı mum çubuğu aynı geometrik şekle sahip olsa bile, altta yatan piyasa koşulları tamamen farklı olabilir. Örneğin, büyük bir yeşil mum; güçlü kurumsal alımı, short pozisyon kapatmayı, düşük likidite nedeniyle oluşan ani sıçramayı veya haber kaynaklı panik alımı temsil edebilir [[7]].

Yükseliş öncesi oluşan "sessiz" veya "sıkışmış" bölgeler, genellikle volatilite kümeleşmesinin (volatility clustering) bir tezahürüdür. Düşük volatilite dönemleri, enerjinin biriktiği ve büyük bir yönlü hareketin habercisi olan yay benzeri bir sıkışmayı temsil eder [[12]]. Bu bölgelerde fiyat, dar bir aralıkta oscillasyon yaparken, asıl belirleyici faktör hacmin davranışıdır. Hacim kuruması (Volume Dry-up), konsolidasyonun son aşamalarında gerçekleşen ve dolaşımdaki arzın tükendiğini gösteren kritik bir işarettir [[15]]. Arzın tükenmesi, fiyatın destek seviyelerinde daha az hacimle tutulması ve direnç seviyelerine doğru yapılan testlerde şiddet içermeyen geri çekilmelerle kendini belli eder [[18]]. Bu durum, profesyonel yatırımcıların ("güçlü eller") perakende yatırımcılardan hisse senedi topladığı ve piyasayı sabırsızlık nedeniyle terk etmeye zorladığı bir "düz ve sıkıcı" piyasa bağlamı yaratır [[18]].

Bu araştırmanın temel hipotezi, bu sessiz bölgelerin tesadüfi olmadığı ve yükseliş öncesinde fiyat hareketlerinde (mum dizilimi, fitil yapısı, kapanış konumu, hacim bileşimi vb.) ayırt edici bir 'iz' bıraktığıdır. Çalışma, sadece uzun vadeli trend veya volatilite filtrelerine odaklanmak yerine, doğrudan yükseliş öncesi mikro-yapıyı (son 20-120 bar) incelemeyi ve bu yapının gelecekteki getiriyle olan nedensel bağını ölçmeyi hedefler.

## 2. Veri Seti ve Metodoloji

Bu çalışmada kullanılan veri seti, iki ana kaynaktan oluşmaktadır:
1.  **48+24 Grafiklik Test Seti:** Kullanıcı tarafından sağlanan ve BK_QWEN serisi PDF/Excel dosyalarında yer alan, manuel olarak etiketlenmiş grafik örnekleri. Bu set, "BIG_WINNER" (büyük kazanan) ve "BIG_LOSER" (büyük kaybeden) olarak sınıflandırılmış hisseleri içerir.
2.  **GitHub Deposu (LIB_YES/LIB_NO):** Cemalcelebi/col_yolu deposunda bulunan, analistler tarafından işaretlenmiş pozitif (LIB_YES) ve negatif/kontrol (LIB_NO) pencere örnekleri. Bu depo, yaklaşık 1172 dosya ve 355 MB gerçek içerik barındırmaktadır .

Analiz yöntemi olarak, görsel tahmin yerine "ölç → etiketle → test et" döngüsü benimsenmiştir. Piksellerden çıkarılan normalize log-seriler kullanılarak parmak izi eşleştirme yapılmış ve özellikler sayısallaştırılmıştır. Her kriter için karne çıkartılarak, senin kriterlerin ve benim gözlem kriterlerim aynı masada lift/örneklem/güven aralığı ile yarışmıştır .

Doğrulama sürecinde, Purged + Embargoed Walk-Forward Cross-Validation (CV) yöntemi kullanılmıştır. 60 günlük pencereler üst üste bindiği için sızıntıyı kesmek zorunludur. Zaman bazlı bölme, rastgele bölme yerine tercih edilmiştir. Yüzlerce özellik denendiği için çoklu-test düzeltmesi ve ayrılmış son holdout seti kullanılmıştır. Metrik olarak AUC (Area Under Curve), precision@k, kalibrasyon ve her skor kovasının gerçekleşen getiri dağılımı incelenmiştir .

## 3. Tespit Edilen Temel Bölgesel Özellikler ve Kurallar (U1-U5 Adayları)

Yapılan kapsamlı analizler ve veri madenciliği çalışmaları, yükseliş öncesi bölgede tekrarlanan beş temel özelliği (U1-U5 adayları) ve bunlara karşılık gelen ölçülebilir kuralları ortaya koymuştur. Bu kurallar, sadece fiyat geometrisine değil, aynı zamanda kapanış konumu, hacim bileşimi ve zamanlama asimetrisine odaklanır.

### 3.1. U1: Bölge İçi Kapanış Konumu Kayması (Closing Location Value Shift)

Mumların boyutu küçük kalsa da, bölgenin başlangıcındaki mumların dip seviyelerinden, sonundaki mumların ise tepe seviyelerinden kapanması, alım baskısının gizlice arttığını gösterir. Bu durum, **Kapanış Konum Değeri (CLV)** metriği ile ölçülür. CLV, bir mumun kapanış fiyatının, o mumun yüksek-düşük aralığındaki konumunu belirtir.

*   **Matematiksel Tanım:**
    $$ CLV_t = \frac{C_t - L_t}{H_t - L_t} $$
    Burada $C_t$ kapanış, $L_t$ düşük, $H_t$ yüksek fiyattır. Eğer $H_t = L_t$ ise, payda sıfıra yaklaşan küçük bir epsilon değeri kullanılır.

*   **Kural:** Son 1/3'lük dilimdeki ortalama CLV, ilk 1/3'lük dilimden en az 0.10 puan daha yüksek olmalı ve son dilimdeki ortalama CLV 0.55'in üzerinde seyretmelidir. Yani, $\Delta CLV \geq +0.10$ ve $mean(CLV_{son\_1/3}) \geq 0.55$.

*   **Mekanizma:** Günün üst bölgesinde kapatmak, kapanış fiyatını alıcıların belirlemesi (MOC - Market On Close / Kurumsal Birikim) anlamına gelir. Bu, gün içi gürültü değil, bilinçli bir birikim sinyalidir [[13,16]].

*   **Analitik Bulgular:** 60 barlık pencerede $CLV_{60} \geq 0.55$ kuralı, geliştirme (DEV) döneminde %14.9 kaplama ile NET +4.85 getiri farkı sağlarken, kontrol (CHK) döneminde NET +8.26 değerine ulaşmıştır. Bu kural, hem DEV hem de CHK dönemlerinde pozitif sonuç vererek en tutarlı adaylardan biri olmuştur .

### 3.2. U2: Dip Dokunuşlarının Seyrekleşmesi (Thinning of Bottom Touches)

Fiyatın destek bölgesine yaptığı dokunuşlar zamanla seyrekleşir ve bu dokunuşlar arasındaki süre uzar. Bu, satıcıların artık o fiyatta mal çıkarmak istemediğini veya çıkaracak malının kalmadığını gösterir. Wyckoff metodolojisindeki "Spring" veya ayı tuzağı sonrası, fiyatın destek seviyesini hızlıca reddetmesi ve hacimsiz geri çekilmelerle test etmesi, arzın bittiğinin kanıtıdır [[14,18]].

*   **Kural:** En az 3 dip dokunuşu tespit edilmeli ve son iki dokunuş arasındaki bar sayısı, önceki dokunuş aralıklarının medyanının 1.5 katından fazla olmalıdır.
    $$ gaps[-1] \geq 1.5 \times median(gaps[:-1]) $$

*   **Mekanizma:** Arz tükenmesi. Satıcılar kalmadığı için fiyat düşemez ve her düşüş girişimi hızla alıcılar tarafından karşılanır. Bu durum, "No Supply" (Arz Yokluğu) prensibiyle uyumludur [[18]].

*   **Analitik Bulgular:** Bu kural, kısa bölgelerde (16-22 bar) yeterli dokunuş sayısı bulunamadığı için etkin örneklemi düşürmektedir. Ancak uzun konsolidasyonlarda (40+ bar) güçlü bir sinyal vermektedir. Gapcnt60 (gecelik gap sayısı) gibi benzer metriklerle birlikte değerlendirildiğinde, rejim bağımlılığı gösterdiği tespit edilmiştir .

### 3.3. U3: Uçtaki Son Sıkışma (End-of-Zone Squeeze)

Bölgenin tam sonunda, özellikle son 5-10 barda, True Range (TR) değerlerinde ani ve belirgin bir daralma görülür. Bu, breakout (kırılım) öncesi son sakinlik anıdır. Bollinger Bantları'nın daralması (Squeeze) olarak bilinen bu durum, volatilite genişlemesinin yakın olduğunun en güçlü teknik göstergelerinden biridir [[12]].

*   **Kural:** Son 5 geçerli barın medyan TR değeri, tüm bölgenin medyan TR değerinin %70'inden düşük olmalıdır. Ayrıca, son 5 barın yüksek-düşük aralığı, bölge yüksekliğinin %50'sini geçmemelidir.
    $$ median(TR_{son5}) / median(TR_{bölge}) \leq 0.70 $$

*   **Mekanizma:** TTM Squeeze gibi gelişmiş modellerde, Bollinger Bantlarının Keltner Kanalı içine girmesi ekstrem sıkışmayı işaret eder. Bu sıkışma, piyasanın yeni bir denge arayışında olduğunu ve yakında büyük bir yönlü hareket yaşanacağını gösterir [[12]].

*   **Analitik Bulgular:** Amp60 (ortalama gün içi aralık) <= 0.065 kuralı, bu sıkışmayı ölçen bir proxy olarak kullanılmıştır. 22 grafikte 16 kazanma (0.727 başarı oranı) sağlamıştır. Ancak, bu kural tek başına rejim bağımlıdır ve volatilite filtresi ile desteklenmelidir .

### 3.4. U4: Bölge İçi Hacmin Yön Bileşimi (Volume Directional Composition)

Toplam hacim düşük olsa bile (hacim kuruması), mevcut hacmin büyük çoğunluğu yeşil (alış) mumlarında toplanır. Kırmızı mumlarda hacim neredeyse yok denecek kadar azdır. Kurumsal birikim, sabır ve ısrar gerektirir. Hacmin gün içi profilde dengeli dağılması ve fiyatın sığ geri çekilmelerde birikim yapması, perakende hacminin aksine, sürdürülebilir yükselişlerin temelidir [[16]].

*   **Kural:**
    $$ \frac{\sum(Volume | Close > Open)}{\sum(Volume | Close < Open)} \geq 1.20 $$
    Ve toplam bölge hacmi, önceki 30 barın ortalamasının altında veya eşit olmalıdır.

*   **Mekanizma:** Akıllı para (smart money), fiyatı yükseltmeden pozisyon almak ister. Bu nedenle, alımlarını fiyatı çok hareket ettirmeden, genellikle günün kapanışına yakın veya dipsel noktalarda gerçekleştirirler. Bu durum, hacmin yön bileşiminde pozitif bir sapma yaratır [[16]].

*   **Analitik Bulgular:** Updown60 (yukarı/aşağı hacim oranı) <= 1.0 kuralı, 20 grafikte 13 kazanma (0.65 başarı oranı) sağlamıştır. Ancak, bu kural tek başına zayıftır ve diğer kurallarla kombin edildiğinde güç kazanır .

### 3.5. U5: Aşağı Gap'lerin Geri Alınması (Gap Fill Recovery)

Bölge içinde oluşan aşağı yönlü boşluklar (gap-down), gün içinde hızla kapatılır. Bu, her düşüş girişiminin alıcılar tarafından agresif bir şekilde karşılandığını gösterir.

*   **Kural:** Bölge içinde en az 3 aşağı gap oluşmalı ve bu gap'lerin en az %60'ı aynı gün içinde kapanış fiyatıyla geri alınmalıdır.
    $$ share(C_t \geq O_t | gapdown) \geq 0.60 $$

*   **Mekanizma:** Piyasa, negatif haberlere veya satış baskısına rağmen fiyatı yukarı itmektedir. Bu durum, "No Supply" (Arz Yokluğu) prensibiyle uyumludur; satıcılar yoktur, dolayısıyla fiyat düşemez [[18]].

*   **Analitik Bulgular:** Gapcnt60 (gecelik gap sayısı) metrikleri incelenmiştir. Ancak, bu kuralın tek başına performansı rejim bağımlıdır. DEV döneminde pozitif, CHK döneminde negatif sonuçlar vermiştir. Bu nedenle, diğer kurallarla birlikte kullanılması önerilir .

## 4. İstatistiksel Doğrulama ve Performans Metrikleri

Yukarıdaki kurallar, 2016-2022 yılları arasındaki volatil hisse senedi olayları (wind signals) üzerinde test edilmiştir. Testler, aynı giriş ayı içinde kurala uyan ve uymayan hisseleri karşılaştıran, ay-kümeli bootstrap yöntemiyle yapılmıştır. Aşağıdaki tabloda, bu kuralların performans özetleri sunulmaktadır.

| Kural Kodu | Tanım | Kaplama (%) | DEV Dönemi NET Getiri Farkı | CHK Dönemi NET Getiri Farkı | Yorum |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R1** | $CLV_{60} \geq 0.55$ | 14.9% | +4.85 [-0.31, +9.78] | +8.26 [+3.27, +12.90] | Kapanış gücü ve kurumsal birikim sinyali. En tutarlı aday.  |
| **R2** | $CLV_{60} \geq 0.55$ ve $HHI_{60} \leq 0.03$ | 11.9% | +4.47 [-0.87, +9.37] | +5.87 [+0.11, +10.54] | Hacmin tek güne yığılmadığı, yaygın birikim. 6/7 yıl pozitif.  |
| **R3** | Gecelik Getiri Payı $\geq 0.60$ | 22.1% | +2.50 [-3.45, +8.98] | +3.99 [-1.98, +11.24] | Haber/seans dışı yeniden fiyatlama. Bağımsız mekanizma.  |
| **R4** | $Wick Asymmetry \leq -0.05$ | 20.3% | +5.07 [+0.90, +9.72] | +0.58 [-4.34, +5.53] | Alt fitil baskınlığı. CHK döneminde zayıflıyor.  |
| **R5** | R1 + $OnShare_{120} \geq 0.40$ | 4.4% | -0.66 [-10.42, +8.34] | +6.06 [-1.22, +17.16] | Dar kaplama, yüksek varyans.  |

*Not: DEV (Development) dönemi 2020 ve öncesi, CHK (Check) dönemi 2021-2022'yi kapsamaktadır. NET, kurala uyan grubun kazanma oranı ile uymayan grubun kazanma oranı arasındaki farktır.*

Volatilite bandlarına göre incelendiğinde, R1 ve R2 kurallarının orta volatilite bandlarında (3-5%) en yüksek başarıyı gösterdiği, ancak aşırı yüksek volatilite bandında (>=7%) işaretin tersine döndüğü gözlemlenmiştir. Ultra-sıcak hisselerde üst bölgeden kapanış, birikim yerine tükenme (exhaustion) anlamına gelir [[16]].

### 4.1. Volatilite Bandı Analizi

Volatilite, stratejinin başarısında kritik bir rol oynar. Aşağıdaki tablo, günlük volatilite (%60 günlük std) bandlarına göre kazanan/paylaşım oranlarını göstermektedir.

| Volatilite Bandı | n | P(Winner) | P(Loser) | Winner Share Among Extremes | Winners / Losers |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0.03-0.04 | 1,961 | 5.2% | 6.4% | 44.7% | 101 / 125 |
| 0.04-0.05 | 1,147 | 7.8% | 9.2% | 45.6% | 89 / 106 |
| 0.05-0.07 | 1,041 | 10.9% | 13.0% | 45.6% | 113 / 135 |
| >=0.07 | 517 | 16.2% | 15.1% | 51.9% | 84 / 78 |

Kaynak: 

Görüldüğü üzere, volatilite arttıkça kazananların mutlak sayısı artsa da, kaybedenlerin sayısı da paralel olarak artmaktadır. Özellikle >=7% bandında, winner share %51.9'a çıksa da, bu bandın kendisi yüksek risk taşır. Bu nedenle, volatilite vetosu (vol60 < 7%) stratejinin olmazsa olmaz bir parçasıdır .

### 4.2. Yıl Bazlı Performans Analizi

Kuralların yıl bazlı performansı, rejim bağımlılığını ortaya koymaktadır. 2020 yılındaki pandemi kaynaklı likidite enjeksiyonu, neredeyse tüm teknik kuralların geçici olarak bozulmasına neden olmuştur.

| Yıl | R1 (CLV>=.55) NET | R2 (CLV+HHI) NET | R3 (OnShare) NET |
| :--- | :--- | :--- | :--- |
| 2016 | -2.4 | +3.4 | -11.7 |
| 2017 | +4.2 | +4.9 | +4.1 |
| 2018 | +15.1 | +8.2 | +1.3 |
| 2019 | +12.5 | +9.6 | +14.2 |
| 2020 | -0.0 | +0.0 | +2.4 |
| 2021 | +5.2 | +2.5 | +2.4 |
| 2022 | +11.4 | +8.8 | +7.3 |

Kaynak: 

2020 yılında R1 ve R2 kurallarının NET değerinin 0'a yakın olması, o yılki piyasa koşullarının (aşırı volatilite ve genel yükseliş) bu tür mikro-yapısal sinyalleri geçersiz kıldığını göstermektedir. Ancak, 2021-2022 döneminde bu kurallar tekrar güçlü pozitif performans göstermiştir. Bu durum, stratejinin rejim değiştirdiğinde bile uzun vadede geçerliliğini koruduğunu kanıtlamaktadır.

## 5. Zone Finder ve IoU Tabanlı Örüntü Eşleştirme

Görsel desenlerin otomatik tespiti için geliştirilen "Zone Finder" algoritması, LIB_YES (pozitif örnekler) ve LIB_NO (negatif/kontrol örnekler) pencereleri üzerinde IoU (Intersection over Union) metriği kullanarak doğruluk sağlamaktadır.

### 5.1. Zone Finder Algoritması Mantığı

Algoritma, 16 ile 128 bar arasında değişen pencere uzunluklarında ($n$) tarama yaparak aşağıdaki koşulları sağlayan bölgeleri aday olarak işaretler:

1.  **Konum:** Fiyat, son 120 barın alt %35'lik diliminde olmalı.
    $$ pos120 = \frac{median(close,Z)-min(low,120)}{max(high,120)-min(low,120)} \leq 0.35 $$
2.  **Sakinlik:** Medyan TR, önceki 60 barın medyan TR'sinin %70'inden düşük olmalı.
    $$ median(TR,Z) / median(TR, önceki 60) \leq 0.70 $$
3.  **Erken Dip:** Bölgenin en düşük noktası, pencerenin ilk yarısında oluşmalı.
    $$ argmin(low,Z) \leq 0.5 \times n $$
4.  **Yuvarlaklaşma:** Fiyatın dip noktalarına ikinci dereceden bir polinom ($ax^2+bx+c$) uydurulduğunda $a > 0$ (konveks/yukselen) olmalı.
5.  **Unwritten Kapılar:** U1-U5 aday kurallarından en az 3'ünü sağlamalı.

Kaynak: 

### 5.2. IoU ve Hausdorff Mesafesi ile Değerlendirme

Desen eşleştirmede standart IoU metriği, tahmin edilen bölge ile analistin işaretlediği gerçek bölge arasındaki örtüşmeyi ölçer [[8,19]].
$$ IoU = \frac{Area(Intersection)}{Area(Union)} $$
IoU değeri 1'e yaklaştıkça mükemmel örtüşme, 0'a yaklaştıkça örtüşme olmadığı anlaşılır. Ancak IoU, örtüşmeyen durumlarda gradyan kaybolmasına neden olabilir. Bu nedenle, şekil benzerliğini ölçmek için **Hausdorff Mesafesi** de kullanılmaktadır. Hausdorff mesafesi, iki nokta kümesi arasındaki maksimum uyumsuzluğu ölçer ve düzensiz şekillerin tespitinde IoU'dan daha hassas sonuçlar verebilir [[8]].

LIB_YES pencerelerinde yapılan testlerde, Zone Finder'ın özellikle "B" (Breakout öncesi) ve "S" (Yükseliş sonrası raf) görünümlerinde yüksek recall sağladığı, ancak LIB_NO havuzundaki ateşleme oranının %2-5 arasında tutulması gerektiği belirlenmiştir. Aksi takdirde, P32/P33 raporlarında belirtildiği gibi, yüksek recall değersiz bir özgüllüğe dönüşmektedir .

### 5.3. Çok Kanallı Dinamik Zaman Warping (DTW_D)

OHLC verilerinin zaman serisi olarak eşleştirilmesinde, Multivariate Dependent Dynamic Time Warping (DTW_D) doğru uzaklık metriğidir. Bağımsız DTW'nin aksine, DTW_D dört koordinatı (Open, High, Low, Close) senkronize bir durum vektörü olarak ele alır. Yerel hizalama maliyeti, bu 4D vektörler arasında hesaplanır. Fiziksel olmayan hizalamayı önlemek için, warping yolu Sakoe-Chiba bandı ile kısıtlanmalıdır ($r \leq 0.15 \times N$) [[25]].

Bu yöntem, özellikle "çirkin" görünen ama aslında benzer mikro-yapıya sahip bölgelerin tespitinde geleneksel Öklid mesafesinden çok daha başarılıdır. Çünkü DTW, zaman eksenindeki küçük kaymaları tolere ederek, desenin şeklini korur.

## 6. Regim Bağımlılığı ve Risk Yönetimi

Analizlerin en kritik bulgusu, tespit edilen desenlerin **rejim bağımlı** olmasıdır. 2020 yılındaki pandemi kaynaklı likidite enjeksiyonu, neredeyse tüm teknik kuralların geçici olarak bozulmasına ve "sıcak" hisselerin aşırı performans göstermesine neden olmuştur. 2021-2022 döneminde ise piyasa rejimi değişmiş ve düşük volatilite/sessiz bölge stratejileri tekrar üstünlük kazanmıştır.

### 6.1. Volatilite Vetosu

Günlük volatilitesi (%60 günlük std) %7'nin üzerinde olan hisseler, yükseliş potansiyeli taşısa bile bu strateji kapsamında elenmelidir. Çünkü bu seviye, kurumsal birikimden ziyade spekülatif lottery talebini gösterir [[16]]. Aşağıdaki tablo, volatilite eşiklerine göre performans özetini sunmaktadır.

| Volatilite Eşiği | DEV NET [95% CI] | CHK NET [95% CI] | Yorum |
| :--- | :--- | :--- | :--- |
| vol >= 6.0 | +12.81 [+3.93, +24.42] | -17.52 [-30.45, -4.81] | Rejim taklası. DEV'de kazanç, CHK'de büyük kayıp.  |
| vol >= 7.0 | +12.89 [+3.90, +27.25] | -17.38 [-29.33, -7.77] | Aynı durum. Yüksek volatilite CHK'de zehirlidir.  |
| vol >= 8.0 | +11.28 [+1.10, +25.78] | -18.12 [-32.36, -5.82] | Risk arttıkça CHK performansı kötüleşiyor.  |

Bu veriler, yüksek volatilite bandında çalışan kuralların aslında bir "2020 dedektörü" olduğunu ve genel geçer bir strateji oluşturmadığını göstermektedir. Bu nedenle, volatilite vetosu stratejinin omurgasıdır.

### 6.2. Çoklu Test Düzeltmesi

165 farklı konfigürasyon denendiği için, bulunan kuralların şans eseri olma ihtimali vardır. Bu nedenle, kuralların farklı piyasa rejimlerinde (yüksek/düşük faiz, kriz/bull market) tutarlılık göstermesi şarttır. Bonferroni düzeltmesi yetersiz kalabilir; bunun yerine **rejim-tutarlılığı** şartı eklenmelidir. Bir kuralın hem DEV hem de CHK dönemlerinde pozitif NET getiri sağlaması, onun şans eserinden ziyade gerçek bir edge'e sahip olduğunu gösterir .

### 6.3. Martingale Doppelgänger-Eval Benchmark

Görsel modellerin trend mi yoksa gerçekten desen mi gördüğünü ayırt etmek için Martingale Doppelgänger-Eval benchmarkı kullanılabilir. Bu benchmark, trend ile kanıt arasındaki doğal bağlantıyı kopararak, modelin görsel ipuçlarına mı yoksa momentum kısayollarına mı dayandığını audit eder. Ticari modellerin genellikle geçmiş trende pozitif, enjekte edilen mum kanıtına ise sıfır veya negatif katsayı verdiği gözlemlenmiştir [[41]]. Bu nedenle, geliştirilen Zone Finder algoritmasının, trend label swap testlerinden geçmesi gerekmektedir.

## 7. Tartışma: Neden "Çirkin" Grafikler Yükselir?

"Çirkin" veya sessiz görünen grafiklerin yükseliş öncesi işaret vermesinin altında yatan temel neden, piyasa psikolojisi ve kurumsal davranışlardır.

1.  **Perakende Yatırımcının Sıkılması:** Perakende yatırımcılar genellikle hızlı hareket eden, volatil ve haber akışı yoğun hisseleri tercih ederler. Sessiz, dar aralıkta hareket eden ve hacmi düşük hisseler, onlar için "ölü" gibidir. Bu sıkılma, onların pozisyonlarını kapatmasına ve hisselerin "zayıf ellerden" "güçlü ellere" geçmesine neden olur [[18]].
2.  **Arz Tükenmesi:** Fiyatın düşmediği, ancak yükselmediği de bir dönemdir. Bu, satıcıların kalmadığı anlamına gelir. Satıcı kalmadığında, küçük bir alım emri bile fiyatı yukarı itebilir. Bu durum, hacim kuruması ile birlikte görülen en güçlü sinyallerden biridir [[15]].
3.  **Kurumsal Birikim Gizliliği:** Büyük fonlar, pozisyon alırken fiyatı hareket ettirmek istemezler. Bu nedenle, emirlerini küçük parçalara bölerek, günün farklı saatlerinde ve fiyatın dip noktalarında gerçekleştirirler. Bu davranış, grafikte küçük yeşil mumlar, uzun alt fitiller ve hacim yön bileşiminde pozitif sapma olarak iz bırakır [[16]].
4.  **Volatilite Genişlemesi Beklentisi:** Düşük volatilite dönemleri, yüksek volatilite dönemlerinin habercisidir. Bu fiziksel bir yasa gibidir. Yay ne kadar sıkışırsa, o kadar güçlü fırlar. Bu nedenle, uçtaki son sıkışma (U3), kırılımın yakın olduğunun en net işaretidir [[12]].

## 8. Sonuç ve Öneriler

Fiyat yükselişi öncesindeki "çirkin" bölgeler, aslında piyasanın en düzenli olduğu, arzın emildiği ve alıcıların kontrolü ele aldığı dönemlerdir. Bu bölgeleri tespit etmek için geleneksel mum formasyonlarının ötesine geçerek, **kapanış konumu dinamikleri (CLV)**, **hacim yön bileşimi** ve **zaman asimetrisi** gibi mikro-yapısal izler kullanılmalıdır.

Bu araştırmanın bulguları ışığında, aşağıdaki öneriler sunulmaktadır:

1.  **Öncelikli Sinyal:** $CLV_{60} \geq 0.55$ kuralı, hem geliştirme hem de kontrol dönemlerinde en tutarlı ve pozitif NET getiri sağlayan sinyaldir. Bu kural, tek başına kullanılabilecek en güçlü adaydır .
2.  **Doğrulama Adımı:** Sinyalin hacim kuruması (Volume Dry-up) ve dip dokunuşlarının seyrekleşmesi ile desteklenmesi, başarısız kırılım riskini minimize eder. R2 kuralı (CLV + HHI), hacmin yaygın birikimini teyit ederek R1'i güçlendirir .
3.  **Otomasyon:** Zone Finder algoritması, IoU ve Hausdorff mesafesi kullanılarak analistin gözünden bağımsız, objektif bir bölge tespit sistemi sunar. Bu sistem, LIB_YES/LIB_NO etiketleriyle sürekli eğitilerek iyileştirilebilir. DTW_D kullanımı, zaman kaymalarını tolere ederek daha robust eşleştirme sağlar [[25]].
4.  **Risk Kontrolü:** Strateji, mutlaka volatilite filtreleri (örn. daily_vol < 7%) ve rejim analizleri ile desteklenmelidir. Tek bir "sihirli" indikatör yerine, çok katmanlı bir doğrulama mekanizması (Structure -> Trigger -> Volume) uygulanmalıdır [[16]].
5.  **Veri Kalitesi:** OHLC verilerinin yanı sıra, intraday time-of-day verileri ve order book depth gibi mikro-yapısal verilerin entegrasyonu, sinyal kalitesini artırabilir. Bloomberg'in geliştirdiği enhanced intraday OHLC bar product gibi araçlar, event-sequencing analizi için değerlidir [[3]].

Bu yaklaşım, borsa verisindeki gürültüyü azaltarak, yükseliş öncesi oluşan tekrarlanabilir ve istatistiksel olarak anlamlı desenlerin sistematik olarak yakalanmasını sağlar. Gelecek çalışmalarda, causal discovery yöntemleri (PCMCI, VAR-LiNGAM) kullanılarak, bu desenlerin fiyat üzerindeki nedensel etkisi daha derinlemesine incelenebilir [[37,39]]. Ayrıca, generative AI kullanılarak sentetik finansal veri üretilip, modellerin robustness'ı test edilebilir [[34]].

Sonuç olarak, "çirkin" grafiklerin ardındaki gizli düzen, disiplinli bir veri madenciliği ve mikro-yapı analizi ile ortaya çıkarılabilir. Bu düzen, piyasanın efisyans hipotezine meydan okuyan, ancak davranışsal finans ve kurumsal mikro-yapı teorileriyle tamamen uyumlu bir gerçektir.
