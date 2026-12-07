# KÜÇÜK MUM ZEMİN (v2 çalışma tanımı): TEHOL + BAKILMAMIŞ BIST HİSSELERİ (2026-12-07)

İş tanımı (ön kayıt): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_2026-12-07.md (4a55438). Kod: arastirma_cikti/oneri/kucuk_mum_zemin.py. ÇALIŞMA TANIMIDIR, geçerli dedektör DEĞİL; eşik oynatılmadı; getiri / isabet / bölgeden sonraki hareket ölçülmedi, yazılmadı.

Kod sha256 75aad7586c043025d511bc4fa89af7ce90cd089341fcd866eb6f2e252300f9eb; TEHOL fiyat sha256 5087c520fb0c05891ab2fb384997314cde2ec9aad1d7d57a5a9dfdeb82428625; yeni hisse fiyat sha256 6e91a81307dc6b2aa9bb9ecef6d7569e7ead30509e746997d83c6de6eb1f3a33; csv sha256 18a1232b08eae984c95fc43b4907efbf3c5dc768b2b56f76231ea7e5b19ea2c6.

## 1. Yapay test (§4)

- GEÇTİ: (i) ZEMİN: tek geçerli bölge 301 .. 330, n 30, küçük 30
  - bulunan: geçerli [{'ilk_1': 301, 'son_1': 330, 'n': 30, 'kucuk': 30}]; aday []
- GEÇTİ: (ii) AYNI BOY: bölge 0, aday 0
  - bulunan: geçerli []; aday []
- GEÇTİ: (iii) AŞAĞI KAYAN: geçerli 0; 1 aday, 'dip savunması'ndan kalır
  - bulunan: geçerli []; aday [{'ilk_1': 301, 'son_1': 330, 'n': 30, 'kucuk': 30, 'neden': ['dip savunması', 'iniş']}]
- GEÇTİ: (iv) TIRMANIŞ: geçerli 0; 1 aday, 'tırmanış'tan kalır
  - bulunan: geçerli []; aday [{'ilk_1': 301, 'son_1': 330, 'n': 30, 'kucuk': 30, 'neden': ['tırmanış']}]
- GEÇTİ: (v) İKİ PARÇA: tek geçerli bölge 301 .. 335, n 35, küçük 30
  - bulunan: geçerli [{'ilk_1': 301, 'son_1': 335, 'n': 35, 'kucuk': 30}]; aday []
- GEÇTİ: (vi) ÇÖKÜŞ SONRASI: bölge 0, aday 0
  - bulunan: geçerli []; aday []
- GEÇTİ: (vii) KESME: 25 t'de kesik durum = tam durum; sızıntılı kopyada (REF t + 5'e kadar) fark > 0
  - dürüst kesme fark 0 / 25; sızıntılı kopya fark 1 / 25

## 2. TEHOL (§5.1)

- veri: 2025-10-13 DÜZELTME (bb_duzelt) ln -0,661 f 0,505444

| periyot | mum | geçerli bölge | aday | kapladığı mum payı |
|---|---|---|---|---|
| haftalik | 721 | 3 | 13 | 0,058 |
| gunluk | 3422 | 2 | 55 | 0,029 |

### TEHOL haftalik: geçerli bölgeler

| no | ilk | son | n | küçük | REF | ilk geçerli | devam | BG ilk / son | tepe / düzlük | a / REF |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 | 2019-04-26 | 2019-08-02 | 15 | 10 | 0,0043 | 2019-06-28 | 0 | 0,440 / 0,091 | 7,5 | 0,40 |
| H2 | 2025-05-09 | 2025-08-15 | 15 | 8 | 1,2358 | 2025-07-11 | 0 | 1,836 / 0,438 | 4,2 | 0,47 |
| H3 | 2026-01-16 | 2026-04-03 | 12 | 8 | 5,2400 | 2026-03-20 | 1 | 1,125 / 1,433 | 4,2 | 0,28 |

Aday (geçersiz) 13: ilk kaldığı şarta göre n < 10 10, küçük < n / 2 3.

### TEHOL gunluk: geçerli bölgeler

| no | ilk | son | n | küçük | REF | ilk geçerli | devam | BG ilk / son | tepe / düzlük | a / REF |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 2024-10-08 | 2024-10-22 | 11 | 10 | 0,1213 | 2024-10-21 | 0 | 1,728 / 1,070 | 34,1 | 0,21 |
| G2 | 2025-03-25 | 2025-08-08 | 88 | 49 | 0,8871 | 2025-06-02 | 3 | 0,388 / 0,288 | 1,7 | 0,38 |

