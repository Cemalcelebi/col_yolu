# ÖN KAYIT — COL_QWEN R1 KEŞİF: Qwen'in beş 'yazılmamış kural'ı (U1-U5) ve bölge bulucusu, yalnız eğitim paketinde

Tarih: 3 Aralık 2026. İş tanımı ve yorum kararları (Y0-Y10): ana model. Kod ve ön kayıt metni: alt ajan (Opus).

## Amaç

KEŞİF. Qwen 1. turda dosyayı açamadan, ölçmeden beş kural (U1-U5, eşikleri sabit) ve bir bölge bulucu tasarımı yazdı.
Biz bu kuralları ve bulucuyu YALNIZ Qwen'e verilen eğitim paketinde (Cemal'in kendi bölgeleri + etiketsiz arka plan) sayıyla ölçeriz.
Saklı sınav KAPALIDIR (sınav barları ve COL_QWEN_BOLME.json'un sınav bölümleri okunmaz; kodda yol kapısı; testte kaynak metin sınaması).
Karar etiketi yok ('iz', 'aday', 'tuttu' yazılmaz); yalnız sayı. Eşikler Qwen'in yazdığı gibidir ve DEĞİŞMEZ.

- Qwen yanıtı: arastirma_cikti/col_qwen/COL_QWEN_R1_YANIT.md, sha256 `bb556392ae13cff7381fbdede0a09f4cd7389e2f396f0662d116532585a851f4` (aynen; değiştirilmez).
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2`.
- Kod: arastirma_cikti/col_qwen/col_qwen_kesif.py
- Kod sha256: `d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b`
- Komut (bir kez): `python arastirma_cikti/col_qwen/col_qwen_kesif.py kos`. `kos` başında: paket sha, Qwen yanıt sha, `IZ_KARNE.ik_kontrol_kapisi(bu dosya)`,
  bu dosyanın git'te commit'li ve commit'ten sonra değişmemiş olması, bu dosyadaki kod sha'sının dosyanın sha'sına eşitliği; biri tutmazsa ölçüm başlamaz.

## Qwen'in kuralları (yanıttan aynen; eşik sözlüğü = koddaki QK_ESIK)

- U1: clv = (c-l)/(h-l); Δclv = ort(clv, son 1/3) - ort(clv, ilk 1/3); KAPI Δclv >= +0,10 VE ort(clv, son 1/3) >= 0,55.
- U2: touch = {t : l_t <= min_low_zone + 0,5 x ATR30}; gaps = ardışık touch farkları; KAPI len(touch) >= 3 VE gaps[-1] >= 8 VE gaps[-1] >= 1,5 x medyan(gaps[:-1]).
- U3: KAPI medyan(TR, son 5 geçerli bar) / medyan(TR, bölge) <= 0,70 VE (max(h, son 5) - min(l, son 5)) <= 0,50 x zone_height.
- U4: KAPI sum(v | c>o) / sum(v | c<o) >= 1,20 (bölge içi) VE sum(v, bölge) / sum(v, önceki 30 bar) <= 1,00.
- U5: gapdown = {t bölgede : o_t < c_{t-1}}; KAPI |gapdown| >= 3 VE pay(c_t >= o_t | gapdown) >= 0,60.
- BULUCU: ön >= 120 geçerli bar; n ∈ [20,24,28,32,40,48,64,80,96,128]; Z = [T-n+1..T]; sırayla: pos120 <= 0,35; max(h, önceki 120) >= 2,0 x max(h, Z);
  (max h - min l)(Z) <= 6 x ATR30; medyan(TR, Z) / medyan(TR, önceki 60) <= 0,70; argmin(l, Z) <= 0,5 x n; min(l, ikinci yarı) >= 0,95 x min(l, ilk yarı);
  min(l, son 10) > 1,001 x min(l, Z); W6 yuvarlaklaşma (a > 0 ve 2a + b > 0); score = U1+..+U5; aday score >= 3; seçim en yüksek score, eşitlikte en uzun n.

## Yorum kararları (ana model; aynen; kodda bunlar uygulanır)

Y0 Veri: yalnız paket (sha yukarıda; kod sha'yı doğrular, tutmazsa durur).
Y1 Geçerli bar: ok == 1. TR_t = max(h-l, |h-c_{t-1}|, |l-c_{t-1}|), önceki geçerli barın kapanışıyla; pencerenin ilk barında h-l. Bütün istatistikler yalnız geçerli barlardan; U2'deki aralıklar bar numarası farkıdır.
Y2 Kapı sınamasında bölge: LIBRARY'de [region_start, region_end]. ATR30 = bölge başından önceki 30 bar içindeki geçerli barların TR ortalaması (geçerli bar < 10 ise ATR30 tanımsız; ATR isteyen kapı 'TANIMSIZ' = geçmedi sayılır ve ayrıca sayılır).
Y3 U1: bölgenin geçerli barları m; m < 6 ise TANIMSIZ. İlk 1/3 = ilk floor(m/3) bar, son 1/3 = son floor(m/3) bar. Kapı yazıldığı gibi.
Y4 U2: harfiyen. touch = bölgenin geçerli barlarından l_t <= min_low_zone + 0,5 x ATR30 olanlar; gaps = ardışık touch bar numaralarının farkları (yan yana barlar 1 verir); kapı yazıldığı gibi (len(touch) >= 3 şartı gaps[:-1]'in boş olmamasını sağlar).
Y5 U3: bölgenin son 5 geçerli barı (m < 8 ise TANIMSIZ); zone_height = bölge geçerli barlarında max(h) - min(l).
Y6 U4: HARFİYEN TOPLAM: bölge içi sum(v | c>o) / sum(v | c<o) >= 1,20 (payda 0 ve pay > 0 ise geçer; ikisi de 0 ise TANIMSIZ) VE sum(v, bölge) / sum(v, bölgeden önceki 30 bar) <= 1,00. BİLGİ VARYANTI U4m (ayrı satır, karar değil): ikinci şartta toplam yerine bar başına ortalama. (Gerekçe: Qwen 'sum' yazdı; bölge 30 bardan uzunsa toplam şartı mekanik olarak zor geçer; yazarın niyeti belirsiz.)
Y7 U5: gapdown = bölgedeki geçerli t, önceki geçerli barla o_t < c_{t-1} (önceki bar bölgenin hemen öncesi olabilir); kapı yazıldığı gibi.
Y8 BÖLGE BULUCU harfiyen, T = pencerenin son barı. 'ÖN': T'ye kadar geçerli bar >= 120, değilse KISA (ayrı sayılır). Aday n için bölge başından önce en az 30 bar olmalı. 'min(low,120)' ve 'max(high,120)' = T-119..T; 'önceki 120' ve 'önceki 60' = bölge başından önceki 120 / 60 bar (mevcut bar daha azsa mevcut kadar; 20'den azsa o n atlanır). ATR30: Y2 (d = bölge başı). 'ilk yarı' = ilk ceil(n/2) bar, 'ikinci yarı' = kalan. argmin(low,Z) bölge içi 0 tabanlı sıra (eşitlikte ilk). 'son 10' = bölgenin son 10 barı. Yuvarlaklaşma: OKU W6 (y = low / low_min - 1, x 0..1 ölçekli; >= 8 geçerli bar; a > 0 ve 2a + b > 0). score = Z üzerinde U1..U5 geçen sayısı (U4 HARFİYEN hali); aday = score >= 3; seçim: en yüksek score, eşitlikte en uzun n.
Y9 ÖLÇÜLER (hepsi BİLGİ; karar etiketi yok):
 A) Cemal'in kendi bölgelerinde kapılar: U1..U5 (ve U4m) için geçen / TANIMSIZ sayısı: LIB_YES 37 (ayrıca reader2 B 23, R 4, S 7, X 3) ve LIB_NO 7; score dağılımı (0..5) ve score >= 3 sayısı.
 B) ARKA PLAN sözde-bölgeleri: her BACKGROUND penceresinde sözde-bölge = son n bar; n, LIB_YES bölge uzunlukları listesinin tohum 20261203 ile karıştırılmış halinin sırayla döndürülmesiyle atanır (pencerede bölge öncesi en az 30 bar kalmıyorsa sıradaki uzunluk). Her U için geçme payı (TR aynı dönem / eski ABD / eski TR ayrı ve birlikte), score >= 3 payı. LIB_YES'e karşı BACKGROUND iki yanlı Fisher p (beş kapı; Bonferroni notu).
 C) AYNI HİSSENİN ÖNCESİ: her LIB_YES penceresinde aynı uzunlukta sözde-bölge, bitişi Cemal'in bölge başından 60 bar önce (bölge öncesi en az 30 bar daha yoksa o pencere atlanır; kaç pencere girdiğini yaz): her U için geçme sayısı.
 D) BULUCUNUN YAPI KAPILARI Cemal'in KENDİ bölgesinde (Z = onun bölgesi): pos120 <= 0,35; önceki 120 bar en yükseği >= 2,0 x bölge en yükseği; yükseklik <= 6 ATR30; medyan TR oranı <= 0,70; en derin dip ilk yarıda; ikinci yarı dibi >= 0,95 x ilk yarı dibi; son 10 barda yeni dip yok; yuvarlaklaşma: her biri için LIB_YES (ve B / R / S / X) ile LIB_NO'da geçen sayısı; hepsini birlikte geçen sayısı; ve her kapının ham değerinin LIB_YES medyanı / çeyrekleri (eşiğin dağılımın neresinde kaldığını göstermek için).
 E) BULUCU (T = pencere sonu): LIBRARY'de ateşleyen sayısı (LIB_YES, reader2 kırılımı, LIB_NO); ateşleyenlerde IoU, başlangıç hatası (bar), recall@IoU >= 0,5; ateşlemeyenlerde 'hangi adımda düştü' hunisi (her adım için: o adıma kadar en az bir n'nin geçtiği pencere sayısı). BACKGROUND'da pencere sonunda ateşleme payı (400; gruplara göre) ve bilgi olarak 'son 20 barın herhangi birinde T alınırsa' ateşleme payı. Qwen'in koyduğu ölçüt: BACKGROUND'da %2-5 ateşleme noktasında LIB_YES yakalama; biz eşik OYNATMAYIZ, yalnız bu sabit tasarımın nerede durduğunu yazarız.
 F) same_stock_group: A ve E'de aynı hissenin birden çok penceresi varsa hisse başına tekilleştirilmiş sayım da ver (grup içinde herhangi biri geçerse 1).
Y10 Örneklem: LIB_YES 37, LIB_NO 7: her tabloda 'örneklem küçük' notu; LIB_NO için yalnız sayı, oran yorumu yok.

## Uygulama ayrıntıları (Y maddelerinin kodda nasıl okunduğu; alt ajan; ana model itiraz ederse değişir)

- 'Önceki 120 / 60 bar içinde 20'den az' sayımı GEÇERLİ bar sayısıyla yapılır (istatistikler yalnız geçerli barlardan: Y1). Bu ve 'bölge başı >= 30' şartı huninin 'sinir' adımıdır.
- Yapı kapılarında ham değer tanımsızsa (ör. önceki 120'de < 20 geçerli bar, ATR30 yok, < 8 geçerli bar W6) kapı TANIMSIZ = geçmedi; D tablosunda ayrıca sayılır.
- W6: x = (bar - bölge başı) / (n - 1) (bar numarası üzerinden 0..1), y = l / min(l, Z) - 1, yalnız geçerli barlar; numpy polyfit derece 2.
- U4'te bölge ya da önceki 30 barda sonlu olmayan v varsa ya da önceki 30 barda geçerli bar / hacim yoksa TANIMSIZ.
- B'de uzunluk ataması: karışık liste döngüsel bir işaretçiyle okunur; sığmayan uzunluk da işaretçiyi ilerletir (sıradaki uzunluk denenir).
- E 'son 20 bar': T = N-20..N-1 için bulucu ayrı ayrı (her biri yalnız 0..T barlarını görür); herhangi biri ateşlerse 1.
- E 'huni': adımlar sinir, pos120, onceki_tepe, yukseklik, tr_oran, dip_erken, ikinci_yari, son10, yuvarlak, skor3; bir n bir adımı ancak önceki bütün adımları geçmişse geçer.
- E 'başlangıç hatası' = bulucunun başı - Cemal'in bölge başı (bar; eksi = önce başlıyor).
- Fisher: LIB_YES (37) ile arka planın sözde-bölgesi uzunluk atanmış bütün pencereleri; TANIMSIZ = geçmedi; Bonferroni = p x 5 (U4m ve skor3 bilgi).

## Çıktılar

- arastirma_cikti/col_qwen/COL_QWEN_R1_KESIF_SONUC.json (A-F tabloları, meta: sha'lar, commit, koşu zamanı)
- arastirma_cikti/col_qwen/COL_QWEN_R1_KESIF_RAPOR.md (tablolar A-F; kısa)
- arastirma_cikti/col_qwen/COL_QWEN_R1_KESIF_SATIR.csv (pencere başına kapı değerleri ve ham oranlar; LIBRARY'de lib_key, arka planda win_id; FİYAT YOK)
- Öz denetim (koşudan sonra): A tablosundan iki hücre ayrı, bağımsız yazılmış kısa kodla yeniden üretilir; SATIR.csv'den en az 3 satır ham barlardan elle doğrulanır.

## Öz sınama (ölçümden önce; paket verisine dokunmadan)

`python arastirma_cikti/col_qwen/col_qwen_kesif.py ozsinama`: 41 iddia GEÇTİ (her kapı için en az bir GEÇEN ve bir GEÇMEYEN yapay örnek; U1 / U2 / U3 TANIMSIZ halleri;
U4 harfiyen geçmez / U4m geçer örneği; bulucu yapay çölde ateşler (IoU 0,94; seçim kuralı düşüşün son 6 barını da aldı), hâlâ düşen şeritte ve rastgele yürüyüşte ateşlemez
(50 tohumda 0; hepsi 'önceki 120 en yükseği >= 2 x bölge en yükseği' adımında düşer); T sonrasına bar eklenince / T sonrası değiştirilince karar aynı; kaynakta sınav dosyası adı yok).
`python test_col_qwen.py kesif`: 6 / 6 GEÇTİ.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma grupları: arka plan 400 sözde-bölge (uzunluklar LIB_YES uzunluklarından, tohum 20261203; uzunluğa bağlı U4 toplam şartı aynı koşulda) ve aynı hissenin 60 bar öncesi (C); TR aynı dönem / eski ABD / eski TR ayrı; U4 toplamın uzunluk yanlılığı U4m bilgi satırıyla gösterilir |
| K2 | geleceğe bakma | EVET | bulucu() girişte kes(P, T) ile yalnız 0..T barlarını alır ve TR'yi o dilimden yeniden hesaplar; ozsinama 'geleceğe bakma' iki iddia (T sonrası ekleme / değiştirme kararı değiştirmez); kapılar yalnız bölge ve öncesini okur |
| K3 | geçerli bar | EVET | ok == 1 olmayan bar hiçbir istatistiğe girmez (_gec); TR önceki GEÇERLİ kapanışla (dizi()); ozsinama 'TR geçersiz barı atlar' |
| K4 | tekilleştirme | EVET | A ve E'de same_stock_group ile hisse başına tekil sayım (_tekil, E['LIB_YES_hisse_tekil']); her pencere bir kez sayılır (bulucu pencere başına tek seçim) |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız bölge içi yapı kapıları ve bulucu ateşlemesi |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli (son kapanış = 100), v pencere medyanına bölünmüş; bütün ölçüler pencere içi oran (clv, TR oranı, ATR katı, hacim oranı); fiyat düzeyi kullanılmaz |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; ölçülen yalnız grafik içi yapı sıklığı; arka plan bileşimi paket üreticisinin (col_qwen_paket.py) seçimi, raporda grup grup ayrı yazılır |
| K8 | örneklem ve dönem | EVET | LIB_YES 37, LIB_NO 7: her tabloda 'örneklem küçük' notu, LIB_NO yalnız sayı; reader2 R 4 / X 3 hücreleri küçük; 5 kapı için Fisher + Bonferroni (p x 5); arka plan dönem grupları ayrı |
| K9 | ön kayıt | EVET | Bu dosya: Y0-Y10 aynen, eşik sözlüğü (QK_ESIK), kod sha256 ve paket sha; kos ön kaydın git'te commit'li ve değişmemiş olmasını ve kod sha eşitliğini denetler (on_kapi); commit zamanı < koşu zamanı SONUC.json meta'da |
| K10 | ayrıştırma | EVET | Paket OKU'daki okuma koduyla açılır (zipfile + lzma, WINDOWS sayfası); şema sütunları ve bar sırası kodda denetlenir; koşudan sonra SATIR.csv'den >= 3 satır ham barlardan elle doğrulanır |
| K11 | yeniden üretim | EVET | Koşudan sonra A tablosundan iki hücre ayrı, bağımsız yazılmış kısa kodla yeniden üretilir ve raporda karşılaştırılır |
| K12 | ifade | EVET | Karar etiketi yok ('iz' / 'aday' / 'tuttu' / 'anlamlı' yazılmaz); rapor 'yalnız sayı' başlığı taşır; yorum ana modelindir |
| K13 | süreç | EVET | Saklı sınav kapalı: _kapi_yol 'sinav' / gt11 / colb / bk yollarını durdurur, test kaynakta sınav dosya adı ve sınav bölümü atfı olmadığını sınar; defter dosyalarına, Qwen yanıtına, col_qwen_paket.py'ye dokunulmadı (test); commit / ağ yok; çakışma kapısı _cakisma_kontrol_qk |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif ölçümü |
