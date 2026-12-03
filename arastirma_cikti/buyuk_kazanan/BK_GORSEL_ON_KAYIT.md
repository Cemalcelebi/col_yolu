# BK GÖRSEL KOL — ÖN KAYIT

Tarih: 2026-12-03. Yazan: görsel kol alt ajanı (opus). Ana çalışma: BK_ON_KAYIT.md (§3 olay kümesi, §4 etiketler, §14 OYNAK taban).
Bu dosya gerçek bir model yanıtı görülmeden yazıldı (Aşama 1). Aşama 1'de dış modele yalnız `GET /v1beta/models` gönderildi.

## 1. Soru

Görüntü okuyan bir model, yalnız sinyal ÖNCESİ grafiğe (son 120 bar) bakarak 60 günde büyük kazananı (BK: r60 >= +%50) büyük kayıptan
(BKy: r60 <= -%33,3) ayırabiliyor mu? Okuyucular: (a) Cemal'in kendisi yükleyeceği Qwen (KÖR-48 + ETİKETLİ-24), (b) bu oturumdan Gemini
(GEMİNİ-200 tek grafik + KÖR-48 levha).

## 2. Veri ve olay havuzu

- Yalnız KEŞİF paketi: `bk_ortak.bk_veri_yukle()` (kesik 2025-03-31; giriş <= 2024-12-31). Mühür dizini ve tam veri yolları okunmaz.
- Havuz: tur == 'ruzgar'; sg60 >= 0,030 (OYNAK taban, §14); BK == 1 ya da BKy == 1; t'den önce >= 250 geçerli bar
  (geçerli bar = O/H/L/C/V sonlu, H > L, V > 0).
- EK ŞART (görev tanımındaki "göstergeler pencere başında da dolu olsun" şartının mekanik karşılığı): t dahil >= 319 geçerli bar
  (120 bar pencere + SMA200 için 199 önceki bar). 250 şartından sonra havuz 794 (BK 373, BKy 421); 319 şartıyla 770 (BK 367, BKy 403).
  Eşik getiri görülmeden, yalnız gösterge tanımından çıktı.
- Etiket: rb_satir r60 (giriş t+1 açılış, 60. işlem günü kapanışı). Etiket yalnız anahtarda (repo dışı).

## 3. Grafik tanımı (bk_gorsel.bkg_seri / _ciz)

- Son 120 GEÇERLİ bar, t (sinyal günü) son bar (x = 0); x ekseni -119 .. 0. t sonrası hiçbir bar kullanılmaz (kodda `ii.max() <= t_i` kapısı).
- Mum: yükselen (C >= O) yeşil, düşen kırmızı. Bollinger (20, 2; ddof 0) bantları + orta bant (SMA20); SMA50 (turuncu), SMA200 (lacivert).
  Göstergeler geçerli bar serisinin önceki barlarından hesaplanır; pencere başında doludur (boşsa olay hata verir).
- Fiyat: pencerenin ilk barının kapanışı = 100 (oran ölçek; bölünme / temettü düzeltmesinin t sonrası etkisi pencere içinde sabit çarpan
  olduğu için şekli değiştirmez; gerçek fiyat düzeyi gösterilmez, §14 Değişiklik 2 ile uyumlu). Y ekseni LOG (oynak hisselerde şekil
  korunur). Y sınırı mumlar + SMA50 / SMA200 kapsar; Bollinger bandı ani sıçramada eksen dışında kırpılır (ilk denemede bant mumları ezdi).
- Hacim: alt panel, pencere içi en büyük hacme bölünmüş, birimsiz.
- Tarih, hisse adı, sektör yok. Başlıkta yalnız hücre numarası (KÖR: 1..48; ETİKETLİ: A1..A12, B1..B12; GEMİNİ tek grafiklerde başlık yok).
- PNG: matplotlib Agg, beyaz zemin; PIL ile yeniden kodlanır (metin / zaman / yazılım parçası yok; denetlendi).

