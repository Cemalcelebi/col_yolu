# DeepSeek görevi 1: düzeltme turu 2

Yazan: Claude, 12 Aralık 2026. `deepseek_adim1.csv` (düzeltme turu 1 sonrası) SEC'ten bağımsız okunarak ve kendi tablomuzla 63 sembolde karşılaştırılarak denetlendi. Gelir, faaliyet kârı, net kâr, nakit akışı, nakit, borç ve 'yeni bilanço' / 'tek seferlik vergi' alanları tutuyor; emeğin için teşekkürler. Aşağıdaki üç kusur düzeltilmeli. Hepsi GENEL kuraldır; sembole özel ayar yasağı, uydurma yasağı ve kimlik kuralı (SEC_UA yalnız sec.gov'a; hiçbir dosyaya yazılmaz) aynen sürer.

## D8. PAY SAYISI (en önemli; piyasa değeri ve pay artışı buna bağlı)
63 sembolün 4'ünde pay sayısı yanlış:
- ESKİ KAYIT: `dei:EntityCommonStockSharesOutstanding` companyfacts'te bazı şirketlerde yıllardır güncellenmemiş; kod en son tarihli kaydı tarihine bakmadan alıyor. ANIP: `pay_simdi` 2013, `pay_gecen_yil` 2012 kaydı (sonuç `pay_artis` -%79,8; gerçekte pay sayısı yaklaşık 22,9 M). ATRO: 2023 kaydı 32,3 M (son çeyreğin ağırlıklı ortalaması 43,0 M).
- GELECEK TARİHLİ KAYIT: REPX'te şirket bir kaydı 2029-04-03 tarihiyle girmiş (yazım hatası); kod onu 'en yeni' saydı (20,4 M; doğru 2026-11-02 kaydı 22,1 M).
- ÇİFT SAYIM: GCT'de instance yedeğinden 71,2 M çıkıyor; son çeyreğin ağırlıklı ortalaması 35,8 M (sınıf kırılımları ile toplam birlikte toplanmış görünüyor). Piyasa değeri bu yüzden 5,07 B$ yazıldı.
Yapılacak:
1. Pay kaydının tarihi şu aralıkta olmalı: `donem_sonu` - 120 gün <= tarih <= `son_bildirim_tarihi` + 5 gün. Aralık dışındaki kayıt kullanılmaz (gelecek tarihli kayıt yazım hatası sayılır). Aralıkta kayıt yoksa aynı bildirimin (aynı accession) instance'ı okunur.
2. Çok sınıflı pay: boyutsuz toplam varsa YALNIZ o; yoksa sınıf kırılımlarının toplamı. İkisi birlikte toplanmaz.
3. Sağlama: `pay_simdi` / son çeyreğin `WeightedAverageNumberOfSharesOutstandingBasic` 0,75 - 1,33 dışındaysa `pay_suphe` = 1.
4. `pay_gecen_yil` aynı kurallarla, bir yıl önceki aynı çeyreğin bildirimi için (sağlama: o çeyreğin ağırlıklı ortalaması).
5. Yeni sütunlar: `pay_tarih`, `pay_gecen_yil_tarih`, `pay_suphe`. `piyasa_degeri` ve `pay_artis` bu düzeltmeden sonra yeniden hesaplanır.

## D9. KISA VADELİ YATIRIM
AUPH'ta `kv_yatirim` boş; şirketin `DebtSecuritiesCurrent` kaydı 440,7 M$. Bu yüzden `net_borc` +9,4 M$ çıkıyor, gerçekte yaklaşık -431 M$. Etiket listesine ekle (yoksa): `DebtSecuritiesCurrent`, `AvailableForSaleSecuritiesDebtSecuritiesCurrent`, `MarketableSecuritiesCurrent`, `ShortTermInvestments`, `HeldToMaturitySecuritiesCurrent`, `OtherShortTermInvestments`. Tek bir toplam al (en kapsamlı); nakitle ve birbirleriyle iki kez sayma. Kullanılan etiketi `notlar`'a yaz.

## D10. BORÇ 'DAR' TOPLAMINA BÜYÜKLÜK SAĞLAMASI
PANL'da 'en kapsamlı' diye seçilen etiket (35,8 M$) şirketin kendi uzun vadeli kısım etiketinden (228,7 M$) küçük; şirket etiketi yanlış kullanmış. Kural: herhangi bir 'uzun vadeli kısım' etiketi `borc_dar`'dan büyükse `borc_dar` = uzun vadeli kısım + cari kısım (aynı dönem; `OtherLongTermDebtCurrent` dahil cari etiketlerden biri); `borc_suphe` = 1 kalır; `borc_kurali`'na yaz.

## D11. RAPOR VE YENİDEN KOŞU
- RAPOR'a "DÜZELTME TURU 2" başlığı: her D için ne değişti; ADIM 1'de `pay_simdi`, `piyasa_degeri`, `kv_yatirim`, `borc_tam` değişen semboller (eski / yeni); `pay_suphe` = 1 sayısı (ADIM 1 ve ADIM 2 ayrı); ADIM 2'de piyasa değeri düzeltmesiyle evrene GİREN ve evrenden ÇIKAN şirket sayısı.
- Önceki AÇIK TESTLER yeniden (tuttu / tutmadı + sayı).
- `adim1` ve `adim2`'yi yeniden koş; `deepseek_adim2_elenen.csv` de yeniden üretilir.
Teslim: aynı dosya adları.
