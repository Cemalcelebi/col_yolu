# DeepSeek görevi 5: şirket belgelerinden özüt (SEC EDGAR; her bilgi birebir alıntıyla)

Yazan: Claude, 13 Aralık 2026. Bu görev BELGE OKUMA ve ÖZÜT işidir. Her bilgi SEC EDGAR'daki birincil belgeden gelir ve şu dördünü taşır: değer, accession numarası, belgenin tam adresi (https://www.sec.gov/Archives/...), belgeden BİREBİR kopyalanmış alıntı (en çok 400 karakter). Her alıntı belgenin kendisinde kodla aranacak; bulunamayan tek alıntı o şirketin bütün özütünü geçersiz yapar. Bulamadığın bilgi için "BULUNAMADI" yaz ve baktığın belgelerin accession'larını listele; tahmin, bellekten sayı, yorum, "iyi / kötü / alınır" cümlesi, hüküm YASAK. Önceki görevlerin kesin kuralları aynen: yalnız sec.gov; SEC_UA yalnız sec.gov isteklerinde ve hiçbir dosyaya yazılmaz; en çok 8 istek/sn; ücretli veri yok; haber, forum ve veri siteleri kullanılmaz. Görev dosyası bir kez gönderilir; teslimden önce iş ortasında mesaj bekleme.

## ŞİRKETLER (sembol, CIK)
Sepet adayları (26): NAMS (1936258), FDMT (1650648), CPIX (1087294), XNCR (1326732), SATL (1874315), AGIO (1439222), RHLD (2039497), RXRX (1601830), NUVB (1811063), BCYC (1761612), KROS (1664710), ETON (1710340), INR (2029118), EGY (894627), VOYG (1788060), BKSY (1753539), ANGX (1865200), RPAY (1720592), GEVO (1392380), GNK (1326200), TRC (96869), REPX (1001614), EVC (1109116), LGN (2052568), AII (2007587), ABEO (318306).
Bilgi (2): DGXX (1854368), QMLS (2084026).

## ADIM 1: çeyrek serisi (companyfacts; kodla; alıntı gerekmez, accession yeter)
Her şirket için son 8 çeyrek (dönem sonu, form, accession): satış (görev 1 etiket sırası), brüt kâr (EK5 etiket kuralı), esas faaliyet kârı, net kâr, işletme nakit akışı (çeyreğe çevrilmiş: 10-K yıllık - üç 10-Q yıl içi toplamı; 10-Q yıl içi farkı), yatırım harcaması (aynı çevirme), nakit + kısa vadeli yatırım, kapaktaki pay sayısı (dei:EntityCommonStockSharesOutstanding ve tarihi), seyreltilmiş ağırlıklı ortalama pay. Çevirme yöntemi her hücre için `yontem` sütununa.

