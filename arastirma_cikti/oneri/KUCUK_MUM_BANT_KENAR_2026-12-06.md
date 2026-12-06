# Küçük mum: BANT penceresinde kenar ölçüleri (2026-12-06)

Sürüm: kucuk_mum_bant_kenar 1.0 (2026-12-06) · iş tanımı (ön kayıt) KUCUK_MUM_BANT_ORNEK_IS_TANIMI_EK2_2026-12-06.md (4fc9e4f) · BETİMLEME: kapı / eşik yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet yok.

SINIR: 5 kör ✓; bu 32 sayfa DÖRDÜNCÜ kez ölçü seçiminde kullanılıyor (Ç341, Ç345, kenar ve piksel betimleri); AUC'ler temiz sınav değildir.

## Yapay sağlama: GEÇTİ (18 / 18)

Kenar betiminin (i) ve (iv) kurguları; pencere = kenar penceresi (104 + 12). BK1 / BK2 / BK3 / BK5 kenar betiminin kn_pencere değerleriyle birebir aynı; BK_PAY (i) 1, (iv) 0.

## AUC (✓ / ✗; n >= 10 ve ölçü hesaplanabilen sayfalar)

Bootstrap %95 sınıf içi (2.000; tohum 20261214). BK3: etiket permütasyonu p (5.000). Ötekiler: yedisinin 'en büyüğü' permütasyonu ve tek adım maxT düzeltmeli p. Yön: BK1 - BK5 ön kayıttan; BK_PAY ve ORAN büyük, M9 ve M7 küçük (ön kayıtta yazılı değil; alt ajanın seçimi, Ç341'deki okumaya göre).

| ölçü | yön | n ✓ / ✗ | AUC | bootstrap %95 | p |
|---|---|---|---|---|---|
| BK3 | K | 4 / 20 | 0,38 | [0,04; 0,74] | 0,7974 (etiket perm.) |
| BK1 | K | 5 / 20 | 0,47 | [0,13; 0,82] | 0,9826 (maxT düzeltmeli) |
| BK2 | K | 4 / 20 | 0,31 | [0,05; 0,66] | 1,0000 (maxT düzeltmeli) |
| BK5 | B | 4 / 20 | 0,64 | [0,21; 0,95] | 0,6207 (maxT düzeltmeli) |
| BK_PAY | B | 5 / 20 | 0,68 | [0,44; 0,88] | 0,4667 (maxT düzeltmeli) |
| ORAN | B | 4 / 20 | 0,58 | [0,24; 0,89] | 0,7926 (maxT düzeltmeli) |
| M9_INCELIK | K | 4 / 18 | 0,86 | [0,68; 0,99] | 0,0428 (maxT düzeltmeli) |
| M7_KONUM104 | K | 4 / 20 | 0,81 | [0,49; 1,00] | 0,0916 (maxT düzeltmeli) |

- Yedi ikincil ölçünün en büyük AUC'si: M9_INCELIK 0,86; 'en büyüğü' permütasyon p = 0,0428.
- KARAR ETİKETİ: BU ETİKETLERLE AYIRMIYOR (BK3).
- Bant kısa (n < 10; ölçülmedi): s.3 (R, ✗, n 2), s.12 (R, ✗, n 5), s.22 (R, ✗, n 4), s.25 (R, ✗, n 8), s.26 (R, ✗, n 3), s.27 (R, ✗, n 1), s.29 (R, ✗, n 9).

## Cemal'in üç hücresi

| düzen sırası | sayfa | kol | etiket | n | K | BK1 | BK2 | BK3 | BK5 | BK_PAY | M9 | M7 | M10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 16 | S | ✓ | 28 | 23 | 0,86 | 0,74 | 0,86 | 0,79 | 0,11 | 0,24 | 0,29 | -0,41 |
| 4 | 4 | G | ✗ | 16 | 7 | 0,97 | 0,94 | 0,97 | 0,68 | 0,00 | 0,34 | 0,67 | 1,07 |
| 27 | 15 | S | ✗ | 10 | 7 | 0,99 | 0,96 | 0,99 | 0,71 | 0,20 | 0,53 | 0,77 | 0,64 |

## BK3'e göre sıralı sayfa tablosu (küçükten büyüğe; ad / tarih yok)

| sıra | sayfa | kol | etiket | n | K | BK1 | BK2 | BK3 | BK5 | BK_PAY | ORAN | M9 | M7 | M10 | durum |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 20 | S | ✗ | 10 | 8 | 0,67 | 0,62 | 0,67 | 0,74 | 0,30 | 0,80 | 0,19 | 0,54 | -0,97 | ok |
| 2 | 23 | S | ✗ | 10 | 8 | 0,78 | 0,73 | 0,78 | 0,82 | 0,40 | 0,80 | 5,00 | 0,95 | 1,59 | ok |
| 3 | 31 | G | ✗ | 15 | 9 | 0,78 | 0,80 | 0,80 | 0,82 | 0,33 | 0,60 | 0,60 | 0,87 | -1,35 | ok |
| 4 | 21 | S | ✗ | 16 | 7 | 0,73 | 0,81 | 0,81 | 0,69 | 0,31 | 0,44 | - | 0,95 | 2,15 | ok |
| 5 | 16 | S | ✓ | 28 | 23 | 0,86 | 0,74 | 0,86 | 0,79 | 0,11 | 0,82 | 0,24 | 0,29 | -0,41 | ok |
| 6 | 8 | G | ✗ | 17 | 9 | 0,94 | 0,89 | 0,94 | 0,67 | 0,00 | 0,53 | 0,55 | 0,66 | -1,67 | ok |
| 7 | 30 | S | ✗ | 10 | 8 | 0,95 | 0,69 | 0,95 | 0,68 | 0,30 | 0,80 | 0,41 | 0,56 | 1,29 | ok |
| 8 | 4 | G | ✗ | 16 | 7 | 0,97 | 0,94 | 0,97 | 0,68 | 0,00 | 0,44 | 0,34 | 0,67 | 1,07 | ok |
| 9 | 17 | S | ✗ | 14 | 12 | 0,97 | 0,66 | 0,97 | 0,64 | 0,07 | 0,86 | 0,46 | 0,65 | -0,71 | ok |
| 10 | 13 | S | ✓ | 17 | 10 | 0,98 | 0,98 | 0,98 | 0,70 | 0,29 | 0,59 | 0,41 | 0,75 | -1,18 | ok |
| 11 | 15 | S | ✗ | 10 | 7 | 0,99 | 0,96 | 0,99 | 0,71 | 0,20 | 0,70 | 0,53 | 0,77 | 0,64 | ok |
| 12 | 5 | G | ✗ | 10 | 6 | 1,00 | 0,79 | 1,00 | 0,68 | 0,00 | 0,60 | 0,26 | 0,32 | -1,24 | ok |
| 13 | 24 | S | ✗ | 15 | 8 | 1,02 | 0,87 | 1,02 | 0,63 | 0,27 | 0,53 | 0,56 | 0,50 | -0,21 | ok |
| 14 | 6 | S | ✗ | 26 | 12 | 1,04 | 1,00 | 1,04 | 0,69 | 0,04 | 0,46 | 0,97 | 0,77 | -0,70 | ok |
| 15 | 10 | G | ✗ | 10 | 2 | 0,95 | 1,05 | 1,05 | 0,56 | 0,00 | 0,20 | 0,57 | 0,61 | 1,59 | ok |
| 16 | 18 | R | ✗ | 17 | 4 | 0,83 | 1,06 | 1,06 | 0,54 | 0,24 | 0,24 | 0,51 | 0,77 | -1,64 | ok |
| 17 | 28 | S | ✗ | 14 | 5 | 1,08 | 1,12 | 1,12 | 0,58 | 0,14 | 0,36 | 0,54 | 0,71 | -0,68 | ok |
| 18 | 7 | G | ✗ | 10 | 5 | 1,12 | 0,95 | 1,12 | 0,54 | 0,00 | 0,50 | 0,42 | 0,61 | 1,58 | ok |
| 19 | 11 | S | ✗ | 16 | 9 | 1,16 | 0,75 | 1,16 | 0,61 | 0,06 | 0,56 | 0,16 | 0,28 | -1,61 | ok |
| 20 | 32 | S | ✗ | 24 | 10 | 1,23 | 1,03 | 1,23 | 0,55 | 0,08 | 0,42 | 0,50 | 0,60 | -1,50 | ok |
| 21 | 2 | S | ✓ | 12 | 7 | 1,25 | 1,20 | 1,25 | 0,71 | 0,25 | 0,58 | 0,11 | 0,19 | 0,20 | ok |
| 22 | 14 | S | ✗ | 12 | 7 | 1,36 | 0,96 | 1,36 | 0,51 | 0,00 | 0,58 | - | 0,91 | 1,73 | ok |
| 23 | 1 | G | ✗ | 15 | 8 | 1,36 | 1,24 | 1,36 | 0,61 | 0,00 | 0,53 | 0,29 | 0,23 | 1,19 | ok |
| 24 | 9 | G | ✓ | 23 | 6 | 1,66 | 1,07 | 1,66 | 0,27 | 0,04 | 0,26 | 0,27 | 0,16 | 2,00 | ok |
| 25 | 3 | R | ✗ | 2 | 0 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |
| 26 | 12 | R | ✗ | 5 | 0 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |
| 27 | 19 | S | ✓ | 29 | - | 0,59 | - | - | - | 0,66 | - | - | - | - | ok |
| 28 | 22 | R | ✗ | 4 | 0 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |
| 29 | 25 | R | ✗ | 8 | 3 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |
| 30 | 26 | R | ✗ | 3 | 0 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |
| 31 | 27 | R | ✗ | 1 | 0 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |
| 32 | 29 | R | ✗ | 9 | 6 | - | - | - | - | - | - | - | - | - | bant kısa (n < 10) |

## Notlar

- Bant her sayfada kucuk_mum_bant.bt_bant ile yeniden hesaplandı ve BANT koşusunun sonucu (n, bant başı) ile birebir denetlendi.
- M9, M7, M10: kucuk_mum_kor_betim.kb_olcu(w, bant başı, t) çağrıldı (yeniden yazılmadı); kb_olcu'nun skalası S bant başından önceki 156 hafta (en az 52), yoksa ölçü boş.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; taban etiket permütasyonu |
| K2 | geleceğe bakma | EVET | Sayfalar T'de fiziksel kesik; bk_olcu ve bt_bant yalnız [: t + 1] okur; KENAR / HİSSE bant öncesinden |
| K3 | geçerli bar | EVET | Hacim > 0 ve H > L olmayan hafta pencereden ve KENAR / HİSSE'den atılır |
| K4 | tekilleştirme | EVET | Ayrı sayfalar; sınıf içi bootstrap |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |
| K6 | veri birimi | EVET | Oranlar birimsiz; kaynakla aynı kip |
| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem görenler; sonuç yalnız bu sayfalar için |
| K8 | örneklem ve dönem | EVET | ✓ n <= 5; sayfalar dördüncü kez kullanılıyor; çoklu deneme düzeltmesi; bulgu denmez |
| K9 | ön kayıt | EVET | EK 2 4fc9e4f koşudan önce commit'li; kos kod sha'sını sağlamayla denetler; ön kayıtta yazılmayan yönler raporda açık |
| K10 | ayrıştırma | EVET | Anahtar sha (kb_veri); bant BANT koşusuyla birebir; üç hücre BANT koşusundaki düzen sırası eşlemesi |
| K11 | yeniden üretim | EVET | İki sayfa bağımsız betikle (BITTI_BANT_KENAR.md) |
| K12 | ifade | EVET | Karar etiketi ön kayıt sözcükleriyle |
| K13 | süreç | EVET | Çakışma kapısı; yasak / commit'li dosyalar değişmedi; anahtarlar açılmadı; ağ yok; commit yok |
| K14 | boyut | UYGULANMAZ | Öneri yok |

## HATA

- Yok.
