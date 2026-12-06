# EK İŞ TANIMI 2 (DÜZELTME-2): YÜRÜYEN KUTU dedektörü YK3 = YK2 + YÜKSEKLİK KAPISI - 6 Aralık 2026 gece

Ana iş tanımı KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md ve ek 1 (YK2) değişmez. Bu ek yalnız aşağıdakileri ekler; kontrol listesi (K1-K14), yasaklar, veri, yürüyüş, rapor biçimi aynen geçerlidir.

## Neyi neden yanlış bulduk
Cemal (6 Aralık 2026 gece; yürüyen PDF s.3, Hisse 1, 4 Ağu 2017 sayfasındaki kod kutusunu kırmızıyla işaretleyerek): "Bir hata daha buldum: kutunun yüksekliği fazla olursa bu sıkışma değildir, trend içi olmuş olur." Aynı sayfada kendi kutusunu çizdi: Eylül 2016 - Ocak 2017 yatay bandı.
Kusur: YK2'de kutu yüksekliği kapısı yok; G3 yalnız aşağı kaymayı engelliyor. Küçük mumlu, basamak basamak YÜKSELEN bölge kutu sayıldı (Hisse 1: Şub - Ağu 2017; yükseklik 4,14 ve 5,02 x S; net +3,8 x S). Ana modelin ön etiketi de 'yatay değil' demişti (KUCUK_MUM_YURUYEN_GOZ_2026-12-06.md).
Ölçü (ana modelin kısa hesabı; yükseklik = (en yüksek - en düşük) / kapanış ortancası / S): Cemal'in temiz örnekleri 1,49 - 2,79 (KOCMT_K1 2,45; GSDDE 2,38; RBCAA 2,41; AHGAZ 2,63; KLSYN 1,49; ✓ koyduğu beş kutu 1,56 - 2,61; s.3'te çizdiği kutu dar okumayla 2,79). Reddettikleri: Hisse 1 kod kutusu 4,14 - 5,02; KOCMT_K2 3,46. Cemal'in 6 Aralık dairelerinden yükselişin başını içine alanlar 3,5 - 11,4 (bilinen sorun; Ç334).

## YK3 (YK2'nin bütün kapıları aynen + G4)
- G4 YÜKSEKLİK: YUKSEKLIK(W) = (penceredeki en yüksek - en düşük) / penceredeki kapanış ortancası <= 3,00 x S. [Eşik ana modelin yazımı, ADAY; Cemal'in ✓ / ✗'siyle sınanır; sonuç görüldükten sonra oynatılmaz.]
- KUTU(T) = G2', G3 ve G4'ü sağlayan EN UZUN pencere (L = 9 .. 30). Gerisi aynı.
- Bilgi merdiveni (yalnız rapor tablosu, ANA küçük mum eşiğinde): yükseklik tavanı 2,50 / 3,00 (ANA) / 4,00 için kutu sayısı ve aktif hafta payı.
- YK2 çıktıları silinmez: csv ve rapor md '_yk2' ekiyle saklanır (PDF'e dokunma: Cemal şu an onu işaretliyor; KUCUK_MUM_YURUYEN_2026-12-06.pdf DEĞİŞMEZ, yeni PDF ÜRETİLMEZ).

## Testler (sözlü beklentiler ANA eşikte TUTMAK ZORUNDA; tutmuyorsa `kos` koşmaz, tanım / eşik oynatılmaz, ana modele dönülür)
- Öncekiler aynen (POZ bulunur, T_ilk 9. - 11. hafta; NEG-i .. iv kutu yok). POZ kutusunun yüksekliği kuruluş gereği 3 x S'in altında olmalı (dev mumlar kutu ortasına göre simetrik); değilse sentetik seri düzeltilir ve DÜZELTME notu yazılır.
- Yeni NEG-v: 14 hafta küçük mum (0,5 x S), her hafta eşit adımla yükselen, toplam yüksekliği 5 x S olan bölge -> ANA eşikte kutu YOK (hiçbir alt pencere de geçmemeli).
- Yeni POZ-2: NEG-v'nin hemen ardından gelen 12 haftalık yatay, küçük mumlu (0,5 x S), yüksekliği 1,5 x S olan bölge -> bulunur; kutu başlangıcı yatay bölgenin içinde (yükselen kısmı içine almaz).
- Kesme testi (Y-T1), eşitlik testleri ve rastgele taban aynen.

## Rapor ekleri (KUCUK_MUM_YURUYEN_2026-12-06.md yeniden yazılır; başında YK1 / YK2 / YK3 yan yana özet)
- Üç küçük mum eşiği için: '1' yakalama (haftalık / günlük), '2' aktif, ✓ aktif, aktif hafta payı gerçek / rastgele, kutu sayısı.
- PDF'teki 4 hissenin 2016-01-01 .. 2019-12-31 arası YK3 kutuları (ANA eşik): hisse, kutu uçları, L, KM / S, YUKSEKLIK / S.
- Hisse 1'de (A) Cemal'in reddettiği bölge (2017-02-24 .. 2017-08-04): YK3 orada kutu görüyor mu; görüyorsa uçları ve yüksekliği.
- Cemal'in s.3'te çizdiği kutu (A; yaklaşık 2016-09-12 .. 2017-01-13; ana modelin ekran görüntüsünden okuması; grafikte sonrası görünürken çizildi): üç eşikte YAKALADI mı; kutu sonunda küçük hafta / L, KM / S, YUKSEKLIK / S, YON / S (dar okuma 2016-12-30'a kadar ayrıca).
- Eski örnek günleri ve Cemal'in 15 '1' kutusu tablosuna YUKSEKLIK / S sütunu.
- KM_SCR/yuruyen/BITTI_YURUYEN3.md (en çok 50 satır).
