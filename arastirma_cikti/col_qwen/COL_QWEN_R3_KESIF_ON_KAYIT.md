# ÖN KAYIT — COL_QWEN R3 KEŞİF-3: Qwen'in 'V2 çöl dedektörü' kodu (find_desert_zones; çapa mantığı; K1-K6), yalnız eğitim paketinde

Tarih: 4 Aralık 2026. İş tanımı ve yorum kararları (V0-V6): ana model. Kod ve ön kayıt metni: alt ajan (Opus).

## Amaç

KEŞİF. Qwen 3. turda çalıştırılabilir Python kodu verdi (2. geri bildirimde bulucunun arka planda %74 ateşlediğini gördükten sonra).
Qwen 'önceki turda ölçüm betiği tarafından doğrulanan V2 kuralları' diyor; bu kurallar bizde ÖLÇÜLMEDİ (2. turda ölçülen G1-G4 idi) ve
V2 kural metni elimizde yok: tek tanım yanıttaki İLK python bloğudur. Bu blok, hiç değiştirilmeden, YALNIZ eğitim paketinde ölçülür.
Saklı sınav KAPALIDIR. Ağ isteği yok (yanıttaki ikinci blok, yfinance örneği, çalıştırılmaz). Karar etiketi yok; yalnız sayı.

