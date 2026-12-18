# DeepSeek görev 10: ABD güncel temel veri tablosu (18 Aralık 2026)

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. "İyi / kötü" cümlesi yazma. Önceki görevlerin dosyalarına DOKUNMA.

## 1. Liste (sabit)
Ekteki g10_semboller_v1.csv (1412 sembol; sıra sütunu işlem sırasıdır: ilk 19 ad ÖNCE biter). Ekleme / çıkarma yapma.

## 2. Kaynak ve kurallar
- Yalnız SEC EDGAR: https://www.sec.gov/files/company_tickers.json (sembol -> CIK), https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json, https://data.sec.gov/submissions/CIK##########.json
- User-Agent YALNIZ SEC_UA ortam değişkeninden okunur; koda, dosyaya, rapora yazılmaz. Saniyede en çok 8 istek. Hata veren adı 3 kez dene; olmazsa EKSİK'e yaz, UYDURMA.
- Kesim günü: filed <= 2026-12-18. Her değer için hangi bildirimden (accn), form, filed, dönem başı (start), dönem sonu (end) geldiği yazılır.
- Aynı dönem için birden çok kayıt varsa EN ERKEN filed olan alınır (sonradan düzeltilmiş değer alınmaz); düzeltme varsa 'duzeltme_var' = 1.
- Yuvarlama yok. Birim USD ve adet (shares) dışındaysa satırı EKSİK'e yaz.

## 3. Adım adım
A. Sembol -> CIK eşle. Eşleşmeyen sayısı ve adları.
B. Her ad için SON 6 ÇEYREĞİN tek çeyreklik değerleri (süre 80 - 100 gün olan kayıt; yoksa yıl başından beri (YTD) değerlerin farkı; dördüncü çeyrek = yıllık - 9 aylık; hangi yolla bulunduğu 'yol' sütununda: ceyrek / ytd_fark / yillik_fark):
   - gelir: sırayla ilk bulunan etiket: RevenueFromContractWithCustomerExcludingAssessedTax, Revenues, RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueNet (kullanılan etiket yazılır)
   - faaliyet_kari: OperatingIncomeLoss
   - net_kar: NetIncomeLoss
   - isletme_nakit: NetCashProvidedByUsedInOperatingActivities (YTD'dir; çeyreğe çevir)
C. Her ad için SON bilanço değerleri (an değerleri): nakit (CashAndCashEquivalentsAtCarryingValue), pay sayısı (dei: EntityCommonStockSharesOutstanding; yoksa CommonStockSharesOutstanding) ve aynı payın bir yıl önceki değeri.
D. submissions dosyasından, filed 2025-12-01 .. 2026-12-18 arasındaki bütün bildirimlerin listesi: form, filed, accn, items (8-K madde numaraları). Ayrıca sayım: NT 10-K + NT 10-Q adedi; 'items' içinde 3.02 geçen 8-K adedi; 4.01 geçen 8-K adedi; son 10-Q / 10-K'nın filed günü.
E. Her adımın SAYISI: kaç ad girdi, kaç ad çıktı, neden (CIK yok / companyfacts yok / gelir etiketi yok / çeyrek kurulamadı).

## 4. Teslim (klasör: C:\Users\onurc\deepseek\g10; adlar AYNEN; eski adla dosya verme)
1. g10_ceyrek_v1.csv : sembol, cik, kalem (gelir / faaliyet_kari / net_kar / isletme_nakit), etiket, start, end, deger, yol, form, accn, filed, duzeltme_var
2. g10_bilanco_v1.csv : sembol, cik, nakit, nakit_end, nakit_filed, pay, pay_end, pay_filed, pay_1yil_once, pay_1yil_once_end
3. g10_bildirim_v1.csv : sembol, cik, form, filed, accn, items
4. g10_bildirim_ozet_v1.csv : sembol, nt_adet, m302_adet, m401_adet, son_10q_10k_filed, son_10q_10k_form
5. g10_adim_sayim_v1.csv : adım, giren, çıkan, neden
6. g10_ham_ilk19.tar.xz : ilk 19 adın companyfacts ve submissions JSON dosyaları, bayt değiştirmeden + manifest (dosya adı, sha256)
7. g10_rapor_v1.txt : yalnız sayılar; EKSİK ve HATA başlıkları; indirme saati
8. g10_kod.py : kullanılan kod (tek dosya)

İlk 19 ad bitince ara teslim olarak 1 - 4 ve 6'yı '_ilk19' ekiyle ayrıca kaydet (g10_ceyrek_v1_ilk19.csv ...), sonra kalan adlara devam et.
Bitince tek satır yaz: "GÖREV 10 TAMAM" ve dosya adları.
