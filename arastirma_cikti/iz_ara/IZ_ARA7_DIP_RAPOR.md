# İZ ARAMA DEVRİ 6 — DİP + OYALANMA + AL (COLL sözünün 2. yöntemi): RAPOR

Ön kayıt: IZ_ARA7_DIP_IS_TANIMI_2026-12-09.md (ab25f66). Kod: iz_ara7_dip.py 1.0. Kontrol listesi: IZ_ARA7_DIP_KONTROL.md. Bütün sayılar iz_ara7_dip_sonuc.json'dandır. Satır dosyaları $IA_SCR/t7d/ altındadır (satir_B.parquet, gercek_dip_G.parquet, kimlik_B.parquet). Kapsam: ABD, cetvel L evreni; finans şirketleri, COLL ve DGXX örneklem dışı (3.133 sembol); karar ayları 2014-01 .. 2026-02; fiyat 31.08.2026'da kesik. `kos` bir kez koşuldu.

## BULGU TABLOSU

Birincil ölçü r6, yani girişten 6 ay sonraki getiri. Eşli fark = hedefin r6'sı - kontrol havuzunun r6 ortalaması. Güven aralığı ay kümeli özyüklemeyle (B = 10.000) hesaplandı.

| | B1 (dip 4 ay tutundu) | B2 (B1 + hâlâ dibe yakın) |
|---|---|---|
| hedef satır (şirket) | 11.545 (2.287) | 3.331 |
| A eşli satır / B eşli satır | 7.155 / 10.075 | 2.418 / 2.885 |
| r6 hedef ortalama / medyan | +%3,8 / -%0,3 | +%1,7 / +%0,7 |
| r6 Kontrol-A ortalama (eşli satırlarda) | +%4,0 | +%3,3 |
| r6 Kontrol-B ortalama (B satırlarında; hedef aynı satırlarda) | +%12,1 (hedef +%8,8) | +%4,0 (hedef +%2,8) |
| eşli fark A (%95) | -0,2 puan [-2,2; +1,9] | -1,6 puan [-3,3; +0,2] |
| eşli fark B (%95) | -3,4 puan [-13,7; +4,4] | -1,3 puan [-4,7; +1,4] |
| medyan eşli fark A | -4,1 puan | -3,1 puan |
| en büyük 10 satır çıkınca fark A | -1,2 puan | -2,4 puan |
| tek yanlı p (A) | 0,570 | 0,960 |
| K6 (6 ayda +%50) hedef / A / fark A | %10,5 / %9,2 / +1,3 [+0,1; +2,7] | %6,8 / %6,0 / +0,9 [-0,4; +2,2] |
| Z6 (6 ayda -%33) hedef / A / fark A | %18,9 / %15,0 / +3,9 [+1,9; +6,3] | %14,2 / %10,3 / +3,9 [+1,9; +6,3] |
| K12 (12 ayda ikiye katladı) hedef / A | %4,9 / %4,6 | %2,8 / %3,2 |
| Z12 (12 ayda yarıya indi) hedef / A | %10,3 / %8,4 | %8,2 / %5,4 |
| kriterler a..h | a E, b H, c H, d H, e H, f E, g H, h E | a E, b H, c H, d H, e H, f E, g H, h E |
| KARAR | **TUTMADI** | **TUTMADI** |

Kontrol-B'ye göre Z6 / K6 farkları: B1'de Z6 -2,9 puan [-5,0; -0,6], K6 +0,05; B2'de Z6 -2,3, K6 -0,5 puan. Kontrol-B, dibi tutunmamış düşmüş eştir.

