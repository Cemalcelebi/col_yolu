# EK İŞ TANIMI (DÜZELTME-1): YÜRÜYEN KUTU dedektörü YK2 - 6 Aralık 2026 gece

Ana iş tanımı: KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md (değişmez). Bu ek yalnız aşağıda yazılanları değiştirir; kontrol listesi (K1-K14), yasaklar, veri, yürüyüş kuralı, rapor biçimi aynen geçerlidir.

## Neyi neden yanlış bulduk (ilk koşu: KUCUK_MUM_YURUYEN_2026-12-06.md §2)
G2 pencere ORTALAMASIYLA yazılmıştı (ana modelin yazım hatası): 9 haftalık pencerenin yalnız 3 - 6 haftası küçükken geçiyor; 'uzun' şartı küçük mum SAYISINI değil pencere boyunu ölçüyor. Cemal'in sözü: "kutu uzun olmalı, çok sayıda mum içermeli" ve "öteki bölgelerde olmadığı kadar fazla küçük mum". Kanıt (sonuç değil, tanım sınaması): sentetik POZ kutusu 3. haftada görüldü (beklenen 9. - 11. hafta); NEG-i (çöküş sonrası 6 haftalık sakinlik) kutu sayıldı; barları karıştırılmış rastgele seride aktif hafta payı %18,6, gerçek veride %21,1 (dedektör ayırt etmiyor); 0,90 ve 1,00 eşiklerinde rastgele > gerçek.
Gerekçe Cemal'in etiketlerini yakalama oranı DEĞİLDİR: yeni yazımın Cemal'in 2026 kutularını daha AZ yakalaması beklenir; olduğu gibi yazılır.

## YK2 (G1 ve G3 aynen; yalnız G2 değişir)
- S aynı tanım (pencere başlangıcından önceki en yeni 156 geçerli haftanın b ortancası; en az 52).
- KÜÇÜK HAFTA: b <= e x S. e = 0,75 (ANA); merdiven 0,90 ve 1,00 (yalnız rapor tablosu).
- G2': pencerenin İLK haftası küçük VE penceredeki küçük OLMAYAN hafta sayısı <= max(2, floor(0,20 x L)) (Cemal: "arada bir iki mum uzun olur").
- KUTU(T) = G2' ve G3'ü sağlayan EN UZUN pencere (L = 9 .. 30). Kutu dönemi, T_ilk, T_son, çıkış, bilgi sütunları aynı; KM / S (en büyük 2 atılmış ortalama) artık yalnız bilgi sütunu; ek bilgi sütunu: küçük hafta sayısı / L.
- YK1 çıktıları silinmez: csv ve rapor '_yk1' ekiyle saklanır; yeni çıktılar ana adlara yazılır; raporun başında YK1 / YK2 yan yana özet tablo (üç eşik: '1' yakalama haftalık / günlük, '2' aktif, ✓ aktif, aktif hafta payı gerçek / rastgele, kutu sayısı).

## Testler (sözlü beklentiler ANA eşikte TUTMAK ZORUNDA)
- Sentetik seriler belirlenimci kurulur: 'normal' haftalarda (segment dışı dahil) b, S'in 0,90 - 1,50 katı aralığında (0,75 x S altına inmez); segment dışı kapanış sürüklenmesiz; NEG-iv'te 5 dev mum eşit aralıklı (yaklaşık 3 haftada bir).
- POZ: bulunur, T_ilk kutunun 9. - 11. haftası. NEG-i, NEG-ii, NEG-iii, NEG-iv: ANA eşikte kutu YOK. Beklenti tutmuyorsa `kos` KOŞMAZ; tanım / eşik oynatılmaz; neden yazılır ve ana modele dönülür.
- 'Dedektör = bağımsız hesap' eşitlik testleri, Y-T1 kesme testi ve rastgele taban aynen koşar.

## PDF
- İşaretleme dönemi 2016-01-01 .. 2019-12-31 (kutu seyrekleşeceği için 4 yıl; YK2 sonucu görülmeden yazıldı). Hisse seçimi aynı kural (aynı 4 hisse). 'Boş bölüm' sayfası 52 haftada bir. Gerisi (ad yok, eksenler yalnız sayfa tarihine kadar, ✓ / ✗ kutucuğu, kapak) aynı; kapaktaki kural özeti YK2'ye göre: "en az 9 hafta; mumların en az %80'i hissenin kendi 3 yıllık ortancasının 0,75'inden küçük (bir iki uzun mum bozmaz); aşağı kaymıyor".
- Levhalar ve BITTI dosyası yeniden yazılır: KM_SCR/yuruyen/BITTI_YURUYEN2.md (en çok 60 satır).
