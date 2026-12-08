# İZ ARAMA DEVRİ 4 — EK ÖN KAYIT 12 (8 Aralık 2026): 'TEPEDEN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ GÜÇLÜ TEPKİ' (Cemal'in 9 Kasım 'sıkı dosya' tarifinin fiyat kısmı)

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları aynen. Bu ek, EK8'in (8-K maddeleri) ön kayıtlı A4 tanımını yeni kontrol gruplarıyla ve hiç görülmemiş dönemde sınar. Ölçümden ÖNCE ve Devir 3 ileri test sonuçları (D3) OKUNMADAN ÖNCE commit edilir.

## Neden (EK8 / K3 sonucu; hepsi görülmüş sayılardır, bu yüzden bu ek 'seçim sonrası'dır)
- A4 = 8-K madde 2.02 (bilanço) VE tepki günü piyasaya göre >= +%10 VE DÜŞMÜŞ (tepki gününden önceki kapanış, son 250 günün en yüksek kapanışının en çok 0,60 katı). EK8'de ön kayıtlı 24 hipotezden ikisiydi (A4_U1, A4_U2).
- EK8 keşif kapısından (2013-19; BH q <= 0,10) GEÇMEDİ: A4_U1 +1,42 [-0,86; +3,67] n 640; A4_U2 +0,13 [-2,72; +2,97] n 339. Bu yüzden doğrulama sayıları yalnız BİLGİ tablosunda: 2020 - Mayıs 2026 A4_U1 +2,71 [+0,90; +4,73] n 2.358; A4_U2 +5,97 [+2,81; +9,16] n 1.152 (hücreler 2020-22 +0,8 / +1,9; 2023-26 +4,1 / +8,5). Aynı bağlam ikizine (düşmüş hissede habersiz >= +%10 yükseliş günü) göre iki dönemde de artı: keşif +7,6 / +8,2; doğrulama +6,2 / +8,5. Medyan fark eksi (-3,0 / -1,4). 250. günde ikiye katlamış: A4_U2 %15,7 / eş %12,6; yarıda: %19,7 / %24,8 (iki dönem birlikte).
- Aynı ailede bilgi: A3_U2 (düşmüş şartsız, küçük hisse) doğrulama +4,37 [+2,52; +6,28]; A5_U2 +3,02 [+1,35; +4,64].
- ADI KONAN YÖNTEM KUSURLARI (bu ekin gerekçesi; 'sonuç tutmadı' değil):
  1. EK8 keşif kapısının gücü küçük kollarda yetersizdi: kalibrasyona göre +3 puan n 300'de yarı yarıya yakalanıyor; A4 kollarında keşif n 339 ve 640.
  2. CLAUDE.md karar kuralı (2 Aralık 2026) hücreleri BİRLEŞTİRİR ve 'eski yıllarda sıfır, son yıllarda artı' sonucu DÖNEMSEL ADAY sayar; EK8 iki aşamalı kapı kullandı ve bu okumayı yapmadı.
  3. Kova eşi düşmüşlüğe göre eşli değil: tepeden %40 düşmüş ve bugün hâlâ yaşayan hisse seçilmiş örnektir (batanlar yok); düşmüş hissenin getirisi eşinden yapay yüksek görünebilir. Düşmüş eşle sınanmadan sonuç okunmaz.
  4. 'Medyan FARK > 0' şartı eş ORTALAMASINA göre ölçülüyor; getiriler sağa çarpık olduğu için etkisiz tanımlarda da eksi çıkıyor (EK8: A7_U1 ortalama 0,00 / medyan -0,5; A7_U2 +0,4 / -1,3; A1_U2 keşif -0,1 / -2,0). Şart, plasebonun medyanına göre ve sıra ölçüsüyle yazılır.

