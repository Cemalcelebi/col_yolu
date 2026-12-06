# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ - seçim günlüğü (2026-12-06)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_set.py (kucuk_mum_kor_set 1.0 (2026-12-06)). İş tanımı: KUCUK_MUM_KOR_SET_IS_TANIMI_2026-12-06.md. Ön kayıt + kontrol: KUCUK_MUM_KOR_SET_KONTROL.md. Dedektör YK4 (kucuk_mum_yuruyen içe aktarıldı; değişmedi), eşikler 0,75 / 1,00.

TESPİT ONAYI işi: getiri / isabet / sonrası hesaplanmadı. Sayfa -> kol -> hisse eşlemesi yalnız anahtar dosyasında (KM_SCR/kor/anahtar_kor.json); bu raporda yalnız kol BAŞINA sayılar var.

## 1. Hisse seçimi

- Havuz: BIST 583, ABD 1416. Dışlama kaynakları (ad sayısı): a_eski_fiyat 23, b_json 35, d_elle 13, c1_csv 320, c2_csv 457; birleşik 595; havuzda düşen BIST 107, ABD 238.
- Dışlama sonrası sıra (tohum 20261206): BIST 476, ABD 1178 (EK beklentisi ~494 / ~1195; %10 içinde).

Dışlama (c), EK'e göre (c1 = tam evren taşımayan csv, bütün semboller; c2 = tam evren taşıyan csv, yalnız üyelik işaretli satırlar). 'Ad' = havuzdaki ad sayısı (dosya başına; dosyalar arası örtüşme var):

| csv | Tür | Kullanılan sütun | Dışlanan ad |
|---|---|---|---|
| kucuk_mum_bolge_2026-12-05.csv | c2 | bolge, yakin, bolge_suzulen | 90 |
| kucuk_mum_bolge_gunluk_son_2026-12-05.csv | c2 | bolge, v3_liste, yakin_g | 34 |
| kucuk_mum_cemal_kutu_2026-12-06.csv | c1 | hepsi | 12 |
| kucuk_mum_devralma.csv | c1 | hepsi | 18 |
| kucuk_mum_haftalik_2026-12-05.csv | c2 | liste_b_sira | 9 |
| kucuk_mum_sirala_2026-12-05.csv | c2 | v3_liste, bolge, aday | 179 |
| kucuk_mum_sirala_v2_2026-12-05.csv | c2 | v3_liste, bolge, aday, kucuk_v2, listeden_kucuk | 103 |
| kucuk_mum_sirala_v2_adaylar_2026-12-05.csv | c1 | hepsi | 79 |
| kucuk_mum_yatay_2026-12-06.csv | c1 | hepsi | 109 |
| kucuk_mum_yogun_2026-12-06.csv | c1 | hepsi | 107 |
| kucuk_mum_yogun_ek_2026-12-06.csv | c1 | hepsi | 107 |
| kucuk_mum_yuruyen_kutular_2026-12-06.csv | c1 | hepsi | 14 |
| kucuk_mum_yuruyen_kutular_2026-12-06_yk1.csv | c1 | hepsi | 16 |
| kucuk_mum_yuruyen_kutular_2026-12-06_yk2.csv | c1 | hepsi | 15 |
| kucuk_mum_yuruyen_kutular_2026-12-06_yk3.csv | c1 | hepsi | 15 |

- Pazar başına hedef uygun hisse: 20 (ek gerekmedi).