Hücrelere göre eşli fark A (%95) ve B (%95):
- B1 2014-19 (n 3.038 / 3.372): A -1,5 [-4,1; +0,7]; B +0,8 [-2,7; +3,6].
- B1 2020-22 (1.294 / 2.583): A +3,7 [-3,2; +11,2]; B -22,1 [-44,4; +3,0].
- B1 2023-26 (2.823 / 4.120): A -0,5 [-3,6; +2,4]; B +5,0 [-0,2; +10,1].
- B2 2014-19 (1.102 / 1.139): A -1,5 [-3,3; +0,4]; B -0,4 [-2,6; +1,9].
- B2 2020-22 (426 / 647): A -1,3 [-6,4; +3,1]; B -5,8 [-21,1; +3,8].
- B2 2023-26 (890 / 1.099): A -1,8 [-5,2; +1,9]; B +0,6 [-2,1; +3,1].

Hiçbir hücrede üst uç sıfırın altında değil, yani (f) sağlandı. Karar okuması şöyle:
- (b) ve (c) iki kolda da sağlanmadı.
- Üst uçlar iki kontrolde de +5 puanın altında: B1'de +1,9 ve +4,4; B2'de +0,2 ve +1,4.
- Bu yüzden 'TUTMADI': 4 ay tutunan dipten girmek, 6 ayda ne sıradan eşi (kova eşi) ne de düşmüş eşi 5 puan geçecek bir üstünlük gösteriyor.
- Kaybeden payı (Z6) kova eşinden 3,9 puan fazla.

## MUTLAK TEZ (Cemal'in 'yüzde yüz'ü; karar değil)

| | YUK3 (ilk 3 ayda bir ay >= +%10) | POZ6 (6 ayda artıda) |
|---|---|---|
| B1 hedef | %45,0 (n 7.221) → tutmuyor | %49,4 (n 7.155) → tutmuyor |
| B1 Kontrol-A / Kontrol-B | %41,5 / %49,8 | %50,6 / %49,1 |
| B2 hedef | %41,5 (n 2.429) → tutmuyor | %51,0 (n 2.418) → tutmuyor |
| B2 Kontrol-A / Kontrol-B | %37,5 / %49,1 | %53,2 / %48,7 |
| 'hemen al' (k = 0) | %48,6 (n 19.807) | %45,0 (n 19.560) |

Dip 4 ay tutunduktan sonra alınan hissenin 100'de 45'inde ilk üç ay içinde +%10'luk bir ay geliyor; 100'de 49'u 6 ay sonra artıda. Yüzde yüze yakın değil, yarı yarıya.

## GERİYE (G; betimleme)

Gerçek dip günü = önceki 125 ve sonraki 250 işlem gününün en düşük kapanışı; tepeden en az %25 aşağıda; L evreninde. 6.891 dip, 2.004 şirket; düşüş ortancası -%46.

Dipten sonra eski seviyeye ulaşanların payı:

| eski seviye | 21 gün (1 ay) | 63 gün (3 ay) | 126 gün (6 ay) | 250 gün (12 ay) |
|---|---|---|---|---|
| E30 (dipten +%30) | %44,6 | %80,4 | %94,2 | %98,8 |
| EAY (dipten bir ay önceki fiyat) | %49,2 | %80,4 | %90,0 | %97,7 |
| EYARI (düşüşün yarısı geri) | %16,5 | %57,1 | %77,9 | %90,9 |
| ETEPE (eski tepe) | %1,1 | %11,1 | %30,2 | %57,8 |

- V dönüş (21 günde düşüşün yarısı geri): **%16,5**. Yıllara göre %9 (2017) ile %25 (2020) arasında.
- İlk 21 gündeki en yüksek kapanışın dibe oranı: ortanca 1,27 (çeyrekler 1,18 / 1,43).
- E30'a ilk ulaşma günü: 0-21 gün %44,6; 22-63 gün %35,8; 64-126 gün %13,7; 127-250 gün %4,6; hiç ulaşmayan %1,2.
- Düşüşün yarısını 250 günde geri alanlarda (n 6.261) ulaşma günü ortancası 48 işlem günü (yaklaşık 2,3 ay).
- Derinliğe göre V dönüş: -%25..-%40 düşüşte %30,5 (n 2.541); -%40..-%60'ta %12,2 (n 2.506); -%60'tan derinde %3,0 (n 1.844). Derin düşüşte +%30 kolay (21 günde %82), düşüşün yarısı zor.
- Hıza göre V dönüş: hızlı düşüşte (tepeden dibe 63 günden kısa) %36,8 (n 1.116); yavaş düşüşte %12,6 (n 5.775).

