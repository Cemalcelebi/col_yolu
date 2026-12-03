# BK QWEN 2. TUR KURALLARI — ÖN KAYIT (3 Aralık 2026)

Modül: `arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py` (2. tur bölümü `8) 2. TUR`; komutlar `sagla2`, `olc3`). Test: `test_bk_qwen.py` (bölüm 13).
Çıktılar (AŞAMA 2): `BK_QWEN2_KALIBRASYON.json` (önce), `BK_QWEN2_SONUC.json`, `BK_QWEN2_RAPOR.md`; satır verisi repo dışı `/root/.kasa/ham/bk/qwen/satir2.pkl`.
Tanım sağlaması çıktısı (yalnız K1 sayıları): `BK_QWEN2_SAGLAMA.json`.
`olc3` bu dosya git'e işlenmemişse ya da commit'ten sonra değişmişse DURUR (bkqk_onkayit_kapisi + IZ_KARNE.ik_kontrol_kapisi). Bu dosya commit'ten sonra değiştirilmez.
Bu ön kayıt yazılırken K2 (2023-24) olaylarının hiçbir özelliği ve sonucu hesaplanmadı / okunmadı.

## A. KARARLAR (ana modelin; AYNEN)

Qwen'in yanıtı (aynen; eşikler değişmez):
Evren: kind == 'wind' VE daily_vol_60d_pct < 7.0 -> n = 2.532 (144 W / 187 L). (Dosya zaten >= 3 olanları içeriyor.)
R1: clv60 = mean((c[t]-l[t]) / max(h[t]-l[t], 1e-12) for t in bars[-60:])  # h==l -> 0 ; R1 = clv60 >= 0.55. Kaplama %14,9 (378 / 2532). DEV (sinyal yılı <= 2020): 18 W / 7 L, NET +4,85 [-0,31; +9,78]; CHK (2021-22): 4 W / 7 L, NET +8,26 [+3,27; +12,90].
R2: hhi60 = sum((dv[t]/sum(dv[-60:]))**2 for t in bars[-60:])  # dv NaN/0 -> 0 ; R2 = (clv60 >= 0.55) and (hhi60 <= 0.03). Kaplama %11,9 (301). DEV 13 W / 4 L, NET +4,47; CHK 3 W / 7 L, NET +5,87 [+0,11; +10,54].
R3: on120 = sum(log(o[t]/c[t-1]) for t in bars[-120:]); in120 = sum(log(c[t]/o[t]) for t in bars[-120:]); R3 = on120/(abs(on120)+abs(in120)) >= 0.60. Kaplama %22,1 (559). DEV 39 W / 10 L, NET +2,50; CHK 8 W / 19 L, NET +3,99 [-1,98; +11,24].
Qwen'in notları: >= %7 bandında clv60 >= 0.55 için eğitimde NET -15,95 ('ters döner'); R2, R1'in alt kümesi; yaklaşık 165 konfigürasyon denendi; kontrol penceresi yoktu.

