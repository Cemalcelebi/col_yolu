# ÖN KAYIT — COL_QWEN R2 KEŞİF-2: Qwen'in dört kapılı dedektörü (G1-G4) ve yeni bölge bulucusu, yalnız eğitim paketinde

Tarih: 4 Aralık 2026. İş tanımı ve yorum kararları (Z0-Z10): ana model. Kod ve ön kayıt metni: alt ajan (Opus).

## Amaç

KEŞİF. Qwen 2. turda dosyayı yine açamadı; G1-G4 kapılarını ve bulucuyu 1. tur geri bildirim tablolarımızdan ELLE türetti ve
kütüphane sayılarını elle saydı, arka plan paylarını tahmin etti. Biz bu kuralları, eşikleri hiç değiştirmeden, YALNIZ Qwen'e verilen eğitim
paketinde ölçeriz ve onun el sayımıyla karşılaştırırız. Saklı sınav KAPALIDIR (sınav barları ve COL_QWEN_BOLME.json'un sınav bölümleri okunmaz;
yol kapısı col_qwen_kesif._kapi_yol; testte kaynak metin sınaması). Karar etiketi yok; yalnız sayı.

- Qwen R2 yanıtı: arastirma_cikti/col_qwen/COL_QWEN_R2_YANIT.md, sha256 `b2649569bcdf84afebd4148b21a3443ba86e9ea16933128d0ef08566fde48119` (aynen; değiştirilmez).
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2`.
- İçe aktarılan R1 kodu: arastirma_cikti/col_qwen/col_qwen_kesif.py, sha256 `d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b` (değiştirilmez).
- Kod: arastirma_cikti/col_qwen/col_qwen_kesif2.py
- Kod sha256: `911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57`
- Komut (bir kez): `python arastirma_cikti/col_qwen/col_qwen_kesif2.py kos`. `kos` başında: paket sha, Qwen R2 yanıt sha, R1 kod sha,
  `IZ_KARNE.ik_kontrol_kapisi(bu dosya)`, bu dosyanın git'te commit'li ve commit'ten sonra değişmemiş olması, bu dosyadaki kod sha'sının
  dosyanın sha'sına eşitliği; biri tutmazsa ölçüm başlamaz.

## Qwen'in kuralları (yanıttan aynen; eşik sözlüğü = koddaki Q2_ESIK)

```
G1  min(l over last ceil(0.20*m) valid bars of Z) >= 1.005 * minlow
G2  min(l over second half of Z) >= 0.95 * min(l over first half of Z)
G3  count(valid t in Z : l_t <= minlow + 0.50*ATR30) >= 4
G4  (sum(v over valid Z)/m) / (sum(v over valid [s-30,s-1])/m_prior) <= 1.20

find_zone(bars[0..T]):
  if count(valid bars in [0,T]) < 40: return SHORT
  best = NONE
  for n in 8 .. min(130, T-29):            # s = T-n+1 >= 30
      s = T-n+1
      if valid bars in [s-30, s-1] < 10: continue
      Z = [s,T]
      if G1 and G2 and G3 and G4 hold on Z: best = (s, n)   # keep going: largest n wins
  return best        # largest passing n; NONE if no n passes
