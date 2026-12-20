# DeepSeek görev 13: 'çöl + dönüş' listesinin grafik dosyası (20 Aralık 2026)

Yalnız ÇİZİM İŞİ. Yorum, sıralama, seçim, öneri YOK. SORU SORMA (DEEPSEEK_CALISMA_KURALI_SORU_SORMA_2026-12-19.md geçerli). Çıktılar kendi çalışma klasöründe g13 alt klasörüne.

## Girdi
- Adlar (bu sırayla, alfabetik): AAON, BRBR, BSX, CELH, COLL, EYE, LHX, LINC, ROL, TMDX.
- Sayılar: g12\g12_col_donus.csv ve g12\g12_temel_v1.csv (tepe_gunu, tepeden_dusus, SATIS_ORAN, ocf_q, net_q, PD_M, sma50, sma200).
- Fiyat: bu 10 ad için Yahoo günlük açılış / yüksek / düşük / kapanış / hacim, 2024-06-01 .. son işlem günü, auto_adjust=True (bölünme ve temettü düzeltmeli). g13\g13_fiyat.csv'ye yaz.

## Sayfa düzeni (A4 yatay; her ad İKİ sayfa)
Sayfa 1 (HAFTALIK): son 104 hafta, mum grafiği. Sayfa 2 (GÜNLÜK): son 190 işlem günü, mum grafiği.
Her iki sayfada:
- DOĞRUSAL fiyat ekseni (logaritmik DEĞİL); y sınırı mumlardan (alt ve üstte %3 boşluk).
- Mumlar: yükselen yeşil (#2e9e5b), düşen kırmızı (#d64545); fitil ince, gövde belirgin.
- Gri Bollinger bandı (20 mum, 2 sapma): üst ve alt çizgi açık gri, arası çok açık gri dolgu, orta çizgi kesik gri.
- Günlük sayfada ayrıca 50 günlük ortalama (mavi, kalın) ve 200 günlük ortalama (turuncu, kalın); haftalık sayfada 40 haftalık ortalama (turuncu).
- Tepe günü: dikey kesik siyah çizgi ve üstünde 'TEPE' yazısı.
- Altta hacim çubukları (grafik yüksekliğinin beşte biri; aynı renkler, soluk).
- Son kapanış: sağ kenarda yatay ince çizgi ve fiyat etiketi.
- BAŞLIK (büyük, en az 20 punto, kalın): '<SEMBOL>  HAFTALIK' / '<SEMBOL>  GÜNLÜK'.
- ALT BAŞLIK (en az 14 punto), tek satır: 'Tepeden düşüş: -%xx | Satış (yıllık): +%xx | Son çeyrek nakit: xx M$ | Son çeyrek net kâr: xx M$ | Piyasa değeri: xx M$' (yüzdeler tam sayı; M$ bir ondalık; Türkçe ondalık virgül).
- Günlük sayfanın alt başlığına ek: 'Son 20 gün mum boyu ortancası: %x,x | gövde ortancası: %x,x' (boy = (yüksek - düşük) / kapanış; gövde = |kapanış - açılış| / açılış).
- Sağ üst köşede iki büyük boş kutu (en az 1,5 cm) ve yanlarında '✓' ve '✗' yazısı.
- Eksen yazıları en az 12 punto; tarih ekseni ay adlarıyla (Oca, Şub, Mar, Nis, May, Haz, Tem, Ağu, Eyl, Eki, Kas, Ara) ve yıl.
- Sayfada başka yazı, puan, 'çöl', 'aday', 'öneri' sözcüğü YOK.

## Kapak (ilk sayfa)
Başlık: 'ABD: tepeden %30+ düşmüş, temeli sağlam, 50 günlük ortalamanın üstünde (18 Aralık 2026)'. Altında 10 adın tablosu: sembol, tepeden düşüş %, satış (yıllık) %, son çeyrek nakit M$, son çeyrek net kâr M$, piyasa değeri M$. En altta tek satır: 'Çalışma listesidir. Her sayfada ✓ ya da ✗ işaretle.' Yazılar en az 14 punto.

## Teslim (g13 klasörü)
1. COL_DONUS_ABD_2026-12-18.pdf (kapak + 20 sayfa; matplotlib, PdfPages; dpi 150)
2. g13_fiyat.csv
3. g13_kod.py
4. g13_rapor.txt: sayfa sayısı, her ad için mum sayısı (haftalık / günlük), EKSİK, HATA, VARSAYIMLAR.
Kendini denetle: PDF'in sayfa sayısı 21 mi; her sayfada mum sayısı > 0 mı; eksen doğrusal mı (koda assert). Bitince tek satır: "GÖREV 13 TAMAM".