1. Soru: Qwen'in 2016-22 oynak rüzgâr olaylarından geliştirdiği üç kural, görmediği 2023-24 olaylarında büyük kazanan / büyük kayıp dengesini (NET) aynı ayın kural dışı olaylarına göre iyileştiriyor mu?
2. Kurallar ve evren şartı U yukarıdaki gibi, eşikler aynen. U = rüzgâr olayı, ham sg60 >= 0,03 VE paket tanımıyla daily_vol_60d_pct < 7.0 (paket üretecinin aynı fonksiyonu ve yuvarlaması).
3. Özellikler K1 ve K2 için AYNI koddan ve paket üretecinin AYNI pencere fonksiyonundan (aynı ölçek ve yuvarlama: fiyat sinyal günü kapanışı = 100, 5 anlamlı basamak; dv bin USD tam sayı; en çok 250 bar; yalnız bar <= 0) hesaplanır. Pencereler dosyaya yazılmaz.
4. TANIM SAĞLAMASI (K2 görülmeden): Qwen'in eğitim sayıları bizim kodla, Qwen'e giden dosyadan (BK_QWEN_R2_TEK.xlsx) yeniden üretilir: evren 2.532 (144 / 187); R1 378 (DEV 18 / 7; CHK 4 / 7); R2 301 (DEV 13 / 4; CHK 3 / 7); R3 559 (DEV 39 / 10; CHK 8 / 19). Qwen'in açık bırakmadığı ayrıntılar sayılar tutana kadar şu belgeli varyantlardan seçilir ve seçim ön kayda yazılır: pencerede eksik bar (olay 120 + 1 bardan kısa ise: False / mevcut barlarla), payda 0 (False), dv NaN -> 0, bars[-60:] = bar -59..0, bars[-120:] = bar -119..0 (c[t-1] için bar -120 gerekir; yoksa o terim atlanır ya da olay False). Sayılar birebir tutmalı. Tutmazsa en yakın varyant K1 sayılarıyla seçilir; kalan fark kural başına olay sayısının %1'inden küçükse 'küçük fark' notuyla sürülür, büyükse o kural TANIM BELİRSİZ kalır ve ölçülmez. Aynı özellikler ham keşif dizilerinden üretilen pencereyle (dosyadan değil, üreteç fonksiyonundan) K1 için de hesaplanır; iki yol aynı bayrakları vermelidir (uyuşmayan olay sayısı raporlanır).
5. Sınav verisi: keşif K2 (giriş 2023-01-01 .. 2024-12-31) rüzgâr olayları, U şartı; KÖR-48'in K2 olayları hariç (Qwen 1. turda gördü). Mühürlü 200'lük setin K2 olayları DAHİL (1. tur ölçümüyle aynı; toplu ölçüm tek tek sonuç açmaz; hariç tutmak uç olayları eksiltir); bilgi satırı: onlar da hariç. Sonuç değişkenleri keşif tablosundan: BK (r60 >= +0,50), BKy (r60 <= -1/3), fark (eşli getiri farkı). 2025-26 açılmaz.
6. Cetvel (BK_QWEN_ON_KAYIT EK-1 yöntem 2, aynen; aynı fonksiyonlar): kural içi / dışı aynı giriş ayı içinde; ay ağırlığı n1*n0/(n1+n0); NET = [P(BK) - P(BKy)] iç eksi dış; KAT_BK ve KAT_BKy Mantel-Haenszel; eşli getiri farkının ay katmanlı farkı; ay kümeli bootstrap 5.000, tohum 20261205.
7. Karar (kural başına; 3 kural, Bonferroni): ADAY = NET'in tek yanlı 0,05 / 3 düzeyindeki alt ucu (bootstrap %1,667 yüzdeliği) > 0 VE n >= 30 olan yıl hücrelerinden (2023, 2024) hiçbiri anlamlı ters değil (hücrenin %95 üst ucu < 0 olmayacak). TUTMADI = birleşik NET'in %95 üst ucu < +3 puan (anlamlı etki; 1. turla aynı). Aksi ÖLÇÜLEMEDİ. K1 eğitim verisidir, karara girmez. Geçen kural ADAY'dır (iz değil): ileri test + başka pazar + kasa kuralı. R2, R1'in alt kümesi: ikisi birlikte geçerse tek mekanizma sayılır.
8. PLASEBO ve KALİBRASYON gerçek sonuç okunmadan ÖNCE (ayrı json; AŞAMA 2'nin ilk adımı): kural bayrakları ay içinde karıştırılır (ay başına kural içi sayısı korunur); 'ADAY' payı <= %10 ve ortalama NET yanlılığı mutlak <= 0,5 puan olmalı, değilse sonuç ÖLÇÜLEMEDİ (CETVEL KUSURLU). Sahte üstünlük gömme (+3 ve +5 NET puanı; K2 evreninin gerçek ay yapısı ve her kuralın gerçek kapsamasıyla) ile yakalama oranı. Tekrar sayıları 1. tur KALIBRASYON2 düzeniyle aynı.
9. Bilgi satırları (karar değil): mutlak paylar (kural içi / dışı n, BK ve BKy sayısı ve payı); 2023 ve 2024 ayrı; oynaklık bandı (3-4, 4-5, 5-7); >= %7 bandında R1 (Qwen'in 'ters döner' iddiası); mühürlü set hariç; K2 KONTROL olaylarında aynı kurallar (aynı U; Qwen'in 'kontrolde çalışıyor mu' sorusu); K1'de bizim cetvelle NET (DEV / CHK; Qwen'in sayılarıyla yan yana); uç olaylarda eşiksiz AUC (clv60, hhi60, gecelik pay); kazanan / kaybeden KAT'ları; eşli getiri farkı.
10. Çoklu deneme: Qwen yaklaşık 165 konfigürasyon bildirdi; K1 sonuçları kanıt sayılmaz; K2 tek bağımsız sınavdır ve bir kez koşulur.
11. Ölçüm komutu ön kayıt commit edilmeden / değişmişse DURUR (bkqk_onkayit_kapisi düzeni) ve IZ_KARNE.ik_kontrol_kapisi(ön kayıt yolu) çağrılır.

