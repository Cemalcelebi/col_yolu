# EK İŞ TANIMI 3 (DÜZELTME-3): YK3'te kutu yüksekliği GÖVDEDEN ölçülür ve ŞARTTIR - 6 Aralık 2026 gece

Ana iş tanımı, ek 1 (YK2) ve ek 2 (YK3, G4 fitilden) değişmez. Bu ek yalnız EK2'deki G4'ün ÖLÇÜSÜNÜ ve eşiğini değiştirir, bir test ve rapor satırları ekler. EK2 koşusunun sonucu bu ek yazılırken görülmedi. Kontrol listesi (K1-K14), yasaklar, veri, yürüyüş aynen.

## Neyi neden yanlış bulduk
Cemal (6 Aralık 2026 gece, EK2'den sonra): "Ama kutu yüksekliği de aynı küçük mum gibi şart olsun, önemli, skill; sadece kutu yüksekliği fitillerden hesaplanmasın, mumların gövdeleri esas alsın."
Kusur: EK2'de G4 fitilden (en yüksek H - en düşük L) yazılmıştı. Tek bir uzun fitil kutuyu yüksek gösterir; Cemal kutuyu gövdelerin oturduğu banttan okuyor.
Ölçü (ana modelin kısa hesabı, kutu sınırlarıyla; GÖVDE yüksekliği = (en yüksek max(O, C) - en düşük min(O, C)) / kapanış ortancası / S; parantezde fitil yüksekliği):
- Cemal'in temiz örnekleri: KOCMT_K1 1,87 (2,45); s.3'te Hisse 1'de çizdiği kutu dar okumayla 2,32 (2,79), geniş okumayla (yükselişin ilk haftaları içinde) 2,98 (3,56); ESAB_B1 2,38 (2,95); RBCAA 2,20; TKFEN_K1A 1,98; CNXC 1,76; ✓ koyduğu beş kutu 0,78 - 1,94.
- Reddettiği: Hisse 1 kod kutusu 4,01 - 4,56 (4,14 - 5,02).
- Yükselişin başını içine alan 6 Aralık daireleri: 2,94 - 10,4 (bilinen sorun; Ç334).
- Kodun 0,75 kutularında (57) gövde / fitil ortanca oranı 0,73 (1,62 / 2,22).

## G4 (EK2'deki G4'ün yerine)
- YUKSEKLIK_GOVDE(W) = (penceredeki en yüksek max(O, C) - en düşük min(O, C)) / penceredeki kapanış ortancası <= 2,50 x S. S aynı (fitil dahil haftalık mum boyu ortancası; küçük mum ölçüsü DEĞİŞMEZ).
- Eşik gerekçesi: EK2'deki fitil eşiği 3,00'ün gövde karşılığı (0,73 x 3,00 = 2,2; yuvarlak 2,50); Cemal'in temiz örnekleri en çok 2,38, reddettiği en az 4,01. [Ana modelin yazımı, ADAY; Cemal'in ✓ / ✗'siyle sınanır; sonuç görüldükten sonra oynatılmaz.]
- KUTU(T) = G2', G3 ve G4'ü (gövde) sağlayan EN UZUN pencere (L = 9 .. 30). G4 küçük mum kapısı gibi ZORUNLU; üç küçük mum eşiğinde (0,75 ANA; 0,90; 1,00) de uygulanır.
- csv bilgi sütunları: YUKSEKLIK_GOVDE_S ve YUKSEKLIK_FITIL_S (ikisi de).
- Bilgi merdiveni (yalnız rapor, ANA küçük mum eşiğinde): gövde tavanı 2,00 / 2,50 (ANA) / 3,00 ve karşılaştırma için EK2 yazımı (fitil 3,00): kutu sayısı, aktif hafta payı gerçek / rastgele.

## Testler (sözlü beklentiler ANA eşikte TUTMAK ZORUNDA; tutmuyorsa `kos` koşmaz, tanım / eşik oynatılmaz, ana modele dönülür)
- EK2'deki bütün testler aynen (POZ, NEG-i .. iv, NEG-v yükselen basamak -> kutu yok; POZ-2 ardından gelen yatay bölge -> bulunur), yükseklik gövdeden.
- Yeni POZ-3 (gövde / fitil ayrımı): 12 haftalık yatay, küçük mumlu bölge; gövdeler 1,5 x S'lik bantta; iki haftada uzun fitil (o iki hafta küçük DEĞİL; fitil yüksekliği 4 x S) -> ANA eşikte BULUNUR (fitil ölçüsüyle kalırdı; testte ikisi de gösterilir).
- Kesme testi (Y-T1), eşitlik testleri, rastgele taban aynen.

## Rapor (KUCUK_MUM_YURUYEN_2026-12-06.md yeniden yazılır; EK2'deki rapor eklerinin hepsi + aşağıdakiler)
- Başta YK1 / YK2 / YK3 yan yana özet (üç küçük mum eşiği).
- Yükseklik geçen her tabloda iki sütun: GÖVDE / S (kapı) ve FİTİL / S (bilgi).
- Hisse 1 (A): Cemal'in reddettiği 2017-02-24 .. 2017-08-04 bölgesinde YK3 kutu görüyor mu (uçları, iki yükseklik); Cemal'in çizdiği kutu (2016-09-12 .. 2017-01-13; dar okuma .. 2016-12-30) üç eşikte YAKALADI mı; kalıyorsa HANGİ kapıdan (G2' küçük hafta sayısı / L, G3, G4).
- BİLGİ SATIRI (kural DEĞİL; karar için): küçük mum kapısı OLMADAN (yalnız G1 uzunluk + G3 + G4 gövde): Cemal'in '1' yakalama (haftalık / günlük), '2' aktif, ✓ aktif, Hisse 1'deki Cemal kutusu, aktif hafta payı gerçek / rastgele, kutu sayısı. Bu satır PDF'e, csv'nin ana satırlarına ve skill'e girmez.
- PDF ÜRETİLMEZ, mevcut PDF'e ve levhalara dokunulmaz (Cemal onu işaretliyor).
- KM_SCR/yuruyen/BITTI_YURUYEN3.md (en çok 50 satır).
