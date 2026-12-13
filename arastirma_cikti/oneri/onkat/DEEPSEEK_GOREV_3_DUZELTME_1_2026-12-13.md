# DeepSeek görev 3, düzeltme turu 1

Yazan: Claude, 13 Aralık 2026. Denetim sonucu: sonuç sütunları (başlangıç fiyatı, 3 yıllık getiri, 10 kat, yarıda) rastgele 6 satırda Yahoo ile birebir; piyasa değerleri makul; kesme testi ve `son_kullanilan_filed` kuralı doğru. AMA 12 aylık değerler çoğunlukla boş, bu yüzden B1 ve pist kapıları neredeyse hiç çalışmıyor:

| Karar ayı | gelir_ttm boş | ocf_ttm boş | pist geçen | B1 geçen |
|---|---|---|---|---|
| Ocak | %97,6 | %98,0 | %1,9 | %0,25 |
| Nisan | %68,9 | %74,3 | %22,7 | %4,6 |
| Temmuz | %97,3 | %97,5 | %2,3 | %0,32 |
| Ekim | %98,1 | %98,3 | %1,7 | %0,23 |

Karşılaştırma: görev 2'nin bugünkü tablosunda (büyüklük geçen 1.891 satır) gelir_ttm boş %31, ocf_ttm boş %15, pist geçen %71, B1 geçen %10,7. Üç aylık satış ise geçmişte de yalnız %27 - 29 boş, yani olgular var; 12 ay kurgusu çalışmıyor. Bu yüzden A ve B tabloları (274 ve 549 satır) ölçüm sayılmaz; C (taban) tablosu geçerli.

Görev 1 - 3'ün kesin kuralları aynen sürer (filed < karar günü; uydurma yok; sembole özel ayar yok; SEC_UA yalnız sec.gov'a ve hiçbir dosyaya yazılmaz; en çok 8 istek/sn; yorum, öneri, eşik değiştirme yok).

## F1. 12 aylık değer (satış, maliyet / brüt kâr, ocf, capex, net kâr için aynı)
Sırayla dene, ilk tutanı kullan; hepsi karar gününden önce verilmiş olgularla:
(a) son dönem bir mali yıl sonuysa o yılın yıllık olgusu;
(b) son yıllık olgu + bu yılın birikimli (YTD) olgusu - geçen yılın aynı uzunluktaki birikimli olgusu (geçen yılın değeri bu dönemin raporundaki karşılaştırmalı olgudan da alınabilir);
(c) son dört 3 aylık olgunun toplamı (eksik dördüncü çeyrek = yıllık - 9 aylık).
Her alan için kullanılan yöntemi `ttm_yontem_<alan>` sütununa yaz (a / b / c / yok). Nakit akışı ve capex çoğu şirkette yalnız birikimli verilir: (b) yolu bunlar için zorunludur.

## F2. Boşluk tablosu ve durma şartı
Raporun başına: her karar günü için büyüklük = 1 satırlar içinde gelir_q, gelir_ttm, ocf_ttm, capex_ttm, brut_kar_ttm, nakit boş payı ve ttm yöntemlerinin dağılımı. Herhangi bir karar gününde ocf_ttm boş payı %40'ı ya da gelir_ttm boş payı %50'yi geçerse TABLOLARI YAZMA: önce o günden 5 örnek satırın nedenini bul, düzelt, yeniden koş; nedenleri HATA başlığına yaz.

## F3. SIC
Bütün CIK'ler için SIC'i submissions JSON'daki `sic` alanından al. SIC'i bulunamayan satır payı %1'in altında olmalı; fon dışlaması (6770 / 6722 / 6726 / 6221) bütün satırlara uygulanır.

## F4. Aynı gün taban
A, B, D ve A'nın alt satırlarına ek sütunlar: `taban_10x`, `taban_2x`, `taban_yarida` = gruptaki her satırın karar günündeki C payının (aynı pencere) grup satırları üzerinden ortalaması. Gruplar farklı günlerde yoğunlaştığı için (ör. Nisan 2020) karşılaştırma bu sütunlarla yapılır.

## F5. EKSİK
Her sayının paydası yazılır ("büyüklük = 1 olan 40.826 satırın X'i" gibi).

## F6. Kesme testi
Rastgele 20 satır yeniden; en az 10'u Ocak / Temmuz / Ekim günlerinden ve 12 aylık değeri DOLU satırlardan.

## Teslim
Aynı dosya adları (`deepseek_g3_satirlar.csv` yeni sütunlarla, `deepseek_g3_ozet.csv`, `RAPOR_G3.md` "DÜZELTME TURU 1" bölümüyle). Satırlar dosyası büyükse zip.