Not: bu tablo dibin sonradan bilindiği andan bakar. Tanım gereği dipten sonraki 250 günde daha düşük kapanış yoktur, bu yüzden yükseliş payları mekanik olarak yüksektir. Ayrıca yalnız yaşayan hisseler içinde ölçüldü (SINIRLAR).

## ANINDA (A; betimleme)

Karar anında dip görünen ayların ne kadarı gerçek dipti (sonraki 12 ayda dip kırılmadı):

| k (tutunulan ay) | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| satır | 38.263 | 18.433 | 14.720 | 12.601 | 11.152 | 9.295 | 8.503 |
| gerçek dip payı | %18,5 | %37,7 | %46,6 | %51,6 | %56,3 | %59,4 | %63,3 |

- Dip görünen ayın 100'de 18'i gerçek dip; 4 ay tutunduktan sonra 100'de 56'sı.
- Hisse başına gerçek dipten önceki yanlış aday sayısı (7.002 gerçek dip bölümü): ortanca 2, ortalama 3,5, sıfır yanlış aday %27, üçüncü çeyrek 5.

Burada satır sayısı, DERIN12 tanımlı olan dışlamalı satırların sayısıdır; tablodaki pay bu satırlar üzerinden hesaplandı.

## k PROFİLİ (bilgi)

Eşli fark A ve B, r6 üzerinden (%95):

| k | n A / n B | r6 hedef ort / medyan | fark A | fark B | YUK3 hedef / A | Z6 hedef / A |
|---|---|---|---|---|---|---|
| 0 (hemen al) | 19.560 / 34.971 | +%0,5 / -%3,9 | -2,7 [-4,5; -0,9] | +2,1 [+0,0; +4,3] | %48,6 / %46,0 | %23,2 / %17,9 |
| 1 | 10.359 / 18.340 | +%1,3 / -%2,6 | -1,5 [-3,3; +0,3] | +0,9 [-0,5; +2,2] | %45,6 / %43,9 | %20,1 / %15,9 |
| 2 | 9.535 / 14.394 | +%1,3 / -%2,7 | -1,4 [-3,6; +0,8] | +0,2 [-2,4; +2,4] | %45,6 / %45,1 | %20,9 / %16,1 |
| 3 | 8.400 / 11.579 | +%3,6 / -%0,5 | -0,2 [-2,5; +2,2] | +0,9 [-1,7; +3,5] | %47,3 / %43,7 | %18,6 / %14,8 |
| 4 (B1) | 7.155 / 10.075 | +%3,8 / -%0,3 | -0,2 [-2,2; +1,9] | -3,4 [-13,7; +4,4] | %45,0 / %41,5 | %18,9 / %15,0 |
| 5 | 7.072 / 9.287 | +%7,2 / +%1,4 | +2,3 [-1,1; +5,2] | -4,0 [-17,6; +4,5] | %46,9 / %42,3 | %16,5 / %14,0 |
| 6 | 6.384 / 8.799 | +%10,4 / +%4,1 | +3,3 [-0,9; +7,5] | +0,4 [-6,3; +6,1] | %48,2 / %44,2 | %15,3 / %13,2 |

