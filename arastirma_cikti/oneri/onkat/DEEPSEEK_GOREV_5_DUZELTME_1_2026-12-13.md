# DeepSeek görevi 5 - düzeltme 1: metin özütü yeniden (belge seçimi ve çıkarma yöntemi adım adım), belge paketi, B2 listesi bütün bildirimlerle

Yazan: Claude, 13 Aralık 2026. Görev 5'in bütün kuralları aynen geçerli (yalnız sec.gov; SEC_UA yalnız sec.gov isteklerinde ve hiçbir dosyaya yazılmaz; en çok 8 istek/sn; ücretli veri yok; haber / forum / veri sitesi yok; tahmin, bellekten sayı, yorum, hüküm YASAK; bulunamayan bilgi 'BULUNAMADI' + bakılan accession'lar). Şirket listesi görev 5'teki 28 ad (26 + DGXX, QMLS). Görev dosyası bir kez gönderilir; iş ortasında mesaj bekleme.

## v1 denetiminin sonucu (neyi düzelteceksin)
- ADIM 1 (çeyrek serisi) KABUL: yeniden yapma, v1 dosyası kalır.
- G13 ve G15 KABUL: v1 satırlarını v2'ye aynen kopyala.
- G1, G2, G3, G4, G5, G6, G8, G9, G10 28 adın hepsinde 'BULUNAMADI' geldi; G7 25 adda 'BULUNAMADI'. Bakılan belgeler her adın son 6 bildirimiydi; 10-K hiç okunmadı. Son 10-Q elde olduğu halde gelir kırılımı çıkmadı: çıkarma yöntemi kusurlu.
- G12 alıntılarının hepsi yanlış yerden (içindekiler tablosu, ileriye dönük beyan kalıbı, kısaltma listesi).
- G11'de 2 satırda sayı yok.
- ADIM 3'te her şirketin yalnız en son madde 1.01 bildirimi var; istenen son 365 günün HEPSİ.
- ADIM 4 pist_ay yeniden üretilemedi: pist YAZMA (ana model hesaplar).
- RAPOR_G5.md teslim edilmedi.

## A. BELGE SEÇİMİ (her ad için; data.sec.gov submissions'tan, kodla)
`https://data.sec.gov/submissions/CIK##########.json` içindeki `filings.recent` dizileri (form, filingDate, accessionNumber, primaryDocument, items). Gerekirse `filings.files` sayfaları.
- D1 = en son `10-K` (yoksa `20-F` / `40-F`; `/A` alma).
- D2, D3 = en son iki `10-Q`.
- DP = D1, D2, D3 arasında dönem sonu (reportDate) en yeni olan ('son periyodik rapor').
- D4 = en son `DEF 14A`.
- D5 = `items` içinde `2.02` geçen en son üç `8-K`; her birinin EX-99.1 eki: bildirim dizin sayfası `https://www.sec.gov/Archives/edgar/data/{cik}/{accession_tiresiz}/{accession}-index.htm` tablosunda Type sütunu `EX-99.1` olan belge (yoksa ilk `EX-99` ile başlayan).
- D6 = `items` içinde `2.01` geçen son 24 ayın 8-K'ları (birincil belge).
- D7 = son 365 günün `4` ve `4/A` bildirimleri; ham XML adresi: primaryDocument'teki `xslF345X0?/` ön eki atılmış ad.
- D8 = son 12 ayın `S-3`, `S-3ASR`, `424B1` .. `424B8` bildirimleri.
Belge adresi her zaman `https://www.sec.gov/Archives/edgar/data/{cik}/{accession_tiresiz}/{belge_adi}`.

## B. METİN SADELEŞTİRME (bütün alıntılar bu metinden)
HTML'den: `<script>`, `<style>` ve `<ix:header>` ... `</ix:header>` blokları silinir; bütün etiketler boşlukla değiştirilir; HTML varlıkları çözülür (html.unescape); `​` ve `\xa0` boşluk olur; ardışık boşluklar teke iner. ALINTI = bu sadeleştirilmiş metnin BİREBİR alt dizgisi (en çok 400 karakter), kodla kesilir; elle yazılmaz. Teslimden önce her alıntıyı kendi kodunla sadeleştirilmiş metinde ara; bulunamayan sayısı 0 olmalı.

