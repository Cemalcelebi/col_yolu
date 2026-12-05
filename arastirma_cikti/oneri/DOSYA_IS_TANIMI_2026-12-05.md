# İŞ TANIMI — DOSYA KAPISI v2 (birincil kaynak), 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (web / dosya). Karar günü: 4 Aralık 2026 (bilgi tarihi <= 4 Ara 2026; sonrası yazılmaz).
Amaç: öneri modülü DOSYA kapısı. TARAMA v2 (TARAMA_IS_TANIMI_2026-12-05.md) ilk 5 adayı + mevcut pozisyonlar için birincil kaynak denetimi.
Hiçbir hisseye 'al' / 'öneri' denmez; bulgu tablosu üretilir. ÖLÇÜLMÜŞ SİNYAL YOK (profil geçmişte eşlerini geçmedi); taban oranlar her çıktının başında yazılır:
12 ayda ikiye katlanma %4-7, yarıya inme %6-7; oynak havuzda %9-16 / %17-21; 3 yılda 10 kat yaklaşık %1-2.

Bu dosya DOSYA araştırması başlamadan önce yazıldı; kapı kuralı sonuca göre değişmez.

## 0. ÖNCE OKU
- Kontrol listesi (K1-K14): scratchpad `oneri/kontrol.txt`. Raporda 'KONTROL LİSTESİ' (en az K2, K6, K10, K12, K13) ve 'HATA' başlıkları zorunlu.
- Önceki dosyalar (yeniden araştırma yapma, üstüne ekle): DOSYA_2026-11-16.md, DOSYA_IZLEME_2026-11-16.md (FORTE, YEOTK, PNLSN, GWIND 16 Kas'a kadar tarandı), ONERI_DEFTERI.md (yalnız OKU).
- Tarama satırları: BIST_TARAMA_2026-12-05.md + bist_tarama_2026-12-05.csv; ABD_TARAMA_2026-12-05.md + abd_tarama_2026-12-05.csv.

## 1. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, mevcut .py dosyaları, tarama raporları ve csv'leri, bu iş tanımı. git commit / push yok. Kullanıcıya dosya gönderme / yayın yok.
- E-posta, anahtar, kullanıcı / proje adı hiçbir isteğe yazılmaz. SEC istekleri yalnız genel istemci adıyla (`col-yolu-arastirma/1.0`); 403 / engel dolanılmaz, 'erişilemedi' yazılır. KAP 429 verirse beklenir. Ücretli kaynak yok.
- Yalnız kendi çıktı dosyan yazılır (§5). Her sayının yanında kaynak (KAP bildirim no + tarih + başlık; SEC form türü + tarih + accession). Kaynağı olmayan sayı yazılmaz ('bulunamadı'). Haber sitesi yalnız birincil kaynağa götüren ipucudur.
- Sayfa tarihi ile bildirim tarihi karıştırılmaz; XBRL sütun sırası sayfa başlığından doğrulanır (çeyrek / kümülatif; cari / önceki yıl).

## 2. HER ADAY İÇİN (tablo + 5-8 satır düz dil)
1. İŞ: ne yapar; gelirin kaynağı (ürün / müşteri / coğrafya); gerçek, tekrarlayan gelir mi.
2. SON ÇEYREK (BIST 3Ç26; ABD en son 10-Q): satış, brüt kâr, esas faaliyet kârı, KONSOLİDE net kâr ve ana ortaklık payı; aynı çeyrek geçen yıl ve yılbaşından beri. İvmenin kaynağı: hacim mi, fiyat mı, tek seferlik teslim / varlık satışı / değerleme / parasal kazanç mı (TMS 29). Tek seferlikse açıkça yaz.
3. NAKİT VE BORÇ: nakit, finansal borç, net borç / özkaynak, kısa vadeli borç payı, işletme nakit akışı (yılbaşından beri), stok ve alacak artışı, finansman gideri / faaliyet kârı.
4. SEYRELME: son 12 ayda bedelli, tahsisli, ihraç, dönüştürülebilir; AÇIKLANMIŞ ama yapılmamış bedelli / kayıtlı sermaye tavanı artışı / raf kaydı (S-3, ATM, 424B5); pay geri alımı.
5. ORTAK HAREKETİ: son 6 ayda kurucu / ana ortak / yönetici alım ve satışları (KAP pay alım satım bildirimi; SEC Form 4), sermayeye oranı.
6. SÖZLEŞME / KATALİZÖR: isimli sözleşmeler, ihaleler, teslim takvimi; bilanço gününden beri gelen bildirimler; önümüzdeki 60 günde bilinen olaylar (4Ç bilanço tarihi, genel kurul, teslim, vade).
7. LEKE: SPK / SEC işlemi, tedbir, kayyım, TMSF, brüt takas / açığa satış yasağı, tasfiye fonu payı (tarama sütunu), bağımsız denetim görüşü (şartlı / olumsuz), işletmenin sürekliliği notu, borsa uyarısı (kotasyon eksikliği), ters bölünme.
8. BAYRAK / KORUMA SAYISI (ONERI_DEFTERI risk süzgeci): zarar eden, nakit yakan, ihraç eden / raf kaydı, zirveden en uzak (>= %70), en küçük, en düşük fiyat, ters bölünme / koruma: kârlı, seyreltmeyen, bilanço tepkisi iyi, likit.

## 3. KAPI KURALI v2 (mekanik; önceden yazılı)
GEÇTİ = aşağıdakilerin HEPSİ:
- (a) gerçek ve tekrarlayan gelir: ana işten satış var; son çeyrek satışının çoğu tek seferlik teslim / varlık satışı DEĞİL;
- (b) ivme: son çeyrek satışı yıllık artmış VE esas faaliyet kârı > 0 ve yıllık artmış VE konsolide net kâr > 0. [16 Kas dersi: ana ortaklık payı kârının düşmesi tek başına düşürmez; nedeni yazılır. Konsolide net kâr yıllık düşmüşse neden tek seferlik baz etkisi mi (parasal kazanç, değerleme) kalıcı mı (finansman gideri, marj) ayrıca yazılır; kalıcıysa (b) sağlanmaz.]
- (c) nakit seyrelmesi yok: son 12 ayda bedelli / tahsisli / ATM kullanımı yok VE açıklanmış, bekleyen bedelli / tahsisli / yeni raf kaydı yok;
- (d) leke yok: §2.7'deki hiçbir madde yok (tasfiye fonu payı <= %1 bayraktır, leke değil).
Herhangi biri sağlanmıyorsa GEÇMEDİ (hangisi olduğu yazılır). Birincil kaynak bulunamadıysa / okunamadıysa BELİRSİZ.
BAYRAK (kapıyı düşürmez, öne yazılır): son 6 ayda kurucu / ana ortak NET SATIŞI sermayenin >= %1'i ('Uzak' sinyali); işletme nakit akışı negatif; finansman gideri faaliyet kârının yarısından fazla; tek müşteri / tek sözleşme bağımlılığı; GYO'da teslim muhasebesi.

## 4. MEVCUT POZİSYON YENİLEMESİ (kapı kuralı da uygulanır; ayrıca aşağıdaki sorular yanıtlanır)
- YEOTK (BIST; 6 Kas alındı): 16 Kas'tan beri KAP bildirimleri; Reap ile isimli İHRACAT SÖZLEŞMESİ imzalandı mı (ekleme olayı); yeni sözleşme / ihale; bedelli / tahsisli / ortak satışı; 4Ç26 bilançosunun beklenen tarihi; azınlık payı konusu (3Ç'de ana ortaklık kârı düşmüştü).
- DGXX (ABD; 175 adet, ort. 2,01 $): 13 Kas'tan beri SEC dosyaları ve şirket duyuruları; BORÇ KAPANIŞI ve FAZ 1 TESLİMİ (15 Aralık hedefi) oldu mu, gecikme / revizyon var mı (ekleme olayları); yeni ATM / ihraç; nakit; madencilik gelirinin payı.
- QMLS (ABD; 83 adet, ort. 4,58 $; ekleme yok; en geç 8 Oca 2027 satılacak): 13 Kas'tan beri dosyalar; yeni ihraç / ters bölünme / kotasyon uyarısı; 8 Ocak'tan önce bilinen olay var mı.

