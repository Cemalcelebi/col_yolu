# İZ ARAMA DEVRİ 3 — EK ÖN KAYIT 11 (8 Aralık 2026): KAYITSIZ PAY SATIŞI DURUM İŞARETİ + 'BİLANÇO GÜNÜ GÜÇLÜ TEPKİ + TEMİZ DOSYA' BİRLEŞİĞİ + İLERİ TEST

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları aynen. Bu ek iki kol ve bir ileri testtir; ölçümden ÖNCE commit edilir.

## Neden (Devir 2 / K3 sonucu; ana model satır dosyalarından yeniden hesapladı)
- N1 (8-K madde 3.02, kayıtsız pay satışı): keşif (2013-19) -1,8 puan (küçük hisse -3,2), doğrulama (2020 - Mayıs 2026) -6,8 [-8,9; -4,4] (küçük hisse -9,9); 250 günde yarıya inme %42,5 / eş %29,8. Olay şirketin kötü dönemiyle tetiklenir: Devir 1 kuralı gereği soru DURUM testiyle sorulur (kol D1).
- A3 (bilanço 8-K'sı + tepki günü piyasaya göre >= +%10): keşif +1,40 [+0,35; +2,42], doğrulama +1,21 [+0,01; +2,42]; habersiz aynı büyüklükte yükseliş gününe göre +4,6 / +2,8 puan; ama medyan fark eksi ve portföy rastgele portföylerin %89,5'inden iyi (eşik %90): ETKİ VAR, KULLANILABİLİR DEĞİL. Kasa kuralı (aynı olayda iki-üç ölçü) ve Cemal'in 'sıkı dosya' tarifi (güçlü bilanço tepkisi + seyrelme / leke yok) gereği birleşik tanım sınanır (kol D2). SINIR: birleşik tanım A3 ve kaçınma işaretleri aynı veride görüldükten sonra yazıldı; geçerse ADAY'dır ve asıl sınama ileri testtir (kol D3).

## KOL D1 — KAYITSIZ PAY SATIŞI DURUM İŞARETİ (kaçınma; yön AŞAĞI)
IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md'nin bütün tanımları (karar günleri, evren, hücreler, Kontrol 1 kova eşi, Kontrol 2 en yakın komşu, r60, FARK1 / FARK2, sıçrama kuralı + duyarlılık, ay ve şirket kümeli bootstrap, PL1, PL-ŞİRKET, kalibrasyon, olasılık tablosu, karar şartları) AYNEN; kod iz_ara_kacinma.py değiştirilmez, içe aktarılır. Yeni işaretler:
- PS = son 250 işlem gününde karar günü <= t olan, maddeleri arasında 3.02 bulunan en az bir 8-K.
- BİRİNCİL (3): D4 = PS (kontrol: PS = 0); D5 = PS VE KS = 0 (TB ve GB yok; PS'nin eski işaretlerden bağımsız katkısı; kontrol: PS = 0 ve KS = 0); D6 = KS2 = TB ya da GB ya da PS (kontrol: KS2 = 0).
- Doz (bilgi): son 250 günde 1 / 2+ adet 3.02; son 3.02'den bu yana 0-60 / 61-125 / 126-250 gün.
- Olasılık tablosu (250 gün) ve 'temiz piyango havuzu' tablosu KS2 ile yeniden (OYN en üst beşte bir: KS2 = 0 / KS2 = 1 yan yana: yarıya indi, ikiye katladı, ortanca).
- Yaygınlık: yıl yıl evrenin ve en oynak beşte birin yüzde kaçı PS / KS2 taşıyor.
- İleri test (bir kez; IA_SCR/kacinma/ileri/ fiyatları 2026-09-01 .. 2026-12-04, daha önce indirildi): 2026-06, 07, 08, 09 ay başları; D4, D5, D6; ön kayıtlı okuma 'YÖN TUTTU' = ortalama FARK1 < 0 VE medyan FARK1 < 0.
- Cemal'in adları (bilgi; öneri değil): DGXX, QMLS, LMB, DCTH, EMPD, COLL, ASPN, ALGT, ECHO, PLOW, JANX, BBIO için 2026-12-04 itibarıyla PS işareti ve son 3.02 tarihi.
Çıktılar: iz_ara_ps.py (test / isaret / plasebo / kos / ileri / adlar), IZ_ARA_PS_KONTROL.md, IZ_ARA_PS_RAPOR.md, iz_ara_ps_sonuc.json; satırlar IA_SCR/ps/ (kimlik kopyası isaret_kimlik.csv: sembol, karar günü, PS, KS, KS2).

## KOL D2 — 'BİLANÇO GÜNÜ GÜÇLÜ TEPKİ + TEMİZ DOSYA' (yükseliş; yön YUKARI)
IZ_ARA_EK8_8K_MADDE_ON_KAYIT_2026-12-08.md'nin tanımları (tepki günü T, TG, giriş, evren U1, kova eşi, FARK, ikiz ve FARK_B, tekilleştirme, sıçrama kuralı, PL1, kalibrasyon) AYNEN; kod iz_ara_8k.py değiştirilmez, içe aktarılır.
- A3 = 8-K madde 2.02 VE TG >= +%10 (EK8'deki gibi; U1).
- TEMİZ(T) = T gününe kadar bilinen: son 500 işlem gününde ters bölünme YOK (TB = 0) VE son 250 işlem gününde NT 10-K / NT 10-Q YOK (GB = 0) VE son 250 işlem gününde 3.02'li 8-K YOK (PS = 0). (TB / GB tanımları EK_KACINMA'daki gibi.)
- BİRİNCİL (1): A3T = A3 VE TEMİZ. Dönem: giriş 2013-01-01 .. 2026-05-29; hücreler 2013-17, 2018-22, 2023-26.
- Bilgi: A3K = A3 VE TEMİZ değil (yan satır); A3T içinde TG dilimleri (+%10..+%15, +%15..+%25, >= +%25); A3T VE DÜŞMÜŞ (EK8 tanımı); raf satışı (son 250 günde 424B5) olan / olmayan; işlem değeri >= 5 M$.
- Karar şartları (EK8 doğrulama şartları, bütün döneme): (a) FARK > 0 ve ay kümeli %95 alt uç > 0; (b) n >= 30 olan hiçbir hücrede anlamlı ters değil; (c) PL1 temiz; (d) FARK_B > 0 ve alt ucu > 0; (e) medyan FARK > 0 VE en büyük 10 olay çıkınca işaret aynı; (f) olay r60 ortancası > 0 VE 10 yuvalı portföy (60 gün tut) aynı gün aynı kovadan çekilen 200 rastgele portföyün %90'ından büyük (sıra karıştırmalı aralık da). Hepsi EVET: ABD-ADAY (seçim sonrası; asıl sınama ileri test). (a), (b) EVET ve kalanlardan biri HAYIR: ETKİ VAR, KULLANILABİLİR DEĞİL. (a) HAYIR: TUTMADI / ÖLÇÜLEMEDİ (EK8 tablosu).
- Olasılık tablosu (250 gün): A3T / kova eşi / A3K: ikiye katladı, yarıya indi, ortanca.
Çıktılar: iz_ara_a3t.py (test / olay / plasebo / kos / ileri), IZ_ARA_A3T_KONTROL.md, IZ_ARA_A3T_RAPOR.md, iz_ara_a3t_sonuc.json; satırlar IA_SCR/a3t/ (kimlik kopyası olay_kimlik.csv: tanım, sembol, T).

## KOL D3 — İLERİ TEST (yeni veri; bir kez; D2 ölçümü bitip json yazıldıktan SONRA; D2 ajanı koşar)
Veri: sec_bildirim.parquet'teki 2026-06-01 .. 2026-09-08 tepki günlü 8-K'lar (60 günlük pencere 2026-12-04'e kadar tamamlanır) ve IA_SCR/kacinma/ileri/ günlük fiyatları (2026-09-01 .. 2026-12-04; panelle birleştirilir). Bu dönemin getirilerini 8-K kolu görmedi (EK8 doğrulaması 2026-05-29 girişinde bitti).
Tanımlar ve cetvel AYNEN (kod değişmeden): A3, A3T, A3K, N1 (U1). Küçük n önceden biliniyor; ön kayıtlı okuma: YUKARI tanımlarda 'YÖN TUTTU' = ortalama FARK > 0 VE medyan FARK > 0; N1'de = ortalama FARK < 0 VE medyan FARK < 0; aralık ve FARK_B de yazılır. Fon krizi bir BIST olayıdır; bu ABD ileri testidir (31.08.2026 sonrası veri kullandığı raporda yazılır).

## Sınırlar (raporlara aynen)
Yalnız yaşayan 3.749 hisse; Avrupa karşılığı yok (en fazla ABD-ADAY); D2 birleşiği aynı veride görülen iki bulgudan kuruldu (ileri test dışında örneklem dışı kanıt yok); ileri test tek dönem (bir bilanço mevsimi), n küçük.