## C. XBRL (satır içi) OKUMA
10-K / 10-Q HTML'leri satır içi XBRL taşır. `ix:header` içindeki `xbrli:context` öğelerinden her bağlamın dönemini (startDate / endDate ya da instant) ve boyutlarını (`xbrldi:explicitMember` dimension = üye) oku. Sayılar `ix:nonFraction` öğeleridir: değer = metin (virgüller atılır) x 10^scale; `sign="-"` ise eksi; `format` 'fixed-zero' / tire ise 0. Metin değerleri `ix:nonNumeric`. Her XBRL satırının alıntısı: öğeyi içeren en yakın `<tr>` satırının sadeleştirilmiş metni; tabloda değilse öğenin çevresindeki 300 karakter.

## D. ALANLAR (yöntem)
- G1 GELİR KIRILIMI: DP'de adının yerel kısmı 'Revenue' içeren (büyük / küçük harf fark etmez) bütün `ix:nonFraction` öğeleri; adında Deferred, Receivable, Cost, Unearned, Remaining, Percentage, Obligation geçenler hariç; şirketin kendi etiketleri (ör. `xyz:CollaborationRevenue`) DAHİL. Yalnız 80 - 100 günlük dönemler: son çeyrek ve bir yıl önceki aynı çeyrek (DP 10-K ise 350 - 380 günlük yıllık dönemler; not = 'yıllık'). Satır başına: etiket adı, boyut = üye çiftleri, başlangıç, bitiş, değer, alıntı. Hiç öğe yoksa BULUNAMADI.
- G2 TEK SEFERLİK: companyfacts'ten (alıntı gerekmez, accession yeter), son 4 çeyrek, ADIM 1'deki çeyreğe çevirme ile: GainLossOnSaleOfPropertyPlantEquipment, GainLossOnDispositionOfAssets, GainLossOnSaleOfBusiness, AssetImpairmentCharges, GoodwillImpairmentLoss, ImpairmentOfIntangibleAssetsExcludingGoodwill, FairValueAdjustmentOfWarrants, GainLossOnInvestments, GainsLossesOnExtinguishmentOfDebt, GainLossRelatedToLitigationSettlement, InsuranceRecoveries, ValuationAllowanceDeferredTaxAssetChangeInAmount, OtherNonoperatingIncomeExpense. Sıfır olmayan her değer bir satır.
- G3 SATIN ALMA: companyfacts BusinessCombinationConsiderationTransferred1, PaymentsToAcquireBusinessesNetOfCashAcquired, BusinessAcquisitionsProFormaRevenue (son 8 çeyrek); ayrıca D6'nın her biri için madde 2.01 metninin ilk 600 karakteri (alıntı).
- G4 MÜŞTERİ YOĞUNLUĞU: D1 ve DP'de adı 'ConcentrationRisk' içeren bütün `ix:nonFraction` öğeleri: boyut = üye çiftleri, dönem, değer, alıntı.
- G5 YÖNETİM BEKLENTİSİ: D5'in üç EX-99.1'inde cümleler (nokta + boşluk + büyük harf ile böl): şu sözcüklerden biri (guidance, outlook, expects, expect, anticipates, reaffirm, raises, lowers, target, forecast) VE şu kalıplardan biri ($, %, million, billion) geçen her cümle (bülten başına en çok 8). Hiç yoksa: deger = 'beklenti verilmemiş', alıntı boş, not = 'beklenti cümlesi yok' + bültenin accession'ı.
- G6 HEDEF MARJ: D1 ve D5 eklerinde 'margin' VE (long-term, long term, target, goal, model) geçen cümleler (en çok 5).
- G7 İŞLETME SÜREKLİLİĞİ: D1 ve DP'de 'substantial doubt' geçen HER cümle (tam cümle; 400'ü aşarsa iki alıntı). Bölüm başlığı: cümleden önceki 5.000 karakterde şu kalıplardan EN SONUNCUSU: going concern, liquidity, risk factors, report of independent registered public accounting firm, management's discussion, basis of presentation, subsequent events; `not` sütununa bulunan kalıp ve karakter uzaklığı.
- G8 BORÇ ARAÇLARI: DP'de adı şunlardan biri olan öğeler (boyut üyeleriyle, son dönem): DebtInstrumentFaceAmount, DebtInstrumentCarryingAmount, LongTermDebt, LongTermDebtNoncurrent, LongTermDebtCurrent, ConvertibleNotesPayable, ConvertibleDebtNoncurrent, NotesPayable, LineOfCredit, LineOfCreditFacilityMaximumBorrowingCapacity, DebtInstrumentInterestRateStatedPercentage, DebtInstrumentMaturityDate, DebtInstrumentConvertibleConversionPrice1, DebtInstrumentConvertibleNumberOfEquityInstruments. Hiç yoksa BULUNAMADI.
- G9 SEYRELTİCİ ARAÇLAR: (a) DP'de ClassOfWarrantOrRightOutstanding, ClassOfWarrantOrRightExercisePriceOfWarrantsOrRights1, ClassOfWarrantOrRightNumberOfSecuritiesCalledByWarrantsOrRights, WarrantsAndRightsOutstandingMaturityDate öğeleri; (b) DP'de (at-the-market, at the market, sales agreement, equity distribution agreement, open market sale) VE '$' geçen cümleler; (c) D8'in her biri: tarih, form, accession; 424B'lerde sadeleştirilmiş metnin 'per share' geçen İLK cümlesi alıntı.
- G10 İÇERİDEN İŞLEMLER: D7'nin her XML'inde `nonDerivativeTable/nonDerivativeTransaction`: transactionDate, transactionCoding/transactionCode, transactionAmounts/transactionShares/value, transactionPricePerShare/value, transactionAcquiredDisposedCode; `reportingOwner/reportingOwnerId/rptOwnerName`; varsa `aff10b5One`. Kişi başına P ve S adedi ve tutarı (adet x fiyat), ayrı satırlar; toplam net satış ($) ayrı satır (`sira` = 0). Alıntı yerine accession; her satırın `not` sütununa katkı veren accession'lar. Son 365 günde Form 4 yoksa deger = 0, not = 'form 4 yok'.
- G11 YÖNETİM PAYI: D4'te sadeleştirilmiş metni 'as a group' içeren HER `<tr>`: bütün hücrelerin metni ' | ' ile birleşik (deger), satırın sadeleştirilmiş metni (alıntı).
- G12 DAVA / SORUŞTURMA: D1'de `item\s*3\.?\s*legal\s+proceedings`, DP'de `item\s*1\.?\s*legal\s+proceedings` (büyük / küçük harf fark etmez) düzenli ifadesinin SON geçişi (ilk geçiş içindekiler tablosudur); oradan bir sonraki `item\s*\d+[a-z]?\.` geçişine kadarki metnin ilk 800 karakteri, iki alıntı. Bölüm bir nota gönderiyorsa (note, Note) DP'de (litigation, lawsuit, class action, subpoena, investigation, complaint) geçen cümleler de (en çok 5).
- G14 DENETÇİ: G14 v1 satırlarını kopyala; ayrıca D1'deki `ix:nonNumeric name="dei:AuditorName"` değeri ve alıntısı.