- Qwen R3 yanıtı: arastirma_cikti/col_qwen/COL_QWEN_R3_YANIT.md, sha256 `64859433b1fa3d53786e9713291ea9b8323eba623abb6aa344248136e2e60cb0` (aynen; değiştirilmez).
- Çalıştırılan blok (yanıttaki ilk ```python bloğu, 126 satır), sha256 `8386a2f65a381f051ed4485467ad79dced601889c21a15d3b500b362b938a8b5`
  (kod bu sha'yı ve blokta ağ / dosya / süreç çağrısı olmadığını denetler).
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2`.
- İçe aktarılan kodlar (değiştirilmez): col_qwen_kesif.py `d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b`; col_qwen_kesif2.py `911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57`.
- Kod: arastirma_cikti/col_qwen/col_qwen_kesif3.py
- Kod sha256: `3b7e39c4948ffd0686be8465257c692ae13ab83ce99548ebd4e966ea05ab8e02`
- Komut (bir kez): `python arastirma_cikti/col_qwen/col_qwen_kesif3.py kos`. `kos` başında: paket sha, R3 yanıt sha, iki içe aktarılan kodun sha'ları,
  `IZ_KARNE.ik_kontrol_kapisi(bu dosya)`, bu dosyanın git'te commit'li ve commit'ten sonra değişmemiş olması, bu dosyadaki kod sha'sının dosyanın
  sha'sına eşitliği; ardından ölçümden ÖNCE tanım sağlaması (V4); biri tutmazsa ölçüm başlamaz / durur.

## Yorum kararları (ana model; aynen; kodda bunlar uygulanır)

V0 Veri: yalnız paket. Sınav barları ve BOLME.json'un sınav bölümleri okunmaz.
V1 BİRİNCİL NESNE = Qwen'in işlevi AYNEN: `kos`, COL_QWEN_R3_YANIT.md içindeki İLK ```python bloğunu çalışma anında metinden çıkarır ve exec eder (kopyalanmış / elden geçirilmiş sürüm değil). Her pencere için df: sütunlar open / high / low / close / volume (paketteki o / h / l / c / v), RangeIndex 0..n-1, bar sırasıyla. Geçerlilik Qwen'in kodundaki kuraldır (high > low ve volume > 0); paketin ok bayrağı birincil ölçümde KULLANILMAZ. Kaç barda ok == 0 ama Qwen-geçerli (ve tersi) olduğu sayılır. BİLGİ VARYANTI 'ok': ok == 0 barların volume'ü 0 yapılıp aynı işlev çağrılır (yalnız ateşleme sayıları: LIB_YES, LIB_NO, arka plan).
V2 L = 250 (kodun varsayılanı). Kod T'yi range(L, len(df)) ile gezdiği için len(df) <= 250 olan pencerede hiçbir T değerlendirilemez: bu pencereler KISA sayılır ve ayrı yazılır (paylar hem bütün pencereler hem KISA hariç üzerinden). BİLGİ VARYANTI 'kısa L': yalnız KISA pencerelerde L = len(df) - 1 ile aynı işlev (yalnız ateşleme sayıları; ayrı satır; birincil sonuca katılmaz).
V3 'T'DE ATEŞLEDİ' tanımı: işlev df[0..T] (T dahil) ile çağrılır; dönen listenin SON bölgesinin 'end' değeri T ise T'de ateşlemiştir; bulunan bölge = o bölgenin [start, end]'i (birleştirme mantığı yüzünden start, T'deki çapadan önce olabilir: ikisini de kaydet).
V4 ARAÇLI YENİDEN YAZIM (tanı için): `v2_T(df, T)` aynı adımları tek T için hesaplar ve durum döner: W_KISA (son 250 geçerli barda < 60), CAPA_BASTA (çapa W'nun ilk 3 barında), M_DISI (m < 0,05 L ya da > 0,55 L), ON_KISA (çapadan önce < 10 geçerli bar), K1 (medyan TR Z > 0,70 x medyan TR önceki 30), K2 (max(close, önceki 30) / min(low, Z) < 1,12), K45 (min(low, son ceil(0,20 m)) / min(low, Z) (1,000; 1,20] dışında), K6 (dokunuş < 4; eşik = minlow + 0,25 x (maxhigh - minlow)), GECTI; ayrıca çapa s, m ve dört ham değer. TANIM SAĞLAMASI (kos içinde, ölçümden önce): bütün LIBRARY pencerelerinde bütün T'ler ve bütün arka plan pencerelerinde son T için 'v2_T GECTI' <=> 'aynen işlev T'de ateşledi (V3)'; bir tek uyuşmazlıkta DUR ve raporla (kodu sonuca uydurma).
V5 ÖLÇÜLER (hepsi sayı):
 A) LIBRARY, T = pencerenin son barı (= Cemal'in bölge sonu): ateşleyen (LIB_YES 37; B 23 / R 4 / S 7 / X 3; LIB_NO 7), KISA; ateşleyenlerde bulunan bölge uzunluğu, Cemal'in bölgesiyle IoU (çeyrekler), başlangıç hatası (çeyrekler), recall@IoU >= 0,5 (37 ve B 23 üzerinden); ateşlemeyenlerde v2_T durum hunisi (durum başına pencere sayısı).
 B) LIBRARY, işlev YAZILDIĞI GİBİ bütün pencerede (bütün T >= 250, birleştirilmiş çıktı): en az bir bölge dönen pencere sayısı; en iyi IoU; Cemal'in bölgesi içinde İLK ateşleyen T'nin konumu (T - s_c) / (T_c - s_c) (çeyrekler) ve bölge içinde ateşleyen T'lerin payı.
 C) BACKGROUND: (C1) T = pencere sonu: ateşleme payı (birlikte ve BG_TR_AYNI / BG_ESKI_ABD / BG_ESKI_TR), KISA ayrı; durum hunisi. (C2) işlev yazıldığı gibi bütün pencerede: en az bir bölge dönen pencere payı; değerlendirilen T sayısı medyanı; 1.000 değerlendirilen T başına ateşleyen T sayısı. Qwen'in 1. tur hedefi (%2-5) ve bu yanıttaki iddiası ('rastgele düzlüklerde yanlış alarmı engeller') yanında yazılır.
 D) KAPILAR CEMAL'İN KENDİ BÖLGESİNDE (tanı; Z = onun bölgesi, önceki 30 Qwen-geçerli bar): m aralığı [12,5; 137,5], ön >= 10, K1, K2, K3 (dip konumu (argmin - s) / (m - 1) <= 0,40; Qwen'in notundaki tanım), K45, K6, hepsi: LIB_YES (sınıflı), LIB_NO; AYNI kapılar arka planın sözde-bölgelerinde (1. / 2. turdakiyle aynı 400); Fisher iki yanlı kapı başına (p x 5) ve hepsi için; ham değer çeyreklikleri (LIB_YES ve arka plan): K1 oranı, K2 oranı, K45 oranı, K6 dokunuş sayısı, dip konumu.
 E) ÇAPA TANISI (LIBRARY, T = pencere sonu, KISA olmayanlar): son 250 geçerli barın en düşük dibi Cemal'in bölgesinin İÇİNDE mi (sayı; sınıflı); çapa - Cemal'in bölge başı (bar; çeyrekler); çapa bölgeden ÖNCEyse kaç bar önce.
 F) same_stock_group ile hisse başına tekil: A'da ateşleme ve IoU >= 0,5.
 G) KOD SAĞLAMLIĞI (bilgi; yapay veriyle, ağ yok): Qwen'in kendi örnek kullanımındaki gibi TARİH indeksli df ile çağrılınca ne oluyor (hata metni ya da yanlış sonuç); NaN içeren satır; len(df) <= L; tek satırlık özet.
