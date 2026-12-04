# ÖN KAYIT — COL_QWEN R5 KEŞİF-5: Qwen'in 'V6 erken çöl dedektörü' kodu (find_desert_early_v6; çapa + Z = [s, T], kırılım yok, sekiz kapı), yalnız eğitim paketinde

Tarih: 4 Aralık 2026. İş tanımı: ana model. Kod, yorum kararları (Y0-Y22) ve ön kayıt metni: alt ajan (Opus); ana model itiraz ederse değişir.

## Amaç ve okuma kuralı

KEŞİF. Cemal Qwen'in 5. tur yanıtını iletti ("bu eklemelerle sen ne dersin"); yanıt yalnız bir python kodudur (V6 'erken' dedektör: kırılım
beklemeden, çöl oluşurken sinyal). Kod, hiç değiştirilmeden, YALNIZ eğitim paketinde ölçülür. Saklı sınav KAPALIDIR. Ağ isteği yok.

OKUMA KURALI: iz / tespit geçerliliği hükmü ve sonrası getirisi YOK (hiçbir sonrası fiyatı ölçülmez). Tek karar etiketi: 'REFERANS ÇİZGİSİNİ GEÇTİ /
GEÇMEDİ' (ARAMA-1 kabul şartlarının aynısı: rastgele <= %8 iken çöl >= %50; yalnız okuma içindir, saklı sınav bu etiketle AÇILMAZ). Eşik sonuca göre
oynanmaz; kodun eşikleri Qwen'indir.