## Tanımlar (EK8'den AYNEN; eşik değişmez; kod iz_ara_8k.py ve iz_ara_a3t.py değiştirilmez, içe aktarılır)
- T, TG, DÜŞMÜŞ, giriş (T+1 açılış), r60, evren kolları U1 / U2, kova eşi ve FARK, ikiz ve FARK_B, tekilleştirme (aynı hisse, aynı tanım, 60 işlem günü), sıçrama kuralı + duyarlılık kolu, PL1: EK8'deki gibi.
- TEMİZ(T): EK11'deki gibi (son 500 günde ters bölünme yok, son 250 günde geç bildirim yok, son 250 günde 3.02'li 8-K yok).
- BİRİNCİL (2): E1 = A4_U1; E2 = A4T_U1 (A4 VE TEMİZ). İKİNCİL (bilgi; karar değil): A4_U2, A4T_U2, A3_U2, A5_U2, A4K_U1 (A4 VE TEMİZ değil).
- Dönem (geçmiş): giriş 2013-01-01 .. 2026-05-29; hücreler 2013-17, 2018-22, 2023-26.

## Yeni kontrol grupları
- EŞ D2 (düşmüş, aynı gün, olaysız; KARAR eşi): giriş günü aynı; T'de DÜŞMÜŞ = 1; aynı evren kolu; aynı OYN beşte biri; son 60 işlem gününde A3 olayı yok; en az 15 eş, yoksa OYN şartı düşer, yine yoksa olay bu ölçüde ölçülmez (sayısı yazılır). FARK_D2 = r60 - eş ortalaması; SIRA_D2 = olayın r60'ının bu eşler içindeki yüzdelik sırası - 0,50.
- EŞ D1 (düşmüş, bilanço açıklamış, güçlü tepki yok; bilgi): T'nin +-10 işlem günü içinde tepki günü olan, 2.02'li 8-K'sı bulunan, o gün DÜŞMÜŞ = 1, aynı evren kolu, aynı OYN beşte biri, TG < +%10 hisse-günleri; r60 kendi girişinden; en az 10 ikiz, yoksa +-20 gün. FARK_D1. Alt satırlar: ikiz TG <= -%10 / -%10 .. +%10.
- PL2 (aynı şirket, olaysız gün): her olay için aynı hissenin T-250 .. T-61 ve T+61 .. T+250 aralığında, DÜŞMÜŞ = 1 olan ve +-2 gününde hiçbir 8-K'sı olmayan rastgele günü; 200 tekrar; plasebo FARK_D2 ortalaması ve [gerçek - plasebo] farkının %95 aralığı. (Plasebo sonraki günleri de kullanır; yalnız tanı içindir, karar girişi değildir.)
- DOZ (bilgi): TG dilimleri (+%10..15, +%15..25, >= +%25); düşüş derinliği (0,60 .. 0,45; < 0,45); işlem değeri (< 1 M$, 1 - 5 M$, >= 5 M$); Spearman rho.

## Karar şartları (geçmiş; bütün dönem birleşik; CLAUDE.md 2 Aralık kuralı)
(a) FARK (kova eşi) > 0 ve ay kümeli %95 alt uç > 0;
(b) n >= 30 olan hiçbir hücre anlamlı ters değil (hücrenin kendi %95 üst ucu < 0 olmayacak); hücreler arası en yüksek - en düşük farkı için z >= 1,96 ise 'DÖNEMSEL';
(c) PL1 temiz (yanlılık <= 0,5 puan; yanlış 'anlamlı' payı <= %10);
(d) FARK_B > 0 ve alt ucu > 0;
(g) FARK_D2 > 0 ve ay kümeli %95 alt uç > 0 (düşmüş eşe göre de üstün);
(h) PL2: [gerçek - plasebo] alt ucu > 0 (şirketin kendi olaysız düşmüş günlerinden de üstün);
(e) SIRA_D2 ortalaması > 0 ve alt ucu > 0; medyan FARK, PL1'in medyan FARK'ından büyük; en büyük 10 olay çıkınca FARK işareti aynı;
(f) kullanılabilirlik: olay r60 ortancası > 0 VE 10 yuvalı portföy (60 gün tut; aynı gün birden çok olay varsa tohumlu rastgele sıra) her olay yerine aynı gün EŞ D2 havuzundan rastgele hisse alınan 200 portföyün %90'ından büyük; sıra karıştırmalı (200) aralık da yazılır.