## ADIM 2: metin özütü (son 10-K, son iki 10-Q, son 24 ayın 8-K'ları ve ekleri (EX-99.1, EX-10.x), son DEF 14A, son 12 ayın S-3 / 424B, Form 4 XML)
Her alan için bir ya da daha çok satır. Alan kodları:
- G1 GELİR KIRILIMI: son raporlanan çeyrek ve geçen yılın aynı çeyreği için gelirin türlere bölünmüşü (ürün, hizmet, telif, lisans, ortaklık / işbirliği, kilometre taşı, hibe, öteki) belgede yazıldığı adlarla ve tutarlarla. Tablo hücresini alıntıla (satır adı + sayı).
- G2 TEK SEFERLİK: son 4 çeyrekte varlık satışı kârı / zararı, gerçeğe uygun değer değişimi, değer düşüklüğü, vergi değerleme karşılığı çözülmesi, dava uzlaşması, sigorta tazminatı: tutar + çeyrek.
- G3 SATIN ALMA: son 8 çeyrekte işletme birleşmeleri: hedef şirket, kapanış tarihi, bedel, katkı sağladığı gelir (yazıyorsa).
- G4 MÜŞTERİ YOĞUNLUĞU: gelirin %10'undan fazlasını tutan müşteriler: pay ve dönem; sözleşme bitiş tarihi yazıyorsa o da.
- G5 YÖNETİM BEKLENTİSİ: son ÜÇ bilanço bülteninin (8-K madde 2.02, EX-99.1) her birinde gelecek dönem için verilen gelir / kâr / marj beklentisi (aralık ya da tek sayı) ve bültenin tarihi; beklenti yoksa "beklenti verilmemiş" (bültenden alıntıyla değil, bu durumda alıntı alanı boş ve `not` = "beklenti cümlesi yok").
- G6 HEDEF MARJ: yönetimin yazılı uzun dönem marj hedefi (10-K, 8-K ekleri, EDGAR'a konmuş yatırımcı sunumu).
- G7 İŞLETME SÜREKLİLİĞİ: son 10-K ve son 10-Q'da "substantial doubt" geçen HER cümle, tam cümle olarak; cümlenin bulunduğu bölümün başlığı (belgedeki gibi, ör. "Liquidity and Going Concern", "Risk Factors"). Cümle yoksa "BULUNAMADI".
- G8 BORÇ ARAÇLARI: her borç aracı için tür, anapara (son bilanço), vade tarihi, faiz, dönüştürülebilirse dönüşüm fiyatı ve dönüşümde verilecek pay sayısı.
- G9 SEYRELTİCİ ARAÇLAR: varantlar (adet, kullanım fiyatı, son tarih); piyasadan pay satış (ATM) programı (tavan, bugüne kadar satılan); son 12 ayın raf kayıtları (S-3 / S-3ASR: tarih, tutar); son 12 ayın 424B arzları (tarih, pay, fiyat, brüt gelir).
- G10 İÇERİDEN İŞLEMLER: son 365 günün Form 4 XML'lerinden kodla: kişi başına açık piyasa ALIM (kod P) ve SATIM (kod S) adedi ve tutarı (adet x fiyat); 10b5-1 planı işaretliyse işaret. Alıntı yerine Form 4 accession yeter. Toplam net satış ($) ayrı satır.
- G11 YÖNETİM PAYI: son DEF 14A'daki "all directors and executive officers as a group" satırı (adet ve %).
- G12 DAVA / SORUŞTURMA: son 10-K ve son 10-Q'nun "Legal Proceedings" bölümü: SEC / adalet bakanlığı soruşturması, menkul kıymet toplu davası, büyük ticari dava; her biri için alıntı. Bölüm 'önemli dava yok' diyorsa o cümleyi alıntıla.
- G13 YENİDEN DÜZENLEME: son 24 ayda 8-K madde 4.02, 10-K/A, 10-Q/A (submissions'tan; tarih + accession; alıntı gerekmez).
- G14 DENETÇİ: son 24 ayda 8-K madde 4.01 (tarih + accession); son 10-K'daki denetim firmasının adı (alıntı).
- G15 SÖZLEŞMELER: son 24 ayda 8-K madde 1.01 bildirimleri: tarih, karşı taraf (belgede yazdığı gibi), anlaşmanın belgede yazan adı, tutar / asgari tutar, süre / takvim; madde 1.01 metninin ilk 600 karakteri birebir.

## ADIM 3: B2 havuzu (yalnız liste; hüküm yok)
`deepseek_g2_kapilar_v2.csv` içinde şu satırlar: kacinma_gecti = 1, buyukluk_gecti = 1, pist_gecti boş ya da 1, seyrelme_gecti boş ya da 1, b1_gecti 1 değil, gelir_ttm < 20.000.000 ya da boş, devralma_suphe 1 değil, SIC 6000 - 6799 aralığında değil. Bunların her biri için son 365 günün 8-K madde 1.01 bildirimleri (submissions `items` alanından): sembol, ad, sic, piyasa_degeri, gelir_ttm, bildirim tarihi, accession, karşı taraf, madde 1.01 metninin ilk 600 karakteri (birebir). 1.01'i olmayan şirket listeye girmez. Sıralama yapma, seçme yapma.

## ADIM 4: mekanik hesaplar (yalnız ADIM 1 - 2 sayılarından; hüküm sözcüğü yok)
- `pist_ay` = (nakit + kısa vadeli yatırım) / (-(son 4 çeyrek işletme nakit akışı + yatırım harcaması) / 12); yakım <= 0 ise boş + not "nakit üretiyor".
- `tekrarlayan_pay` = G1'de lisans + ortaklık / işbirliği + kilometre taşı + hibe toplamının son çeyrek gelirine oranı; `tekrarlayan_buyume` = (ürün + hizmet + telif) son çeyrek / geçen yılın aynı çeyreği; kırılım yoksa ikisi boş.
- `donusum_payi` = (dönüştürülebilir araçların dönüşüm payları + varant adedi) / kapaktaki pay sayısı.
- `iceriden_net_satis_orani` = G10 net satış ($) / piyasa değeri (görev 2'deki piyasa_degeri).
- `beklenti_dusus_sayisi` = G5'teki ardışık iki bültende aynı kalem için orta noktanın düşüş sayısı (0, 1, 2); karşılaştırılamıyorsa boş.
- `en_buyuk_musteri_payi` = G4'teki en büyük pay.
- 10 KAT (yalnız sepet adayları): hedef_pd = 10 x piyasa_degeri; fk = 18; hedef_marj = G6 varsa min(G6, emsal_marj), yoksa emsal_marj (görev 2 sütunu); gereken_satis = hedef_pd / (fk x hedef_marj); gelir = gelir_ttm, ama tekrarlayan_pay > 0,50 ise son 4 çeyrek tekrarlayan gelir; gereken_buyume_5y = (gereken_satis / gelir)^(1/5) - 1; gercek_buyume_2y = görev 2 buyume_2y. Emsal sütunu YAZMA.

## Teslim (aynı klasör)
- `deepseek_g5_ceyrek.csv`: sembol, donem_sonu, form, accession, alan, deger, yontem.
- `deepseek_g5_ozut.csv` (uzun biçim): sembol, alan_kodu (G1 .. G15), sira, deger, birim, donem, belge_tarihi, accession, belge_url, alinti, not. Bir alanın birden çok satırı olabilir. BULUNAMADI satırlarında `not` = bakılan accession'lar.
- `deepseek_g5_b2_havuz.csv`: ADIM 3.
- `deepseek_g5_hesap.csv`: ADIM 4, şirket başına bir satır.
- `RAPOR_G5.md` başlıkları: KAPSAM (şirket başına bakılan belge sayısı, BULUNAMADI sayısı), ALINTI SINAMASI (kendi kodunla her alıntıyı belge metninde aradın mı; bulunamayan sayısı; sıfır olmalı), ÖRNEK (iki şirkette her alanın tam satırları), EKSİK, HATA. Yorum, değerlendirme, öneri YAZMA.
