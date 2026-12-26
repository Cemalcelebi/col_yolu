# Canlı ABD taraması: çöl + dönüş, karar günü 24 Aralık 2026 (RAPOR)
Yazan: alt ajan (Opus), 26 Aralık 2026. İş tanımı: CANLI_ABD_IS_TANIMI_2026-12-26.md.
ÇALIŞMA TARAMASIDIR; öneri değil, yön ölçümü değil. Çöl görüntüsünün tek başına yön izi olmadığı 17 Aralık'ta ölçüldü.

## 1. Sayımlar (tanımlar 18 Aralık ile aynı; ölçü işlevleri g12_kod.py'den içe aktarıldı)
| düşüş eşiği | evren | düşmüş | A | ARA | B | SAGLAM | COL | DONUS | kapıdan kalan | A yolu listesi |
|---|---|---|---|---|---|---|---|---|---|---|
| %10 | 1.366 | 1.078 | 62 | 420 | 596 | 438 | 143 | 294 | 29 | 6 |
| %15 | 1.366 | 938 | 34 | 323 | 581 | 359 | 136 | 233 | 28 | 4 |
| %25 | 1.366 | 683 | 3 | 147 | 533 | 218 | 122 | 152 | 26 | 1 |

- 18 Aralık'ta (%10): düşmüş 1.119, COL 105, DONUS 234, liste 3. Evrenin tamamında COL 148, DONUS 530.
- Çöl + dönüş listesi (düşüş >= %30, COL, DONUS, SAGLAM, kapıdan geçen): 10 ad: AAON, BSX, CELH, COLL, EYE, GPK, LINC, ROL, RUN, TMDX. Yeni giren: GPK, RUN. Çıkan: BRBR, LHX. Onunun da sınıfı B.
- Süzgeç dökümü: düşüş >= %30 + COL + DONUS 48 ad; SAGLAM olan 11 (biri kaçınma kapısından kaldı), SEYRELME 12, NAKIT_YAKIYOR 11, BILINMIYOR 9, SATIS_DUSUYOR 4, SAGLAM_DEGIL 1.
- A yolu listesi: AFRM (10, 15), DAL (10), DASH (10, 15, 25), IBKR (10, 15), NTAP (10), SVV (10, 15).
- COL 'son bir ayda herhangi bir gün eşiği geçti' demektir, 'bugün çölde' demek değildir: COL_son_gun ve puan_K sütunlarına bakın.