## 5. ÇIKTI
- BIST kolu: arastirma_cikti/oneri/DOSYA_BIST_2026-12-05.md. Adaylar: FORTE, FMIZP, SNGYO, INTEM + YEOTK (pozisyon). FORTE ve YEOTK için 16 Kas dosyasının üstüne yalnız yenilikler + kapı kuralı v2 ile yeniden karar. Bitince scratchpad `oneri/dosya_bist/BITTI.md` (kısa özet).
- ABD kolu: arastirma_cikti/oneri/DOSYA_ABD_2026-12-05.md. Adaylar: ABD taramasının ilk 5'i (ana model listeyi görev mesajında verir) + DGXX, QMLS (pozisyon). Bitince scratchpad `oneri/dosya_abd/BITTI.md`.
- Bölümler: ÖZET tablosu (aday, kapı sonucu, hangi şart, bayrak / koruma sayısı, tek satır neden) · ADAY TABLOLARI (§2) · POZİSYON SORULARI (§4, evet / hayır + kaynak) · KAYNAK LİSTESİ · KONTROL LİSTESİ · HATA (bulduğun her hata; tarama csv'sindeki sayı birincil kaynakla tutmuyorsa burada; çelişen kaynak varsa ikisi de).
- Öz denetim: her adayda en az 3 sayı (satış, faaliyet kârı, net kâr) birincil kaynaktan doğrudan okunur ve tarama csv'siyle karşılaştırılır (tutar / tutmaz).