## 4. Setler (tohum 20261203; bk_gorsel.bkg_uret)

- Eşleme (bkg_esle): rastgele sıralı BK listesi; her BK'ye aynı takvim yıl-çeyreğinden (t), yoksa aynı yıldan, rastgele bir BKy; set içinde
  sembol tekil. 112 çiftin 82'si aynı çeyrekten, 112'si aynı yıldan.
- GEMİNİ-200: 100 çift (100 BK + 100 BKy), tek grafik 1400 x 1000, /root/.kasa/ham/bk/gorsel/tek/<10 hane rastgele hex>.png (repo dışı).
- KÖR-48: GEMİNİ-200'ün ilk 24 çifti (alt küme), rastgele sırayla 1..48; 8 levha x 6 grafik (2 sütun x 3 satır), 2400 x 3000:
  gorsel/BK_KOR_levha_1..8.png.
- ETİKETLİ-24: GEMİNİ-200 ile hem olay hem SEMBOL ayrık 12 çift; A levhası 12 BK, B levhası 12 BKy (3 x 4, 3000 x 4000), levhada yalnız
  'A' / 'B' harfi: gorsel/BK_ETIKETLI_A.png, _B.png.
- Tarih aralığı: KÖR 2017-03 .. 2024-11; ETİKETLİ 2021-04 .. 2024-12; GEMİNİ 2017-03 .. 2024-11.
- ANAHTAR: /root/.kasa/ham/bk/gorsel/anahtar.json (repo dışı, 0600). sha256 = 0695cbeb5707485879aec41c68a6c8d85c96e94bfcba4c8bbebcf106ef717830

## 5. Soru metinleri

gorsel/BK_QWEN_SORU_KOR.txt (her KÖR levha için), gorsel/BK_QWEN_SORU_ETIKETLI.txt (iki levha birlikte); İngilizce, başta tek satır Türkçe
açıklama. Gemini tek grafik sorusu: bk_gorsel.SORU_TEK (`score | reason`). Gemini KÖR levhaları: SORU_KOR'un Türkçe satırı çıkarılmış hali.
Soru metni sınıfların "yaklaşık yarı yarıya" olduğunu söyler (setler gerçekten dengeli; gerçek taban oran değildir, bkz. §8).

## 6. Ölçü ve karar (bk_gorsel.bkg_puanla; sabit)

- Ayrıştırma: `numara | puan | gerekçe` satırları (markdown tablo biçimi de kabul); '|' içerip ayrışmayan / bilinmeyen numaralı satır =
  bozuk; tekrar = ilk sayılır; gelmeyen = eksik. Eksikler AUC dışında; duyarlılık satırı: eksik = 3.
- AUC (BK = 1, BKy = 0; puan 1-5; Mann-Whitney, bağlar orta sıra). %95 aralık: sınıf içi tabakalı bootstrap, 5.000, tohum 20261203.
- AYIRIYOR = AUC %95 aralığının alt ucu > 0,50. Şans tabanı 0,50.
- İsabet: puan >= 4 ('yükselir') olanların BK payı; puan <= 2 ('düşer') olanların BKy payı; puan dağılımı sınıf başına.
- KÖR-48 PİLOTtur (n 48; AUC ~0,66 altını ayıramaz). GEMİNİ-200'de AYIRIYOR çıkarsa bu bir HİPOTEZ KAYNAĞIdır: modelin gerekçeleri
  ölçülebilir özelliğe çevrilip BK veri setinde ayrı ön kayıtla sınanır; iz ya da aday DEĞİLDİR.
- Sahte sınama (bkg_sahte; gorsel/sahte_sinama.json): kusursuz yanıt AUC 1,0; ters 0,0; rastgele KÖR 0,57 [0,40; 0,73], GEMİNİ 0,55
  [0,47; 0,63]; 200 rastgele yanıtta yanlış AYIRIYOR oranı KÖR %4, GEMİNİ %3 (beklenen ~%2,5; 200 denemede örnekleme oynaması);
  bozuk / tekrar / eksik / tablo biçimi doğru sayıldı. GEÇTİ.

