# KÜÇÜK MUM — GÜNLÜK + HAFTALIK ÇAPRAZ TABLO VE GÖRSEL ONAY DOSYASI, 5 Aralık 2026

**Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin.** Bu bir ölçüm değildir: sonrası getirisi hesaplanmadı; v2 haftalık BÖLGE listesi değişmedi (csv'den okundu).

Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `goster`. İş tanımı: KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md (sha256 c09b9bd22232…). Bilgi tarihi <= 4 Aralık 2026.

## TANIM

- Geçerli gün: hacim > 0 ve yüksek > düşük (kilitli / hacimsiz gün atlanır). Günlük boy = (yüksek − düşük) / kapanış.
- GUNLUK_ORAN = son 20 geçerli günün boy ortancası / ondan önceki 120 geçerli günün boy ortancası (önceki pencerede en az 100 geçerli gün; yoksa NA). Önceki pencere 120 GEÇERLİ gün olarak okundu (bar değil).
- GÜNLÜK KÜÇÜK = GUNLUK_ORAN <= 0,75. Haftalık BÖLGE = v2 (K4_SAY >= 3 VE K4_MAX <= 1,50 VE KUTU4 <= 1,50).
- Evren = v2 havuzu (şartı geçen, süzgece takılmayan): BIST 429, ABD 2.270. ABD BÖLGE 37 hissenin 5'i teyitli devralmadır (MG, VRNS, QGEN, CART, LNTH); tablolarda içeridedir, PDF'te yoktur; ayrıca devralmasız satır verilir.

## ÇAPRAZ TABLO (GÜNLÜK KÜÇÜK x HAFTALIK BÖLGE)

### BIST (havuz 429)

| GÜNLÜK KÜÇÜK | BÖLGE evet | BÖLGE hayır | Toplam |
|---|---|---|---|
| evet | 6 | 24 | 30 |
| hayır | 9 | 390 | 399 |
| NA | 0 | 0 | 0 |
| Toplam | 15 | 414 | 429 |

### ABD (havuz 2270)

| GÜNLÜK KÜÇÜK | BÖLGE evet | BÖLGE hayır | Toplam |
|---|---|---|---|
| evet | 11 | 16 | 27 |
| hayır | 26 | 2217 | 2243 |
| NA | 0 | 0 | 0 |
| Toplam | 37 | 2233 | 2270 |

## BÖLGE OLANLARDA GUNLUK_ORAN

| Pazar | Küme | n | Ortanca | En küçük | En büyük | GÜNLÜK KÜÇÜK | NA |
|---|---|---|---|---|---|---|---|
| BIST | BÖLGE | 15 | 0,77 | 0,51 | 0,90 | 6 | 0 |
| ABD | BÖLGE (37, devralmalar dahil) | 37 | 0,86 | 0,10 | 1,07 | 11 | 0 |
| ABD | BÖLGE devralmasız (32, PDF'tekiler) | 32 | 0,88 | 0,57 | 1,07 | 6 | 0 |

Karşılaştırma için havuzun tamamında GUNLUK_ORAN ortancası: BIST 1,05, ABD 1,07.

## GÜNLÜK KÜÇÜK OLUP HAFTALIK BÖLGE OLMAYANLAR

| Pazar | n | K4_SAY 0 | 1 | 2 | 3+ | KUTU4 ortanca | K4_SAY < 3 | K4_MAX > 1,50 | KUTU4 > 1,50 |
|---|---|---|---|---|---|---|---|---|---|
| BIST | 24 | 3 | 8 | 9 | 4 | 2,21 | 20 | 3 | 21 |
| ABD | 16 | 1 | 6 | 8 | 1 | 1,52 | 15 | 3 | 8 |

Bir hisse birden çok şarttan kalabilir (son üç sütun toplamı n'den büyük olabilir).

## TEK TEK DEĞERLER

| Hisse | Pazar | Hafta sonu (cuma) | GUNLUK_ORAN | Son 20 ortanca boy | Önceki 120 ortanca boy | Önceki pencere geçerli gün | GÜNLÜK KÜÇÜK | K4_SAY | K4_MED | K4_MAX | KUTU4 | Haftalık BÖLGE | Veri kaynağı / not |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OZYSR | BIST | 2026-12-04 | 0,670 | %2,82 | %4,22 | 120 | evet | 2 | 0,68 | 1,48 | 1,41 | HAYIR | hazır set; veri başı 2024-12-04 |
| KTB | ABD | 2026-12-04 | 1,079 | %3,64 | %3,37 | 120 | hayır | 2 | 0,81 | 1,03 | 1,15 | HAYIR | hazır set; veri başı 2025-06-02 |
| RKLB | ABD | 2026-12-04 | 1,251 | %7,79 | %6,23 | 120 | hayır | 0 | 1,35 | 2,24 | 2,83 | HAYIR | hazır set; veri başı 2025-06-02 |
| RKLB | ABD | 2026-03-13 | 0,873 | %6,38 | %7,31 | 120 | hayır | 3 | 0,66 | 0,98 | 1,08 | EVET | hazır set; veri başı 2025-06-02 |
| TEHOL | BIST | 2024-12-13 | 0,500 | %2,36 | %4,72 | 120 | evet | 4 | 0,53 | 0,72 | 0,82 | EVET | tehol_gunluk.pkl (yfinance TEHOL.IS); veri başı 2023-06-01 |

4 Aralık satırlarında haftalık ölçüler o güne kadarki veriyle yeniden hesaplandı ve v2 csv'si ile aynı olmalı; geçmiş tarihler (RKLB 13 Mart 2026, TEHOL 13 Aralık 2024) için veri o cumaya kesildi.

## BÖLGE HİSSELERİ (v2 sırası)

| Pazar | Sıra | Hisse | K4_SAY | K4_MED | GUNLUK_ORAN | Günlük küçük mü | PDF sayfası |
|---|---|---|---|---|---|---|---|
| BIST | 1 | PRKME | 3 | 0,51 | 0,809 | hayır | 2 |
| BIST | 2 | CELHA | 4 | 0,53 | 0,512 | evet | 3 |
| BIST | 3 | BLUME | 3 | 0,56 | 0,846 | hayır | 4 |
| BIST | 4 | TKFEN | 3 | 0,57 | 0,675 | evet | 5 |
| BIST | 5 | KOCMT | 3 | 0,61 | 0,677 | evet | 6 |
| BIST | 6 | GSDHO | 4 | 0,62 | 0,739 | evet | 7 |
| BIST | 7 | KLYPV | 3 | 0,62 | 0,777 | hayır | 8 |
| BIST | 8 | ENERY | 4 | 0,63 | 0,660 | evet | 9 |
| BIST | 9 | MERCN | 3 | 0,63 | 0,774 | hayır | 10 |
| BIST | 10 | AVGYO | 4 | 0,65 | 0,690 | evet | 11 |
| BIST | 11 | GSDDE | 4 | 0,65 | 0,763 | hayır | 12 |
| BIST | 12 | ASELS | 3 | 0,66 | 0,851 | hayır | 13 |
| BIST | 13 | EKSUN | 3 | 0,67 | 0,856 | hayır | 14 |
| BIST | 14 | KRDMA | 3 | 0,68 | 0,904 | hayır | 15 |
| BIST | 15 | YEOTK | 3 | 0,72 | 0,882 | hayır | 16 |
| ABD | 1 | MG | 4 | 0,09 | 0,101 | evet | yok (teyitli devralma) |
| ABD | 2 | VRNS | 4 | 0,10 | 0,133 | evet | yok (teyitli devralma) |
| ABD | 3 | QGEN | 4 | 0,23 | 0,286 | evet | yok (teyitli devralma) |
| ABD | 4 | CART | 4 | 0,33 | 0,430 | evet | yok (teyitli devralma) |
| ABD | 5 | SEB | 3 | 0,55 | 0,565 | evet | 17 |
| ABD | 6 | LH | 3 | 0,57 | 0,784 | hayır | 18 |
| ABD | 7 | IMAX | 3 | 0,58 | 0,897 | hayır | 19 |
| ABD | 8 | SPT | 3 | 0,59 | 0,991 | hayır | 20 |
| ABD | 9 | LNTH | 4 | 0,60 | 0,720 | evet | yok (teyitli devralma) |
| ABD | 10 | DHR | 3 | 0,62 | 0,748 | evet | 21 |
| ABD | 11 | MORN | 3 | 0,62 | 0,728 | evet | 22 |
| ABD | 12 | AVTR | 3 | 0,63 | 0,972 | hayır | 23 |
| ABD | 13 | MYGN | 3 | 0,63 | 0,855 | hayır | 24 |
| ABD | 14 | MIAX | 3 | 0,63 | 0,594 | evet | 25 |
| ABD | 15 | SPSC | 3 | 0,63 | 0,881 | hayır | 26 |
| ABD | 16 | GILD | 3 | 0,64 | 0,860 | hayır | 27 |
| ABD | 17 | ERIE | 4 | 0,64 | 0,873 | hayır | 28 |
| ABD | 18 | EFX | 3 | 0,64 | 0,790 | hayır | 29 |
| ABD | 19 | ROL | 3 | 0,65 | 1,069 | hayır | 30 |
| ABD | 20 | MAS | 3 | 0,65 | 0,830 | hayır | 31 |
| ABD | 21 | BWA | 3 | 0,66 | 1,050 | hayır | 32 |
| ABD | 22 | MCRI | 3 | 0,66 | 0,748 | evet | 33 |
| ABD | 23 | BCRX | 3 | 0,66 | 0,891 | hayır | 34 |
| ABD | 24 | WMG | 3 | 0,67 | 0,820 | hayır | 35 |
| ABD | 25 | CARG | 3 | 0,67 | 0,886 | hayır | 36 |
| ABD | 26 | BOBS | 3 | 0,68 | 0,936 | hayır | 37 |
| ABD | 27 | LCLN | 3 | 0,68 | 0,935 | hayır | 38 |
| ABD | 28 | SPGI | 3 | 0,68 | 0,762 | hayır | 39 |
| ABD | 29 | H | 3 | 0,69 | 0,977 | hayır | 40 |
| ABD | 30 | VGNT | 3 | 0,69 | 0,769 | hayır | 41 |
| ABD | 31 | IDA | 3 | 0,69 | 0,939 | hayır | 42 |
| ABD | 32 | ESRT | 3 | 0,69 | 0,993 | hayır | 43 |
| ABD | 33 | DIN | 3 | 0,69 | 0,716 | evet | 44 |
| ABD | 34 | PDM | 3 | 0,70 | 0,803 | hayır | 45 |
| ABD | 35 | DHC | 3 | 0,70 | 0,998 | hayır | 46 |
| ABD | 36 | MWA | 3 | 0,71 | 0,914 | hayır | 47 |
| ABD | 37 | DGX | 3 | 0,74 | 0,922 | hayır | 48 |

## GÖRSEL ONAY DOSYASI VE LEVHALAR

- PDF: arastirma_cikti/oneri/KUCUK_MUM_BOLGE_GRAFIK_2026-12-05.pdf — 48 sayfa (kapak + 47 hisse), 1.04 MB, 6 x 9 inç dikey, mumlar vektör.
- Kapak özeti: Günlük ölçü (son 20 günün mum boyu / önceki 120 günün; küçük = en çok 0,75): bu sayfalardaki BIST hisselerinin 6 / 15'i, ABD hisselerinin 6 / 32'si günlükte de küçük; taranan havuzda günlükte küçük olup haftalık bölge olmayan BIST 24, ABD 16 hisse var.
- Ana modelin göz kapısı için levhalar (scratchpad oneri/kucuk/levha/): levha_ABD_BOLGE_05.png, levha_ABD_BOLGE_06.png, levha_ABD_BOLGE_07.png.
- Onay PNG'leri (150 dpi, pdftoppm): onay_sayfa_kapak.png, onay_sayfa_bist01.png, onay_sayfa_abd05.png, onay_sayfa_abd37.png.


## ÖZ DENETİM

- PDF sayfa sayısı (pdfinfo): 48 = kapak + BIST 15 + ABD 32. Boyut 1,04 MB (tavan 8 MB). Sayfa 432 x 648 pt (6 x 9 inç), yazı tipi DejaVu Sans gömülü (TrueType), en küçük yazı 9 punto.
- Rastgele 3 sayfa (tohum 20261205: s. 2 BIST #1 PRKME, s. 28 ABD #17 ERIE, s. 48 ABD #37 DGX): başlıktaki sıra, hisse, K4_SAY, K4_MED, kapanış ve stop çizgisi PDF metninden (pdftotext) okundu; altısı da v2 csv ile aynı.
- Haftalık panelin son 4 mumu: bağımsız kod (günlük ham fiyattan pandas resample W-FRI) ile çizimin kullandığı seri (km_haftalik Oh / Hh / Lh / Ch) üç hissede birebir aynı (en büyük fark 0). Karar haftası mumu v1 csv'sindeki hafta_O / H / L / C ile aynı; son 4 haftanın en düşüğü x 0,98 = csv stop_aday_b (üçünde de). İlk pencere haftası 9-13 Kas = csv pencere_bas.
- GUNLUK_ORAN bağımsız kısa kodla 7 hissede (PRKME, GSDDE, DHR, SEB, DGX, OZYSR, KTB) yeniden hesaplandı: hepsi birebir aynı. Çapraz tablo bağımsız kodla yeniden sayıldı: BIST 6 / 24 / 9 / 390, ABD 11 / 16 / 26 / 2.217, NA 0: rapordakiyle aynı.
- Türkçe karakter: kapak ve 3 hisse sayfası 150 dpi PNG'ye çevrildi (pdftoppm) ve gözle bakıldı: ı, ş, ğ, ü, ç, ö, İ, ✓, ✗ doğru; PDF metni de doğru çıkıyor ('Kapanış', 'Haftalık').
- `python arastirma_cikti/oneri/kucuk_mum_haftalik.py test`: EXIT 0 (v1 testleri + v2 testleri + 7 goster testi; v2'de bilinen S5 / S7 KALDI satırları önceki koşudaki gibi, bolge izni değişmedi).
- Yasak dosyalar ve v1 / v2 çıktıları md5 ile aynı (KUCUK_MUM_HAFTALIK / BOLGE / BOLGE_GOZ md, iki csv); eski levhalar (ABD_BOLGE_01-04, BIST, YAKIN) aynı. `git status --short`: yalnız kucuk_mum_haftalik.py (M) + bu rapor + PDF (yeni).
- E-posta biçimi taraması: rapor, kod ve PDF metninde yok. PDF ve raporda 'al', 'öneri', 'kesin' sözcüğü yok.

## KONTROL LİSTESİ

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | UYGULANMAZ | ölçüm değil; getiri / eş karşılaştırması yok |
| K2 geleceğe bakma | EVET | km_veri_yukle 4 Ara sonrası barı atar; RKLB 13 Mar ve TEHOL 13 Ara o cumaya kesildi; test G5 gelecek barın sonucu değiştirmediğini sınar |
| K3 geçerli bar | EVET | geçerli gün V > 0 ve H > L; test G2 kilitli / hacimsiz günün atlandığını sınar |
| K4 tekilleştirme | UYGULANMAZ | her hisse bir satır; olay sayımı yok |
| K5 giriş fiyatı | UYGULANMAZ | getiri yok; stop çizgisi yalnız gösterim (v2 csv) |
| K6 veri birimi | EVET | oran düzeltilmiş seriden (çarpan H, L, C'de aynı, oranı değiştirmez); grafik ham fiyat |
| K7 hayatta kalma | EVET | evren bugünün listesi (v2 havuzu); yorum yok |
| K8 örneklem ve dönem | UYGULANMAZ | iddia yok; betimleme |
| K9 ön kayıt | EVET | ONKAYIT_GOSTER.md 16:06Z, kod yazılmadan önce; eşikler KM_ESIK 'g_' anahtarları; v2 listesi csv'den okundu |
| K10 ayrıştırma | EVET | haftalık son 4 mum bağımsız kodla; 3 sayfa başlığı PDF metninden csv ile |
| K11 yeniden üretim | EVET | GUNLUK_ORAN 7 hissede, çapraz tablo tamamen bağımsız kodla (scratchpad oz_goster.py, oz_goster.json) |
| K12 ifade | EVET | 'al / öneri / kesin' yok; kapakta iş tanımındaki cümle aynen |
| K13 süreç | EVET | çakışma kapısı ve e-posta kapısı korundu; yasak dosyalar md5 ile aynı; commit yok. Kod değişti: Colab'da kullanılıyorsa çalışma zamanını yeniden başlat |
| K14 boyut | UYGULANMAZ | öneri değil |

## HATA

- H1 (kendi hatam, düzeltildi; yalnız gösterim): ilk üretimde GUNLUK_ORAN iki haneye yuvarlanıyordu; eşiğe yakın değerler çelişkili görünüyordu (DHR / MCRI 0,748 '0,75 evet', SPGI 0,762 / GSDDE 0,763 '0,76 hayır'). Raporda hisse satırları 3 hane; PDF başlığında eşiğe 0,005'ten yakın değer 3 hane. Sınıflama değişmedi.
- H2 (kendi hatam, düzeltildi): ilk PDF ortamın varsayılan yazı tipiyle (Inter, Type 3) üretildi; görüntü doğruydu ama PDF metninden 'ı' ve 'ş' çıkmıyordu (sayfa denetiminde 'Kapanış' bulunamadı). PDF DejaVu Sans + TrueType gömmeyle yeniden üretildi; metin doğru.
- H3 (bilgi): `test` komutu scratchpad'deki test_bolge.json'u zaman damgasıyla yeniden yazar (v2'den gelen davranış); md5 değişti, içerik yeniden hesaplandı. v1 test_sonuc.json ve rklb_sinama.json aynı kaldı. Eski test_bolge.json yedeklenmemişti.
- H4 (okuma): 'önceki 120 geçerli gün' 120 GEÇERLİ gün olarak okundu. Bar okumasıyla (120 bar içinde en az 100 geçerli gün) havuzda yalnız 1 hisse NA olurdu: BIST BIGEN (83 geçerli gün; bugün GÜNLÜK KÜÇÜK, BÖLGE değil). Çapraz tabloda 'GÜNLÜK KÜÇÜK evet, BÖLGE hayır' BIST hücresi bu okumayla 24 yerine 23 olurdu.
- H5 (bilgi): kapak cümlesi en az 9 punto yazıyla tek satıra sığmıyor; iki satıra bölündü, metin aynen duruyor.
- H6 (bilgi): ABD fiyat seti 2 Haziran 2025'te başladığı için ABD sayfalarında 50 haftalık ortalama yılın ilk yarısında çizilemiyor (yaklaşık Mayıs 2026'dan başlıyor).
- H7 (bilgi): haftalık panelde geçersiz haftalar (kilitli / hacimsiz günlü) da çizilir (v2 levhalarıyla aynı); ölçüye girmezler. Levha 07 tek hücreli (13 = 6 + 6 + 1).
