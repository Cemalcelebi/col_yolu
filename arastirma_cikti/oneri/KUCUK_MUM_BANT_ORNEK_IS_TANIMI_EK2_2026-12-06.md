# KÜÇÜK MUM BANT ÇALIŞMA ÖRNEĞİ, İŞ TANIMI EK 2 (6 Aralık 2026 gece): BANT PENCERESİNDE KENAR ÖLÇÜLERİ

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. KUCUK_MUM_BANT_ORNEK_IS_TANIMI_2026-12-06.md (+ EK 1) ve KUCUK_MUM_KENAR_BETIM_IS_TANIMI_2026-12-06.md'nin devamıdır; oradaki tanımlar aynen geçerlidir.

## Neyi neden yanlış bulduk
BANT koşusunun sonucu (ana modelin göz kapısı, levha 1): yeni kutu Cemal'in "1" bölgesini bütün olarak tutuyor (kör s.16: 28 mum, 23 küçük), ama Cemal'in "çok anlamsız" dediği yeri de bölge sayıyor (kör s.4: 16 mum, 7 küçük); BÖLGE = evet ✓ 4 / 5, ✗ 18 / 27: bant kutuyu doğru KURUYOR ama iyi bölgeyi kötüden AYIRMIYOR. PDF bu yüzden Cemal'e GÖNDERİLMEDİ.
Adı konmuş kusur: kenar betimi (Y1, Y3, BARIZ_050) kodun 9 mumluk DİLİMİ üstünde ölçülmüştü; dilimin "kenarı" (önceki 26 hafta) çoğu sayfada aynı tabanın kendisiydi (kör s.16'da BARIZ_050 = 0 / 9). Cemal'in "kenarından bariz ayrılır, mumların büyük kısmı bariz küçük" sözü BÜTÜN bölge (bant) için sınanmalı: kenar = banttan hemen önceki mumlar.

## Ölçüler (ön kayıt; değişmez)
Pencere = BANT penceresi (n hafta; t'de biter). Yalnız n >= 10 olan sayfalar ölçülür (ötekiler "bant kısa" diye ayrı sayılır).
KENAR = bandın ilk haftasından hemen önceki 26 geçerli hafta (az ise boş); HİSSE = bandın ilk haftasından önceki 104 geçerli hafta (en az 52; az ise boş).
- BK1 = Q75(bant b) / ortanca(KENAR b). Yön: KÜÇÜK.
- BK2 = Q75(bant b) / ortanca(HİSSE b). Yön: KÜÇÜK.
- BK3 = max(BK1, BK2). Yön: KÜÇÜK. BİRİNCİL.
- BK5 = min(MW(bant b, KENAR b), MW(bant b, HİSSE b)). Yön: BÜYÜK.
- BK_PAY = banttaki mumlardan b_i <= 0,50 x ortanca(KENAR b) olanların payı (bilgi).
- ORAN = K / n (BANT koşusundan; bilgi).
- Bant penceresiyle kb_olcu(w, bant başı, t): M9_INCELIK, M7_KONUM104, M10_YON_S (referans; yeniden yazılmaz, işlev çağrılır).
## Çıktı
- Sayfa sayfa tablo (ad / tarih yok): sayfa, kol, etiket, n, K, BK1, BK2, BK3, BK5, BK_PAY, M9, M7, M10; BK3'e göre sıralı. Cemal'in üç hücresi (kör s.16, s.4, s.15) ayrıca tek tek.
- AUC (✓ / ✗; ölçülebilen sayfalar): BK3, BK1, BK2, BK5, BK_PAY, ORAN, M9, M7; bootstrap %95 (2.000; tohum 20261214); BK3 için permütasyon p (5.000); ötekiler için "en büyüğü" permütasyon p.
- Karar etiketi: BK3 "ADAY SIRALAMA ÖLÇÜSÜ" eğer AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE p < 0,05; değilse "BU ETİKETLERLE AYIRMIYOR". Kapı / eşik YAZILMAZ. SINIR: 5 kör ✓; bu 32 sayfa dördüncü kez ölçü seçiminde kullanılıyor (raporda yazılır).
- Kod: kucuk_mum_bant.py'ye yeni komut `kenar` (BANT işlevine ve mevcut komutlara dokunmadan) ya da yeni dosya kucuk_mum_bant_kenar.py; rapor arastirma_cikti/oneri/KUCUK_MUM_BANT_KENAR_2026-12-06.md; csv kucuk_mum_bant_kenar_2026-12-06.csv; bitiş <scratchpad>/oneri_bant/bant/BITTI_BANT_KENAR.md (en son; en fazla 20 satır: EXIT, sha, karar etiketi, AUC satırları, üç hücre, BK3 sıralaması [sayfa + kol + etiket]).
- Yasaklar aynı (defter dosyaları, .claude/, kucuk_mum_ornekler.json, mevcut modüller ve iş tanımları değiştirilmez; commit / push yok; sonrası okunmaz).