- 'Hemen al' (k = 0) kova eşinden anlamlı biçimde geride: -2,7 puan. Kaybeden payı da kova eşinden 5,3 puan fazla.
- Beklendikçe hedefin ortalaması artıyor; k = 6'da +%10,4.
- Eşe göre fark hiçbir k'de alt ucu sıfırın üstüne çıkmıyor; k = 5 ve 6 sıfıra yakın, artı yönde.
- Bu tablo bilgi satırıdır. Seçilen k ancak ayrı ön kayıtla sınanırsa sonuç olur.

## BİLGİ SATIRLARI (karar değil)

| kol | n A / n B | r6 hedef ort / medyan | fark A | fark B | Z6 hedef / A | K6 hedef / A |
|---|---|---|---|---|---|---|
| B1, dibe yakın değil (4 ayda zaten yükselmiş) | 4.737 / 7.190 | +%4,9 / -%1,0 | +0,6 [-2,1; +3,2] | -4,2 [-16,9; +5,9] | %21,3 / %17,4 | %12,3 / %10,8 |
| B1, düşüş -%25..-%40 | 3.526 / 3.333 | +%3,5 / +%1,6 | -1,1 [-2,6; +0,3] | +3,4 [+1,0; +5,6] | %10,2 / %8,0 | %5,8 / %5,2 |
| B1, düşüş -%40..-%60 | 2.353 / 3.751 | +%1,9 / -%1,1 | -2,1 [-4,0; -0,0] | -1,6 [-9,5; +5,0] | %21,8 / %16,9 | %11,2 / %10,1 |
| B1, düşüş < -%60 | 1.276 / 2.991 | +%8,4 / -%9,0 | +6,1 [-0,7; +13,1] | -13,1 [-31,9; +4,1] | %37,5 / %30,9 | %22,1 / %18,3 |
| B1, oynak (oyn60 >= %3) | 2.166 / 4.737 | +%6,0 / -%7,7 | +4,3 [-0,7; +9,1] | -10,5 [-26,8; +3,9] | %33,3 / %30,8 | %20,3 / %18,5 |
| B1, oynak dışı | 4.989 / 5.338 | +%2,9 / +%1,5 | -2,1 [-3,5; -0,7] | +3,0 [+0,1; +6,1] | %12,6 / %8,2 | %6,2 / %5,1 |
| B1, şirket başına ilk satır | 1.504 / 1.881 | +%2,5 / -%1,3 | +0,4 [-3,2; +4,4] | -4,5 [-12,6; +1,5] | %20,2 / %14,5 | %9,6 / %8,2 |
| kırılımla gir (C >= 1,15 x DK ilk ay; k 2..6) | 1.883 / 2.231 | -%0,0 / -%1,8 | -2,7 [-4,4; -1,0] | +0,9 [-0,8; +2,6] | %14,3 / %10,6 | %5,0 / %6,3 |
| 12 aylık dip tanımı (düşüş <= -%30) ile B1 | 4.108 / 6.691 | +%4,9 / +%0,2 | +0,1 [-2,4; +2,4] | -6,3 [-19,7; +4,2] | %19,4 / %15,5 | %11,2 / %9,9 |

Hücre tablosu BULGU TABLOSU'ndadır. Okuma:
- Oynak olmayan ve sığ düşen (-%25..-%40) dipte düşmüş eşe göre küçük bir artı var (+3,0 ve +3,4 puan; alt uç sıfırın üstünde), ama kova eşine göre eksi.
- Kırılımla girmek kova eşinden anlamlı biçimde geride (-2,7 puan).
- Hepsi bilgi satırıdır; ayrı ön kayıt olmadan sonuç değildir.

## COLL VE DGXX (örneklem dışı)