## 7. Gemini koşusu (Aşama 2; kod: bkg_gemini)

Tek grafik = tek istek; sıcaklık 0; gövdede yalnız görüntü + soru metni; başlıkta sahte anahtar (vekil değiştirir), genel User-Agent.
429 / 5xx'te üstel beklemeli yeniden deneme (en çok 5); günlük kota reddinde ya da art arda 10 hatada DURUR; kısmi sonuç puanlanır.
Yanıtlar /root/.kasa/ham/bk/gorsel/gemini_yanit.jsonl (repo dışı). Model: liste içinden en yüksek sürümlü 'pro' (görüntü okuyan, gömme /
ses / görüntü üretimi / lite hariç); seçilen ad rapora yazılır.
ERİŞİM DURUMU (Aşama 1, 2026-12-03): `GET /v1beta/models` -> HTTP 401 UNAUTHENTICATED, reason API_KEY_SERVICE_BLOCKED (sahte anahtar,
?key=, Bearer ve anahtarsız denemelerin hepsi aynı). Vekilin taktığı kimlik bu servise kapalı görünüyor. Başka servise gidilmedi, anahtar
aranmadı. Aşama 2'de bir kez daha denenir; yine 401 ise Gemini kolu 'ERİŞİM YOK' diye raporlanır.

## 8. Sınırlar (önceden)

- Küçük örneklem: KÖR-48 pilot; GEMİNİ-200'de bile AUC ~0,58 altı ayırt edilemez.
- Geriye dönük seçilmiş İKİ UÇ sınıf: ortadaki (+%50 ile -%33 arası) hisseler yok; ayırma başarısı, gerçek kullanımda (bütün olaylar) aynı
  başarı demek değildir.
- Taban oran gerçekte yarı yarıya değil (OYNAK tabanda BK ve BKy birlikte olayların küçük bir kısmı); setler dengelenmiştir.
- Yaşayan evren / hayatta kalma: rb_satir evreninin sınırları aynen geçerli (BK_ON_KAYIT §9); batan hisselerin bir kısmı BKy'de eksik olabilir.
- Okuyucu modelin eğitim verisi bu dönemi kapsayabilir; ama grafikte ad / tarih / fiyat düzeyi olmadığından tanıma olasılığı düşüktür
  (sıfır değildir: belirgin şekiller ezberlenmiş olabilir).
- Dış model (Qwen) Cemal tarafından elle çalıştırılır; soru metni dışındaki bağlam (sohbet geçmişi) kontrol edilemez.

## 9. Sızıntı denetimi (bkg_sizinti; gorsel/sizinti.json; tam hali repo dışında sizinti_tam.json)

- PNG metin parçası: levhalarda 0, tek grafiklerde 0 (yalnız IHDR / IDAT / IEND / pHYs).
- Soru metinlerinde ve dosya adlarında sembol / tarih dizgisi: 0 (ilk denetimde İngilizce vurgu sözcüğü "NEXT" bir hisse koduyla çakıştı;
  sözcük küçük harfe çevrildi).
- Görüntü boyutu: bütün tek grafikler 1400 x 1000; KÖR levhaları 2400 x 3000; ETİKETLİ 3000 x 4000.
- Dosya boyutu ~ sınıf AUC: GEMİNİ-200 0,464 (ortanca BK 115.187 B, BKy 116.059 B); KÖR-48 alt kümesi 0,457. Kimlik sırası ~ sınıf 0,512;
  dosya zamanı ~ sınıf 0,542; KÖR numarası ~ sınıf 0,526. Sıra / ad / boyut sınıfı ele vermiyor.
- Set ayrıklığı: ETİKETLİ ile GEMİNİ (ve KÖR) olay kesişimi 0, sembol kesişimi 0; set içi sembol tekrarı 0; KÖR ⊂ GEMİNİ.
- Repo içindeki json'larda levha başına sınıf sayısı ve olay başına sonuç yok (puan_<okuyucu>.json yalnız toplu ölçü yazar).