V6 Dil ve örneklem: yalnız sayı; 'iz / aday / tuttu / anlamlı' yazılmaz; LIB_NO 7, R 4, X 3 için 'örneklem küçük'; KISA yüzünden küçülen paydalar her tabloda yazılır.

## Uygulama ayrıntıları (alt ajan; ana model itiraz ederse değişir)

- v2_T kodla BİREBİR: TR = max(h - l, |h - önceki BAR kapanışı|, |l - önceki BAR kapanışı|) (Qwen'in kodu shift(1) kullanır: önceki GEÇERLİ kapanış değil); ilk barda h - l.
  Çapa = W'daki ilk en düşük low. 'W'nun ilk 3 barı' (V4 metni ve Qwen'in yorumu) kodda `s < W.index[2]` yani yalnız ilk İKİ geçerli bar: v2_T kodu izler
  (CAPA_BASTA = W'nun ilk iki geçerli barı); öz sınamada üçüncü barda çapanın kabul edildiği örnek var. Ölçekler ve karşılaştırmalar kodun ifadeleriyle aynı
  (`m < (0.05 * L)`, `math.ceil(0.20 * m)`, `not (1.000 < r <= 1.20)`); NaN karşılaştırmaları pandas gibi (medyan / min / max NaN atlar).
- 'T = son bar' ateşlemesi (A, C1) aynen işlevin bütün pencere çıktısından okunur (son bölgenin end'i = N-1). İşlevin her T adımı yalnız 0..T barlarını
  kullandığı için bu V3 ile aynıdır; bunu iki tanım sağlaması sınar: (1) V4'teki (LIBRARY'de bütün T'lerde aynen işlev df[0..T] ile ayrı çağrılır;
  arka planda son T'de); (2) EK: her pencerede (LIBRARY ve arka plan) v2_T'nin geçtiği T'lerden Qwen'in birleştirme kuralıyla kurulan bölge listesi,
  aynen işlevin bütün pencere çıktısına birebir eşit olmalı (birleştirme kuralı kodda `birlestir`). Biri tutmazsa kos DURUR.
- C2 'ateşleyen T' sayısı arka planda v2_T'den sayılır (sağlama 2 bütün T'leri dolaylı sınar); B'de LIBRARY'nin bütün T'leri doğrudan aynen işlevle de sınanmıştır.
- B 'bölge içinde ateşleyen T payı': bölge içindeki DEĞERLENDİRİLEN T'ler (T >= 250) üzerinden; değerlendirilen T sayısı yanında yazılır.
- D: m ve ön Qwen-geçerli barlardan; K1 / K2 öncesinde en az bir geçerli bar varsa hesaplanır ('ön >= 10' ayrı kapı; 'hepsi' onu da ister); K3 = (Z'deki ilk en düşük
  low'un bar numarası - s) / (m - 1), m = 1 ise TANIMSIZ; K45 ve K6 kodun ifadeleri. Arka plan sözde-bölgeleri col_qwen_kesif2.sozde_uzunluk (1. ve 2. turla aynı;
  2. turda R1 SATIR.csv ile eşitliği denetlenmişti). Fisher: K1, K2, K3, K45, K6 için p x 5; 'hepsi' tek; p değerleri JSON'a ham float yazılır (yuvarlanmaz).
- E: çapa = v2_T'nin T = son bardaki s'si (W_KISA'da yok). 'Bölge içinde' = rs <= çapa <= re.
- Varyant 'ok': ok == 0 barların volume'ü 0; aynen işlev; T = son bar ateşleme. Varyant 'kısa L': yalnız KISA pencerelerde L = len - 1.
- Şemadan (ölçüm değil; WINDOWS n_bars): KISA = n_bars <= 250 olan pencereler LIB_YES'te 14 / 37 (B 11, R 1, S 1, X 1), LIB_NO'da 1 / 7, arka planda 179 / 400.

## Qwen'in kodunda okuyarak görülenler (ölçülmeden)

1. Çapa 'W'nun ilk 3 barı' denetimi kodda yalnız ilk iki geçerli barı dışlar (`s < W.index[2]`).
2. TR önceki bar kapanışıyla (shift(1)); geçersiz barın kapanışı da sonraki TR'ye girer.
3. `df.loc[0, 'tr']` etiket 0 varsayar; Qwen'in kendi örneğindeki tarih indeksli df ile `KeyError: 0` (öz sınama G). `W = df.iloc[w_valid]` etiketleri sıra numarası sayar.
4. `range(L, len(df))`: L hem pencere boyu hem gereken geçmiştir; len(df) <= 250 ise hiçbir T değerlendirilmez (paket pencerelerinin büyük kısmı; yukarıda).
5. K3 kodda yok (Qwen'in notu: çapa en düşük dipten başladığı için yapısal olarak sağlanır).
6. Birleştirmede 'length' eklenirken geçerli bar sayısı (m), uzatılırken toplam bar sayısı.
7. Her T'de geçerli bar listesi baştan taranır (O(n^2)); performans notu.

## Çıktılar (AŞAMA 2)

- arastirma_cikti/col_qwen/COL_QWEN_R3_KESIF_SONUC.json (A-G, tanım sağlaması sayıları, ok farkı; p değerleri ham float)
- arastirma_cikti/col_qwen/COL_QWEN_R3_KESIF_RAPOR.md
- arastirma_cikti/col_qwen/COL_QWEN_R3_KESIF_SATIR.csv (pencere başına durum, çapa, bulunan bölge, IoU, D kapı değerleri; FİYAT YOK; .gitignore'da kalır)
- Qwen'e İngilizce geri bildirim taslağı (scratchpad; repo dışı).
- Öz denetim (koşudan sonra): en az iki hücre bağımsız kodla, SATIR.csv'den >= 3 satır elle.

## Öz sınama (ölçümden önce; paket verisine dokunmadan)

`python arastirma_cikti/col_qwen/col_qwen_kesif3.py ozsinama`: 22 iddia GEÇTİ (ham değer her iddiada önce kaydedildi):
- İlk python bloğu çıkarıldı (sha tuttu), aynen işlev çalışıyor.
- Durum örnekleri (v2_T, T = son bar): W_KISA (50 geçerli bar); CAPA_BASTA (yükselen seri, s W'nun 1. barı; s 2. barda); M_DISI (dip 3. barda: kod kabul eder, m 248;
  hâlâ düşen seri, m 1); ON_KISA (çapa öncesi 5 geçerli bar); K1 (oran 1,00); K2 (oran 1,043); K45 (oran 1,399); K6 (dokunuş 1); GECTI (yapay çöl: s 249, m 121,
  K1 0,293, K2 1,338, K45 1,048, dokunuş 35).
- v2_T = aynen işlev BÜTÜN T'lerde (df[0..T] ile ayrı çağrı) ve birleşik çıktı eşit: yapay çöl (120 T, 20 geçen), düşen şerit (120 T, 13 geçen), rastgele seri tohum 7 (350 T, 14 geçen).
- Aynen işlev yapay çölde T = son barda ateşler: bölge 249..369, gömülü şerit 250..369 ile IoU 0,992. Hâlâ düşen şeritte son barda ateşlemez (M_DISI).
- Geleceğe bakma: T sonrasına 60 rastgele bar eklenince v2_T kararı (GECTI) ve aynen işlevin T'deki ateşlemesi aynı; T'ye kadar biten bölgeler aynı.
- G (kod sağlamlığı): tarih indeksli df -> `KeyError: 0`; NaN satır -> hata yok, sonuç NaN'sızla aynı (1 bölge, 249..369); len 250 -> boş liste, len 251 -> 0 bölge.
- RASTGELE SERİ SAYIMI (bilgi; eşik yok): 200 tohum, 600 bar, 2. turdaki üreteç, günlük oynaklık %3: T = son barda ateşleme 1 / 200 (%0,5);
  bütün seride (T 250..599) en az bir bölge dönen seri 39 / 200 (%19,5); 70.000 değerlendirilen T'de 373 ateşleyen T (1.000 T başına 5,33);
  durum hunisi (T = son bar): CAPA_BASTA 6, M_DISI 123, K1 70, GECTI 1. Her seride son T'de v2_T ile aynen işlev uyuştu.
`python test_col_qwen.py kesif3`: 6 / 6 GEÇTİ; `kesif2` 6 / 6, `kesif` 6 / 6.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma: arka plan 400 pencere (aynı işlev, T = son bar ve bütün T) ve 1. / 2. turdakiyle aynı 400 sözde-bölge (D; K2.sozde_uzunluk); gruplar ayrı; rastgele seri sayımı öz sınamada (bilgi); KISA payları ayrı ve KISA hariç |
| K2 | geleceğe bakma | EVET | v2_T yalnız 0..T barlarını okur; aynen işlevin T adımı nedensel (tanım sağlaması: LIBRARY'de bütün T'lerde df[0..T] ile ayrı çağrı); ozsinama: T sonrası 60 bar eklenince karar aynı |
| K3 | geçerli bar | EVET | Birincil ölçümde Qwen'in geçerlilik kuralı (high > low ve volume > 0) aynen; paketin ok bayrağıyla fark sayılır (ok_fark) ve 'ok' varyantı ayrı satır |
| K4 | tekilleştirme | EVET | same_stock_group ile hisse başına tekil: A ateşleme ve IoU >= 0,5 (R['F']); işlevin kendi birleştirmesi aynen |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız işlevin ateşlemesi, bölge örtüşmesi ve kapı tanısı |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli (son kapanış = 100), v pencere medyanına bölünmüş; işlev yalnız oran / karşılaştırma kullanır (TR medyan oranı, fiyat oranı, dokunuş sayısı); volume yalnız > 0 denetimi |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; ölçülen yalnız grafik içi yapı sıklığı; arka plan bileşimi paket üreticisinin seçimi, grup grup ayrı |
| K8 | örneklem ve dönem | EVET | LIB_NO 7, R 4, X 3 'örneklem küçük'; KISA pencereler (şemadan: LIB_YES 14, arka plan 179) her tabloda ayrı ve KISA hariç paylar; D'de beş kapı Fisher + p x 5 |
| K9 | ön kayıt | EVET | Bu dosya: V0-V6 aynen, çalıştırılan blok sha, kod sha256, içe aktarılan iki kodun sha'sı, paket sha; kos ön kaydın commit'li ve değişmemiş olmasını ve sha eşitliklerini denetler (on_kapi3); commit zamanı < koşu zamanı SONUC.json meta'da |
| K10 | ayrıştırma | EVET | Paket OKU'daki okuma koduyla açılır (K1.paket_yukle; şema ve lib_key etiketi BOLME 'library' ile denetlenir); Qwen bloğu yanıt metninden sha'lı çıkarılır; koşudan sonra SATIR.csv'den >= 3 satır elle doğrulanır |
| K11 | yeniden üretim | EVET | Ölçümden önce tanım sağlaması (v2_T ile aynen işlev; iki yol); koşudan sonra A / D'den en az iki hücre bağımsız kodla yeniden üretilir |
| K12 | ifade | EVET | Karar etiketi yok; Qwen'in 'yanlış alarmı engeller' sözü onun iddiası olarak tırnakla; rapor yalnız sayı |
| K13 | süreç | EVET | Saklı sınav kapalı (K1._kapi_yol; test kaynakta sınav dosya adı yok); çalıştırılan blokta ağ / dosya / süreç çağrısı yok (qwen_islev denetler; yfinance bloğu çalışmaz); dokunulmaz dosyalar değişmedi (test); commit / ağ yok; çakışma kapısı _cakisma_kontrol_q3 |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif ölçümü |