- **COLL**: 30 dip adayı ayı. B1 7 kez ateşledi; 7'sinde r6 ölçüldü; 5'inde 6 ay sonra artıda; 5'inde ilk 3 ayda +%10'luk ay var. B2 3 kez ateşledi.
  - Dip 2016-08, karar 2016-12: r6 -%21.
  - Dip 2017-05, karar 2017-09: r6 +%142.
  - Dip 2018-09, karar 2019-01 (B2): r6 -%32.
  - Dip 2019-07, karar 2019-11: r6 +%1.
  - Dip 2022-05, karar 2022-09 (B2): r6 +%49.
  - Dip 2023-06, karar 2023-10 (B2): r6 +%69.
  - Dip 2025-04, karar 2025-08: r6 +%7,5.
  - Cemal'in üç örneğinin üçü de B1'de ateşliyor. 2022-05 ve 2023-06 kazandırıyor.
  - 2025-04'te '4 ay bekle' kararı 2025-08 ay sonundadır, yani +%30'luk 4. aydan SONRA; girişten sonra r6 +%7,5.
  - Aynı kural COLL'da iki kez de zarar ettirdi (-%21 ve -%32).
- **DGXX**: 17 dip adayı ayı. B1 5 kez ateşledi; 4'ünde r6 ölçüldü:
  - karar 2023-04: -%25;
  - karar 2024-01: -%21;
  - karar 2025-02: +%49;
  - karar 2025-08: +%22;
  - karar 2026-07: ölçülemedi (fiyat 31.08.2026'da kesik).
  - 6 ay sonra artıda 2 / 4; ilk 3 ayda +%10'luk ay 3 / 4. B2 hiç ateşlemedi.
  - 'Hemen al' (k = 0) satırlarında DGXX'in 2022-12 ve 2025-04 diplerinde r6 +%350 ve +%343. Ama aynı kol 2022'de beş kez -%67..-%78 verdi. DGXX çoğu karar gününde L evreninin dışındaydı.

## PLASEBO

- PL-EŞ (her hedefin yerine aynı gün, aynı kovadan Kontrol-A havuzundan rastgele hisse; 500 tekrar):
  - B1: yanlılık -0,19 puan (SE 0,02); 'alt uç > 0' payı %1,4 → **TEMİZ**.
  - B2: -0,11 puan (SE 0,03); %2,2 → **TEMİZ**.
- PL-ŞİRKET (aynı hisse, hedef olmayan ve önceki 12 ayında dip adayı bulunmayan rastgele ay; 200 tekrar):
  - Şirket türü payı B1'de -6,0 puan (std 0,2; 8.896 hedef kullanıldı, uygun ayı olmayan 2.616 hedef düştü).
  - B2'de -6,8 puan (2.728 kullanıldı, 599 düştü).
  - 'Hedef - şirket payı' bilgi olarak B1'de +5,8, B2'de +5,2 puan. Ama bu sayı yanlıdır (Ç366 kural 1): seçilen 'dip adayı olmayan' aylar çoğunlukla aynı şirketin DÜŞÜŞTEN ÖNCEKİ aylarıdır, sonraki 6 ay düşüşü içerir. Şirket türü payı bu yüzden mekanik olarak eksidir. Arınmış fark sonuç olarak okunmaz.

## KALİBRASYON (300 tekrar; PL-EŞ yapısında; r6'ya +5 puan, A ve B farklarına aynı işlevle gömüldü)

- B1: üstünlük yokken yanlış ADAY %0,0. +5 puanın (b) VE (c) ile yakalanma payı %100. Tam ADAY olarak yakalanma %99,3. Sahte hedef n ortancası 6.916.
- B2: yanlış ADAY %0,0; yakalama %100; tam ADAY %88,7; n 2.338.
- Yakalama %80'in üstünde olduğu için tutmayan sonuç TUTMADI okunur, ÖLÇÜLEMEDİ değil.

## SINIRLAR

- **Hayatta kalma**: yalnız bugün yaşayan hisseler var. Batan şirketin dibi 'tutunmaz' ya da hiç gelmez. G ve A'daki gerçek dip payları ve bütün yükseliş payları YUKARI yanlıdır. Hedef ile eş aynı evrenden olduğu için eşli farkın yanlılığı daha küçüktür ama sıfır değildir.
- **Aynı veri**: tanım COLL'a bakılarak yazıldı; COLL örneklem dışıdır ve ayrı tabloda durur.
- **Ölçülemeyen satırlar**:
  - B1'de 11.545 hedefin 4.357'si için kova eşi (Kontrol-A) yok ve 33'ünde r6 tanımsız, bu yüzden A kolu 7.155 satır. Kontrol-B'de 1.437 satır eşsiz, B kolu 10.075 satır.
  - B2'de A 909 eşsiz + 4 r6 tanımsız (2.418); B 442 eşsiz (2.885).
  - A eşi olmayan satırlar daha çok oynak / düşmüş kovalardadır. Bu yüzden A kolu, hedeflerin daha sakin kısmını ölçer. B kolu bu kısmı da kapsar.
  - Kova düzeyi: B1'de A kolunun 4.392 satırı tam kovada (OYN x MOM x LİK), 2.763'ü LİK düşürülmüş kovada; B kolunun 9.244 satırı tam hücrede (OYN x LİK), 831'i yalnız OYN.
- **Dönem**: karar ayları 2014-01 .. 2026-02; 31.08.2026 sonrası yok. 2020-22 hücresinde Kontrol-B aralığı çok geniş (2020 düşüşü ve toparlanması).
- **Piyasa**: yalnız ABD; BIST ve Avrupa ölçülmedi.

## KONTROL LİSTESİ

K1-K13 EVET, K14 UYGULANMAZ. Kanıt IZ_ARA7_DIP_KONTROL.md'dedir. Her komutun başında `IZ_KARNE.ik_kontrol_kapisi` çağrıldı. Koşu sırası:
1. etiket (getirisiz; elle doğrulama 8 / 8 eşit);
2. test: sentetik geçti; kesme testi 2019-06-28 (85.797 satır), 2021-12-31 (137.248) ve 2024-11-29 (204.326) kesimlerinde fark 0, yalnız-tam / yalnız-kesik 0;
3. kalibrasyon;
4. plasebo;
5. kos (bir kez; ikinci koşu kodla reddedilir).

K11 yeniden üretim: satır dosyasından B1 ve B2'nin FA_r6 ve FB_r6 ortalamaları, n, YUK3, K6, Z6 ve POZ6 eşit üretildi (aşağıda HATA 1).

## HATA

1. **K11 denetim satırında alt küme hatası (kod; sonuç değişmiyor).** sonuc.json `yeniden_uretim.B*.esit = false` yazıyor. Nedeni denetim kodu: YUK3 payını FA_r6 tanımlı satırlarda hesaplıyor (B1 7.155 satır → %44,78). Mutlak tez ise FA_YUK3 tanımlı satırlarda hesaplıyor (7.221 satır → %45,01); r6 için 6 ay ileri gerekir, YUK3 için 3 ay. Satır dosyasından aynı alt kümeyle yeniden hesaplanınca B1 %45,0076 / %45,0076 ve B2 %41,4986 / %41,4986 eşit; FA_r6, FB_r6, n, K6, Z6 ve POZ6 farkları da eşit. kos yeniden koşulmadığı için json'daki 'false' alanı yerinde bırakıldı; doğru okuma budur.
2. **SAPMA (okuma; iş tanımında boşluk, en dar okuma):** (f) 'hiçbir hücrede üst uç < 0 değil' iki kontrolde de (A ve B) denetlendi.
3. **SAPMA (okuma):** L evreni şartı yalnız karar gününde (tK) arandı, dip ayında aranmadı.
4. **SAPMA (okuma):** Kontrol-B'nin 'son 4 ay' şartı k profilinde de D-3 .. D (karar ayı dahil son 4 ay) olarak uygulandı.
5. **SAPMA (okuma):** kalibrasyonda B farkı, seçilen satırın kendi B hücresinden alındı.
6. **SAPMA (okuma):** PL-ŞİRKET'te uygun ayı olmayan hedefler düştü (B1 2.616, B2 599).
7. **Yorum hatası olmasın diye not:** PL-ŞİRKET'in 'arınmış' farkı (+5,8 puan) bulgu değildir. Plasebo ayları şirketin düşüşünden önceki dönemleri seçiyor (yukarıda PLASEBO). İş tanımının bu satırı ('hedef - şirket payı') bu olayda yanlı bir sayı üretir. Bu adı konmuş bir iş tanımı kusurudur.
8. **Geliştirme sırasında düzeltilen kod hataları** (gerçek koşudan önce): d7_pl_hazir'de artık yer tutucu satır kaldırıldı. Kesme testinde ay sınırı T1-2'den T1-1'e alındı (son ay da karşılaştırılsın). Kuru koşuda elle fark denetimi, farkı tanımlı satırlara taşındı.

## ÖNERİLEN DEFTER KAYDI (taslak; yalnız ana model yazar)

Ç? (9 Aralık 2026) İZ ARAMA DEVRİ 6, DİP + OYALANMA + AL (COLL sözünün 2. yöntemi; ön kayıt ab25f66; kod arastirma_cikti/iz_ara/iz_ara7_dip.py; rapor IZ_ARA7_DIP_RAPOR.md). ABD L evreni, 2014-01 .. 2026-02.

GERİYE: gerçek diplerin (6.891) %45'i 1 ayda, %80'i 3 ayda dipten +%30'a çıktı. V dönüş (21 günde düşüşün yarısı geri) %16,5. Eski tepeye 12 ayda dönen %58. Dibi önceden bilen bakış; yalnız yaşayan hisseler; yukarı yanlı.

ANINDA: dip görünen ayın %18,5'i gerçek dip; 4 ay tutununca %56, 6 ayda %63. Gerçek dipten önce hisse başına ortanca 2 yanlış aday.

İLERİYE:
- B1 (dip 4 ay tutundu; n 11.545; A eşli 7.155): 6 ayda +%3,8 / kova eşi +%4,0; fark -0,2 puan [-2,2; +1,9]; düşmüş eşe göre -3,4 [-13,7; +4,4]; medyan fark -4,1; Z6 +3,9 puan fazla. TUTMADI.
- B2 (B1 + dibe yakın; 3.331): -1,6 [-3,3; +0,2] ve -1,3 [-4,7; +1,4]. TUTMADI.
- Kalibrasyonla +5 puan %100 yakalanırdı; plasebo temiz.
- MUTLAK TEZ: 4 ay tutunan dipte ilk 3 ayda +%10'luk ay %45 (kova eşi %42); 6 ayda artıda %49 (eş %51). Tutmuyor.
- k profili: 'hemen al' kova eşinden -2,7 puan geride; k = 5 - 6 +2,3 / +3,3 (anlamsız; bilgi).

COLL: B1 7 kez ateşledi; 5'i artıda (2017 +%142, 2022 +%49, 2023 +%69), 2 zarar (-%21, -%32). 2025-04 dipte karar sıçramadan sonra. DGXX: 4 ölçülende 2 artı.

KARAR: İZ DEĞİL (güç yeterli: n 7.155 / 2.418, yakalama %100). Bu, '4 ay tutunan dipten al' kuralı için bir hükümdür; 'dipten sonra yükseliş olmuyor' hükmü değildir. Dipten sonraki yükseliş geriye bakışta gerçek (G), ama karar anında dibin gerçek olup olmadığı bilinmiyor ve tutunan dip eşinden iyi değil.

HATA: K11 denetim satırı YUK3'ü yanlış alt kümede karşılaştırdı (sonuç değişmiyor); PL-ŞİRKET 'arınmış fark' bu olayda yanlı (düşüş öncesi ayları örnekler). İleri test: aynı komut 2027 verisiyle.
