# DeepSeek görev 10, DÜZELTME 1 (19 Aralık 2026)

Yalnız VERİ İŞİ. Yorum yok. Soru sorma (DEEPSEEK_CALISMA_KURALI_SORU_SORMA_2026-12-19.md geçerli). Yeniden İNDİRME YOK: g10\ham klasöründeki JSON dosyalarından hesapla. v1 dosyalarına dokunma; yeni dosyalar _v2 ekiyle.

Denetimde tutanlar: çeyreklik gelir / net kâr / işletme nakdi (9 gizli testin 9'u). İki kusur:

## K1. Gelir (ve öteki kalemler) eski etikette takılıyor
177 sembolde gelirin son dönemi 2026-06-01'den eski (örnek ALHC: son satır 2023-12-31; şirket sonradan başka etiket kullanıyor). Neden: 'sırayla ilk bulunan etiket' kuralı.
DÜZELTME: her kalem için aday etiketlerin HEPSİNİ oku; her dönem (start, end) için değeri, o dönemi içeren etiketlerden görev 10'daki öncelik sırasıyla al (etiket sütununa hangisi olduğunu yaz). Yani etiket seçimi sembol başına değil DÖNEM başına. Gelir aday listesine ekle: Revenues, RevenueFromContractWithCustomerExcludingAssessedTax, RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueNet, RevenuesNetOfInterestExpense, InterestAndDividendIncomeOperating, PremiumsEarnedNet, RealEstateRevenueNet, HealthCareOrganizationRevenue (bu sırayla). Net kâr için ikinci sütun: 'net_kar_toplam' = ProfitLoss (azınlık dahil; varsa).
Aynı dönem-bazlı kural faaliyet_kari, net_kar, isletme_nakit için de uygulanır.

## K2. Pay sayısı ve nakit 'son değer' değil
Bazı sembollerde pay_end çok eski (WRBY 2021-11-09, ECHO 2020-09-30, ACN 2010-03-19).
DÜZELTME: pay için adaylar: dei:EntityCommonStockSharesOutstanding, us-gaap:CommonStockSharesOutstanding, us-gaap:CommonStockSharesIssued. Aynı 'end' tarihinde birden çok satır (hisse sınıfı) varsa TOPLA ve 'sinif_sayisi' yaz. 'pay' = filed <= 2026-12-18 olan kayıtlar içinde EN GEÇ end tarihli değer (eşitlikte dei önce). 'pay_1yil_once' = o end tarihinden 330 - 400 gün önceki en yakın end'in değeri (aynı etiket ailesinden; yoksa öteki aileden ve 'aile_farkli' = 1). Nakit için de EN GEÇ end.

## Teslim (g10 klasörü)
1. g10_ceyrek_v2.csv (aynı sütunlar + net_kar_toplam satırları kalem = 'net_kar_toplam')
2. g10_bilanco_v2.csv (aynı sütunlar + sinif_sayisi, aile_farkli, pay_etiket)
3. g10_duzeltme1_sayim.csv : kalem başına 'son dönemi 2026-06-01'den eski sembol sayısı' v1 ve v2; pay_end 2026-06-01'den eski sembol sayısı v1 ve v2; v1 ile v2 arasında değeri değişen (sembol, kalem, end) sayısı.
4. g10_rapor_v2.txt (yalnız sayılar; VARSAYIMLAR, EKSİK, HATA)
5. g10_kod_v2.py
Bitince tek satır: "GÖREV 10 DÜZELTME 1 TAMAM". Sonra, klasörde duruyorsa, görev 11'e kendiliğinden başla.