Aday (geçersiz) 55: ilk kaldığı şarta göre küçük < n / 2 14, n < 10 38, dip savunması 1, tırmanış 2.

## 3. Cemal'in 13 işaretiyle karşılaştırma

| öğe | karar | öğe periyodu | bakılan | kesişen / öğe mum | ZEMİN bölgesi | yoksa |
|---|---|---|---|---|---|---|
| H1 | OLUMSUZ | haftalik | haftalik | 0 / 36 | - | aday: 2015-04-03 .. 2015-09-25 n 26 küçük 5: küçük < n / 2 |
| H1 | OLUMSUZ | haftalik | gunluk | 0 / 164 | - | aday: 2015-01-02 .. 2015-08-07 n 148 küçük 54: küçük < n / 2, dip savunması |
| H2 | OLUMSUZ | haftalik | haftalik | 0 / 16 | - | hiç başlamadı; en küçük a / REF_t 1,00 |
| H2 | OLUMSUZ | haftalik | gunluk | 0 / 76 | - | aday: 2016-03-09 .. 2017-01-02 n 205 küçük 67: küçük < n / 2 |
| H3 | OLUMSUZ | haftalik | haftalik | 0 / 25 | - | aday: 2021-06-25 .. 2021-12-03 n 24 küçük 9: küçük < n / 2 |
| H3 | OLUMSUZ | haftalik | gunluk | 0 / 119 | - | aday: 2021-11-12 .. 2021-12-14 n 23 küçük 4: küçük < n / 2; 2022-01-12 .. 2022-02-21 n 29 küçük 5: küçük < n / 2 |
| H4 | KARMA | haftalik | haftalik | 0 / 11 | - | aday: 2023-06-30 .. 2023-06-30 n 1 küçük 1: n < 10 |
| H4 | KARMA | haftalik | gunluk | 0 / 49 | - | aday: 2023-07-20 .. 2023-09-05 n 33 küçük 14: küçük < n / 2 |
| SENIN_KUTUN_2 (TEHOL_CEMAL_2026) | OLUMLU | haftalik | haftalik | 10 / 10 | H3 2026-01-16 .. 2026-04-03 |  |
| SENIN_KUTUN_2 (TEHOL_CEMAL_2026) | OLUMLU | haftalik | gunluk | 0 / 45 | - | aday: 2026-01-26 .. 2026-04-03 n 49 küçük 32: tırmanış |
| G23 | OLUMSUZ | gunluk | gunluk | 0 / 13 | - | hiç başlamadı; en küçük a / REF_t 0,49 |
| G23 | OLUMSUZ | gunluk | haftalik | 0 / 3 | - | hiç başlamadı; en küçük a / REF_t 0,54 |
| G24 | OLUMLU | gunluk | gunluk | 0 / 26 | - | aday: 2024-11-25 .. 2024-12-03 n 7 küçük 5: n < 10, dip savunması, iniş |
| G24 | OLUMLU | gunluk | haftalik | 0 / 6 | - | aday: 2024-10-18 .. 2024-12-13 n 9 küçük 7: n < 10 |
| G25 | OLUMLU | gunluk | gunluk | 13 / 13 | G2 2025-03-25 .. 2025-08-08 |  |
| G25 | OLUMLU | gunluk | haftalik | 4 / 4 | H2 2025-05-09 .. 2025-08-15 |  |
| G26 | OLUMLU | gunluk | gunluk | 10 / 10 | G2 2025-03-25 .. 2025-08-08 |  |
| G26 | OLUMLU | gunluk | haftalik | 3 / 3 | H2 2025-05-09 .. 2025-08-15 |  |
| G27 | SILKELEME (hüküm yok) | gunluk | gunluk | 0 / 17 | - | aday: 2026-01-26 .. 2026-04-03 n 49 küçük 32: tırmanış |
| G27 | SILKELEME (hüküm yok) | gunluk | haftalik | 4 / 4 | H3 2026-01-16 .. 2026-04-03 |  |
| G28 | OLUMSUZ | gunluk | gunluk | 0 / 11 | - | hiç başlamadı; en küçük a / REF_t 0,57 |
| G28 | OLUMSUZ | gunluk | haftalik | 0 / 3 | - | hiç başlamadı; en küçük a / REF_t 1,34 |
| G29 | OLUMSUZ | gunluk | gunluk | 0 / 16 | - | hiç başlamadı; en küçük a / REF_t 0,67 |
| G29 | OLUMSUZ | gunluk | haftalik | 0 / 5 | - | hiç başlamadı; en küçük a / REF_t 0,39 |
| TEHOL_B02 | (söz yok; Cemal'in kutusu) | haftalik | haftalik | 0 / 10 | - | aday: 2024-10-18 .. 2024-12-13 n 9 küçük 7: n < 10 |
| TEHOL_B02 | (söz yok; Cemal'in kutusu) | haftalik | gunluk | 11 / 49 | G1 2024-10-08 .. 2024-10-22 |  |

## 4. Yeni hisseler (§5.2)

- Evren sektor_BIST.csv 583 sembol; dışlanan 197 (kaynaklar: {'fiyat_uzun': 23, 'kor1': 51, 'kor2': 106, 'kor3': 259, 'ks_elle': 13, 'json_ad': 17}); kalan 386; tohum 20261207 sırasıyla 6 deneme; alınan: KFEIN, ASUZU, TCELL, ISFIN, HEDEF, YBTAS.
- Alınmayan (geçerli mum < 750 ya da hata): yok.

| hisse | periyot | mum | geçerli bölge | aday | kapladığı pay |
|---|---|---|---|---|---|
| KFEIN | gunluk | 2134 | 1 | 33 | 0,015 |
| KFEIN | haftalik | 447 | 0 | 6 | 0,000 |
| ASUZU | gunluk | 3478 | 3 | 56 | 0,014 |
| ASUZU | haftalik | 727 | 0 | 19 | 0,000 |
| TCELL | gunluk | 3483 | 1 | 48 | 0,003 |
| TCELL | haftalik | 727 | 0 | 14 | 0,000 |
| ISFIN | gunluk | 3484 | 3 | 54 | 0,131 |
| ISFIN | haftalik | 727 | 0 | 14 | 0,000 |
| HEDEF | gunluk | 1245 | 2 | 25 | 0,021 |
| HEDEF | haftalik | 264 | 0 | 4 | 0,000 |
| YBTAS | gunluk | 2247 | 5 | 26 | 0,127 |
| YBTAS | haftalik | 614 | 0 | 10 | 0,000 |

Veri düzeltmeleri (yeni hisseler):
- ISFIN 2019-03-18: DÜZELTME (ln -0,280; f 0,907660)
- YBTAS 2013-04-03: VERİ BOŞLUĞU (ln -0,426)
- YBTAS 2013-06-24: VERİ BOŞLUĞU (ln -0,306)

## 5. Kesme denetimi (§5.3)

- TEHOL gunluk: 50 rastgele t; fark 0
- TEHOL haftalik: 50 rastgele t; fark 0
- KFEIN gunluk: 50 rastgele t; fark 0
- KFEIN haftalik: 50 rastgele t; fark 0

## 6. Taban (§5.4; bilgi)

- TEHOL günlük b ve getiri sırası karıştırılmış kopya (tohum 7): 3422 mum, geçerli bölge 0, aday 67, kapladığı pay 0,000 (gerçek TEHOL günlük: 0,029).

## 7. PDF

/home/user/col_yolu/arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_2026-12-07.pdf (16 sayfa, 0,24 MB; sha256 61f80a65e5c376929112fb38414b7f736c947d6cfcc2a1af073e6b6da92b9c9d); metin taraması {'eposta': False, 'kullanici': False, 'getiri': False}.

- s.1: kapak
- s.2: T1 TEHOL haftalik 2019-04-26 .. 2019-08-02 (kod H1; n 15, küçük 10)
- s.3: T2 TEHOL haftalik 2025-05-09 .. 2025-08-15 (kod H2; n 15, küçük 8)
- s.4: T3 TEHOL haftalik 2026-01-16 .. 2026-04-03 (kod H3; n 12, küçük 8)
- s.5: T4 TEHOL gunluk 2024-10-08 .. 2024-10-22 (kod G1; n 11, küçük 10)
- s.6: T5 TEHOL gunluk 2025-03-25 .. 2025-08-08 (kod G2; n 88, küçük 49)
- s.7: N1 KFEIN gunluk 2020-05-11 .. 2020-06-29 (kod G1; n 33, küçük 18)
- s.8: N2 ASUZU gunluk 2016-03-04 .. 2016-03-25 (kod G2; n 16, küçük 8)
- s.9: N3 ASUZU gunluk 2020-05-12 .. 2020-06-05 (kod G3; n 16, küçük 8)
- s.10: N4 TCELL gunluk 2026-03-19 .. 2026-04-02 (kod G1; n 10, küçük 5)
- s.11: N5 ISFIN gunluk 2020-04-06 .. 2020-05-07 (kod G2; n 22, küçük 13)
- s.12: N6 ISFIN gunluk 2023-11-06 .. 2025-07-23 (kod G3; n 426, küçük 216)
- s.13: N7 HEDEF gunluk 2022-09-16 .. 2022-10-07 (kod G1; n 16, küçük 11)
- s.14: N8 HEDEF gunluk 2023-11-06 .. 2023-11-17 (kod G2; n 10, küçük 5)
- s.15: N9 YBTAS gunluk 2023-12-26 .. 2024-01-19 (kod G3; n 18, küçük 10)
- s.16: N10 YBTAS gunluk 2025-08-12 .. 2025-09-01 (kod G4; n 15, küçük 8)

Levhalar: /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin/levha_ZEMIN_01.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin/levha_ZEMIN_02.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin/levha_ZEMIN_03.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin/levha_ZEMIN_04.png

## KONTROL LİSTESİ (K1 - K14)

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | Betim / çalışma tanımı; karşılaştırma ölçümü yok; taban (§5.4) yalnız bilgi |
| K2 | geleceğe bakma | EVET | zm_tara t'de yalnız [0 .. t]; kesme denetimi §5 fark 0; yapay (vii) sızıntılı kopya fark verdi |
| K3 | geçerli bar | EVET | hacim > 0 ve H > L (zm_seriler); hacim 0 önceki satır = veri boşluğu (düzeltme yok) |
| K4 | tekilleştirme | EVET | bölgeler ayrık; DEVAM kuralı aynı düzlüğü tek bölge sayar (yapay v) |
| K5 | giriş fiyatı | UYGULANMAZ | getiri yok |
| K6 | veri birimi | EVET | TEHOL bb_duzelt (2025-10-13); yeni hisselerde mutlak ln > 0,25 günleri düzeltme / veri boşluğu ayrımıyla (rapor §4) |
| K7 | hayatta kalma | EVET | evren bugünün sektor_BIST.csv listesi (batanlar yok); çalışma örneği, sonuç genellenmez |
| K8 | örneklem ve dönem | EVET | TEHOL + 6 hisse; 'bulgu' denmez; Cemal'in 13 işareti tek tek listelendi |
| K9 | ön kayıt | EVET | iş tanımı 4a55438 koşudan önce commit'li; sayılar oynatılmadı |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok (Yahoo fiyat) |
| K11 | yeniden üretim | EVET | PDF bölgeleri kos sonucuyla yeniden hesaplanıp karşılaştırıldı (aynı değilse PDF durur) |
| K12 | ifade | EVET | 'çalışma tanımı / onay seti değil'; getiri sözü yok (PDF metin taraması) |
| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar değişmedi (git: değişiklik yok); e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |

## HATA

- Rapor ilk koşusunda K6 satırındaki '|ln|' yazımı markdown tablosunu bozdu (13. işteki hatanın tekrarı); 'mutlak ln' yazıldı, test + kos yeniden koşuldu.
- Yapay (vii) sızıntılı kopya farkı yalnız 1 / 25 t'den (t = 301, bölge başlangıcı) geldi: tanımda REF yalnız başlangıçta kullanıldığı için sızıntı çoğu t'de görünmez; denetimin gücü seçilen t'lere bağlı (beklenti tuttu, değiştirilmedi).

## ÖNERİ (tanım değiştirilmedi; yeni ön kayıt ister)

- ADI KONMUŞ KUSUR (DEVAM zinciri): aradaki küçük olmayan mumlar üye sayıldığı için bölgenin [min L; max H] aralığı her devamda genişler ve donmuş REF eski fiyat düzeyinde kalır (fiyat yükseldikçe 0,50 x REF eşiği göreli olarak gevşer); ISFIN günlük G3 bu yüzden 2023-11-06 .. 2025-07-23, 426 mum (iki tepe dahil) tek bölge oldu. Yeni ön kayıtla: devam aralığı yalnız küçük mumlardan ya da ilk geçerli andaki aralıkla dondurulsun; bölge boyu / aralık tavanı.
- GÖZLEM (TEHOL haftalık T3 = Cemal'in 2026 kutusu 10 / 10): bölge çöküşün son büyük kırmızı mumlarını tolere edilen üye olarak içeriyor (kutu tepesi çöküş mumundan); Cemal'in kutusu bunları dışarıda bırakıyor. Günlükte aynı dönem 'tırmanış'tan kalıyor (aday 2026-01-26 .. 2026-04-03).
- GÖZLEM: 6 yeni hissenin hiçbirinde haftalık geçerli bölge yok (aday 4 - 19); TEHOL'de Cemal'in OLUMLU G24 ve B02 kutusu haftalıkta n 9 ile 'n < 10'dan, günlükte G24 n 7 ile kalıyor.
