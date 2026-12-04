# ÖN KAYIT — COL_QWEN R4 KEŞİF-4: Qwen'in 'V3.1 çöl dedektörü' kodu (find_desert_zones_v3_1; K1-K6 + K7-K10), yalnız eğitim paketinde

Tarih: 4 Aralık 2026. İş tanımı: ana model. Kod, yorum kararları (W0-W18) ve ön kayıt metni: alt ajan (Opus); ana model itiraz ederse değişir.

## Amaç ve okuma kuralı

KEŞİF. Qwen 4. turda V2 kodunu (KEŞİF-3'te ölçüldü) dört yeni kapıyla genişletti: K7 (doji benzeri yapı / alt fitil kısalması), K8 (Bollinger sıkışma),
K9 (dip serisine parabol, uçta yukarı kıvrılma), K10 (son 5 barda EMA20 üstü). Elimizdeki tek tanım yanıttaki koddur (V3 metni ve Cemal'in Qwen'e yazdığı
özellik listesi bize iletilmedi). Kod, hiç değiştirilmeden, YALNIZ eğitim paketinde ölçülür. Saklı sınav KAPALIDIR. Ağ isteği yok.

OKUMA KURALI: bu bir KEŞİF'tir. İz / tespit geçerliliği hükmü yazılmaz; karar etiketi yok. Sonuç 'Qwen kodunun eğitim paketindeki sayımı'dır.
Sınava götürme ölçütü COL_QWEN_GOREV.md ('Kurallar gelince', madde 1-2: ön kayıt, tanım sağlaması; ardından SINAV-1 / SINAV-2) ve
COL_QWEN_R3_KESIF_ON_KAYIT.md'dekiyle aynı kalır (burada yeniden yazılmaz). Eşik sonuca göre oynanmaz; kodun eşikleri Qwen'indir.

- Qwen R4 yanıtı: arastirma_cikti/col_qwen/COL_QWEN_R4_YANIT.md, sha256 `ce7985704053a8a3835d5c91fa29d55308dbff8e3d6dc3acaa86251dac786687` (aynen; değiştirilmez).
- Çalıştırılan blok (yanıttaki TEK ```python bloğu), sha256 `d3f6900125719bc9d4261e281ce000aa898696af33794bf59521d2769a44371e`
  (kod bu sha'yı, tek blok olduğunu ve blokta ağ / dosya / süreç çağrısı ya da pandas / numpy / math dışı içe aktarım olmadığını denetler).
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2`.
- İçe aktarılan kodlar (değiştirilmez): col_qwen_kesif.py `d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b`;
  col_qwen_kesif2.py `911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57`; col_qwen_kesif3.py `3b7e39c4948ffd0686be8465257c692ae13ab83ce99548ebd4e966ea05ab8e02`.
- Karşılaştırma girdileri (okunur, değiştirilmez): COL_QWEN_R3_KESIF_SONUC.json sha256 `b42969535e35a8623525226e54ae208462d1f72ec07a8b97e36de80ddd809871`;
  COL_QWEN_GOZ.json sha256 `e2cac92ca150d6a0ec455b7e7de31c0a7b4bd658678010f6db1fa331449fd960`; COL_QWEN_R1_KESIF_SATIR.csv (gitignore'da; varsa sözde-bölge eşitliği).
- Komut (bir kez): `python arastirma_cikti/col_qwen/col_qwen_kesif4.py kos`. `kos` başında (on_kapi4): paket sha, R4 yanıt sha, üç içe aktarılan kodun sha'sı,
  blok sha, `IZ_KARNE.ik_kontrol_kapisi(bu dosya)`, bu dosyanın git'te commit'li ve commit'ten sonra değişmemiş olması, aşağıdaki kod sha'sının dosyanın
  sha'sına eşitliği. Ardından ölçümden ÖNCE tanım sağlaması; biri tutmazsa ölçüm başlamaz / durur.

## V2 (R3) ile V3.1 satır satır karşılaştırma (blok metinleri difflib ile karşılaştırıldı)

- AYNI (yalnız yorum satırları değişti): geçerlilik (high > low ve volume > 0), TR (önceki BAR kapanışı, shift(1); `df.loc[0,'tr'] = h - l`),
  `for T_idx in range(L, len(df))`, W = son L geçerli bar (< 60 ise atla), çapa = W'daki ilk en düşük low, `s_idx_in_W < W.index[2]` (yalnız ilk İKİ bar),
  m sınırları `m < 0.05*L or m > 0.55*L`, pre = çapadan önceki son 30 geçerli bar (< 10 ise atla), K1 (0,70), K2 (1,12), K3 kodda yok (sabit), K45
  (`math.ceil(0.20*m)`, `not (1.000 < r <= 1.20)`), K6 (0,25 bant, >= 4 dokunuş), birleştirme kuralı (başlangıç son bölgenin içindeyse uzat; değilse ekle).
- YENİ: imza `find_desert_zones_v3_1(df, L=250, ema_period=20, bb_period=20, bb_std=2)`; göstergeler (EMA20, Bollinger 20 / 2); skor (her kapıya puan);
  K6'dan sonra sırayla K7, K8, K9, K10 (`continue` ile); bölgeye 'score' alanı; uzatmada `score = max(...)`.
- Sonuç: V3.1'in T'deki geçişi = V2'nin T'deki geçişi VE K7 VE K8 VE K9 VE K10. Bu yüzden T düzeyinde V3.1 ateşi V2 ateşinin alt kümesi OLMALI (D'de sayılır;
  değilse kos durur). Birleşik bölge listeleri alt küme olmayabilir (geçen T'ler seyrelince bölgeler bölünür / kısalır): bu ayrı sayılır.

## Yorum kararları (kodda bunlar uygulanır)

- W0 df: KEŞİF-3 V1 aynen: sütunlar open / high / low / close / volume (paketteki o / h / l / c / v), RangeIndex 0..n-1, bar sırasıyla; varsayılan parametreler.
  `df.loc[0,'tr']` tamsayı etiket ister: tarih indeksli df ile `KeyError: 0` (A4'te yazılır; ölçüm RangeIndex ile).
- W1 `Z[...] = ...` atamaları: Z = `df.iloc[z_valid]` kopyası üzerinde; yalnız yerel Z'yi değiştirir, df'yi ve sonraki T'leri etkilemez. İşlevin ürettiği
  uyarılar (tür: ilk 60 karakter) paket koşusunda sayılır (A4); bu modülün kendi ResourceWarning'leri sayılmaz.
- W2 K8 NaN: `last_10 > pre_30 * 0.35` NaN ile False döner, kapı GEÇER (pre_Z'nin bb_width'i tümüyle NaN ise; Bollinger 20 bar dolmadan). İşlev gibi geçer
  sayılır; böyle geçen T sayısı paket ve A3 için ayrıca yazılır. B'de çapa öncesi hiç geçerli bar yoksa K8 TANIMSIZ.
- W3 Skor: puanlar 1 + 1 + 0,5 + 1,5 + 1 + 1,5 + (1,5 + 1 + 1, uzunluk koşulları sağlanırsa) = 10,0. L = 250'de m >= 13 olduğundan len(Z) >= 10 her zaman:
  her ateşte skor SABİT 10,0 (bilgi taşımaz). Skor ölçülmez; yalnız tanım sağlamasında birebir üretilir.
- W4 Göstergeler bütün barlar (geçersizler dahil) üzerinden, pencerenin ilk barından hesaplanır (işlev gibi; `ewm(adjust=False)`, `rolling(20)`, std ddof 1).
  İkisi de nedenseldir: df[0..T] ile çağrı aynı değerleri verir (geleceğe bakma öz sınamada).
- W5 K7: Z = geçerli barlar; gövde oranı = |c - o| / (h - l + 1e-10), alt fitil oranı = (min(o, c) - l) / (h - l + 1e-10); ilk yarı = ilk len(Z)//2 bar, ikinci yarı
  kalan; K7a = ikinci yarı ortalaması < 0,65 x ilk yarı ortalaması; K7b = ortalama gövde < 0,30; K7 = K7a VEYA K7b.
- W6 K9: x = Z içindeki geçerli bar SIRASI (bar numarası değil), y = low; ikisi de [0, 1]'e (1e-10 ile) ölçeklenir; `np.polyfit(..., 2)`; a <= 0 ya da 2a + b <= 0 ise kalır.
- W7 K10: son 5 geçerli barda kapanış > EMA20 sayısı >= 3.
- W8 K3 kodda hâlâ yok (sabit 0,5 puan). B'de KEŞİF-3 tanımıyla (dip konumu (argmin - s) / (m - 1) <= 0,40) ölçülür.
- W9 Uzunluk koşulları: K8, K9 için len(Z) >= 10, K10 için >= 5; değilse işlev kapıyı UYGULAMAZ (geçer). B'de kısa bölgede de böyle (geçti sayılır).
- W10 Birleştirme V2 ile aynı ('length' eklenirken m, uzatılırken toplam bar; KEŞİF-3'te yazıldı) + score max.
- W11 ÖN ADIMLAR KEŞİF-3 ile aynı: v31_T'nin ilk dokuz durumu col_qwen_kesif3.v2_T'dir (W_KISA, CAPA_BASTA, M_DISI, ON_KISA, K1, K2, K45, K6); V2 GECTI ise
  K7, K8, K9, K10 sırayla; ilk takılınan şart durum olur (C). K7-K10 işlevdeki pandas ifadeleriyle aynı yazılır (yeni_kapilar).
- W12 'T'de ateşledi' KEŞİF-3 V3 ile aynı (df[0..T] ile çağrı, son bölgenin end'i T). KISA = len(df) <= 250 (işlev hiçbir T'yi değerlendirmez); ayrı yazılır,
  paylar değerlendirilebilen pencereler üzerinden (A2'de 'hepsi' payı da). KEŞİF-3'ün bilgi varyantları ('ok', 'kısa L') tekrarlanmaz (R3'te ok farkı 0 bar).
- W13 TANIM SAĞLAMASI (kos içinde, ölçümden önce): (1) LIBRARY'de bütün T'ler ve arka planda son T için 'v31_T GECTI' <=> aynen işlev df[0..T] ile T'de ateşledi;
  (2) her pencerede v31_T'nin geçtiği T'lerden birleştirme kuralıyla (score dahil) kurulan liste = aynen işlevin bütün pencere çıktısı; (3) aynı biçimde V2 tarafı
  (v2 durumları) = KEŞİF-3'ün aynen V2 işlevi; (4) T düzeyinde V3.1 geçip V2 geçmeyen T = 0. Bir tek uyuşmazlıkta DUR ve raporla (kodu sonuca uydurma).
- W14 A1 'bölgeyle örtüşen tespit': işlevin bütün pencere çıktısında Cemal'in bölgesiyle en az bir barı ortak olan bölge var mı; IoU >= 0,5 hem T = bölge sonu
  ateşinde hem bütün pencerenin en iyi bölgesinde.
- W15 Sınıflar COL_QWEN_GOZ.json (B 23 dipte şerit, R 4, S 7 raf / tepe, X 3); kos her LIB_YES için GOZ sınıfı = WINDOWS reader2_view (KEŞİF-3'ün kullandığı) denetler.
- W16 B'de kapılar Cemal'in KENDİ bölgesinde: Z = [region_start, region_end] içindeki geçerli barlar, pre = öncesindeki son 30 geçerli bar (KEŞİF-3 d_kapilar);
  göstergeler pencere başından. Rastgelede sözde-bölgeler col_qwen_kesif2.sozde_uzunluk (R1 SATIR.csv'deki BG_SOZDE ile aynı; kos dosya varsa eşitliği denetler,
  farklıysa DURUR). 'hepsi_eski' = KEŞİF-3 'hepsi' (m aralığı, ön >= 10, K1, K2, K3, K45, K6); 'hepsi_birden' = hepsi_eski + K7 + K8 + K9 + K10.
- W17 Ortak kapılar KEŞİF-3 ile AYNEN aynı çıkmalı (çöl / rastgele): K1 12 / 51, K2 36 / 285, K3 28 / 189, K45 33 / 222, K6 36 / 362, hepsi 6 / 10;
  sabitle ve R3 SONUC.json ile denetlenir; tutmazsa DURUR.
- W18 Fisher iki yanlı, çöl 37 x rastgele (sözde-bölgeli) 400; Bonferroni çarpanı 11 (K1, K2, K3, K45, K6, K7a, K7b, K7, K8, K9, K10); 'hepsi' satırları çarpansız.
  p değerleri JSON'a ham float yazılır (yuvarlanmaz).

## Ölçüler (hepsi yalnız eğitim paketinde; yalnız sayı)

- A1 LIBRARY (çöl 37, B, S, R, X, 'değil' 7): KISA sayısı; değerlendirilebilen pencerelerde T = bölge sonunda ateş (V3.1 ve V2), IoU >= 0,5 (T'de),
  bütün pencerede bölgeyle örtüşen tespit, en iyi IoU >= 0,5, en az bir bölge.
- A2 Arka plan (hepsi ve üç grup): KISA; pencere sonunda ateş / pencerenin herhangi bir yerinde tespit (payda değerlendirilebilen pencere; 'hepsi' payı ayrıca);
  aynı pencerelerde V2 sayıları; 1.000 değerlendirilen T başına geçen T; ilk takılınan şart.
- A3 Yapay rastgele yürüyüş: col_qwen_kesif2.rastgele_seri(tohum 0..199, 600 bar, %3) (KEŞİF-3 ile aynı): son barda ateş / seri boyunca tespit; aynı serilerde V2;
  geçen T; K8'i NaN ile geçen T.
- A4 Sağlamlık: tarih indeksli df ile çağrı, NaN / uzunluk notları (öz sınamanın G'si), paket koşusunda işlevin uyarıları, K8'e ulaşan ve NaN ile geçen T sayısı.
- B Kapılar Cemal'in kendi bölgesinde: sütunlar çöl 37 / dipte şerit (B) 23 / raf-tepe (S) 7 / 'değil' 7 / rastgele 400 (+ R 4, X 3 bilgi); satırlar m aralığı,
  ön >= 10, K1, K2, K3, K45, K6, K7a, K7b, K7, K8, K9, K10, hepsi_eski, hepsi_birden (geçen / TANIMSIZ); Fisher ve Bonferroni (W18). Yeni dört kapının sürekli
  ölçüleri (eşik oynatılmadan, betimleme; q25 / medyan / q75): alt fitil oranı ikinci yarı / ilk yarı, ortalama gövde oranı, Bollinger oranı (son 10 / önceki 30),
  parabol a ve uç eğimi (ve a > 0, uç eğim > 0 sayıları), son 5 barda EMA üstü sayısı; K8'i NaN ile geçen bölge sayısı.
- C Neden ateşlemiyor: değerlendirilebilen pencerelerde T = bölge sonunda v31_T'nin ilk takılınan şartı (dağılım; çöl, sınıflar, 'değil'); arka planda da (A2).
- D V2 ile ilişki: bütün paket pencerelerinde değerlendirilen T, V2 geçen T, V3.1 geçen T, V3.1 geçip V2 geçmeyen T (0 olmalı; değilse kos durur ve neden yazılır).

## Çıktılar (AŞAMA 2)

- arastirma_cikti/col_qwen/COL_QWEN_R4_KESIF_SONUC.json (A1-A4, B, C, D, tanım sağlaması sayıları; p ham float)
- arastirma_cikti/col_qwen/COL_QWEN_R4_KESIF_RAPOR.md
- arastirma_cikti/col_qwen/COL_QWEN_R4_KESIF_SATIR.csv (pencere başına durum, çapa, bulunan bölge, IoU, B kapı değerleri; FİYAT YOK; .gitignore'da)
- Öz denetim (koşudan sonra): en az iki hücre bağımsız kodla, SATIR.csv'den >= 3 satır ham barlardan.

## Öz sınama (ölçümden önce; yalnız yapay veri, paket verisine dokunmadan)

`python arastirma_cikti/col_qwen/col_qwen_kesif4.py ozsinama` (iddia sayısı: ozsinama çıktısındaki sayı; buraya elle yazılmaz). Sınananlar:
- Yanıttan tek blok çıkarılır, sha sabit; işlev adı find_desert_zones_v3_1.
- Pozitif (KEŞİF-3 yapay çölü: dipte yuvarlak şerit, doji mumlar): kısa-devresiz kapı vektöründe on kapının hepsi geçer; işlev T = son barda ateşler; skor 10,0;
  bölge gömülü şeritle IoU >= 0,9.
- Negatifler (K1, K2, K45, K6, K7, K8, K9, K10): her biri kısa-devresiz kapı vektöründe TAM BİR kapıdan kalır (kalan listesi = o kapı; ön adımlar tamam),
  v31_T'nin ilk takılınan şartı o kapı, işlev ateşlemez. K3 işlevde yok: B tanımında dip bölge sonundayken K3'ün kaldığı ayrıca sınanır.
- Pozitif K7a: gövde >= 0,30 iken alt fitil kısalmasıyla K7 geçer (K7a doğru, K7b yanlış), on kapı geçer, işlev ateşler.
- v31_T = aynen işlev bütün T'lerde (df[0..T] ile ayrı çağrı), birleştirme (score dahil) eşit, V3.1 ⊆ V2 (aynen V2 işleviyle): pozitif, negatif K8, negatif K10,
  rastgele seri tohum 7, K8 NaN serisi.
- K8 NaN (W2): çapa 15. barda, pre_Z'nin Bollinger genişliği tümüyle NaN; kapı geçer, işlev ateşler.
- Geleceğe bakma: T sonrasına 60 rastgele bar eklenince v31_T kararı ve aynen işlevin T'ye kadarki bölgeleri aynı.
- Sağlamlık (bilgi): tarih indeksli df -> `KeyError: 0`; len 250 -> boş liste, len 251 -> 0 bölge.
- Kaynakta sınav dosyası adı yok.
`python test_col_qwen.py kesif4`: 6 test; `kesif`, `kesif2`, `kesif3` bozulmadı. Sahte (yapay) paketle kuru koşu (scratchpad; gerçek paket açılmadan) bütün tabloları üretti.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma: arka plan 400 pencere (aynı işlev, pencere sonu ve bütün T), 1.-3. turdakiyle aynı 400 sözde-bölge (B; R1 SATIR ile eşitlik denetimi), yapay rastgele yürüyüş 200 seri (A3; KEŞİF-3 üreticisi); aynı pencerelerde V2 yan yana; KISA ayrı |
| K2 | geleceğe bakma | EVET | v31_T yalnız 0..T barlarını ve nedensel göstergeleri (ewm adjust=False, rolling) okur; tanım sağlaması LIBRARY'de bütün T'lerde df[0..T] ile ayrı çağrı; ozsinama: T sonrası 60 bar eklenince karar ve bölgeler aynı |
| K3 | geçerli bar | EVET | Qwen'in geçerlilik kuralı (high > low ve volume > 0) aynen; Z / pre yalnız geçerli barlar; göstergeler işlev gibi bütün barlardan (W4); R3'te ok farkı 0 bar |
| K4 | tekilleştirme | EVET | İşlevin kendi birleştirmesi aynen (W10); pencere başına bir sonuç satırı; T sayıları ayrı satırda (bağımsız olay iddiası yok) |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız işlevin ateşlemesi, bölge örtüşmesi ve kapı sayımı |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli; işlev yalnız oran / karşılaştırma kullanır (TR, fiyat, gövde / fitil oranları, Bollinger genişliği oranı, normalize parabol, EMA karşılaştırması); volume yalnız > 0 |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; grafik içi yapı sayımı; arka plan bileşimi paket üreticisinin seçimi, grup grup ayrı |
| K8 | örneklem ve dönem | EVET | 'değil' 7, R 4, X 3, S 7 'örneklem küçük'; KISA ayrı ve paydalar yazılı; Fisher 11 kapı Bonferroni; karar dili yok |
| K9 | ön kayıt | EVET | Bu dosya: W0-W18, ölçü tanımları, blok sha, kod sha256, içe aktarılan üç kodun ve karşılaştırma girdilerinin sha'sı, paket sha; on_kapi4 commit ve değişmemişlik denetimi; commit zamanı < koşu zamanı SONUC.json meta'da |
| K10 | ayrıştırma | EVET | Paket K1.paket_yukle ile (şema ve lib_key etiketi BOLME 'library' ile denetlenir); Qwen bloğu yanıttan sha'lı çıkarılır; sınıf GOZ.json = reader2_view denetlenir; koşudan sonra SATIR.csv'den >= 3 satır ham barlardan doğrulanır |
| K11 | yeniden üretim | EVET | Ölçümden önce dört tanım sağlaması (W13) ve ortak kapıların KEŞİF-3 ile eşitliği (W17); koşudan sonra en az iki hücre bağımsız kodla yeniden üretilir |
| K12 | ifade | EVET | Karar etiketi yok; sonuç 'Qwen kodunun eğitim paketindeki sayımı'; Qwen'in sözleri onun iddiası olarak; rapor yalnız sayı |
| K13 | süreç | EVET | Saklı sınav kapalı (K1._kapi_yol; kaynakta sınav dosya adı yok; test); blokta ağ / dosya / süreç çağrısı yok (qwen_islev denetler); dokunulmaz dosyalar değişmedi (test); commit / ağ yok; çakışma kapısı _cakisma_kontrol_q4 |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif ölçümü |

- Kod: arastirma_cikti/col_qwen/col_qwen_kesif4.py
- Kod sha256: `b9965c8289fc68a858aca7d2f01ab4cb5f82e22172a6b620de2f1c0b0c819b8a`