## 2. Fiyat ve sağlamalar
- Kaynak Yahoo (yfinance 1.9.0; auto_adjust=False), 2024-06-01 .. 2026-12-24; istenen 1.412, gelen 1.412; 892.370 satır. K = 2026-12-24; K'de mumu olan 1.389.
- K'de mumu olmayan 23 sembolden 18 Aralık sonrasında kesilenler: BEPC (son mum 23 Aralık), MKTX (son mum 22 Aralık; bekleyen devralması kayıtlı). Neden araştırılmadı.
- 16 Aralık kapanışı / abd_son.csv: ortak 1.288, oran ortancası 1,0000; %1'den çok farklı 2 (FNF 1,0132; RYN 1,0138). 18 Aralık kapanışı / g12_temel_v1.csv: ortak 1.389, ortanca 1,0000, farklı 0. İki addaki fark 16 Aralık dosyasının kendisinde görünüyor (18 Aralık'ta aynı).
- 16 Aralık'tan sonra bölünme yok.
- TANIM SAĞLAMASI: aynı kod 18 Aralık'a kesik yeni fiyatla koşuldu: evren 1.365 (18 Aralık: 1.366), düşmüş 1.118 (1.119); eksik olan yalnız BEPC. Ortak 1.118 satırda TEMEL, DONUS, KAPIDAN_KALDI farkı 0; sınıf farkı 1 (AMD; BETA_ARTIK en çok 0,0016 oynuyor); tepeden düşüş, sma200, PD_M farkı yuvarlama düzeyinde.
- Bağımsız yeniden üretim (pandas'sız ayrı kod): 1.078 satır x 4 sütun (tepeden düşüş, sma200 konumu, g20, DONUS) = 4.312 hücrede fark 0; COL 143, DONUS 294 ve 10 adlık liste aynı.
- Kesme denetimi: 24 Aralık (yapay gelecek satırı) ve 9 Aralık (gerçek 15.286 gelecek satırı) için 10'ar sembol, 580'er hücre: fark 0. Makine puanı: 16 Aralık'a kesik koşu ile 24 Aralık koşusunun ortak günlük 20.579 satırında fark 0.

## 3. Makine: yeniden kuruldu, BİLİNEN CEVAP KAPISI GEÇTİ
- Kurulum: goz_ogren.py ozellik + egit (kopya klasörde), sonra c24_model_kur.py: tur 2 ve sınav modeli depodaki eğitim işlevleriyle; aday taraması (yalnız sayfa indeksini vermek içindi) yerine indeksler depodaki anahtarlardan okundu.
- Model eşliği: tur 2 anahtarının 80 sayfasında ve sınav anahtarının 40 sayfasında puan farkı en çok 4,9e-7 (anahtar 6 basamak yazılı, yani birebir). n 413, ✓ 203, CV AUC 0,804 / kör 0,840, plasebo 0,465 / 0,562 / 0,543, uzunluklar [20, 26, 44] ve [9, 10, 14]: sınav raporuyla aynı.
- Kapı (16 Aralık'a kesik fiyat, canli_abd_tara.py değiştirilmeden, abd_son.csv ile):

| | n | Spearman | fark ortancası | en büyük fark | eşik üstü eski / yeni / ortak |
|---|---|---|---|---|---|
| hepsi | 2.440 | 0,9895 | 0,000 | 0,415 | 25 / 24 / 24 (%96) |
| 1D | 1.286 | 0,9940 | 0,000 | 0,284 | 22 / 22 / 22 |
| 1W | 1.154 | 0,9838 | 0,000 | 0,415 | 3 / 2 / 2 |

- 2.440 satırın 246'sında fark 0,01'den, 28'inde 0,1'den büyük. Kapanış ve çoğunda mum boyu aynı; nedeni BULUNAMADI (eski ham dosya elimizde yok; hacim ya da geçmiş mum farkı olabilir, sınanmadı).
- Bir aylık COL (16 Kasım - 16 Aralık) düşmüş adlarda: eski 105, yeni 107, ortak 103; yalnız eski BEPC, LHX; yalnız yeni IBM, JBGS, PZZA, TPG.
- 24 Aralık koşusu: BAS = 2026-11-24 (g12'de 16 Kasım - 16 Aralık penceresinin aynı boyu); 22 günlük + 5 haftalık karar günü; 1.387 hisse. K gününde eşik üstü günlük 42, haftalık 7 (16 Aralık'ta 22 ve 2).
- BAS'a duyarlılık (bilgi, tanım değişmedi): pencere 16 Kasım'dan başlasaydı listeye BRBR, FOUR, PLAY da girerdi.

## 4. 18 Aralık'ın 10 adı
c24_onceki10.csv. 8'i hâlâ listede. BRBR çıktı: eşik üstü son puanı 19 Kasım, bir aylık pencerenin dışında kaldı (fiyat +%4,0). LHX çıktı: tepeden düşüş %27,4'e indi (fiyat +%4,1).

## 5. Levha
26 hücre, 5 sayfa: lv1.png .. lv5.png; anahtar c24_levha_anahtar.json. Hücrelerde yalnız numara ve periyot yazar; doğrusal eksen kodda sınanıyor. Yazım notları: 'COL olup DONUS olmayan' kolunda düşüş, TEMEL ve kaçınma şartı aranmadı (iş tanımı yalnız COL ve DONUS diyor). Fiyat ekseni rakamları görünür (18 Aralık düzeni gibi).

## 6. Sınırlar
- Temel veri 18 Aralık'ta donduruldu: 18 Aralık'tan sonra gelen bilanço, geç bildirim (K2) ve pay değişikliği GÖRÜLMEDİ. ESKI_VERI (> 100 gün) 3 ad; TEMEL etiketi bu yüzden değişen ad yok.
- Tatil haftası, 24 Aralık yarım gün: mumlar ve hacim bütün piyasada küçük; K günündeki eşik üstü sayının 22'den 42'ye çıkmasının bir kısmı bundan olabilir (sınanmadı).
- Yeni adlarda (GPK, RUN, DASH) web'de devralma teyidi YAPILMADI; yalnız kucuk_mum_devralma.csv dışlandı (bu dosya 18 Aralık'tan sonra güncellendi).
- Yalnız bugün işlem gören hisseler. Makine en emin olduğu dilimde sınandı; dinlenme türü öğrenilmedi.

## 7. KONTROL LİSTESİ
| madde | durum | kanıt |
|---|---|---|
| K1 kontrol grubu | UYGULANMAZ | getiri / olay ölçümü yok |
| K2 geleceğe bakma | EVET | kesme denetimi fark 0; puan son günü <= K kodda durdurucu; temel 18 Aralık'ta donmuş |
| K3 geçerli bar | EVET | H >= L, V > 0, OHLC > 0 süzgeci (g12 ile aynı; H = L olan mum atılmaz) |
| K4 tekilleştirme | UYGULANMAZ | hisse başına tek satır |
| K5 giriş fiyatı | UYGULANMAZ | giriş yok |
| K6 veri birimi | EVET | iki eski kapanış dosyasıyla oran ortancası 1,0000; bölünme taraması |
| K7 hayatta kalma | EVET | sınırlar bölümünde yazılı |
| K8 örneklem / dönem | UYGULANMAZ | bulgu iddiası yok |
| K9 ön kayıt | EVET | iş tanımı 14f136a koşudan önce; eşik değişmedi |
| K10 ayrıştırma | EVET | ilk 20 sembolde sütun denetimi; bütün evrende kapanış karşılaştırması |
| K11 yeniden üretim | EVET | 4.312 hücre bağımsız kod, fark 0 |
| K12 ifade | EVET | öneri / yön dili yok |
| K13 süreç | EVET | yasak dosyalara dokunulmadı, commit yok, anahtar / e-posta yok, ücretsiz kaynak |
| K14 boyut | UYGULANMAZ | öneri değil |

## HATA
1. (kendi) Kesme denetiminin ilk yazımı 20 ve 14 'farklı hücre' verdi: hücreler metin olarak kıyaslanıyordu (1 / 1.0). Sayı sayıyla kıyaslanınca fark 0.
2. (kendi) Levhanın ilk çiziminde hacim çubukları mumlarla hizalı değildi (hacim ekseninin sınırı verilmemişti); düzeltildi, levha yeniden üretildi, anahtar aynı kaldı.
3. (kendi) Model için önce bütün aday taraması başlatıldı; ikinci koşuyla işlemciyi paylaşınca ikisi de yavaşladı. Tarama durduruldu, kısa yol birebir modeli verdi.
4. (eski dosya) abd_son.csv'de FNF ve RYN'nin 16 Aralık kapanışı bugünkü Yahoo değerinden %1,3 farklı.
5. (açık) Kapıdaki 28 satırda 0,1'den büyük puan farkının nedeni bulunamadı; eşik çevresindeki tek tek adlar (18 Aralık'ta LHX gibi) kaynak farkıyla girip çıkabilir.

## Dosyalar ve yeniden koşma
c24_tara.py (indir, saglama, g12_yeniden, kapi, puan, tablo, kesme, levha), c24_model_kur.py (model). csv ve png .gitignore'da: commit için `git add -f` gerekir. c24_model_kur.py ayrı dosyadır (iş tanımı tek dosya diyordu; model kurulumu tarama kodundan ayrı tutuldu).
