# ÖN KAYIT — BINBN ÇÖL BÖLGESİ: QWEN VERİ DOSYASI + EK ÖZELLİK BETİMLEMESİ (G1-G18, T1-T4)

Tarih: 4 Aralık 2026 (AŞAMA 1: ön kayıt + kod + öz sınama + test; `kos` ÇALIŞMADI, G / T / F hiçbir gerçek veride hesaplanmadı).
Kod: arastirma_cikti/col_qwen/col_binbn_betim.py · Test: test_col_binbn.py

## Amaç ve kapsam

Cemal'in kendi çöl örneği: BINBN, günlük, şerit 2024-12-17 (ilk mum) .. 2025-01-22 (son mum), ikisi dahil. Kendi tarifi dört söz:
dip savunması; mumlar öteki bölgelere göre bariz küçük; Bollinger çok dar; alt fitil üste göre kısa. Soru: bu dört sözün ve F1-F17'nin
DIŞINDA bölgeyi ayıran başka ölçülebilir şey var mı. İki bakış: (i) BINBN bölgesi kendi öncesine göre; (ii) aynı özellikler pakette
çöl 37 / 'değil' 7 / sözde-bölge 400 (BINBN'e özgü olanla genel olanı ayırmak için; n = 1 örnekten kural çıkarılmaz).

Bu bir BETİMLEME / ADAY TARAMASIDIR: karar, iz iddiası, sonrası getirisi YOK. Bölgeden SONRAKİ hiçbir bar okunmaz (veri bölgenin son gününde
kesilir). ADAY çıkanlar yalnız bir sonraki kural aramasının (ARAMA-2) özellik listesine önerilir. Saklı sınav açılmaz; ağ yok.

## İŞ 1 — Veri ve Qwen dosyası (AŞAMA 1'de yapıldı; ölçüm değil)

- Kaynak: /tmp/veri/V_BIST.pkl (sha256 `bbd09faa33fc5d1350c72fdfd038962e8079f950b5ae6eddc19c1efa881b1f51`) -> sözlük['BINBN'], ilk bardan
  (verideki ilk bar 2024-10-11) 2025-01-22'ye; 72 bar, bölge 26 bar (bar 47-72), geçersiz bar 0.
- Çarpan (dosya / gerçek) iki ekran mumunun 8 fiyat oranının ortancası: 1,2067226363 (8 oranın bağıl yayılımı 6,6e-8). Gerçek = dosya / çarpan.
- Her barda ızgara sınaması (288 fiyat): 0,05 TL ızgarasında en büyük sapma 8,2e-6 TL, ızgara dışı fiyat 0 (0,01: 0; 0,02: 76; 0,10: 76).
  Bilgi: her fiyat kendi BIST bant adımında (50-100 TL: 0,05; 100-250 TL: 0,10): bant adımı dışı fiyat 0. Kırılma yok; çarpan ilk bardan
  bölge sonuna sabit.
- Fiyat 0,05 ızgarasına yuvarlanır (2 hane); hacim = dosya hacmi x çarpan (tam sayı; yuvarlama payı en çok 1,5e-8). Ekran mumları birebir:
  fiyat farkı 0,00; hacim farkı %0,04 (4.271.840 / 4,27 M) ve %0,10 (2.983.088 / 2,98 M).
- Qwen dosyası (repo DIŞI): QWEN_BOLGE_VERI.txt = aşağıdaki İngilizce istek metni aynen + '--- DATA (CSV) ---' + CSV
  (bar,open,high,low,close,volume,in_region; bar 1..72; in_region = 1 yalnız 47..72). Kimlik / tarih / pazar / kullanıcı izi yok
  (kimlik_tara); bölge sonrası satır yok. Dosya sha256 `ba7c25dcf414a2ad67e7d16965615dc488c16b136e9a265f23ee42f3cb0b454e`.
  Anahtar (repo dışı, denetim için): QWEN_BOLGE_ANAHTAR.json.

İngilizce istek metni (aynen; kodda BB_ISTEK):

```
You are given the daily OHLCV bars of one instrument, as plain CSV below. Rows with in_region = 1 are a zone that an expert analyst marked by eye as a "desert": a quiet strip that forms at the bottom after a sharp fall. Rows with in_region = 0 are all the bars before the zone. Nothing after the zone is given, on purpose.

The analyst's own description of a desert has four points:
1. the floor is defended (lows stop at the same level),
2. the candles (high minus low) are clearly smaller than in other parts of the chart,
3. the Bollinger band is very narrow,
4. lower wicks are short: over the zone as a whole, lower wicks are smaller than upper wicks.

Your task: find what ELSE is true of this zone that the analyst did not say.

Step 0 (proof that you read the data; answer these first, numbers only): total number of rows; number of rows with in_region = 1; first and last bar number of the zone; the lowest low inside the zone and its bar number; the highest high inside the zone and its bar number.

Step 1: check the analyst's four points with numbers computed from the table (zone versus the bars before it).

Step 2: list every additional measurable property of the zone that the four points do not cover. For each one give: (a) an exact formula on open / high / low / close / volume, (b) its value inside the zone, (c) its value in the bars before the zone, (d) one sentence on why it could matter. Look at least at: where the open and the close sit inside each candle, gaps between one close and the next open, how many bars touch the floor and how they are spread, the upper wicks (spikes that fail), volume level and volume trend, volume on up bars versus down bars, the sequence of up and down closes, how the fall before the zone looks (speed, size, where it started), and the last bars of the zone.

Step 3: for each property say whether it can be computed on the last bar of the zone using only bars up to that bar (no look-ahead).

Rules: use ONLY the numbers in the table. Every number you report must be reproducible from the table; name the bar numbers you used. If you cannot compute something, say so; do not estimate, do not invent. Do not write a detector function. Do not guess which instrument this is and do not use outside knowledge. Answer as tables, short.
```

## İŞ 2 — Tanımlar (SABİT; iş tanımından AYNEN)

Gösterim: Z = bölgenin geçerli barları (m adet); ÖNCE = bölgeden önceki geçerli barlar; R = H - L; taban = min L(Z); med = ortanca C(Z);
geçerli bar ve önceki geçerli kapanış tanımı col_kural_a1.py ile aynı.

- G1 taban_temas   = Z'de L <= taban x 1,005 olan bar payı
- G2 taban_seri    = art arda L <= taban x 1,01 olan en uzun dizi / m
- G3 kapanis_duzluk= std(C(Z)) / med
- G4 bosluk        = ortanca(|O_t - C_(t-1)| / C_(t-1)), Z
- G5 kapanis_yeri  = ortalama((C - L) / R), Z'de R > 0 barlar
- G6 acilis_yeri   = ortalama((O - L) / R), aynı barlar
- G7 ust_sivri     = Z'de (H - max(O, C)) >= 1,5 x ortanca R(Z) olan bar payı
- G8 hacim_egilim  = ortanca V(Z'nin ikinci yarısı) / ortanca V(Z'nin ilk yarısı)
- G9 hacim_yon     = ortalama V(C > O barlar) / ortalama V(C < O barlar), Z; biri boşsa tanımsız
- G10 yesil_pay    = Z'de C > O olan bar payı
- G11 otokor       = Z içi kapanıştan kapanışa log getirilerin 1 gecikmeli otokorelasyonu (m >= 10)
- G12 aralik_cv    = std(R / C) / ortalama(R / C), Z
- G13 geri_donus   = (tepe - taban) / (tepe - kalkis); tepe = bölgeden önceki son 120 geçerli barın (en az 30) en yüksek H'si, kalkis = tepe barından ÖNCEKİ (eldeki, en çok 250 bar) en düşük L (tepeden önce en az 10 bar yoksa tanımsız). ~1 = fiyat önceki yükselişin başladığı yere tam geri dönmüş
- G14 dusus_hizi   = ln(tepe / taban) / (bölge başı ile tepe barı arasındaki geçerli bar sayısı)
- G15 rsi_ort ve rsi_aralik = Z'de RSI14 (Wilder; yalnız o bara kadarki barlarla) ortalaması ve (en büyük - en küçük)
- G16 macd_sifir   = ortalama |MACD(12, 26, 9) histogramı| / med, Z
- G17 tasma_asim   = (max H(Z) - med) / (med - taban)
- G18 son_bar      = (C_son - O_son) / ortanca R(Z)  (bölgenin son barı)
- Yalnız BINBN (gerçek fiyat adımıyla): T1 = ortanca R / fiyat adımı; T2 = tam taban fiyatına eşit L sayısı ve tabanın 1 / 2 / 3 adım içindeki L sayıları; T3 = Z'deki farklı L fiyatı sayısı; T4 = bölge tabanı / verideki ilk barın açılışı ve / ilk 5 barın en düşüğü (tam geri dönüş mü).
- BINBN için ayrıca F1-F17 değerleri (col_kural_a1 tanımıyla; ÖNCE kısa olduğu için tanımsız kalanlar 'tanımsız' yazılır) ve her G / F değerinin paketteki çöl dağılımı ile rastgele dağılımı içindeki yüzdelik sırası.

Paket karşılaştırması (her G için): ortanca kitaplık 12 / kalibre 25 / 'değil' 7 / rastgele 400; AUC (çöl 37'ye karşı rastgele 400) ve yönü;
hisse gruplu (paket_anahtar.pkl yalnız bellekte gruplama) etiket karıştırmalı p (2.000 karıştırma) ve p x 18; tanımsız sayıları.
'ADAY' etiketi (önceden sabit): |AUC - 0,5| >= 0,20 VE p x 18 < 0,05 VE kitaplık ile kalibre ortancaları rastgele ortancasının AYNI yanında.
Bu bir betimleme / aday taramasıdır: karar, iz iddiası, sonrası getirisi YOK; ADAY çıkanlar yalnız bir sonraki kural aramasının (ARAMA-2)
özellik listesine önerilir. F1-F17 ile G'lerin sıra korelasyonu da verilir (ADAY, eski bir özelliğin kopyası mı: |rho| >= 0,7 ise 'kopya').

## YORUM KARARLARI (tanımın uygulamada açık bıraktığı yerler; kodda aynen, sonuç görülmeden)

- Y1 geçerli bar: K1.dizi (H > L ve V > 0); Z ve ÖNCE yalnız geçerli barlar; 'önceki kapanış' = önceki GEÇERLİ barın kapanışı (P['onceki']).
- Y2 std popülasyon (ddof 0): G3, G12.
- Y3 G4: Z'nin ilk barının önceki geçerli kapanışı bölgeden önceki bar olabilir (geçmiş bilgisi; dahil); önceki geçerli bar yoksa o bar atlanır.
- Y4 G7: eşitlik dahil (>=). Y5 G8: yarı = taban(m / 2) bar; m tekse ortadaki bar iki yarıya da girmez; ilk yarı ortancası 0 ise tanımsız.
- Y6 G9 / G10: C = O (doji) ne yeşil ne kırmızı; G9 ortalama (ortanca değil) aynen; G10 paydası m (doji dahil).
- Y7 G11: Z içindeki ardışık geçerli kapanışlardan m - 1 log getiri; ACF = toplam((r_t - r̄)(r_(t-1) - r̄)) / toplam((r_t - r̄)^2); varyans 0 -> tanımsız.
- Y8 G13: 'eldeki' = verinin / pencerenin başı (BINBN: 2024-10-11; paket: pencere başı); tepe eşitliğinde bölgeye EN YAKIN tepe barı;
  kalkış = tepe barından önceki geçerli barların son 250'si (en az 10); tepe <= kalkış -> tanımsız.
- Y9 G14: G13'ün tepesi (ÖNCE >= 30 şartı); payda = tepe barından (hariç) bölgenin ilk geçerli barına (dahil) geçerli bar sayısı (>= 1);
  G13'ün kalkış şartı G14'te aranmaz.
- Y10 G15: Wilder RSI14 pencerenin ilk geçerli barından başlayan geçerli kapanış dizisinde; ilk değer 15. kapanışta (ilk 14 değişimin basit
  ortalaması), sonra (13 x önceki + yeni) / 14; ortalama kayıp 0 -> 100 (ikisi 0 -> 50); Z'de tanımlı değerler. Paket pencerelerinde
  başlangıç pencere başına bağlıdır (bilgi).
- Y11 G16: EMA ilk kapanışla tohumlanır (adjust=False), MACD = EMA12 - EMA26, sinyal = EMA9(MACD), histogram = MACD - sinyal; geçerli kapanışlar, pencere başından.
- Y12 G17: med <= taban -> tanımsız. G18: Z'nin son geçerli barı.
- Y13 T: fiyat adımı 0,05 (bölge 91-100 TL, BIST 50-100 TL bandı); T2 'k adım içinde' = L - taban <= k adım (kümülatif, tabana eşitler dahil);
  T4 'ilk bar' = verideki ilk bar (halka arz günü olduğu veriyle doğrulanmadı; yalnız 'verinin başı').
- Y14 BINBN 'kendi öncesine göre': aynı G tanımı ÖNCE barlarına (bar 1..46) bölge gibi uygulanır (G13 / G14 orada tanımsız); F1-F17
  col_kural_a1.ozellik ile (BINBN ÖNCE = 46 geçerli bar).
- Y15 yüzdelik = (küçük + 0,5 x eşit) / n x 100; dağılımın tanımsızları atılır.
- Y16 AUC: çöl 37 (LIB_YES) / rastgele 400 (BG); tanımsızlar atılır ve sayılır (yön önceden bilinmediği için A1'deki 'tanımsız en kötü' kullanılmaz);
  yön: AUC > 0,5 'çölde yüksek', < 0,5 'çölde düşük'.
- Y17 karıştırma (hisse gruplu): aynı madde sayısındaki hisseler arasında etiket VEKTÖRLERİ karıştırılır, hisse içinde sıra karıştırılır;
  bütün G'lerde aynı 2.000 karıştırma; tohum 20261203; p iki yönlü: (1 + #{|AUC* - 0,5| >= |AUC - 0,5|}) / (1 + 2.000). Paketteki
  (madde, çöl) sınıfları (yalnız hisse sayımı, G hesaplanmadan): (1,0) 289, (1,1) 9, (2,0) 43, (2,1) 10, (2,2) 4, (3,1) 6, (3,2) 1, (4,2) 1
  -> 4 maddeli tek hisse (2 çöl) yer değiştiremez (muhafazakâr).
- Y18 çarpan 18: G15 iki değer verdiği için 19 istatistik var; iş tanımındaki 'p x 18' AYNEN uygulanır (açık soru ana modele: 19 istenirse
  commit'ten önce değişir).
- Y19 'aynı yan': kitaplık ve kalibre ortancalarının ikisi de rastgele ortancasından büyük ya da ikisi de küçük; eşitlik yan sayılmaz.
- Y20 kopya: Spearman bütün paket maddelerinde (37 + 7 + 400 = 444), ikili tam satırlar; G başına en yüksek |rho|'lu F yazılır.
- Y21 paket maddeleri col_kural_a1 ile aynı: LIB_YES 37 (kaynak kitaplık 12 / kalibre 25 etiket_bolgeleri'nden), LIB_NO 7, sözde-bölge
  K2.sozde_uzunluk (R1 ile aynı; K4.r1_sozde_denetim); sayılar 37 / 7 değilse DURUR.
- Y22 Qwen CSV: fiyat 2 hane, hacim tam sayı; anahtar dosyasında dip / tavan birden çok barda ise hepsi yazılır.

## Çıktılar (AŞAMA 2)

COL_BINBN_BETIM_SONUC.json, COL_BINBN_BETIM_RAPOR.md (arastirma_cikti/col_qwen/): BINBN'in ham fiyat SATIRI yok (oranlar ve sayımlar);
paket pencereleri için hisse kodu / tarih / lib_key / win_id yok. Koşudan sonra en az iki hücre (bir G'nin AUC'si, BINBN'in bir G değeri)
bağımsız kodla yeniden üretilir.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma grupları col_kural_a1 ile AYNI paket maddeleri (sözde-bölge 400 K4.r1_sozde_denetim ile R1 eşitliği; 'değil' 7; kitaplık 12 / kalibre 25); BINBN öncesi aynı tanımla; p hisse gruplu 2.000 karıştırma (öz sınamada boş özellikte p ortancası > 0,2, güçlü farkta <= 0,01) |
| K2 | geleceğe bakma | EVET | g_ozellik yalnız <= e barları (öz sınama ve test: e sonrası barlar değişince 19 değer aynı); RSI / MACD nedensel döngü; binbn_hazirla veriyi bölge son gününde keser; Qwen dosyasında bölge sonrası satır yok (test_qwen_dosyasi) |
| K3 | geçerli bar | EVET | K1.dizi geçerli bar (H > L, V > 0); BINBN geçersiz bar 0; öz sınamada hacmi 0 bar Z paydasına girmez (G10 paydası 39) |
| K4 | tekilleştirme | EVET | Her pencere tek madde; aynı hissenin maddeleri karıştırmada birlikte (hisse gruplu); gruplarda ortanca raporlanır; BINBN tek bölge |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş / sonrası yok; betimleme |
| K6 | veri birimi | EVET | BINBN çarpanı 1,2067226 iki ekran mumundan (8 oran yayılımı 6,6e-8); 288 fiyat 0,05 ızgarasında (en büyük sapma 8,2e-6 TL), BIST bant adımı dışı 0; hacim x çarpan; ekran mumları fiyatta birebir, hacimde %0,04 / %0,10; paket özellikleri oran (birimsiz) |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; evren eğitim paketi aynen; BINBN Cemal'in tek örneği |
| K8 | örneklem ve dönem | EVET | BINBN n = 1: kural çıkarılmaz (raporda yazılı); çöl 37 küçük ve 25'i tartışmalı (raporda); 18 karşılaştırma Bonferroni p x 18; ADAY yalnız ARAMA-2 önerisi |
| K9 | ön kayıt | EVET | Tanımlar, ADAY eşikleri, yorum kararları ve kod sha bu dosyada; kos ön kaydın commit'li ve değişmemiş olduğunu ve kod sha'sını denetler (on_kapi); AŞAMA 1'de kos koşmadı, G / T / F gerçek veride hesaplanmadı |
| K10 | ayrıştırma | EVET | V_BIST.pkl sha denetimi; ham kaynaktan 4 satır elle (ekran mumları bar 47 ve 72; bar 1 ve 46 dosya / çarpan = CSV); Qwen CSV geri okunup çerçeveyle eşitlik (veri_komut); paket K1.paket_yukle şema denetimi |
| K11 | yeniden üretim | EVET | Öz sınamada G elle (G1-G14, G17, G18) ve bağımsız hesapla (RSI döngüsü, MACD pandas ewm, G13 / G14); koşudan sonra en az iki hücre bağımsız kodla yeniden üretilecek |
| K12 | ifade | EVET | 'iz / anlamlı / tuttu' sözü yok; tek etiket ADAY (ARAMA-2 özellik önerisi, karar değil); rapor yalnız sayı |
| K13 | süreç | EVET | Çakışma kapısı _cakisma_kontrol_bb; saklı sınav yolu kapalı ve kaynakta adı yok (test); ağ / süreç modülü yok (test); defter dosyalarına dokunulmadı (test); Qwen dosyası repo içine yazılamaz (veri_komut, test); commit / push yok; kod değişirse çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; betimleme |

- Kod: arastirma_cikti/col_qwen/col_binbn_betim.py
- Kod sha256: `71705a3502dbdb229faa459d6b40f6daea71e30d2cd0930c089921a9bc30555b`
- İçe aktarılan (değiştirilmez): col_kural_a1.py sha256 `abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40`; col_qwen_kesif / 2 / 3 / 4 sha'ları col_kural_a1.A1_KOD_SHA ile denetlenir; paket sha col_qwen_kesif.QK_PAKET_SHA.
