# DeepSeek görev 2, düzeltme turu 1

Yazan: Claude, 13 Aralık 2026. Girdi: senin `deepseek_g2_kapilar.csv` ve `deepseek_adim2_evren.csv` dosyaların. Denetim sonucu: satış (rastgele 20 satırda 20 / 20 SEC ile birebir), pay sayısı (19 / 20 ağırlıklı ortalamanın %4'ü içinde; 20.'si doğru biçimde şüpheli işaretli) ve 10 kat hesabı (59 / 59 birebir) DOĞRU. Aşağıdaki beş düzeltmeyi yap; görev 1 ve 2'nin kesin kuralları aynen sürer (uydurma yok; sembole özel ayar yok; SEC_UA yalnız sec.gov'a ve hiçbir dosyaya yazılmaz; en çok 8 istek/sn; yorum ve hisse önerisi yok; eşik değiştirme yok).

## E1. Brüt kâr
`brut_kar_ttm` = `GrossProfit` 12 ay; yoksa gelir_ttm - şu sıradaki İLK bulunan maliyet etiketinin 12 ayı: `CostOfRevenue`, `CostOfGoodsAndServicesSold`, `CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization`, `CostOfServices`, `CostOfGoodsSold`. Hangi etiketin kullanıldığını yeni `brut_kaynak` sütununa yaz. Hiçbiri yoksa `brut_kar_ttm` boş ve yeni `brut_yok` = 1.
Örnek: COHU ve GLOO üçüncü etiketi kullanıyor (şu an boş çıkıyor).

## E2. Sıfır payda
`gelir_q_gecen_yil` <= 0 ve `gelir_q` > 0 ise yeni `yeni_gelir` = 1; `son_ceyrek_buyume` boş kalır.
Örnek: ABEO (gelir_q 13,49 M$, geçen yıl 0).

## E3. En yeni dönemde satış etiketi
`gelir_q` / `gelir_ttm` için seçtiğin etiket `donem_sonu` döneminde yoksa, AYNI dönem için görev 1'in satış etiketi sırasındaki öteki etiketlere bak. Örnek: AWR, BSRR, CODI, NWN, QVCG, UROY, YARW, YEXT, FUBO şu an satışsız çıkıyor.

## E4. Pay şüphesi
`pay_suphe` = 1 satırlarda ek sütunlar: `pay_waso` (`donem_sonu` dönemindeki `WeightedAverageNumberOfSharesOutstandingBasic`), `piyasa_degeri_waso` = pay_waso x kapanis, `pay_artis_waso` (aynı tanımla, geçen yılın aynı dönemindeki WASO'ya göre).

## E5. Kapılar ve hepsi_mekanik (yeni tanım)
- `b1_gecti`: gelir_ttm >= 20 M$ VE (gelir_q / gelir_q_gecen_yil >= 1,30 YA DA yeni_gelir = 1) VE (brut_kar_ttm > 0 YA DA brut_yok = 1).
- `buyukluk_gecti` ve `seyrelme_gecti`, pay_suphe = 1 satırlarda: iki pay sayısıyla (pay_simdi ve pay_waso) ayrı hesapla; ikisinde de 1 ise 1, ikisinde de 0 ise 0, farklıysa boş ve neden "pay dosyada".
- `pist_gecti`: ocf_ttm boş ya da (ocf_ttm = 0 VE nakit boş ya da 0) ise boş, neden "veri yok".
- `hepsi_mekanik` = kacinma 1 VE b1 1 VE pist 1 VE buyukluk 1 ya da "pay dosyada" VE seyrelme 1 ya da "pay dosyada" VE borc 1 ya da boş. Yeni `dosyada_kontrol` sütunu: hepsi_mekanik = 1 olan satırda brut_yok, yeni_gelir, "pay dosyada" ve borç boşluğundan hangileri varsa virgülle yaz.
- ADIM C'yi yeni hepsi_mekanik = 1 satırlarına aynen uygula. `yeni_gelir` = 1 satırlar sıraya girmez; `deepseek_g2_yeni_gelir.csv` dosyasına gelir_ttm'ye göre büyükten küçüğe yazılır.

## Teslim
`deepseek_g2_kapilar.csv` (aynı ad, üzerine yaz), `deepseek_g2_b1_ilk40.csv`, `deepseek_g2_yeni_gelir.csv`, `RAPOR_G2.md` sonuna "DÜZELTME TURU 1" bölümü: her düzeltmenin kaç satırı değiştirdiği; hepsi_mekanik'e giren / çıkan sembol sayıları (adlarıyla); COHU, GLOO, ABEO, AWR ve rastgele 3 satırda yeni sütunların hesabı; HATA başlığı.