- Qwen R5 yanıtı: arastirma_cikti/col_qwen/COL_QWEN_R5_YANIT.md, sha256 `567c5d0ac55c06b66081552d779504dced76a005a13479f546cd511723458e5c` (aynen; değiştirilmez;
  kos bu dosyanın da commit'li ve değişmemiş olmasını denetler).
- Çalıştırılan blok (yanıttaki TEK ```python bloğu), sha256 `43b4132402fcd3b71b48f0f5f600695904bcd448e2d489c3d4ecf3298629300f`
  (kod bu sha'yı, tek blok olduğunu ve blokta ağ / dosya / süreç çağrısı ya da pandas / numpy / math dışı içe aktarım olmadığını denetler).
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2`.
- İçe aktarılan kodlar (değiştirilmez): col_qwen_kesif.py `d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b`;
  col_qwen_kesif2.py `911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57`; col_qwen_kesif3.py `3b7e39c4948ffd0686be8465257c692ae13ab83ce99548ebd4e966ea05ab8e02`;
  col_qwen_kesif4.py `b9965c8289fc68a858aca7d2f01ab4cb5f82e22172a6b620de2f1c0b0c819b8a`; col_kural_a1.py `abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40`.
- Karşılaştırma girdileri (F; okunur, değiştirilmez): COL_QWEN_R2_KESIF_SONUC.json `48f5c4c4d51a51e9f3db5bf367d578cc2b8d8a599cab96ea6101233560acafb8`;
  COL_QWEN_R3_KESIF_SONUC.json `b42969535e35a8623525226e54ae208462d1f72ec07a8b97e36de80ddd809871`; COL_QWEN_R4_KESIF_SONUC.json
  `8b8a12599891131277fd0379bc94a809d712c50c5f0bd1e605f35de7802e9c2e`; COL_KURAL_A1_SONUC.json `ae6ae9f69b2c4d409e304e0339d76f4c52a3b4199c00b640f03a0c7229697032`.
  COL_QWEN_R1_KESIF_SATIR.csv (gitignore'da; varsa sözde-bölge eşitliği, col_qwen_kesif4.r1_sozde_denetim).
- Komut (bir kez): `python arastirma_cikti/col_qwen/col_qwen_kesif5.py kos`. `kos` başında (on_kapi5): paket sha, R5 yanıt sha, beş içe aktarılan kodun ve dört
  karşılaştırma dosyasının sha'sı, blok sha, `IZ_KARNE.ik_kontrol_kapisi(bu dosya)`, bu dosyanın ve R5 yanıtının git'te commit'li ve commit'ten sonra
  değişmemiş olması, aşağıdaki kod sha'sının dosyanın sha'sına eşitliği. Ardından ölçümden ÖNCE tanım sağlaması (Y13); biri tutmazsa ölçüm başlamaz / durur.

## V6'nın yapısı (ana modelin okuması kodla satır satır denetlendi; DOĞRU, iki ekle)

- Çapa s = son L = 250 GEÇERLİ barın İLK en düşük low'u (np.argmin); W'nun ilk iki barındaysa (d_pos < 2) atla. Z = [s, T] içindeki geçerli barlar
  (T dahil, kırılım şartı yok); m 12..137 (`max(8, int(0.05*L))` = 12, `int(0.55*L)` = 137). Öncesi = s'den önceki son 30 geçerli bar (< 10 ise atla).
- Sekiz kapı (işlev sırasıyla, `continue` ile): K1 öncesinin en yüksek kapanışı / Z dibi >= 1,12; K2 Z TR ortancası <= 0,70 x öncesinin TR ortancası;
  K3 son ceil(0,20 m) barın dibi / Z dibi (1,000; 1,20]; K4 Z dibi + 0,25 x (Z tepesi - Z dibi) altına inen low sayısı >= 4; K5 dip konumu / (m - 1) <= 0,40;
  K6 Z'nin son 10 barının Bollinger genişliği ortancası <= 0,35 x [max(0, s - L), s) aralığındaki EN BÜYÜK genişlik (NaN ya da <= 0 ise kalır);
  K7 Z'de alt fitil payı ortalaması / üst fitil payı ortalaması <= 0,85 (NaN ya da üst <= 0 ise kalır); K8 son 5 barda |kapanış - EMA20| ortancası /
  ortalama kapanış <= 0,02.
- EK 1 (ana modelin şüphesi kodla doğrulandı, sayıyla sınanacak): Z = [s, T] ⊂ W ve s W'nun İLK en düşük low'u olduğundan Z'nin dibi her zaman Z'nin
  0. barıdır: K5 HER ZAMAN geçer (ölü kapı). Son ceil(0,2 m) bar (m >= 12 iken) 0. barı içermez: K3 oranı >= 1, alt sınır (1,000) YALNIZ son %20'de
  dibe birebir EŞİT low varken eler. Öz sınamada 1.823 T'de (yapay) K5 0 kez eledi, K3 alt sınırı 12 kez ve hepsi eşitlikte eledi.
- EK 2: K6'nın geçmiş dilimi BÜTÜN barlar üzerindendir (geçersiz barlar dahil; L BAR, L geçerli bar değil) ve EN BÜYÜK değeri alır; EMA ve Bollinger de
  geçersiz barların kapanışını kullanır. Tek bir geçersiz (hacim 0) barın kapanış sıçraması geçmiş genişliği şişirip K6'yı geçirebilir (E6).

## Yorum kararları (kodda bunlar uygulanır)

- Y0 df: sütunlar open / high / low / close / volume (paketteki o / h / l / c / v), RangeIndex 0..n-1, bar sırasıyla; varsayılan parametreler (L = 250,
  EMA 20, Bollinger 20 / 2). Pencere dizileri col_kural_a1.veri_yukle'den (paket + kaynak kırılımı; bars ardışıklık denetimi orada).
- Y1 İşlev BİR KEZ bütün pencereyle çağrılır; sinyal listesi = işlevin ateşlediği bütün T'ler (signal_idx). İşlev her T'yi yalnız 0..T barlarıyla ve
  nedensel göstergelerle değerlendirdiği için 'T'de ateşledi' = 'signal_idx = T olan sinyal var'. Bu, Y13 (2)'de df[0..T] çağrısıyla sınanır.
- Y2 v6_T: işlevin T adımının araçlı yeniden yazımı (aynı pandas gösterge ifadeleri, gosterge5; adım ölçüleri numpy float64 ile; sıfıra bölmede inf / nan
  işlev gibi). Ön adım durumları: T_DISI (T < 250), T_GECERSIZ (T geçersiz bar), W_KISA, CAPA_BASTA, M_DISI, ON_KISA; sonra sekiz kapı KISA-DEVRESİZ
  hesaplanır, durum = işlev sırasıyla ilk takılınan kapı (ya da GECTI). NaN anlamı işlevinki: K1, K2, K8 NaN karşılaştırmasıyla geçer; K3 NaN'da kalır;
  K6 ve K7 NaN'da kalır.
- Y3 T-uygun: bölgenin son geçerli barı T_e >= 250 (işlev T < 250'yi hiç değerlendirmez). T-uygun olmayan (KISA) ayrı sayılır, paylar T-uygun üzerinden
  ('hepsi' payı ayrıca). Kütüphane pencereleri bölge sonunda biter (R4 SATIR: re = n_bars - 1, 44 / 44), yani A1'de T_e = pencerenin son geçerli barı.
- Y4 A1 'bölge sonunda ateş' = T_e'de sinyal var. İlk takılınan şart T_e'deki v6_T durumu.
- Y5 A2 'bölge içi ateş' = signal_idx [rs, re] içinde olan sinyal; her birinde IoU([anchor, signal_idx], [rs, re]) (col_qwen_kesif.iou, uçlar dahil);
  'isabet' = en az bir bölge içi ateşte IoU >= 0,3. İlk bölge içi ateşin göreli konumu = (T_ilk - rs) / max(re - rs, 1) (0 baş, 1 son), ortancası; ilk ateşin
  IoU'su, en iyi IoU, ilk ateşte çapa - bölge başı. NOT: paket bölgeleri en geç 250. barda başlar (R4 SATIR: rs <= 250) ve işlev T >= 250'de çalışır;
  bölgenin ilk kısmında ateş olanaksızdır: ilk ateş konumu yapısal olarak geç yanlıdır (yazılır, düzeltilmez).
- Y6 A3 bölgeden önceki 30 bar = [rs - 30, rs - 1]; değerlendirilebilen = bu aralıkta T >= 250 geçerli bar olan pencere. Paket yapısı (rs <= 250) nedeniyle
  değerlendirilebilen pencere 0 beklenir: o durumda A3 'ÖLÇÜLEMEDİ (bölge öncesi 30 barda T >= 250 yok)' yazılır; başka bir ölçüyle yer değiştirilmez.
- Y7 A4 'değil' 7 (LIB_NO): A1 ve A2'nin aynısı.
- Y8 A5 arka plan 400: değerlendirilen = len > 250. Pencere sonunda ateş (signal_idx = len - 1); pencerede herhangi bir yerde ateş; sözde-bölge
  (col_qwen_kesif2.sozde_uzunluk = R1-R4 ile aynı; [len - L, len - 1]) için A2'nin aynısı (bölge içi ateş, isabet IoU >= 0,3; payda sözde-bölgesi T-uygun
  pencere); 1.000 değerlendirilen T başına geçen T (değerlendirilen T = T >= 250 ve geçerli bar); dört grup (hepsi, TR aynı dönem, eski ABD, eski TR).
  Paket bütünü (444 pencere): geçen T / değerlendirilen T.
- Y9 A6 yapay: (a) rastgele yürüyüş col_qwen_kesif2.rastgele_seri(tohum 0..199, 600 bar, %3) (R3 / R4 ile aynı üretici ve tohumlar): son barda ateş ve
  seri boyunca ateş; (b) karıştırılmış gerçek: col_kural_a1.karistir (ARAMA-1 üreticisi; getiriler ve mum biçimleri birlikte karıştırılır, ilk kapanıştan
  yeniden zincirlenir), WINDOWS sırasıyla len >= 150 ilk 200 arka plan penceresi, tohum 20261203 + i; son barda ve seri boyunca ateş (len <= 250 olanlar
  ateşleyemez: payda değerlendirilebilen ve hepsi ayrı).
- Y10 A7 kaynak kırılımı (kitaplık 12 = Cemal'in kendi çizdiği, kalibre 25 = 18 Eylül göz setinden onayladıkları): col_kural_a1.etiket_bolgeleri yoluyla
  (COL_QWEN_BOLME.json yalnız 'library' bölümü, kaynak_liste; sınav bölümleri bellekte tutulmaz). A1 ve A2 ayrı; ayrıca sınıflar (B, S, R, X) bilgi.
- Y11 B kapılar Cemal'in KENDİ bölgesinde: Z = [rs, re] içindeki geçerli barlar, s = rs (çapa aranmaz), öncesi = rs'den önceki son 30 geçerli bar,
  K6 geçmişi [max(0, rs - 250), rs) (bütün barlar); ifadeler v6_T ile aynı (_olc). TANIMSIZ (None) kuralı: K1 ve K2 öncesinde hiç geçerli bar yoksa;
  K6 son-10 ya da geçmiş genişlik NaN ya da geçmiş <= 0; K7 fitil ortalaması NaN ya da üst <= 0; K8 oranı NaN; K3 oran tanımsızsa. TANIMSIZ 'geçmedi'
  sayılır (hepsi8 / cemal4); her kapıda 'uygulanan' = n - tanımsız ve uygulanan üzerinden pay ayrıca yazılır (R4 W9 dersi). m aralığı (12..137),
  öncesi >= 10 ve 'islev_tam' (sekiz kapı + m + öncesi) bilgi sütunu. B'de K5 ölü DEĞİLDİR (s bölge başıdır, dip bölge içinde her yerde olabilir).
- Y12 B grupları: çöl 37, kitaplık 12, kalibre 25, 'değil' 7, sözde-bölge (sözde-bölgesi olan arka plan; R1-R4 ile aynı) ve sınıflar B 23 / S 7 / R 4 / X 3
  (bilgi). Sekiz kapı tek tek, hepsi8, cemal4 = Cemal'in dört sözüne karşılık gelen K2 (mum küçük: TR kontrastı), K3 (dip savunması), K6 (Bollinger dar),
  K7 (alt fitil kısa). Fisher iki yanlı çöl 37 x sözde; Bonferroni çarpanı 8 (K1..K8); hepsi8 / cemal4 çarpansız; p JSON'a ham float. Ham ölçülerin
  q25 / medyan / q75'i: r1 (K1 oranı), r2 (TR oranı), r3 (son %20 dip / dip), r4 (temas sayısı), r5 (dip konumu), r6 (Bollinger oranı), r7 (alt / üst fitil),
  r8 (EMA uzaklığı).
- Y13 TANIM SAĞLAMASI (kos içinde, ölçümden önce; bir tek uyuşmazlıkta DUR ve raporla, kodu sonuca uydurma): (1) her pencerede v6_T'nin GECTI dediği T
  listesi = aynen işlevin signal_idx listesi; anchor ve zone_len birebir; beş oran (depth_prior, contrast, def_ratio, bb_squeeze, wick_ratio) göreli 1e-12
  içinde; (2) nedensellik: LIBRARY pencerelerinde BÜTÜN T >= 250 için, arka planda tohumlu (20261208) birer T için df[0..T] ile ayrı çağrının sinyalleri =
  tam çağrının <= T sinyalleri (birebir); (3) sözde-bölgeler R1 SATIR.csv ile eşit (dosya varsa).
- Y14 C çapa: T-uygun çöllerde T = T_e iken v6_T'nin çapası (ön adımlara kadar hesaplanan s): bölge içinde / bölgeden önce / sonra; çapa başta (CAPA_BASTA);
  m dışı (M_DISI); |çapa - rs| <= 5; çapa - rs dağılımı (q10 / 25 / 50 / 75 / 90); aynı tablo kitaplık / kalibre / 'değil'.
- Y15 D ölü kapı: pakette ön adımları geçen (W >= 60, çapa W'nun ilk iki barında değil, m 12..137, öncesi >= 10; işlevin kapılara ulaştığı) BÜTÜN
  (pencere, T): her kapının geçme payı (kısa-devresiz), her kapının elediği T, yalnız o kapının elediği T, K5'in elediği T, K3 alt sınırının (oran <= 1,000)
  ve üst sınırının (> 1,20) elediği T, dibin Z'nin 0. barında olmadığı T; gruplar LIB_YES, LIB_NO, arka plan, hepsi. Beklenen (Y-EK 1): K5 eledi = 0,
  'dip Z başında değil' = 0; değilse raporda yazılır (kod durmaz).
- Y16 E kod kusurları (yalnız yapay örnek; ozsinama.kusur_ornekleri, kos'ta yeniden koşulur): E1 tarih indeksi (reset_index: sinyaller aynı, signal_idx
  KONUM), E2 ters sıra (işlev sıralamaz), E3a hiç geçerli bar yok (IndexError), E3b geçerli barda NaN kapanış, E4 low = 0 (sıfıra bölme: o bar çapa olur,
  K1 oranı inf, K3 oranı inf), E5 1000'den başlayan tamsayı indeks (loc = iloc), E6 tek geçersiz barın kapanışı K6 geçmişini şişirir, E7 K5 / K3 alt
  (Y-EK 1), E8 uzunluk (len 250 ve 251: sinyal 0); paket koşusunda işlevin uyarıları sayılır.
- Y17 F karşılaştırma tablosu (raporun başında): R2 (G1-G4 dördü, bölgede: A.LIB_YES.dordu.pay / B.hepsi.dordu.pay), R3 (V2 işlevi bölge sonunda, KISA
  hariç: A.LIB_YES atesledi / kisa_haric; C.hepsi.pay_kisa_haric), R4 (V3.1: A1.col_37 T_ates / degerlendirilen; A2.hepsi.pay_deg), ARAMA-1 AĞIRLIKLI
  (kabul.K1 col / rastgele), ARAMA-1 bulucu (kabul.K2 col_son_ates / bg_son_ates), V6 bölge sonu (A1 / A5 pencere sonu), V6 bölge içi isabet (A2 / A5
  sözde isabet), V6 sekiz kapı bölgede (B hepsi8 çöl / sözde). Önceki sayılar commit'li SONUC.json'lardan okunur (sha'ları yukarıda); ölçü tanımı her satırda
  yazılır (turlar aynı ölçüyü kullanmadı; tablo yan yana okuma içindir).
- Y18 REFERANS ÇİZGİSİ: Çizgi-1 = A1 çöl payı (T-uygun) >= %50 VE A5 arka plan pencere sonu payı (değerlendirilen) <= %8; Çizgi-2 = A2 çöl isabet payı
  (T-uygun) >= %50 VE A5 sözde-bölge isabet payı <= %8. Karar 'REFERANS ÇİZGİSİNİ GEÇTİ' YALNIZ İKİSİ DE sağlanırsa; aksi 'GEÇMEDİ'. Her çizgi ayrıca
  yazılır. Yapay (A6) ve kaynak kırılımı karar dışı bilgi.
- Y19 Kimlik: satır dosyası ve raporda hisse kodu, gerçek tarih, lib_key yok (yalnız win_id). col_kural_a1.veri_yukle anahtar dosyasından hisse kimliğini
  yalnız bellekte gruplama için alır ('farklı hisse' sayısı); hiçbir çıktıya yazılmaz (kos satır dosyasında kimlik / fiyat sütunu bulursa DURUR).
- Y20 İşlevin bir pencerede hata vermesi (ör. geçerli bar yok) kos'u durdurur (pakette beklenmez; R4'te her pencerede geçerli bar vardı).
- Y21 Kod sha'sı bu dosyanın SON satırındadır; kos koşmadan önce bu dosya ve R5 yanıtı commit'lenir (ana model).
- Y22 Örneklem küçük: 'değil' 7, kitaplık 12, R 4, X 3, S 7 'örneklem küçük' diye yazılır; karar dili ('iz', 'aday', 'tuttu', 'anlamlı') kullanılmaz,
  'sağlandı / sağlanmadı' denir.

## Ölçüler (hepsi yalnız eğitim paketinde; yalnız sayı)

- A1 bölge sonunda ateş (çöl 37, sınıflar, kitaplık / kalibre, 'değil' 7): n, KISA, T-uygun, ateş, pay (uygun / hepsi), farklı hisse; ilk takılınan şart.
- A2 bölge içi ateş ve isabet: T-uygun, bölge içi ateş, isabet, pay, ilk ateş konumu / IoU, en iyi IoU, ilk ateşte çapa - bölge başı.
- A3 bölgeden önceki 30 barda ateş (değerlendirilebilen pencere; yoksa ÖLÇÜLEMEDİ).
- A4 'değil' 7: A1 ve A2.
- A5 arka plan 400 ve üç grup: KISA, pencere sonunda ateş, herhangi bir yerde ateş, sözde-bölge isabeti ve bölge içi ateşi, 1.000 T başına; paket bütünü.
- A6 yapay: rastgele yürüyüş 200 ve karıştırılmış gerçek 200: son barda ve seri boyunca ateş.
- A7 kaynak kırılımı: A1 ve A2 kitaplık 12 / kalibre 25.
- B sekiz kapı Cemal'in bölgesinde (Y11, Y12).
- C çapa (Y14). D ölü kapı (Y15). E kod kusurları (Y16). F karşılaştırma (Y17). Referans çizgisi (Y18).

## Çıktılar (AŞAMA 2)

- arastirma_cikti/col_qwen/COL_QWEN_R5_KESIF_SONUC.json (A1-A7, B, C, D, E, F, karar, tanım sağlaması sayıları; p ham float)
- arastirma_cikti/col_qwen/COL_QWEN_R5_KESIF_RAPOR.md (F ve karar başta)
- arastirma_cikti/col_qwen/COL_QWEN_R5_KESIF_SATIR.csv (pencere başına durum, çapa, bölge ölçüleri, B kapı değerleri; FİYAT / KİMLİK YOK; .gitignore'da: `*.csv`)
- Öz denetim (koşudan sonra): en az iki hücre bağımsız kodla, SATIR.csv'den >= 3 satır ham barlardan.

## Öz sınama (ölçümden önce; yalnız yapay veri, paket verisine dokunmadan)

`python arastirma_cikti/col_qwen/col_qwen_kesif5.py ozsinama` (iddia sayısı: ozsinama çıktısındaki sayı; buraya elle yazılmaz). Sınananlar:
- Yanıttan tek blok çıkarılır, sha sabit; işlev adı find_desert_early_v6.
- Pozitif (yapay: sert düşüşün dibinde dar şerit, kısa alt fitil): sekiz kapı kısa-devresiz geçer; işlev son barda ateşler; çapa gömülü dip (249),
  zone_len 121, [çapa, T] şeritle IoU >= 0,9.
- Negatifler (K1, K2, K3 üst, K3 alt-eşitlik, K4, K6, K7, K8): her biri kısa-devresiz vektörde TAM BİR kapıdan kalır, ilk takılınan o kapı, işlev
  ateşlemez. K5 negatifi kurulamaz (Y-EK 1): yerine K5'in hiç elemediği ve dibin hep Z başında olduğu sayılır; K3 alt sınırının yalnız eşitlikte elediği.
- v6_T = aynen işlev (T listesi ve alanlar) ve df[0..T] çağrısı aynı: pozitif (bütün T), sekiz negatif, rastgele yürüyüş tohum 0..5.
- Bölge yardımcısı (bölge içi ateş, IoU, ilk konum) elle hesapla aynı; B: bölge başı çapaya eşitken b_kapilar = v6_T; B'de K5 kalabilir; B TANIMSIZ kuralı.
- Geleceğe bakma: T sonrası 60 bar eklenince T'ye kadarki sinyaller ve v6_T kararı aynı.
- E6: tek geçersiz barın kapanış sıçraması K6'dan kalan seriyi ateşletir. Karıştırılmış gerçek üreticisi yapay pencerede çalışır. Kaynakta sınav dosyası adı yok.
`python test_col_qwen.py kesif5`: 6 test (+ defter); `kesif`, `kesif2`, `kesif3`, `kesif4`, `a1` bölümleri bozulmadı. Sahte (yapay) paketle kuru koşu
(scratchpad; gerçek paket açılmadan) bütün tabloları üretti.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma: arka plan 400 pencere (aynı işlev, pencere sonu / herhangi bir yer / sözde-bölge isabeti; R1-R4 ile aynı 400 sözde-bölge, R1 SATIR eşitlik denetimi), 'değil' 7, rastgele yürüyüş 200 (R3 / R4 üreticisi) ve karıştırılmış gerçek 200 (ARAMA-1 üreticisi); B'de çöl 37 x sözde-bölge Fisher; KISA ayrı |
| K2 | geleceğe bakma | EVET | v6_T yalnız 0..T barlarını ve nedensel göstergeleri (ewm adjust=False, rolling) okur; kos LIBRARY'de bütün T'lerde ve arka planda tohumlu T'de df[0..T] ile ayrı çağrı = tam çağrı (Y13-2); ozsinama: T sonrası 60 bar eklenince sinyaller aynı; sonrası fiyatı ölçülmez |
| K3 | geçerli bar | EVET | Qwen'in geçerlilik kuralı (high > low ve volume > 0) aynen; Z / öncesi / W yalnız geçerli barlar; geçersiz T değerlendirilmez (T_GECERSIZ); göstergelerin geçersiz barları da kullanması işlevin kusuru olarak E6'da gösterilir, düzeltilmez |
| K4 | tekilleştirme | EVET | Pencere başına bir sonuç satırı; T sayıları ayrı satırda (bağımsız olay iddiası yok); farklı hisse sayısı ayrıca (bellekte gruplama) |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız işlevin ateşlemesi, bölge örtüşmesi, çapa ve kapı sayımı |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli; işlev yalnız oran / karşılaştırma kullanır (fiyat oranları, TR oranı, fitil payları, Bollinger genişliği oranı, EMA uzaklığı / fiyat); hacim yalnız > 0 |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; grafik içi yapı sayımı; arka plan bileşimi paket üreticisinin seçimi, grup grup ayrı yazılır |
| K8 | örneklem ve dönem | EVET | 'değil' 7, kitaplık 12, R 4, X 3, S 7 'örneklem küçük'; KISA ayrı, paydalar yazılı; Fisher 8 kapı Bonferroni; karar dili yok, yalnız referans çizgisi etiketi |
| K9 | ön kayıt | EVET | Bu dosya: Y0-Y22, ölçü tanımları, blok ve yanıt sha'sı, beş içe aktarılan kodun ve dört karşılaştırma dosyasının sha'sı, paket sha, kod sha256 (son satır); on_kapi5 commit ve değişmemişlik denetimi; commit zamanı < koşu zamanı SONUC.json meta'da |
| K10 | ayrıştırma | EVET | Paket col_kural_a1.veri_yukle ile (bars şeması, ardışıklık, lib_key etiketi BOLME 'library' ile denetlenir); Qwen bloğu yanıttan sha'lı çıkarılır; koşudan sonra SATIR.csv'den >= 3 satır ham barlardan doğrulanır |
| K11 | yeniden üretim | EVET | Ölçümden önce tanım sağlaması (Y13: v6_T = aynen işlev her pencerede; df[0..T] nedensellik); koşudan sonra en az iki hücre bağımsız kodla yeniden üretilir; F tablosu commit'li SONUC.json'lardan okunur |
| K12 | ifade | EVET | Karar etiketi yalnız 'referans çizgisini geçti / geçmedi'; iz / aday / tuttu / anlamlı yazılmaz; Qwen'in kod yorumları onun iddiası olarak; rapor yalnız sayı |
| K13 | süreç | EVET | Saklı sınav kapalı (K1._kapi_yol; kaynakta sınav dosya adı yok; test); blokta ağ / dosya / süreç çağrısı yok (qwen_islev denetler); dokunulmaz dosyalar değişmedi (test); commit / ağ yok; çakışma kapısı _cakisma_kontrol_q5; kod değiştiyse 'çalışma zamanını yeniden başlat' (docstring) |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif ölçümü |

- Kod: arastirma_cikti/col_qwen/col_qwen_kesif5.py
- Kod sha256: `a7a160a342b00cd68c18301a1b4aa788afb3b6691f73dab18d0290bb742228a3`