## E. B2 LİSTESİ (ADIM 3 yeniden)
1. deepseek_g2_kapilar_v2.csv'de: kacinma_gecti = 1, buyukluk_gecti = 1, pist_gecti boş ya da 1, seyrelme_gecti boş ya da 1, b1_gecti 1 değil, devralma_suphe 1 değil, SIC 6000 - 6799 DEĞİL VE SIC BOŞ DEĞİL.
2. gelir_ttm < 20.000.000 olanlar kalır. gelir_ttm BOŞ olanlarda 12 ay satışı companyfacts'ten yeniden hesapla (görev 1 satış etiket sırası; son 4 çeyrek, ADIM 1 çevirmesi); >= 20.000.000 ise çıkar; hesaplanamıyorsa kalır, not = 'satış hesaplanamadı'. Yeniden hesaplanan değeri `gelir_ttm_yeni` sütununa yaz.
3. Kalan her ad için son 365 günün (13 Aralık 2025 dahil) BÜTÜN 8-K / 8-K/A bildirimleri, `items` içinde 1.01 geçenler: her bildirim bir satır; madde 1.01 metninin ilk 1.500 karakteri (B kuralıyla sadeleştirilmiş, birebir).
Sütunlar: sembol, ad, sic, piyasa_degeri, gelir_ttm, gelir_ttm_yeni, bildirim_tarihi, accession, belge_url, karsi_taraf, metin_1500. Sıralama ve seçim yapma.

