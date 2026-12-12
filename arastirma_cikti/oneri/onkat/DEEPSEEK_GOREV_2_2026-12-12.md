# DeepSeek görevi 2: kapı tablosu (görev 1'in düzeltme turu 2 bittikten SONRA başla)

Yazan: Claude, 12 Aralık 2026. Girdi: düzeltme turu 2'den sonraki `deepseek_adim2_evren.csv`. Bu görev yalnız MEKANİK hesaptır: aşağıdaki kuralları bütün satırlara aynen uygula. Yorum, hisse önerisi, sıralamaya kendi ölçünü katma, eşik değiştirme YASAK. Görev 1'in kesin kuralları (uydurma yok; kaynak = accession; sembole özel ayar yok; SEC_UA yalnız sec.gov'a ve hiçbir dosyaya yazılmaz; en çok 8 istek/sn; ücretli veri yok) aynen sürer. Eşikler sabittir; sonucu görüp değiştirme.

## ADIM A: eksik sütunlar (her satır için; SEC companyfacts + submissions + Yahoo)
1. `brut_kar_ttm`: `GrossProfit` 12 ay (görev 1'in 12 ay kuralı); yoksa gelir_ttm - (`CostOfRevenue` ya da `CostOfGoodsAndServicesSold`) 12 ay; ikisi de yoksa boş + `eksik_neden`.
2. `gelir_ttm_2y`: `donem_sonu`'ndan 2 yıl önceki dönemin 12 ay satışı (aynı kural). `buyume_2y` = (gelir_ttm / gelir_ttm_2y)^(1/2) - 1 (ikisi de > 0 ise; değilse boş).
3. `varlik_buyume`: `Assets` dönem sonu / bir yıl önceki aynı dönem - 1.
4. `islem_degeri_20g`: Yahoo günlük veriden son 20 işlem gününün (kapanış x hacim) ortalaması, $.
5. `raf_satisi_365g`: submissions'ta son 365 günde S-3, S-3ASR, F-3 ya da 424B5 bildirimi varsa 1.
6. `devralma_suphe`: submissions'ta son 180 günde PREM14A, DEFM14A, SC TO-T, SC 14D9 ya da SC 13E3 varsa 1 (yalnız işaret; eleme değil).

## ADIM B: kapılar (her kapı için `X_gecti` 0/1/boş ve `X_neden`)
- `buyukluk`: 50 M$ <= piyasa_degeri <= 3 B$ VE islem_degeri_20g >= 1 M$ VE SIC 6770 / 6722 / 6726 değil. `pay_suphe` = 1 ise boş + neden "pay şüpheli".
- `kacinma` (geçmek için üçü de 0): ters_bolunme_730g satırından son 500 gün; gec_bildirim son 250 gün; piyasa_degeri < 50 M$. (Ters bölünme ve geç bildirim tarihleri sende var; pencereyi 500 / 250 güne indir.)
- `b1`: gelir_ttm >= 20 M$ VE gelir_q / gelir_q_gecen_yil >= 1,30 VE brut_kar_ttm > 0.
- `pist`: (ocf_ttm - capex_ttm) > 0 YA DA (nakit + kv_yatirim) / yıllık yakım x 12 >= 18 (yıllık yakım = -(ocf_ttm - capex_ttm)). capex boşsa 0 say ve `notlar`'a yaz.
- `seyrelme`: pay_artis <= 20 (yüzde birimi). `pay_suphe` = 1 ise boş.
- `borc`: net_borc_tahvil = borc_tam - nakit - kv_yatirim (kira HARİÇ). <= 0 ise 1; > 0 ise boş + neden "vade dosyada"; `borc_suphe` = 1 ise boş + neden "borç dosyada".
- `hepsi_mekanik` = buyukluk, kacinma, b1, pist ve seyrelme 1 VE borc 1 ya da boş.

## ADIM C: 10 kat matematiği (yalnız `hepsi_mekanik` = 1 satırlar)
- `emsal_marj`: aynı SIC ilk iki hanesindeki, tablodaki net_ttm > 0 şirketlerin (net_ttm / gelir_ttm) ortancası; o grupta 5'ten az şirket varsa bütün tablodaki kârlı şirketlerin ortancası. Grubun boyunu `emsal_n` sütununa yaz.
- `gereken_satis` = 10 x piyasa_degeri / (18 x emsal_marj).
- `gereken_buyume_5y` = (gereken_satis / gelir_ttm)^(1/5) - 1.
- `sigiyor_mekanik` = 1 eğer buyume_2y > 0 VE gereken_buyume_5y <= 1,25 x buyume_2y; değilse 0.
- `son_ceyrek_buyume` = gelir_q / gelir_q_gecen_yil - 1. SIRA: `hepsi_mekanik` = 1 satırlar son_ceyrek_buyume'ye göre büyükten küçüğe; ilk 40'ı ayrı dosyaya yaz. Sıraya başka hiçbir ölçü katılmaz.

## Teslim (aynı klasör)
- `deepseek_g2_kapilar.csv`: bütün evren, bütün yeni sütunlar ve kapı sütunları.
- `deepseek_g2_b1_ilk40.csv`: sıralı ilk 40 (sembol, ad, sic, piyasa_degeri, gelir_ttm, son_ceyrek_buyume, buyume_2y, gereken_buyume_5y, sigiyor_mekanik, net_borc_tahvil, borc gerekçesi, pist ay, pay_artis, devralma_suphe, raf_satisi_365g, pay_satisi_302_365g, denetci_degisimi_365g, varlik_buyume, accession).
- `RAPOR_G2.md` başlıkları: KAPI SAYIMI (her kapıdan kaç satır geçti, kaç boş, en sık 3 neden; kapıların art arda uygulanmasında kalan sayı), ÖRNEK (rastgele 5 satırda her kapının hesabı açık açık), EKSİK, HATA.
- Yorum, "bu hisse iyi" gibi cümle, alım önerisi YAZMA.
