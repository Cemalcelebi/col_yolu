# HABER GRUPLARI: ÖN KAYIT (22 Aralık 2026)

Cemal'in sözü (birebir özü): "haber akışına göre gruplamayı testlerde sonra mı yapalım; bazı haberlerin fiyatı %20 - 40 - 60 - 80 - 100 zıplatma gücü var; bunları testlerde mi, yoksa sen mi analiz edip yaparsın; haber akışına göre al sat yapsak olmaz mı?"
Yazım ana modelin; Cemal itiraz ederse değişir. Bu dosya arşiv metinleri ölçüme girmeden yazıldı.

KARAR UFKU: 15 mum (17 Kasım kuralı). 60 gün yalnız bilgi.

## 1. Kim yapar
- Gruplama testte, KODLA ve FİYAT GÖRÜLMEDEN yapılır (fiyatı görüp "bu iyi haberdi" demek geriye bakış olur).
- Ana model fiyatsız, rastgele 100 haberi okur; kodun grubu ile uyum < %90 ise kural düzeltilir (sonuç okunmadan), yeni 100 haberle yeniden bakılır.
- Canlıda kod grubu yazar, ana model Cemal'in takipteki hisselerinde haberin kendisini okur.

## 2. Gruplar (bir haber tek gruba girer; sıra önceliktir)
1. KÖTÜ OLAY: iflas, kottan çıkarma uyarısı (3.01), geç bildirim, işletme sürekliliği şüphesi, soruşturma / dava, denetçi değişikliği (4.01), eski bilançoya güvenilmez (4.02).
2. PAY SATIŞI: 3.02, halka arz / ATM / özel plasman / dönüştürülebilir tahvil / varant.
3. DEVRALMA: birleşme ya da satın alınma anlaşması (hedef / alıcı ayrı).
4. İLAÇ / ONAY: FDA kararı, faz sonucu (iyi / kötü ayrı).
5. BİLANÇO: 2.02 (yıl beklentisi yükseldi / düştü / değişmedi / yok ayrı).
6. SÖZLEŞME / SİPARİŞ: 1.01 ya da bültende tutarı yazılı iş; tutar / son 12 ay satışı oranı ayrı sütun; karşı tarafın adı yazılı mı.
7. DEV ORTAK: adı belli büyük şirketin yatırımı ya da ortaklığı.
8. GERİ ALIM / TEMETTÜ / BÖLÜNME.
9. YÖNETİCİ DEĞİŞİMİ (yalnız 5.02).
10. ÖTEKİ.
0. BİLDİRİMSİZ SIÇRAMA: o gün SEC bildirimi yok.

## 3. Ölçü
- Haber günü = kabul saatine göre bilinebildiği ilk işlem günü (16:00 New York sonrası ertesi güne).
- SICRAMA GÜCÜ (betimleme): grubun haberlerinin kaçı o gün en yüksekte +%20 / 40 / 60 / 80 / 100 gördü.
- ALINABİLEN KISIM (karar): giriş = haber açılıştan önceyse o günün açılışı; gün içindeyse ertesi açılış. Getiri 1, 5 ve 15 mum; +%10 ve üstü payı ile -%10 ve altı payı ayrı.
- Benzer hisse: aynı ay, aynı oynaklık dilimi, haberi olmayan gün; bilanço grubunda bilanço açıklamış ve sakin tepki almış hisse (8 - 11 Aralık dersi: yanlış benzerle bulunan üstünlük doğru benzerle düştü).
- Ayna: her "iyi" grubun karşısında aynı büyüklükte AŞAĞI açılan haberler de ölçülür.

## 4. Dönem ve karar
- Keşif 2023 - 2024; sınama 2025 - 21 Aralık 2026 (keşifte seçilen en çok 5 kural mühürlenir, sınamaya bir kez bakılır). 22 Aralık girmez; 23 Aralık sonrası canlı ileri sınama.
- Karar: benzerine göre ortalama sıra farkının ay kümeli %95 alt ucu > 0, iki dönemde aynı yön, plasebo temiz; n >= 100. Geçen sonuç ADAY'dır.
- Batan / satın alınan şirketlerin fiyatı Ocak 2027'de (Tiingo kotası); o zamana kadar her sonuçta "yalnız yaşayan hisse" yazılır. Devralma grubu fiyat gelmeden ölçülmez (satın alınan hisse eldeki fiyat verisinde yok).
- `IZ_KARNE.py kontrol` tablosu ölçüm kodundan önce bu dosyanın EK'ine doldurulur; kapı geçmeden koşu yok.

## 5. Canlı veride (23 Aralık'tan) eski verinin gösteremediği soru
Haber çıktıktan 1, 5, 15 ve 60 dakika sonra alan ne kazanır: sıçramanın kaçta kaçı o ana kadar bitmiş. Her haber için sütun g20_canli.py fiyat tablosundan.

## 6. Bu ön kayıttan ÖNCE bakılan sayım (BİLGİ; sicrama_sayim_1.py, sicrama_sayim_2.py; çıktı SICRAMA_SAYIM_2026-12-22.txt)
Yalnız 2014 - Kasım 2024 (2025 ve sonrası KAPALI tutuldu); 1.377 bugün yaşayan likit hisse. Günde +%20 kapatan 3.460 hisse-gün (yılda ~317), +%40 487, +%60 182, +%80 88, +%100 48. +%20 kapatanların %35'inde o gün SEC bildirimi var. Açılışta zaten +%20 ve üstü olan 995 günde açılıştan alan 15 mum sonra: bildirimsiz (446) ortanca -%6,7, benzerinden -5,9 puan [-10,2; -0,7]; bilanço (313) ortanca +%3,2, benzerinden +3,7 puan [+1,3; +6,7] (2014-19'da +0,2, 2020-24'te +4,5); öteki bildirimler (236) ortanca -%1,1, fark yok. Yaşayan hisse yanlılığı oynak hissede büyüktür; tekilleştirme yok; benzer = aynı ay aynı oynaklık dilimi (bilanço benzeri değil). Bu sayım 2023 - 2024'ün bir kısmını gördü: keşif dönemi zaten açık, sınama dönemi görülmedi.