```
Sessiz şeridin sonu: s = region_start; (s..T] içinde c_t > max(h over valid bars s..t-1) olan ilk bar; yoksa T.
Qwen'in el sayımı (LIB_YES / B-only / LIB_NO): G1 37 / 23 / 6; G2 35 / 22 / 5; G3 28 / 17 / 5; G4 30 / 22 / 5; dördü birden 23 / 16 / 4;
arka plan tahmini G1 ~%80, G2 ~%50, G3 ~%40, G4 ~%60, dördü ~%10; kendi çizgisi: dördü birden arka planda > ~%15 ise tasarım hedefi tutmuyor.
Geçen LIB_YES listesi (23), geçmeyen B listesi (7, sorumlu kapıyla) ve geçen LIB_NO listesi (4) yanıttaki gibi kodda sabittir (Q2_QWEN_*).

## Yorum kararları (ana model; aynen; kodda bunlar uygulanır)

Z0 Veri: yalnız paket. Sınav barları ve BOLME.json'un sınav bölümleri okunmaz.
Z1 Geçerli bar ok == 1; TR_t = max(h_t, cprev) - min(l_t, cprev), cprev = önceki GEÇERLİ kapanış; pencerenin ilk barında h - l (R1'deki TR ile aynı). İstatistikler yalnız geçerli barlardan.
Z2 Z = [s, T] (bar numarası, uçlar dahil). m = Z'deki geçerli bar sayısı; minlow = min(l, geçerli Z). ATR30 = [s-30, s-1] içindeki geçerli barların TR ortalaması; orada geçerli bar < 10 ise ATR30 TANIMSIZ ve ATR isteyen kapı GEÇMEDİ (ayrıca sayılır).
Z3 G1: k = ceil(0,20 x m); Z'nin SON k geçerli barı; min(l) >= 1,005 x minlow.
Z4 G2: mid = floor((s + T) / 2); ilk yarı = [s, mid]'in geçerli barları, ikinci yarı = [mid+1, T]'nin geçerli barları; biri boşsa TANIMSIZ (= geçmedi). min(l, ikinci) >= 0,95 x min(l, ilk).
Z5 G3: say(geçerli t in Z : l_t <= minlow + 0,50 x ATR30) >= 4.
Z6 G4: (sum(v, geçerli Z) / m) / (sum(v, [s-30, s-1]'in geçerli barları) / m_prior) <= 1,20; m_prior = 0, payda 0 ya da sonlu olmayan v varsa TANIMSIZ (= geçmedi).
Z7 BULUCU harfiyen: yalnız 0..T barlarını görür. [0, T]'de geçerli bar < 40 ise KISA. n = 8 .. min(130, T - 29) artan sırayla; s = T - n + 1; [s-30, s-1]'de geçerli bar < 10 ise o n atlanır; Z = [s, T]'de G1 ve G2 ve G3 ve G4 tutuyorsa best = (s, n); döngü sonunda EN BÜYÜK geçen n döner; hiç n geçmezse YOK.
Z8 SESSİZ ŞERİDİN SONU (yalnız LIBRARY, bilgi): s = region_start; (s, T] içinde c_t > max(h, s..t-1'in geçerli barları) olan ilk geçerli t; yoksa T.
Z9 ÖLÇÜLER (hepsi sayı; karar etiketi yok):
 A) Kapılar Cemal'in bölgelerinde (Z = onun bölgesi): G1..G4 ve DÖRDÜ BİRDEN için geçen / TANIMSIZ: LIB_YES 37 (reader2 B 23 / R 4 / S 7 / X 3) ve LIB_NO 7; geçen win_id listesi. QWEN'İN EL SAYIMIYLA KARŞILAŞTIRMA: onun sayıları (LIB_YES / B / LIB_NO): G1 37 / 23 / 6; G2 35 / 22 / 5; G3 28 / 17 / 5; G4 30 / 22 / 5; dördü birden 23 / 16 / 4 ve yanıtındaki geçen / geçmeyen win_id listeleri. Fark varsa pencere pencere, sorumlu kapı ve ham değerle yaz.
 B) ARKA PLAN sözde-bölgeleri: 1. turdakiyle AYNI sözde-bölgeler (aynı işlev, aynı tohum 20261203; R1 SATIR.csv varsa s, e eşitliğini denetle): her kapı ve dördü birden için geçme payı (BG_TR_AYNI 200 / BG_ESKI_ABD 140 / BG_ESKI_TR 60 ve birlikte). Fisher iki yanlı LIB_YES - arka plan: dört kapı (Bonferroni = p x 4) ve dördü birden (tek). Qwen'in tahminleri (G1 ~%80, G2 ~%50, G3 ~%40, G4 ~%60, dördü ~%10) ölçülenin yanında; Qwen'in kendi çizgisi: 'dördü birden arka planda > ~%15 ise tasarım hedefi tutmuyor'.
 C) AYNI HİSSENİN ÖNCESİ (1. turdaki C ile aynı kurgu: aynı uzunluk, bitiş = bölge başı - 60): kapılar ve dördü birden; yanında aynı pencerelerin kendi bölgesi.
 D) 1. TURUN SEKİZ YAPI KAPISI ARKA PLANDA (bilgi; Cemal'in sözlü kurallarının sıradan grafikteki sıklığı): pos120 <= 0,35; önceki 120 tepe >= 2,0 x; yükseklik <= 6 ATR30; TR oranı <= 0,70; dip ilk yarıda; ikinci yarı dibi >= 0,95; son 10 barda yeni dip yok; yuvarlak: arka plan sözde-bölgelerinde geçme payı (gruplu), yanında LIB_YES (37) ve LIB_NO (7) sayıları (R1 koduyla; aynı işlevler).
 E) BULUCU: (E1) LIBRARY, T = pencerenin son barı (= region_end): ateşleyen sayısı (LIB_YES, B / R / S / X, LIB_NO), KISA sayısı; ateşleyenlerde seçilen n (min / medyan / max), IoU (çeyrekler), başlangıç hatası = bulucu başı - Cemal'in başı (çeyrekler), recall@IoU >= 0,5 (37 üzerinden ve B-only 23 üzerinden). (E2) BACKGROUND, T = pencere sonu: ateşleme payı (400; gruplu; KISA ayrı), seçilen n dağılımı; bilgi: son 20 barın herhangi birinde ateşleme payı. Qwen'in 1. turdaki hedefi 'arka planda %2-5 ateşleme' yanında yazılır.
 F) Sessiz şeridin sonu (Z8): LIB_YES'te sınıf sınıf (B / R / S / X): T'den önce biten sayısı; (t - s) / (T - s) medyanı.
 G) same_stock_group ile hisse başına tekil: A'da dördü birden, E1'de ateşleme ve IoU >= 0,5.
 H) Ham değer çeyreklikleri (q10 / q25 / medyan / q75 / q90), LIB_YES ve arka plan sözde-bölgeleri: G1 ham = min(l, son %20) / minlow; G2 ham = min(l, ikinci) / min(l, ilk); G3 ham = dokunuş sayısı; G4 ham = bar başına hacim oranı.
Z10 Dil ve örneklem: yalnız sayı; 'iz / aday / tuttu / anlamlı' yazılmaz; LIB_YES 37, LIB_NO 7, R 4, X 3 hücrelerinde 'örneklem küçük' notu; LIB_NO için oran yorumu yok.

## Uygulama ayrıntıları (alt ajan; ana model itiraz ederse değişir)

- Ortak işlevler col_qwen_kesif.py'den içe aktarılır: dizi (TR; Z1 ile matematiksel olarak aynı: max(h-l, |h-cprev|, |l-cprev|) = max(h, cprev) - min(l, cprev)),
  kes (geleceğe bakma kapısı), _gec, atr30 (Z2), yapi (D), iou, paket_yukle, _grup, _kapi_yol, _sha, _git.
- Sözde-bölge ataması R1'de ayrı bir işlev değildi (kos içinde satır içi). Bu dosyada aynı algoritma `sozde_uzunluk` olarak yazıldı
  (WINDOWS sırası, aynı tohum, aynı döngüsel işaretçi); `kos` R1 SATIR.csv'deki BG_SOZDE s / e değerleriyle pencere pencere eşitliği denetler, fark varsa DURUR.
- Bulucu ile kapılar aynı işlevleri kullanır; bulucuda '[s-30, s-1]'de geçerli bar < 10' atlaması ATR30'un TANIMSIZ olduğu durumla aynıdır.
- Qwen ile karşılaştırma (A): LIB_YES için 'Qwen geçti' = yanıttaki 23'lük listede olmak; LIB_NO için 4'lük listede olmak. Ayrışan her pencerede:
  ölçülen dördü, geçmeyen kapılar, Qwen'in yazdığı sorumlu kapı (yalnız 7'lik B listesinde var) ve dört ham değer yazılır.
- E1 recall@IoU >= 0,5: hem 37 hem B 23 üzerinden (E['LIB_YES']['iou50'], E['LIB_YES_r2_B']['iou50']).
- E2 'son 20 bar': T = N-20..N-1 için bulucu ayrı ayrı (her biri yalnız 0..T'yi görür); herhangi biri ateşlerse 1.
- F: (t - s) / (T - s); T = s ise tanımsız (medyana girmez).
- H: TANIMSIZ ham değerler çeyrekliklere girmez (n ayrıca yazılır).
- Fisher: LIB_YES (37) ile uzunluk atanmış bütün arka plan sözde-bölgeleri; TANIMSIZ = geçmedi; p x 4 dört kapı için, dördü birden tek.

## Çıktılar (AŞAMA 2)

- arastirma_cikti/col_qwen/COL_QWEN_R2_KESIF_SONUC.json (A-H, meta: sha'lar, commit, koşu zamanı)
- arastirma_cikti/col_qwen/COL_QWEN_R2_KESIF_RAPOR.md (tablolar A-H)
- arastirma_cikti/col_qwen/COL_QWEN_R2_KESIF_SATIR.csv (pencere başına kapı değerleri, ham oranlar, bulucu sonucu, şerit sonu; FİYAT YOK; .gitignore'da kalır)
- Qwen'e İngilizce geri bildirim taslağı (scratchpad; repo dışı).
- Öz denetim (koşudan sonra): A tablosundan en az iki hücre bağımsız kodla paketten yeniden üretilir; SATIR.csv'den en az 3 satır ham barlardan elle doğrulanır.

## Öz sınama (ölçümden önce; paket verisine dokunmadan)

`python arastirma_cikti/col_qwen/col_qwen_kesif2.py ozsinama`: 24 iddia GEÇTİ. Ham değer her iddiada önce kaydedildi:
- G1: geçer (ham 1,010), geçmez (dip son barda, 1,000; dibe %0,4 yakın, 1,004), TANIMSIZ (bölgede geçerli bar yok).
- G2: geçer (0,96), geçmez (0,94), TANIMSIZ (ikinci yarı geçersiz); yarı sınırı floor((s+T)/2).
- G3: geçer (ATR30 1,0, 4 dokunuş), geçmez (3), TANIMSIZ (ATR30 yok); ATR30 < 10 geçerli barda None.
- G4: geçer (1,1), geçmez (1,3), TANIMSIZ (öncesinde geçerli bar yok). TR (Z1): 3,5.
- Bulucu: R1 yapay tabanında ATEŞLER (n 130 = üst sınır, baş bar 130; gömülü şerit 170..259 ile IoU 0,692; en büyük n kuralı düşüşün içine uzanır);
  hâlâ düşen şeritte ATEŞLEMEZ; < 40 geçerli barda KISA; T sonrasına bar eklenince ve T sonrası değiştirilince (T 229, n 121) karar aynı.
- Şerit sonu (Z8): ilk kapanışla önceki tepeyi aşan bar bulunur; yoksa T.
- RASTGELE SERİ SAYIMI (bilgi; eşik yok): 200 tohum, 370 barlık geometrik rastgele yürüyüş (günlük oynaklık %3; açılış önceki kapanış x exp(N(0, %1)),
  H / L gövdenin dışına |N(0, %1,5)|, hacim lognormal(0; 0,5)), T = son bar: bulucu 167 / 200 seride ateşledi (%83,5; seçilen n medyanı 126).
  Sözde-bölge (son 30 bar) geçme sayısı: G1 134 (%67), G2 142 (%71), G3 110 (%55), G4 180 (%90), dördü birden 52 (%26).
`python test_col_qwen.py kesif2`: 6 / 6 GEÇTİ (5 keşif-2 sınaması + defter dosyaları değişmedi); `python test_col_qwen.py kesif`: 6 / 6 GEÇTİ.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma grupları: arka plan 400 sözde-bölge (1. turdakiyle aynı bölgeler, uzunluklar LIB_YES uzunluklarından, tohum 20261203; R1 SATIR.csv ile eşitlik kos'ta denetlenir) ve aynı hissenin 60 bar öncesi (C); gruplar ayrı yazılır; rastgele seri sayımı öz sınamada (bilgi) |
| K2 | geleceğe bakma | EVET | bulucu2() girişte K1.kes(P, T) ile yalnız 0..T barlarını alır, TR yeniden hesaplanır; ozsinama iki geleceğe bakma iddiası (T sonrası ekleme / değiştirme kararı değiştirmez); kapılar yalnız bölge ve öncesini okur |
| K3 | geçerli bar | EVET | ok == 1 olmayan bar hiçbir istatistiğe girmez (K1._gec); TR önceki GEÇERLİ kapanışla; ozsinama TR iddiası 3,5 ve TANIMSIZ halleri (geçerli bar yok) |
| K4 | tekilleştirme | EVET | same_stock_group ile hisse başına tekil: A dördü birden, E1 ateşleme ve IoU >= 0,5 (R['G']); her pencere bulucuda tek seçim |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız bölge içi kapılar, bulucu ateşlemesi ve şerit sonu |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli (son kapanış = 100), v pencere medyanına bölünmüş; bütün ölçüler pencere içi oran (min oranları, ATR katı, bar başına hacim oranı); fiyat düzeyi kullanılmaz |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; ölçülen yalnız grafik içi yapı sıklığı; arka plan bileşimi paket üreticisinin seçimi, raporda grup grup ayrı |
| K8 | örneklem ve dönem | EVET | LIB_YES 37, LIB_NO 7, R 4, X 3: raporda 'örneklem küçük' notu, LIB_NO için oran yorumu yok; dört kapı Fisher + Bonferroni (p x 4); arka plan dönem grupları ayrı |
| K9 | ön kayıt | EVET | Bu dosya: Z0-Z10 aynen, Qwen kuralları ve el sayımı aynen, eşik sözlüğü (Q2_ESIK), kod sha256, R1 kod sha, paket sha; kos ön kaydın git'te commit'li ve değişmemiş olmasını ve sha eşitliklerini denetler (on_kapi2); commit zamanı < koşu zamanı SONUC.json meta'da |
| K10 | ayrıştırma | EVET | Paket OKU'daki okuma koduyla açılır (K1.paket_yukle: zipfile + lzma, WINDOWS; şema ve lib_key etiketi BOLME 'library' ile denetlenir); koşudan sonra SATIR.csv'den >= 3 satır ham barlardan elle doğrulanır |
| K11 | yeniden üretim | EVET | Koşudan sonra A tablosundan en az iki hücre ayrı, bağımsız yazılmış kısa kodla paketten yeniden üretilir ve raporda karşılaştırılır |
| K12 | ifade | EVET | Karar etiketi yok ('iz' / 'aday' / 'tuttu' / 'anlamlı' yazılmaz); Qwen'in 'tasarım hedefi tutmuyor' çizgisi onun sözü olarak tırnakla verilir; rapor yalnız sayı |
| K13 | süreç | EVET | Saklı sınav kapalı: K1._kapi_yol 'sinav' / gt11 / colb / bk yollarını durdurur, test kaynakta sınav dosya adı ve sınav bölümü atfı olmadığını sınar; col_qwen_kesif.py, col_qwen_paket.py, R1 / R2 yanıtları ve defter dosyaları değişmedi (test); commit / ağ yok; çakışma kapısı _cakisma_kontrol_q2 |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif ölçümü |