| (a) | (b) | (g) | (c)(d)(h)(e) | (f) | ETİKET |
|---|---|---|---|---|---|
| EVET | EVET | EVET | hepsi EVET | EVET | ABD-ADAY (seçim sonrası; (b)'de z >= 1,96 ise DÖNEMSEL ADAY) |
| EVET | EVET | EVET | hepsi EVET | HAYIR | OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL |
| EVET | EVET | EVET | biri HAYIR | - | ETKİ VAR, ŞARTLI (hangi şartın kaldığı yazılır) |
| EVET | EVET | HAYIR | - | - | TUTMADI (üstünlük düşmüş hisse olmaktan; olaydan değil) |
| EVET | HAYIR | - | - | - | TUTMADI (ters hücre) |
| HAYIR | - | - | - | - | üst uç < 3 puan ise TUTMADI, değilse ÖLÇÜLEMEDİ |

Çoklu sınama: bu ek 2 birincil sınama ekler (Devir 2 - 4 toplamı raporda yazılır). Geçmiş ölçüm 'seçim sonrası'dır: geçen sonuç ADAY'dır, İZ değildir.

## Olasılık tablosu (250 işlem günü; her tanım için; olay / kova eşi / EŞ D2)
Pencere içinde ikiye katladı; pencere içinde yarıya indi; 250. gün >= 2 kat; 250. gün <= 0,5 kat; 60. gün ortalama ve ortanca; +%10'u -%10'dan önce gördü (60 gün). Kat ve %95 aralık.

## İLERİ TEST (hiç görülmemiş dönem; bir kez)
Veri: tepki günü 2026-06-01 .. 2026-09-08 olan 8-K'lar; IA_SCR/kacinma/ileri/ fiyatları panelle birleştirilir (D3 ile aynı yöntem). Tanımlar ve kod değişmeden: A4_U1, A4T_U1 (birincil); A4_U2, A4T_U2, A3_U2, A5_U2 (bilgi). n küçük (bir bilanço mevsimi) önceden biliniyor.
Ön kayıtlı okuma: 'YÖN TUTTU' = ortalama FARK > 0 VE ortalama FARK_D2 > 0 VE SIRA_D2 ortalaması > 0. Biri eksi: 'YÖN TUTMADI'. n < 30: 'ÖLÇÜLEMEDİ (n)'. Aralıklar, FARK_B, medyan, mutlak paylar (olay / eş) yazılır. Bu ABD ileri testidir; 31.08.2026 sonrası veri kullandığı raporda yazılır.

## BATAN ŞİRKET KOLU (yalnız geçmiş ölçümde (a), (b), (g) EVET çıkarsa; ayrı görev)
Amaç: yaşayan evren yanlılığının büyüklüğü. Veri: /tmp/veri2 K34 nakdi biten şirketler (fiyat + SEC özeti); eksik 8-K madde bilgisi yalnız data.sec.gov/submissions'tan (genel istemci adı; en çok 8 istek / sn); Tiingo yalnız yedek ve en çok 400 sembol. Batan şirketlerdeki A4 olayları sayılır; r60 iki biçimde (kotasyon bitince son fiyat / -%100); yaşayan + batan birleşik FARK yazılır. Ücretli veri açılmaz.

## Sınırlar (rapora aynen)
Seçim sonrası (A4'ün doğrulama dönemi sayıları görüldükten sonra yazıldı); yalnız bugün yaşayan 3.749 ABD hissesi (batan kol ayrıca); Avrupa karşılığı yok (8-K yalnız ABD): en fazla ABD-ADAY; ileri test tek dönem ve küçük n; etki 2023 sonrasında yoğun görünüyor (dönemsel olabilir); sonuç ÖNERİ DEĞİLDİR.

## Çıktılar
iz_ara_a4.py (test / olay / plasebo / kos / ileri), IZ_ARA_A4_KONTROL.md (K1-K14 + uygulama ayrıntıları), IZ_ARA_A4_RAPOR.md, iz_ara_a4_sonuc.json; satırlar IA_SCR/a4/ (kimlik kopyası olay_kimlik.csv: tanım, sembol, T).
