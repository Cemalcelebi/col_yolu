# EK İŞ TANIMI 6 (DÜZELTME-6): YK4 = YK3 + G5 YUKARI KAYMA KAPISI - 6 Aralık 2026 gece

Ana iş tanımı ve ek 1 - 5 değişmez. YK3'ün bütün kapıları (G2', G3, G4 gövde <= 2,50 x S) aynen; yalnız G5 eklenir.

## Neyi neden yanlış bulduk
1. YK3 koşusu (KUCUK_MUM_YURUYEN_2026-12-06.md, YK3): Cemal'in "trend içi" diye reddettiği Hisse 1 kutusu (2017-02-24 .. 2017-08-04; 24 hafta) yok olmadı, 13 haftaya indi (2017-02-24 .. 2017-05-19; gövde yüksekliği 2,43 x S; net kayma +2,14 x S). Yapısal neden (POZ-2 testinde de görüldü): yükseklik tavanı + 'en uzun pencere' kuralı, yavaş ve küçük mumlu bir trendi tavanın hemen altında DİLİMLİYOR; dilimde net kayma yüksekliğe yakın (bant değil, tek yönlü gidiş). ANA eşikte 52 kutunun 11'inde net kayma > +1 x S.
2. Cemal'in iki sözü: "kutunun yüksekliği fazla olursa bu sıkışma değildir, trend içi olmuş olur" (6 Aralık gece) ve "azar azar yukarı ya da aşağı giderse haftalık görünümü küçük mum olmuyor" (6 Aralık, ESAB 2. daire). Sözün YUKARI yönü YK'da kapıya çevrilmemişti (G3 yalnız aşağı kaymayı kesiyor): Cemal'in sözünün şarta çevrilmemesi (hata).
Gerekçe 'sonuç tutmadı' değildir: G5 Cemal'in kutularını yakalama oranını artırmaz (azaltabilir); olduğu gibi yazılır.

## G5 (yeni; G3'ün aynası)
- YON(W) = ln(pencerenin son kapanışı / ilk açılışı) <= +1,00 x S. G3 ile birlikte: mutlak YON <= 1,00 x S (v4'teki Y2 'tek yöne kayma yok' ile aynı yazım, hissenin 156 haftalık skalasıyla).
- Eşik G3'ün aynasıdır; sonuç görülerek seçilmedi. Cemal'in tarihli örnekleri (kutu sınırlarıyla): KOCMT_K1 +0,85, Hisse 1'de çizdiği kutu dar okumayla +0,65, RBCAA +0,53, CNXC +0,49 GEÇER; yükselişin ilk haftalarını içine alan daireler (A geniş okuma +2,27; GSDDE +1,81; TKFEN_K1A +1,88) kalır (bilinen sorun; Ç334). [Ana modelin yazımı, ADAY; Cemal'in ✓ / ✗'siyle sınanır.]
- KUTU(T) = G2', G3, G4, G5'i sağlayan EN UZUN pencere (L = 9 .. 30); üç küçük mum eşiğinde de.
- YK3 çıktıları silinmez: csv ve rapor md '_yk3' ekiyle saklanır.

## Testler (sözlü beklentiler ANA eşikte TUTMAK ZORUNDA; tutmuyorsa `kos` koşmaz, tanım / eşik oynatılmaz, ana modele dönülür)
- Öncekilerin hepsi aynen (POZ, NEG-i .. v, POZ-2 ve POZ-2b dört maddeyle, POZ-3).
- Yeni NEG-vi (yavaş basamak; Hisse 1 2017 türü): 14 hafta küçük mum (0,5 x S), her hafta eşit adımla yükselen, toplam gövde yüksekliği 2,3 x S (G4'ü geçer) -> ANA eşikte kutu YOK (hiçbir alt pencere de geçmemeli). Testte YK3 yazımıyla (G5 yok) BULUNDUĞU da gösterilir.
- Kesme testi (Y-T1), eşitlik testleri, rastgele taban aynen.

## Rapor (KUCUK_MUM_YURUYEN_2026-12-06.md yeniden yazılır)
- Başta YK1 / YK2 / YK3 / YK4 yan yana özet (üç küçük mum eşiği: '1' haftalık / günlük, '2' aktif, ✓ aktif, aktif hafta payı gerçek / rastgele, kutu sayısı).
- EK2 + EK3 rapor eklerinin hepsi YK4 ile (PDF'teki 4 hissenin 2016-2019 kutuları; Hisse 1'in reddedilen 2017 bölgesi; Cemal'in Hisse 1 kutusu geniş / dar ve hangi kapıdan kaldığı; eski örnek günleri; 15 '1' kutusu; yükseklik merdiveni), her kutu satırında YON / S.
- BİLGİ satırı (kural değil): küçük mum kapısı OLMADAN (G1 + G3 + G4 + G5).
- PDF ÜRETİLMEZ; mevcut PDF'e ve levhalara dokunulmaz.
- KM_SCR/yuruyen/BITTI_YURUYEN4.md (en çok 50 satır; bağımsız iki hücre dahil: biri YON / S, biri YUKSEKLIK_GOVDE / S).