| Pazar | Deneme | İndirme başarılı | Başarı payı | Uygun (>= 261 geçerli hafta, 2026-05-29'a kadar) |
|---|---|---|---|---|
| BIST | 31 | 31 | %100.0 | 20 |
| ABD | 20 | 20 | %100.0 | 20 |

## 2. Kutu dönemleri (uygun hisseler; ▲ = T_ilk)

| Pazar | SIKI (0,75) ▲ 2016-01-01 .. 2026-05-29 | GEVŞEK (1,00) aynı aralık | SIKI tümü | GEVŞEK tümü | SIKI dönemli hisse | GEVŞEK dönemli hisse |
|---|---|---|---|---|---|---|
| BIST | 75 | 260 | 108 | 329 | 20 | 20 |
| ABD | 74 | 256 | 78 | 290 | 18 | 20 |

Aday hisse sayıları (kol başına, pazar sırasıyla BIST / ABD): S 20 / 18; G 20 / 20; R 20 / 20.

## 3. Kollar (sayfa numarası verilmez)

| Kol | Sayfa | BIST | ABD |
|---|---|---|---|
| S (SIKI kutu, ▲ haftası) | 16 | 8 | 8 |
| G (yalnız GEVŞEK kutu, ▲ haftası) | 8 | 4 | 4 |
| R (kontrol: kutusuz rastgele pencere) | 8 | 4 | 4 |

Toplam 32 sayfa, tohumla karıştırıldı. Anahtar sha256: `307b309047568d22278407cc1e091279eba519079c14e213719784e438ae2981`

## 4. Kesme denetimi (`kesme`, EXIT 0)

- (i) 32 sayfa: fiziksel kesik veriden karar = tam koşu kararı; 320 karar (sayfa haftası + kutu sayfalarında önceki hafta + kontrol sayfalarında önceki 13 hafta; iki eşik): fark 0; koşul ihlali 0; kesik haftalık bar modül / bağımsız haftalama farkı 0.
- (ii) tohumlu 8 uygun hisse (BIST 4, ABD 4), bütün haftalar (5299 hafta), iki eşik: 10598 karar, fark 0 (bilgi: bağımsız dedektör B ile fark 0).
- (iii) 32 sayfanın kararları bağımsız dedektör B ile (kucuk_mum_kesme_denetim.kesik_karar; dosya değişmedi): 320 karar, fark 0.
- Sonuç: GEÇTİ (166 sn).

## 5. PDF

- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_2026-12-06.pdf: 33 sayfa (kapak + 32), 0.38 MB; sha256 `9a405fec45c0d24d186c006d90f0e6372938487398b9c9043ae0979ad60c6156`.
- Her sayfa tek panel: haftalık mum (log), gösterilen haftaya kadar son 104 geçerli hafta (veri o haftanın Cuma'sında fiziksel kesik), hacim şeridi, çerçeve gövde uçlarından; üç kolda aynı biçim. 104 haftadan kısa geçmişli sayfa: 2.
- Metin taraması (pdftotext): havuz sembolü 0; yıl 0, tarih 0, e-posta 0, dosya yolu 0, pazar adı 0, ay adı 0: TEMİZ.
- Levhalar: KM_SCR/kor/kor_levha_01..08.png (4 sayfa / levha).

## 6. Karar ölçütü (iş tanımı §5; Cemal işaretlemeden önce yazılı, değişmez)

- TESPİT GEÇERLİ (SIKI): S kolunda ✓ >= 13 / 16. AYIRT ETME: R kolunda ✓ > 4 / 8 ise set ÖLÇÜLEMEDİ. G kolu bilgi: ✓ >= 7 / 8 GEVŞEK düzey ayrıca sınanmaya aday. Yalnız ✗ yazılırsa yazılmayanlar ✓.

## 7. Sınırlar

- Düzeltilmiş fiyat (Adj Close) indirildiği günün çarpanlarını taşır (sonraki temettü / bölünme); fiziksel kesme bu çarpanı geri almaz. Oran ölçülerinde etkisi çok küçük, fiyat düzeyi sayfada gösterilmez (kucuk_mum_kesme_denetim C bölümüyle aynı sınır).
- Havuz bugünün listeleri (hayatta kalma yanlılığı); tespit onayında yön taşımaz.
- 32 sayfa küçük örneklemdir; sonuç 'bulgu' değil, kör onay ölçütüne (§6) göre okunur.

## KONTROL LİSTESİ

KUCUK_MUM_KOR_SET_KONTROL.md (K1-K14; `kos` başında IZ_KARNE.ik_kontrol_kapisi geçti). Satırlar:

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri ölçümü yok; görsel onayın kontrol grubu KOL R: aynı uygun hisselerden, aynı tarih aralığında, [T-13, T] kutusuz rastgele pencere, uzunluk S kolunun L dağılımından; çerçeve üç kolda aynı biçim (iş tanımı §3-§5) |
| K2 | geleceğe bakma | EVET | Her sayfa ham günlük verinin gösterilen hafta Cuma'sında fiziksel kesilmesinden çizilir; `kesme` komutu 32 sayfa + 8 hissenin bütün haftalarında kesik karar = tam karar ve bağımsız dedektör B ile eşitlik ister; EXIT 0 olmadan pdf yok |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (kucuk_mum_yuruyen.yr_gunluk -> kucuk_mum_yatay._kk_gunluk); haftalık bar yalnız geçerli günlerden; uygunluk geçerli hafta sayısıyla (>= 261) |
| K4 | tekilleştirme | EVET | Hisse başına kolda en çok 1 sayfa; art arda aktif haftalar tek dönem (yr_donemler); G kolu SIKI dönemle ortak haftasız; R kolu [T-13, T] kutusuz |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: tespit onayı (iş tanımı 'getiri, isabet ÖLÇÜLMEZ'); sayfada gösterilen haftadan sonraki bar yok |
| K6 | veri birimi | EVET | Tek kip: düzeltilmiş O/H/L (x Adj Close / Close), C = Adj Close (yr_gunluk); grafik fiyatı gösterilen hafta kapanışı = 100 endeksi; hacim birimsiz; düzeltme çarpanı sınırı raporda yazılı (U6) |
| K7 | hayatta kalma | EVET | Havuz bugünün listeleri (sektor_BIST.csv, sektor_ABD.csv): batanlar yok; tespit onayı için yanlılık sonuç yönü taşımaz, raporda yazılır |
| K8 | örneklem ve dönem | EVET | 32 sayfa (16 S + 8 G + 8 R), karar ölçütü önceden yazılı (§5: S >= 13/16, R > 4/8 ayırt etmiyor); küçük örneklem 'bulgu' denmez; iki pazar 8+8 / 4+4 / 4+4 |
| K9 | ön kayıt | EVET | İş tanımı commit'li (3ff0bb9) koşudan önce; bu kontrol dosyası indirmeden önce yazıldı; seçim kuralı ve tohum (20261206) sabit; dedektör / eşik değişmez (modül içe aktarılır, yeniden yazılmaz) |
| K10 | ayrıştırma | EVET | Yahoo günlük ham; indirilen her hissede tarih <= 2026-12-04 denetlenir; >= 3 sayfa için kesik haftalık bar ham günlükten elle (bağımsız B haftalama) yeniden kurulup karşılaştırılır (kesme iii) |
| K11 | yeniden üretim | EVET | 32 sayfanın kararı bağımsız dedektör B (kucuk_mum_kesme_denetim.karar / kesik_karar, içe aktarma; dosya değişmez) ile yeniden üretilir; fark 0 şart |
| K12 | ifade | EVET | Sayfa ve kapakta yalnız soru ve işaret; 'iz / anlamlı / al / öneri / kesin' yok; 'tespit denemesi; getiri / isabet yok; karar senin' kapakta |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, yuruyen / kesme kodu) değişmez, git status ile denetlenir; eski köke yazılmaz; PDF metni sembol / tarih / e-posta / yol için kodla taranır; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; tespit onayı seti |

## HATA

- KS-H1 (iş tanımı yazımı, ana model): §1 (c) ilk yazımı tam evren taşıyan beş tarama csv'sini de kapsıyordu ve havuzu sıfırladı (BIST 0 / 583, ABD 0 / 1.416); koşudan önce durdu, EK ile (c1) / (c2) yazımına çevrildi.
- KS-H2 (kendi, kod; koşudan önce): json dışlama düzenli ifadesi ilk yazımda sözcük sınırı aramıyordu ('Cemal' içindeki 'C' gibi tek harfleri sembol sayıyordu); sınır eklendi.
- KS-H3 (kendi, gösterim; ilk PDF'e bakınca): dar fiyat aralıklı sayfalarda y ekseninin üst kısmı etiketsiz kalıyordu (tik üretici 1-2-5 dizisi); ara tikler eklendi, PDF yeniden üretildi. Seçim, anahtar ve kesme değişmedi.
- KS-H4 (gözlem, veri): bir sayfanın geçmişinde uzun süre neredeyse sabit fiyatlı ince mumlar var (olası işlem durması / bayat fiyat; hacim > 0 ve H > L olduğu için K3 süzgecinden geçiyor). Çerçeve o bölgede değil; sayfa değiştirilmedi (seçim kuralı sabit).