## F. HESAP (ADIM 4 yeniden; pist YOK)
v1 sütunları, pist_ay hariç. Tekrarlayan gelir için G1 satırlarını şu sözcük kuralıyla sınıfla ve sınıfı `deepseek_g5_gelir_sinif_v2.csv`'ye yaz (sembol, etiket, üyeler, donem, deger, sinif): etiket ya da üye adında license, licensing, collaboration, milestone, grant, upfront geçen = 'T'; product, service, royalty, subscription geçen = 'R'; ikisi de geçen ya da hiçbiri = 'D'. Toplam satırı (boyutsuz) sınıflanmaz. tekrarlayan_pay = T toplamı / boyutsuz toplam satış (son çeyrek); tekrarlayan_buyume = R toplamı son çeyrek / R toplamı bir yıl önceki çeyrek. Sınıflama mekaniktir; ana model satır satır yeniden okur.

## G. BELGE PAKETİ (zorunlu; ana model SEC belge sunucusuna erişemiyor)
- Alıntı aldığın HER belgeyi ve bütün Form 4 XML'lerini indirdiğin gibi (bayt değiştirmeden) tek pakete koy: `deepseek_g5_belgeler.tar.xz`; 25 MB'ı aşarsa `split -b 25m` ile parçala (`.part_aa`, `.part_ab` ...).
- Dosya adı: `{accession}__{belge_adi}`.
- `deepseek_g5_belge_manifest.csv`: sembol, accession, form, belge_url, dosya, bayt, sha256.
- Ana model her alıntıyı bu dosyalarda arar ve 10-K / 10-Q dosyalarındaki XBRL satış, net kâr ve toplam varlık değerlerini companyfacts'teki aynı accession değerleriyle karşılaştırır.

## TESLİM
- `deepseek_g5_ozut_v2.csv` (v1 şeması; 28 ad; G1 - G15), `deepseek_g5_gelir_sinif_v2.csv`, `deepseek_g5_hesap_v2.csv`, `deepseek_g5_b2_havuz_v2.csv`, `deepseek_g5_belgeler.tar.xz` (ya da parçaları), `deepseek_g5_belge_manifest.csv`, `RAPOR_G5_D1.md`.
- RAPOR_G5_D1.md başlıkları: KAPSAM (ad başına D1 .. D8 accession'ları; alan başına bulunan / BULUNAMADI sayısı), ALINTI SINAMASI (toplam alıntı, kendi kodunla bulunamayan; 0 olmalı), ÖRNEK (AGIO ve BKSY'nin G1, G7, G8, G10, G12 satırlarının tamamı), B2 (temizlikten önce / sonra ad sayısı, çıkarılanlar ve nedeni, toplam bildirim sayısı), EKSİK, HATA. Yorum, değerlendirme, öneri YAZMA.
