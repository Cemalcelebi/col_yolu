# ÖN KAYIT — COL_QWEN R7 KEŞİF-7: 7. tur sorularının (A haftalık ölçek, B dört söz blok ölçeğinde, C overlap'ın temiz hali) kendi ölçümümüz

Yazım zamanı (UTC): 2026-12-05T17:27:00Z (ölçüm kodu yazılmadan ve koşmadan ÖNCE; bu dosya ölçümden sonra DEĞİŞTİRİLMEZ; sonradan gereken her okuma raporda 'ÖN KAYIT DIŞI / PLAN DIŞI' diye ayrı yazılır).
Yazan: alt ajan (Opus). İş tanımı: ana model.

- İş tanımı: arastirma_cikti/col_qwen/COL_QWEN_R7_IS_TANIMI.md, sha256 `ebd7bfaba091d806d453e87c9690352338a073201a74730055083eecfd20bd9f`
- Görev (formüller §3-§5): arastirma_cikti/col_qwen/COL_QWEN_R7_GOREV.md, sha256 `b2c4eb81580495c9a5fab4bb24c2e88e64ded07426cd5a1e0d38b48e95bccf9e`
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2` (COL_QWEN_PAKET.json ile aynı; ön kayıttan önce doğrulandı; kos yeniden denetler).
- Anahtar: /root/.kasa/ham/col_qwen/paket_anahtar.pkl (sha256 `6c44b0f1b66ecb9c381d4703a82a150d8e7dd40cfa32a9e4276ba6d708a4c450`), YALNIZ bellekte: win_id -> lib_key ilk harfi (K = kitaplık 12; E = göz seti 25; N = LIB_NO 7). Hiçbir çıktıya lib_key, hisse adı ya da tarih yazılmaz; yalnız K / G / N kaynak harfi (iş tanımı §3-E bunu ister).
- KEŞİF-6 kodu: col_qwen_kesif6.py sha256 `eb178be21c45929cdbb0dca0d2fce5214aa8d923ac54335cccbf6502c997f565`; yalnız içe aktarılır (pencere / overlap / step_eff / h_atr / small_ref60 / sozde_O1 / paket_yukle), DEĞİŞTİRİLMEZ; kos başında sha denetlenir.
- Kod: arastirma_cikti/col_qwen/col_qwen_kesif7.py (bu dosyadan SONRA yazılır). git commit yok (iş tanımı); mühür = bu dosyanın sha256'sı + yazım zamanı + mtime; kod kos başında bu dosyanın sha'sını sabitle denetler ve `IZ_KARNE.ik_kontrol_kapisi(bu dosya)` çağırır.

## Okuma kuralı

BETİMLEME. Hüküm yok ('kural / iz / tuttu / geçti' yazılmaz); eşik arama yok; bütün eşikler R7 §3 ve KEŞİF-6'dan sabit. Belirsiz noktada en çok iki okuma; ANA okuma (O1) tablolarda, ikinci okuma (O2) yanında bilgi. Sonuç görülüp yeni okuma aranmaz.

## Sabit tanımlar (iş tanımı §2 ana model okumaları + aşağıdaki alt ajan okumaları)

- GEÇERLİ BAR: ok == 1. Bütün ölçüler geçerli barlar üzerinden; geçersiz bar atlanır (blok sayımına girmez).
- Bölge uzunluğu (tabloda): region_end - region_start + 1 (bar); n = bölgedeki GEÇERLİ bar sayısı (eşleme ve B / C ölçülerinde n kullanılır).
- BLOK: T'den (dahil) geriye 5 geçerli barlık; blok 1 en yeni (T'yi içerir). Yalnız TAM (5 geçerli bar) bloklar kullanılır; geriye kalan artık bar (en eskide) atılır. B_O = bloğun ilk barının açılışı, B_H = max h, B_L = min l, B_C = son barın kapanışı. boy_k = (B_H - B_L) / B_C.
- NORMAL = median(boy_k, k = 5..30) mevcut tam bloklardan; k = 5..30 aralığında 20'den az tam blok varsa (yani T'de biten 24 tam blok yoksa) NA. Bloklar 1..4 tam değilse de NA.
- p_k = boy_k / NORMAL (k = 1..4); K4_SAY = say(p_k <= 0,75); K4_MED = median(p_k); K4_MAX = max(p_k); KUTU4 = (max B_H(1..4) - min B_L(1..4)) / B_C(blok 1) / NORMAL. BOLGE = (K4_SAY >= 3) ve (K4_MAX <= 1,50) ve (KUTU4 <= 1,50). NA = 'ölçülemedi', EVET / HAYIR sayımına girmez, ayrı sayılır.
- ARKA PLAN sözde bölgesi: KEŞİF-6 Y5-O1 (= col_qwen_kesif6.sozde_O1 = col_qwen_kesif2.sozde_uzunluk; KEŞİF-6'da Qwen'in dedektör sayısını 17 / 400 birebir veren okuma): bölge = [n_bars - L, n_bars - 1]. T_bg = sözde bölgenin son GEÇERLİ barı. Sözde bölgesi olmayan pencere (KEŞİF-6'da 0) atlanır ve sayılır.
- LIB_YES / LIB_NO için T = bölgenin son geçerli barı.
- G1 = h_atr <= 4,0; G2 = small_ref60 (KEŞİF-6 O1) >= 0,40 (KEŞİF-6 fonksiyonları, bölge / sözde bölge üzerinde; TANIMSIZ = geçmedi). 'G1 ve G2'yi geçen' = ikisini birden geçen.
- overlap, step_eff (bar ölçeği): KEŞİF-6 O1 (c_prev = penceredeki önceki geçerli barın kapanışı; < 6 geçerli bar TANIMSIZ).
- UZUNLUK EŞLEME (iş tanımı §2): LIB_YES bölgesinin geçerli bar sayısı n ise karşılığı, her arka plan penceresinde T_bg'de biten n geçerli barlık dilimdir (pencerede T_bg'ye kadar n geçerli bar yoksa o pencere o bölge için atlanır). Eşlemeli AUC = LIB_YES bölgeleri üzerinden ortalama a_i; a_i = eşlenmiş arka plan değerlerinden LIB_YES değerinden küçük olanların payı (eşitlik 0,5; NA değerler düşer). Eşlemeli arka plan ortancası: O1 = bütün eşlenmiş arka plan değerlerinin havuz ortancası; O2 = her LIB_YES için eşlenmiş ortancaların ortancası (bilgi). Ham AUC = LIB_YES (kendi bölgesi) vs arka plan (sözde bölgesi), Mann-Whitney U / (n1 n2), yanında yazılır.
- GÜNLÜK ORAN: T'de biten son 20 geçerli barın (h - l) / c ortancası / ondan önceki 120 geçerli barın (en az 100 mevcut; azsa NA) aynı ortancası. GÜNLÜK KÜÇÜK = <= 0,75.

## Ölçülecekler ve okumalar

- A1: T = bölge sonu (LIB_YES, LIB_NO, BACKGROUND T_bg): BOLGE EVET / HAYIR / NA sayısı; üç şartın her biri tek başına geçen (ölçülebilenler içinde).
- A2 (bölge içinde her blok sonunda): T_j = T'den j x 5 geçerli bar geri (j = 0, 1, 2, ...). 'Bölge içinde blok' = 5 geçerli barının hepsi bölge içinde. T_j şu sürece denenir: T_j'de biten blok 1..4'ün en az üçü bölge içinde (eşdeğeri: bölge başından T_j'ye kadar >= 15 geçerli bar). O1 (ANA): bu şartı sağlamayan T denenmez; n < 15 olan bölgede deneme yok (A2 'uygulanamaz' sayılır). O2 (bilgi): j = 0 her bölgede denenir (sonra aynı şart). En az bir T'de EVET olan bölge sayısı (paydada en az bir ölçülebilir T'si olan bölgeler). ARKA PLAN: her LIB_YES i için m_i (i'nin O1 deneme sayısı; m_i = 0 ise atlanır) kadar T: T_bg, T_bg - 5, ... (geçerli bar); her arka plan penceresinde 'en az bir EVET' (paydada ilk T'si ölçülebilen pencereler); i başına pay ve LIB_YES dağılımıyla ağırlıklı (i'ler üzerinden ortalama) beklenen pay. LIB_NO için de aynı m dağılımı yazılır (bilgi). İlk EVET'in yeri: zamanca en erken EVET olan T_j için (bölge başından T_j'ye kadar geçerli bar sayısı) ve bunun n'ye oranı; ortancalar.
- A3: K4_MED, K4_MAX, KUTU4: LIB_YES ve BACKGROUND (T_bg) ortancaları ve AUC (4 blok sabit; eşleme gerekmez); LIB_NO ortancaları bilgi.
- A4: LIB_YES ve BACKGROUND için 2 x 2 (G1 ve G2 birlikte geçen / geçmeyen x BOLGE EVET / HAYIR) + BOLGE NA satırı; 'günlükte G1+G2 geçen ama haftalıkta BOLGE HAYIR' LIB_YES pencere kimlikleri.
- A5: GÜNLÜK ORAN iki noktada: (i) T = bölge sonu, (ii) T = bölge başından 20. geçerli bar (bölgede < 20 geçerli bar varsa bölge sonu). Arka planda bölge başı = sözde bölgenin başı (n_bars - L). LIB_YES / LIB_NO / BACKGROUND ortancası ve GÜNLÜK KÜÇÜK payı (NA ayrı); GÜNLÜK KÜÇÜK x BOLGE 2 x 2 (T = bölge sonu) LIB_YES ve BACKGROUND.
- B (bölgenin tamamen içinde kalan bloklar: bölge son geçerli barından geriye nb = floor(n / 5) tam blok; nb < 3 ise NA; B4 dahil hepsine aynı NA kuralı):
  - B1 = Σ alt fitil / Σ üst fitil (alt = min(B_O, B_C) - B_L; üst = B_H - max(B_O, B_C)); Σ üst = 0 ise NA.
  - B2 = median(|B_C - B_O| / (B_H - B_L)) (B_H = B_L bloğu düşer).
  - B3 overlap_blok = Σ TR_k / (max B_H - min B_L); TR_k = max(B_H, c_prev) - min(B_L, c_prev), c_prev = bloktan önceki son geçerli barın kapanışı (= önceki 5'li bloğun kapanışı; bölge dışında olabilir; KEŞİF-6 Y1-O1'in blok karşılığı); pencerede önceki bar yoksa TR = B_H - B_L. step_eff_blok = median(|B_C - c_prev| / TR_k) (c_prev olmayan blok atlanır).
  - B4 = (ikinci yarının en düşük l'si) / (ilk yarının en düşük l'si), günlük geçerli barlarla; ilk yarı = ilk floor(n/2) geçerli bar, ikinci yarı = son floor(n/2) geçerli bar (n tekse ortadaki bar dışarıda).
  - Her biri: LIB_YES ortanca, uzunluk eşlemeli BACKGROUND ortanca (O1 havuz; O2 bilgi), eşlemeli AUC, ham AUC (bilgi), n.
- C1: overlap / n ve overlap / karekök(n) (bar ölçeği overlap, n = geçerli bar): arka planda (sözde bölge) uzunlukla Spearman sıra korelasyonu (ham overlap dahil üçü); ham AUC ve eşlemeli AUC.
- C2: G1 ve G2'yi birlikte geçenler içinde overlap: O1 (ANA) ham = LIB_YES geçenler vs arka plan sözde bölgede geçenler (ortancalar, AUC, n); O2 (eşlemeli) = her LIB_YES geçen için yalnız G1 + G2'yi kendi eşlenmiş diliminde geçen arka plan dilimleri (eşlemeli AUC, havuz ortanca, n).
- D: A1, A2, A5, B1 LIB_YES içinde kitaplık 12 (K) ve göz seti 25 (E) ayrı.
- E: Kitaplık tablosu (44 satır: win_id, label, bölge uzunluğu, n geçerli, overlap, step_eff, h_atr (G1 değeri), small_ref60 (G2 değeri), K4_SAY, K4_MED, K4_MAX, KUTU4, BOLGE, B1, B2, B4, GUNLUK_ORAN (bölge sonu), kaynak K / G / N). Arka plan tablosu: aynı ölçülerin sözde bölgede %5, %25, %50, %75, %95 değerleri; tümü + uzunluk üç dilimi (sözde bölge uzunluğunun 1/3, 2/3 nicelikleri; KEŞİF-6 E3 ile aynı dilimleme: (0, q1], (q1, q2], (q2, ∞)).
- AUC yönü: LIB_YES > arka plan olasılığı (0,5 = ayırmıyor). p değeri hesaplanmaz (betimleme).

## Öz sınama (`python col_qwen_kesif7.py test`; yalnız yapay veri)

- Blok kurma: geçersiz barlar atlanarak 5'li bloklar T'den geriye; B_O / B_H / B_L / B_C elle.
- NA koşulu: T'de biten 23 tam blok -> NORMAL NA; 24 -> ölçülür.
- BÖLGE üç şartı: elle kurulmuş seride K4_SAY, K4_MAX, KUTU4 elle hesaplanan değerleri verir; her şartı tek tek bozan üç seri HAYIR.
- Geçersiz bar atlama: ok = 0 bar blokta sayılmaz; GÜNLÜK ORAN elle; B1 / B2 / B4 elle; eşlemeli AUC elle.
- Yol kapısı 'sinav' içeren yolu reddeder.

## Öz denetim (iş tanımı §4)

A1 LIB_YES BOLGE sayımı ve B2 LIB_YES ortancası ikinci, bağımsız yazılmış kısa kodla (saf Python döngüsü, KEŞİF-6 fonksiyonları kullanılmadan) yeniden üretilir; dosya sağlaması (104.165 / 444 / 44 + 400 / 37 / 7); rapor ve json'da hisse adı / tarih kalıbı taraması; `git status --short`.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma grubu arka plan 400 (KEŞİF-6 tek küme Y5-O1); her LIB_YES uzunluk eşlemeli dilimle (aynı geçerli bar sayısı, T_bg'de biten); tarayıcı benzeri A2'de arka planda aynı sayıda T (m_i dağılımı eşlenir); ham karşılaştırma yalnız bilgi |
| K2 | geleceğe bakma | EVET | Bütün ölçüler T ve öncesindeki barlardan (bloklar T'den geriye; GÜNLÜK ORAN T'de biten 20 + önceki 120); paket pencereleri bölge sonunda biter, sonrası yok; A2'de T_j'den sonraki bar kullanılmaz |
| K3 | geçerli bar | EVET | ok == 1 olmayan bar blok / ölçü dışında; yalnız tam 5 geçerli barlık blok; NORMAL için >= 20 blok, GÜNLÜK ORAN için >= 100 önceki bar; aksi NA ayrı sayılır |
| K4 | tekilleştirme | EVET | Pencere başına tek değer (A2'de pencere başına 'en az bir EVET'); ortanca + n yazılır; aynı hisse kümelenmesi KEŞİF-6 E2'de ölçüldü, burada n ile birlikte yazılır |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız bölge içi ve öncesi biçim ölçüleri |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli; bütün ölçüler oran (boy / NORMAL, fitil oranı, overlap, dip oranı); ölçekten bağımsız |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; arka plan bileşimi paket üreticisinin seçimi (KEŞİF-6 ile aynı) |
| K8 | örneklem ve dönem | EVET | LIB_YES 37, LIB_NO 7, kitaplık 12 / göz 25 küçük örneklem; her sayı n ile; hüküm yok, 'bulgu' denmez |
| K9 | ön kayıt | EVET | Bu dosya: tanımlar, okumalar O1 / O2, iş tanımı / görev / paket / anahtar / KEŞİF-6 sha'ları, UTC yazım zamanı; kod bu dosyanın sha'sını sabitte tutar; koşu zamanı > yazım zamanı denetlenir; commit yasak olduğundan mühür = sha + zaman |
| K10 | ayrıştırma | EVET | Paket şeması (win_id, bar, o, h, l, c, v, in_region, ok), bar ardışıklığı, in_region tutarlılığı KEŞİF-6 paket_yukle ile; koşudan sonra >= 3 pencerede blok ölçüleri saf döngüyle yeniden hesaplanır |
| K11 | yeniden üretim | EVET | A1 LIB_YES BOLGE sayımı ve B2 LIB_YES ortancası bağımsız saf döngü koduyla yeniden üretilir (öz denetim), eşitlik json'a yazılır |
| K12 | ifade | EVET | Yalnız sayı + n; 'kural / iz / tuttu / geçti / anlamlı' yazılmaz; sayı ile yorum ayrı; plan dışı ölçüm 'PLAN DIŞI' başlığında |
| K13 | süreç | EVET | Yol kapısı ('sinav', 'bolme' içeren yol reddedilir; BOLME açılmaz); /root/.kasa altında yalnız iki dosya; dokunulmaz dosyalar git status ile denetlenir; commit / ağ / dış model yok; çakışma kapısı _cakisma_kontrol_q7; çıktıda tarih kalıbı taraması; kod değiştiyse çalışma zamanını yeniden başlat (docstring) |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; betimleyici keşif |