## B. UYGULAMA AYRINTILARI (A'nın kod karşılığı; bu dosyayla birlikte sabit)

Fonksiyonlar (bk_qwen_kural.py bölüm 8): `bkqk2_ozellik_pencere` (üç özellik), `bkqk2_bayrak`, `bkqk2_pencere_uret` (üreteç yolu), `bkqk2_ozellik_tablo` (dosya yolu), `bkqk2_sagla` (sagla2), `bkqk2_tablo` + `bkqk2_karar` (cetvel + karar), `bkqk2_kalibrasyon`, `bkqk2_auc_tablo`, `bkqk2_olc3_kapisi`, `bkqk2_olc3_veri`, `bkqk2_cekirdek`, `bkqk2_olc3`.

Seçilen varyantlar (karar 4; tanım sağlaması bunlarla BİREBİR tuttu, aşağıdaki tablo):
- Pencere = son 250 GEÇERLİ bar (O/H/L/C sonlu), bar 0 = sinyal günü t_i; yalnız dizin <= t_i (bk_qwen_paket2.bkq2_pencere, değiştirilmeden çağrılır). Ölçek: bar 0 kapanışı = 100; o/h/l/c 5 anlamlı basamağa (`_bkq2_yuvarla`) ve ardından dosyaya yazım biçimi `%.6g` ile geri okunan değere; dv = round(C x V / 1000) (bin USD), V sonlu değilse NaN. Böylece üreteç yolu dosyadaki sayıları bayt bayt verir (K1'de özellik farkı 0,0).
- bars[-60:] = bar -59..0; bars[-120:] = bar -119..0. Pencerede eksik bar: MEVCUT BARLARLA (pencere 60 / 120 bardan kısaysa elde olan barlar). U'da 120 + 1 bardan kısa 81 olay var; 'kısa ise False' varyantı R3'ü 536 (DEV 39 / 8; CHK 8 / 15) verir ve TUTMAZ; 'mevcut barlarla' 559 (39 / 10; 8 / 19) verir ve TUTAR -> seçilen.
- Gecelik terim: bar t için c[t-1] gerekir; pencerenin ilk barında (bar -120 penceredeyse kullanılır; olay 120 bardan kısaysa ilk barın) önceki kapanış yoksa o terim ATLANIR. in120 pencerenin bütün barlarıyla.
- clv60: h <= l olan barın terimi 0 (Qwen 'h==l -> 0'); h > l ise (c - l) / max(h - l, 1e-12). (K1 dosyasında h <= l bar 0.)
- hhi60: dv NaN ya da <= 0 -> 0; son 60 barın dv toplamı 0 ise hhi60 = NaN ve R2 YANLIŞ (payda 0 -> False). K1 dosyasında dv boş 0, dv = 0 bar 70, payda 0 olay 0.
- Gecelik pay: payda |on120| + |in120| = 0 ise NaN ve R3 YANLIŞ (K1'de 0 olay).
- R2 = R1 VE hhi60 <= 0,03. Bayrak NaN yalnız pencere yoksa (sinyal günü geçerli bar değil); bu olay kuralda dışarıda sayılır, sayısı raporlanır.
- U: tur == 'ruzgar', bolum == 'kesif', ham sg60 >= 0,03 VE round(100 x sg60, 3) < 7,0 (bk_qwen_paket2 ile aynı Python round; `bkqk2_dvp`); r60 sonlu.
- K2 evreni (olc3, kapıdan sonra): hucre == 'K2', giriş 2023-01-01 .. 2024-12-31, KÖR-48 (anahtar.json 'kor', yalnız olay_id) hariç, mühürlü 200 (anahtar.json 'gemini', yalnız olay_id) DAHİL ve 'muhurlu' sütunuyla işaretli (bilgi satırı onlar hariç). Yazım anında sayılan (sonuç / özellik okunmadan, yalnız kimlik): K2'de KÖR-48 olayı 18, mühürlü set olayı 104 (bütün türler); paket notu: K2 oynak rüzgâr KÖR-48 hariç 1.764 (dvp < 7 süzgecinden önce).
- Yıl hücresi = giriş yılı ('2023', '2024'); ay kümesi = giriş takvim ayı. Cetvel: `bkqk_bilesen2` + `_bkqk_S` (EK-1 ile aynı fonksiyonlar), `bkqk_W` ay kümeli bootstrap, B = 5.000, tohum 20261205. ADAY alt ucu = birleşik NET bootstrap dağılımının 0,05 / 3 = 0,016667 yüzdeliği (`NET_qalfa`); 'n >= 30 hücre' = yılda kural içi >= 30 ve kural dışı >= 30; anlamlı ters = o hücrenin NET %95 üst ucu (97,5. yüzdelik) < 0. TUTMADI = birleşik 97,5. yüzdelik < +0,03.
- Kalibrasyon (`bkqk2_kalibrasyon`, ayrı json, gerçek tablo hesaplanmadan ÖNCE yazılır): B = 1.000, ortak ay ağırlık matrisi tohum 20261204. (a) 2.000 tekrar, tohum 11: üç bayrak sütunu BİRLİKTE (aynı satır permütasyonu) giriş ayı içinde karıştırılır (ay başına kural içi sayısı korunur); her kural için karar 7 koşulur; ölçü 'en az bir kural ADAY' payı, kural başına ADAY payı, ortalama NET yanlılığı ve ortalama eşli fark yanlılığı. KUSUR: 'en az bir kural ADAY' > 0,10 ya da herhangi bir kuralda |ortalama NET yanlılığı| > 0,005 -> bütün kurallar ÖLÇÜLEMEDİ (CETVEL KUSURLU). (b) 500 tekrar / büyüklük, tohum 12: her kural için sahte bayrak = Bernoulli(o kuralın gerçek K2 U kapsaması); bayraklı ve BK = 0, BKy = 0 olaylardan round(delta x bayraklı sayısı) tanesi BK = 1 yapılır (delta 0,03 ve 0,05); yakalama = karar 7 ADAY oranı. Karar 8 gereği yakalama BİLGİDİR (1. turdaki '+5 < %50 ise ÖLÇÜLEMEDİ' kuralı bu turun kararlarında yok; uygulanmaz). Salt oynaklık dünyası (1. tur 10c) bu turda koşulmaz (kararlarda yok).
- Bilgi satırları: dvp bantları [3, 4), [4, 5), [5, 7) aynı cetvel ve etiket (bilgi); dvp >= 7 K2 rüzgâr R1; mühürlü set hariç U; K2 kontrol (tur == 'kontrol', aynı U şartı); K1 (üreteç yolu; K1 rüzgâr, sg60 >= 0,03, dvp < 7, KÖR-48 ve mühürlü set hariç = TEK dosyasının 2.532 olayı) hücre DEV (sinyal yılı <= 2020) / CHK, Qwen'in NET puanlarıyla yan yana; AUC: U'daki uç olaylar, clv60, hhi60, ovr120 (gecelik pay), birleşik + yıllar, ay kümeli bootstrap 1.000 (tohum 14).
- Öz denetim (K11): satır dosyasından ayrı pandas koduyla her kural x 2023 / 2024 kural içi P(BK), P(BKy) json ile aynı.
- Sıra (olc3): kapı -> sagla2 (evren + üç kural + iki yol uyuşması; tutmazsa DURUR; TANIM BELİRSİZ kural ölçülmez) -> K2 / K1 pencereleri -> KALİBRASYON json -> gerçek tablo -> bilgi -> satır pkl + SONUC json + RAPOR.

### Tanım sağlaması (sagla2; yalnız K1; çıktı BK_QWEN2_SAGLAMA.json)

| Satır | Qwen | Bizim (TEK.xlsx dosyası) | Bizim (üreteç, ham keşif dizileri) | Durum |
|---|---|---|---|---|
| Evren n (W / L) | 2.532 (144 / 187) | 2.532 (144 / 187) | 2.532 | TUTTU |
| R1 n; DEV W / L; CHK W / L | 378; 18 / 7; 4 / 7 | 378; 18 / 7; 4 / 7 | 378; 18 / 7; 4 / 7 | TUTTU |
| R2 n; DEV W / L; CHK W / L | 301; 13 / 4; 3 / 7 | 301; 13 / 4; 3 / 7 | 301; 13 / 4; 3 / 7 | TUTTU |
| R3 n; DEV W / L; CHK W / L | 559; 39 / 10; 8 / 19 | 559; 39 / 10; 8 / 19 | 559; 39 / 10; 8 / 19 | TUTTU |
| R3 varyant 'kısa ise False' (seçilmedi) | - | 536; 39 / 8; 8 / 15 | - | TUTMAZ |

İki yol: TEK'teki 2.836 rüzgâr olayının hepsi (sembol, sinyal günü) ile keşif olayına eşleşti (eşleşmeyen 0); dvp 2.836 / 2.836 aynı; bayrak uyuşmayan R1 0, R2 0, R3 0; özellik en büyük mutlak farkı clv60 0,0, hhi60 0,0, ovr120 0,0, n_bar 0.

## C. SÖZLÜK

- Eşikler: clv60 >= 0,55; hhi60 <= 0,03; ovr120 >= 0,60; U: sg60 >= 0,03, dvp < 7,0 (3 basamak); BK r60 >= +0,50; BKy r60 <= -1/3.
- Karar: alfa = 0,05 / 3 (tek yanlı); anlamlı etki +0,03; n_hucre 30. Bootstrap B 5.000, tohum 20261205. Kalibrasyon B 1.000, tohum_W 20261204; (a) 2.000 tekrar tohum 11, eşik pay 0,10 / yanlılık 0,005; (b) 500 tekrar tohum 12, delta 0,03 / 0,05. AUC B 1.000 tohum 14.
- Dosyalar (sha256): BK_QWEN_R2_TEK.xlsx 57508e79b59447803e2c44528b16f06001fe66f6b646cf02f4485e3f007377d5 (Qwen'e giden; repo dışı kopya /root/.kasa/ham/bk/qwen/BK_QWEN_R2_TEK.xlsx; kod sha'yı denetler). bk_qwen_kural.py 3c638044ca29d3adc8801b28c125b102ecb753a57fc47f6af1c9e67fe45fa515. bk_qwen_paket2.py d7ffb3f960f61090fffae79f303e08d36cc886fc4775076cbcd421faf9cd5ca3. BK_QWEN2_SAGLAMA.json ee49b67878f2b39e9073abbd475351e77ecff14bafacbea77979641dae95d899.
- Keşif verisi /root/.kasa/ham/bk/kesif (sha256 ilk 16): olaylar.pkl 9b5f3846ac0fbc7b, O.npy 37c548fbd11920d9, H.npy 6f33293075ab50e0, L.npy 24902035d85bac3e, C.npy 53171c8e110f777e, V.npy a5a48ac2fec91ba1, tarih.npy 340c988364cf715e. Repo HEAD (yazım anı): af12a33.
- AŞAMA 2 komutu: `python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py olc3`.

## D. KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = olc3 çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | kural içi / dışı aynı U evreninde ve AYNI GİRİŞ AYI içinde (ay katmanlı, w = n1 n0 / (n1 + n0)); aynı giriş / çıkış geometrisi (paket r60); para satırı paket eşli farkıyla; plasebo = bayraklar ay içinde karıştırılır 2.000 (kural içi sayısı korunur) gerçek sonuçtan önce; oynaklık bantları 3-4 / 4-5 / 5-7 bilgi |
| K2 | geleceğe bakma | EVET | pencere bkq2_pencere ile yalnız dizin <= t_i, bkqk2_pencere_uret satir max <= t denetler (yoksa BKQKHata); tablo yolu bar > 0 satırı okumaz; test: t sonrası barlar x1,7 / hacim x9 iken özellik aynı; fiyat düzeyi değil oran (bar 0 = 100) |
| K3 | geçerli bar | EVET | geçerli bar = O/H/L/C sonlu (paket kuralı); h <= l barı clv'de 0; dv NaN / 0 -> 0; K1 dosyasında h <= l 0, dv boş 0; 1. tur panel denetimi: sonlu barlarda H <= L 0, V <= 0 0 |
| K4 | tekilleştirme | EVET | olay_id tekil (keşif paketi, aynı hissede 60 gün tek olay); (sembol, sinyal günü) anahtarı tekil denetlenir; KÖR-48 K2 olayları çıkarılır; ortanca yanında |
| K5 | giriş fiyatı | EVET | r60 paket tanımı: giriş = t+1 açılışı, 60. işlem günü kapanışı (BK_ON_KAYIT ile aynı); özellikler t_i kapanışına kadar |
| K6 | veri birimi | EVET | tek kip düzeltilmiş USD panel; özellikler oran (bar 0 = 100 ölçeği), dv bin USD bölünmeye duyarsız; hhi60 dv payları birimden bağımsız |
| K7 | hayatta kalma | EVET | keşif evreninde borsadan silinen hisse yok (BK_ON_KAYIT K7); BKy payı aşağı, NET yukarı yanlı okunur; kural içi ve dışı aynı evrenden; raporda sınır satırı |
| K8 | örneklem ve dönem | EVET | yıl hücreleri 2023 / 2024 ayrı + birleşik; n < 30 hücre ters sayılmaz; 3 kural Bonferroni (0,05 / 3); Qwen ~165 konfigürasyon denedi: K1 kanıt değil, K2 tek sınav bir kez; bilgi satırları karar değil |
| K9 | ön kayıt | EVET | tanım + eşik + karar + varyant + kod sha bu dosyada; olc3 git commit + değişmemişlik + ik_kontrol_kapisi denetler (test: commit edilmemiş kopyayla durur); kalibrasyon ayrı json gerçek tablodan önce; K2 sonuçları yazım anında görülmedi |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; xlsx EVENTS + gömülü xz CSV okuması sha256 kapılı; üreteç yolu ile bayt düzeyinde aynı (fark 0) |
| K11 | yeniden üretim | EVET | Qwen'in K1 sayıları iki yoldan birebir (tablo B); olc3 öz denetimi satır dosyasından ayrı kodla her kural x 2023 / 2024 P(BK), P(BKy); satır verisi /root/.kasa/ham/bk/qwen/satir2.pkl bağımsız denetçiye |
| K12 | ifade | EVET | etiket yalnız mekanik kuralla (ADAY / TUTMADI / ÖLÇÜLEMEDİ); ADAY iz değildir (ileri test + başka pazar + kasa); fiyat değişimi, işlem kârı değil; R1 ve R2 birlikte geçerse tek mekanizma |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_bkqk korundu (yeni adlar bkqk2_ önekli); yasak dosyalara dokunulmadı; mühür / doğrulama ve gorsel2 açılmadı; anahtar.json'dan yalnız kor / gemini olay_id; ağ yok; e-posta taraması json'da; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; dış model kurallarının K2 sınavı |
