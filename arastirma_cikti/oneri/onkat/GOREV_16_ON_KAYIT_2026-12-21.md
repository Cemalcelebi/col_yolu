# Görev 16 ön kaydı (ana model; sonuç ve veri görülmeden; DeepSeek'e verilmez)
CEMAL'İN SÖZÜ (21 Aralık 2026, 'bozulan şey düzelmiş mi' ölçümü sorusuna): "tabiki de o ters giden veya tersi iyi haberden sonra bozulan, daha doğrusu yolda iken karşılaştığı bütün haberleri okuyarak beklentisini şekillendirmeli, dinamik olmalı".
KARAR UFKU: 15 mum (17 Kasım kuralı; 21 Aralık EK). 60 gün hesaplanmaz.
OLAYLAR: görev 14 (SMA200'ü yeşil mumla kıran düşmüş ABD hissesi, 2015 - 2026, n 2.791; 15 mumla TUTMADI: M2r -0,009 [-0,028; +0,011]). Kontroller görev 14'ün (aynı gün, düşmüş + likit, kırmayan; 5'er). Bu formasyonda 3. yöntem (1: 60 gün; 2: 15 mum; 3: 15 mum + haber).

## S1 — girişte okuma (statik): 'bozulan şey düzelmiş mi'
- TEMEL DÜZELDİ = IYI_SAYI = OLCU_SAYI = 3: t'de bilinen son raporda satış büyümesi bir önceki çeyreğinkinden hızlı, faaliyet marjı geçen yılın aynı çeyreğinden iyi, işletme nakdi geçen yılın aynı çeyreğinden iyi. SÜRÜYOR = IYI_SAYI = 0 ve OLCU_SAYI = 3. MEKANİK VEKİLDİR: 2.791 düşüşün nedeni tek tek okunmaz; Cemal'e böyle yazılır.
- BİRİNCİL: TEMEL DÜZELDİ kırılımların M2r'si (3 Aralık cetveli: z = ln(C15 / O1) / (VOL60 x kök 15); olayın kendi görev 14 kontrolleri içindeki sırası - 0,50). ADAY: gün kümeli %95 alt uç > 0 VE 2015-19 / 2020-22 / 2023-26 hücrelerinin hiçbirinin üst ucu < 0. TUTMADI: üst uç < +0,10. Değilse ÖLÇÜLEMEDİ. n < 300 -> ÖLÇÜLEMEDİ (güç).
- İKİNCİL (ikincinin eklediği; devir 2 kuralı 2): aynı olayların M2r'si DÜZELDİ EŞLERİ içinde (kırılımın, temeli düzelmiş şirkete eklediği). Aynı etiket kuralı; eşi < 3 olan olay dışarıda.
- BİLGİ: DÜZELDİ - SÜRÜYOR kırılım farkı (M2r); doz IYI_SAYI 0 / 1 / 2 / 3; RAPOR_YASI <= 20 işlem günü alt kümesi; ONCE20'de NEG olan olaylar.
- PLASEBO (gerçek sonuçtan ÖNCE): IYI_SAYI = 3 olan görev 14 kontrollerinden rastgele 'sahte olay', aynı olayın kalan kontrollerine göre M2r; 200 tekrar; alt uç > 0 payı > %10 ya da |ortalama| > 0,02 -> CETVEL KUSURLU (ÖLÇÜLEMEDİ).
- MUTLAK (bilgi, kontrolle yan yana): 15 mumda +%5 / +%10 / -%5 gören; önce +%5 / önce -%5.

## S2 — yolda okuma (dinamik): Cemal'in asıl sözü
- P0: O1'de al, C15'te sat. P1: t+k kapanışında (k = 0 .. 14) NEG ya da RAPOR_SINIF = KOTU bilinirse O(k+1)'de sat; k = 0 ise hiç girme (getiri 0). Haber gelmeyen olayda P1 = P0.
- BİRİNCİL: haber gelen (P1'in değiştirdiği) olaylarda Δ = getiri(P1) - getiri(P0) (basit getiri) ortalaması, gün kümeli %95 aralık. KARŞILAŞTIRMA: RASTGELE ÇIKIŞ: haber gelmeyen olaylardan aynı sayıda, aynı k dağılımıyla rastgele seçilip aynı günde çıkılır; 1.000 tekrar; Δ dağılımı.
- ADAY: alt uç > 0 VE Δ rastgele çıkış dağılımının %95'inin üstünde. TUTMADI: üst uç < +3 puan. Değilse ÖLÇÜLEMEDİ. Haber gelen olay < 100 -> UYGULANAMADI.
- AYNA (zorunlu; bilgi): RAPOR_SINIF = IYI gelen olaylarda O(k+1) -> C15 getirisi, aynı k'da haber gelmeyen olaylarınkiyle yan yana ('iyi haberde kal' ayrı kural değil).
- BİLGİ: aynı P1 kontrollerde (haber okuma kırılıma mı özgü); NEG türleri ayrı (3.02 / satış izahnamesi / NT / öteki) sayı ve sonrası; BULTEN günü fiyat tepkisi.

## Sınırlar (önceden yazılı)
Yalnız SEC bildirimleri (gazete / sosyal medya arşivi yok; canlı izlemede okunabilir, geçmişte ölçülemez); rapor içeriği yalnız sayılardan; 8-K 2.02 bülteni 10-Q'dan önce gelir ve sınıflanmaz (gecikme); yaşayan hisseler; açık veri (olaylar daha önce bakıldı); sonuç en fazla ADAY.

## Denetim (ana model)
Aşama 2 sayımları ön kayıttaki n şartlarıyla; kesme farkı 0; g16_ornek_ham'dan 3 örnek SEC sayfasında elle (WebFetch); iki olayda m1 - m3 ham çeyrekten yeniden; 5 örnekte acceptance -> bilinme; olay / kontrol fiyat yolunun g14 ile aynı olduğu (C15 / O1 iki olayda); sonuç tabloları ana modelin kendi koduyla ham satırlardan.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL)
| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | görev 14 kontrolleri (aynı gün, düşmüş + likit, kırmayan) + DÜZELDİ eşleri (aynı gün, aynı temel sınıf) + S2 rastgele çıkış |
| K2 | geleceğe bakma | EVET | bilinme = acceptance < 16:00 ET ise filed günü, değilse ertesi gün; çeyrekte ilk dosyalanan değer; kesme 200 + 200 satır |
| K3 | geçerli bar | EVET | g14 paneli ve dışlamaları aynen (bölünme ± 250 gün, t+15 verisi şartı) |
| K4 | tekilleştirme | EVET | g14 olayları 60 gün tekil; haberde aynı accn tek satır |
| K5 | giriş fiyatı | EVET | O1; P1 çıkışı O(k+1); k = 0 ise giriş yok |
| K6 | veri birimi | EVET | USD; m1, m2 oran; m3 yalnız işaretle |
| K7 | hayatta kalma | EVET | evren bugün yaşayan 1.412 sembol; batan yok; mesajda yazılır |
| K8 | örneklem ve dönem | EVET | 2015-19 / 2020-22 / 2023-26 hücreleri; n eşikleri 300 / 100 |
| K9 | ön kayıt | EVET | bu dosya, görev dosyasıyla birlikte veri gelmeden commit |
| K10 | ayrıştırma | EVET | etiket dönem başına en erken dosyalanan; 10 ham örnek + 3 SEC elle |
| K11 | yeniden üretim | EVET | DeepSeek sonuç tablosu yazmaz; sonuçlar ana modelin koduyla ham satırlardan |
| K12 | ifade | EVET | mekanik vekil olduğu yazılır; mutlak paylar yan yana; öneri dili yok |
| K13 | süreç | EVET | defter yalnız ana model; DeepSeek yalnız default-workspace\g16'ya yazar |
| K14 | boyut (gerçek para) | UYGULANMAZ | ölçüm; gerçek işlem yok (EYE şartı ayrı, ONERI_DEFTERI) |