## 10. KONTROL LİSTESİ (`python IZ_KARNE.py kontrol`)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | Getiri karşılaştırması yok; soru iki uç sınıfın ayrılması. Denge kontrolü: her BK'ye aynı çeyrek (82/112) / yıl (112/112) BKy (bkg_esle); şans tabanı 0,50 sahte rastgele yanıtla ölçüldü (yanlış alarm %3-4) |
| K2 | geleceğe bakma | EVET | bkg_seri: kullanılan bar indeksleri <= t_i (kapı); t_i tarihi = olay tarihi (kapı); keşif paketi giriş <= 2024-12-31 (kapı); fiyat ölçeği pencere içi oran (bölünme düzeltmesi şekli değiştirmez); fiyat düzeyi gösterilmez |
| K3 | geçerli bar | EVET | Grafik ve 250 / 319 bar şartı yalnız geçerli barlarla (O/H/L/C/V sonlu, H > L, V > 0); t barı 770 olayın hepsinde geçerli |
| K4 | tekilleştirme | EVET | Her sette sembol tekil (sembol_tekrar 0); ETİKETLİ ile GEMİNİ sembol ayrık; n = bağımsız hisse-olay |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri hesaplanmıyor; etiket rb_satir r60 (giriş t+1 açılış) olduğu gibi |
| K6 | veri birimi | EVET | Tek kip (paket düzeltilmiş fiyat); grafikte oran ölçek (ilk kapanış = 100); hacim pencere içi oran |
| K7 | hayatta kalma | EVET | Sınır §8'de yazılı; rb_satir evreni olduğu gibi; sonuç 'yaşayan evren yanlı' okunur |
| K8 | örneklem ve dönem | EVET | KÖR-48 'pilot'; GEMİNİ-200 'hipotez kaynağı'; iz / aday denmez; dönem dağılımı yazılı (§4) |
| K9 | ön kayıt | EVET | Bu dosya gerçek yanıt öncesi; kod sha aşağıda; anahtar sha; ölçü ve eşik sabit (AUC alt uç > 0,50) |
| K10 | ayrıştırma | EVET | bkg_ayristir sahte yanıtlarla sınandı (bozuk / tekrar / eksik / tablo biçimi; sahte_sinama.json) |
| K11 | yeniden üretim | EVET | AUC bağımsız sıra formülüyle; kusursuz / ters yanıtlarda 1,0 / 0,0; denetçi anahtar + yanıt dosyasından yeniden üretebilir |
| K12 | ifade | EVET | 'AYIRIYOR' yalnız alt uç > 0,50; GEMİNİ sonucu iz / aday değil, hipotez kaynağı |
| K13 | süreç | EVET | Çakışma kapısı (_cakisma_kontrol_bkg); logging; anahtar repo dışı (_repo_disi kapısı); dış istekte proje / kişi bilgisi yok; yasak dosyalara dokunulmadı; commit yok; Colab'da kod değişirse çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok |

## 11. SHA

- bk_gorsel.py sha256 = 9d49a0d8ea842ca819d8da3f7eadda9fb5e8969b5a9277528c054910ea666f72 (git hash-object 3593cda27a4435838fda889aeb4c495ee5ca3ace).
  Not: görüntüler bir önceki sürümle (a9614ebb...) üretildi; sonraki değişiklik yalnız soru metnindeki "NEXT" sözcüğü ve sizinti.json'un
  repo kopyası; grafik / set kodu aynı. Soru dosyaları yeni sürümün sabitlerinden yeniden yazıldı.
- anahtar.json sha256 = 0695cbeb5707485879aec41c68a6c8d85c96e94bfcba4c8bbebcf106ef717830
- BK_QWEN_SORU_KOR.txt af8d14ab...21fd8; BK_QWEN_SORU_ETIKETLI.txt 4e1250e0...b3ff; levha sha'ları: `sha256sum gorsel/*.png`.
