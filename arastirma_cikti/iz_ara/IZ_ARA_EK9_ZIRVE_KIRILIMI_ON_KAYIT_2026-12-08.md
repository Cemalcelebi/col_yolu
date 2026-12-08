# İZ ARAMA DEVRİ 2 / K4 — EK ÖN KAYIT 9 (8 Aralık 2026): YENİ 52 HAFTA ZİRVESİ KIRILIMI OLAYI

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları ve IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md'nin evren, likidite, hücre, veri ayıklama, giriş, M2r 15 mum, PL1, kalibrasyon, PL2, karar şartları (a) - (f), etiket tablosu ve olasılık tablosu yazımı AYNEN geçerlidir (EK4 ölçüm kodu iz_ara_gap.py değiştirilmez; veri hazırlığı ve ölçü işlevleri içe aktarılır; EK4 raporundaki uygulama seçimleri aynen: bölünme günü ayıklama, hücre üyeliği günü, tekilleştirme - likidite sırası, fiyat eşiği birimi, portföy toplama biçimi). Farklar aşağıdadır.

## Neden
Envanter (8 Aralık): 52 hafta zirvesine YAKINLIK sürekli ölçü olarak ölçüldü ve tutmadı (K59 S9, K60, Ç122); 'yeni zirve KIRILIMI' (ilk geçiş günü) olay olarak hiç ölçülmedi. Fiyat-hacim ölçüsü olduğu için iki karar pazarında (ABD + Avrupa) ölçülebilir.

## Sabit tanımlar
- OLAY Z (taze kırılım): kapanış(t) > t-1'e kadar son 250 işlem gününün en yüksek kapanışı VE t-60 .. t-1 günlerinin hiçbirinde böyle bir kapanış yok (en az 60 işlem günüdür yeni zirve kapanışı yok). En az 310 geçerli bar. Tekilleştirme tanımın içindedir (60 gün).
- OLAY ZH (hacimli taze kırılım): Z VE hacim(t) >= 2 x önceki 60 işlem gününün hacim ortancası.
- Giriş = t+1 açılışı.
- EŞ A (BİRİNCİL; aynı bağlamdaki ikiz = zirveye yakın ama kırmamış): aynı pazar, aynı gün, likit, aynı s60 beşte biri, kapanış(t) / son 250 günün en yüksek kapanışı 0,90 .. 1,00 arasında (o gün kırılım yok), son 60 günde Z olayı yok. En az 10 eş (yoksa komşu oynaklık dilimi; yine yoksa olay atılır, sayısı yazılır).
- EŞ B (BİLGİ; sıradan): EK4'ün eş tanımındaki gibi aynı pazar, gün, s60 beşte biri, olaysız (zirveye yakınlık şartı yok).
- BİRİNCİL SINAMALAR (2): Z ve ZH; karar ölçüsü M2r 15 mum, EŞ A ile; yön YUKARI; anlamlı etki +0,10.
- BİLGİ: r60 eşli fark (EŞ A); 250 gün olasılık tablosu (ikiye katlama / yarıya inme; olay / EŞ A / EŞ B); doz: baz derinliği (t-60 .. t-1 en düşük kapanış / eski zirve) üçte birleri ve baz uzunluğu (son zirve kapanışından bu yana gün: 60-120, 121-250, 250+); işlem değeri >= 5 M$ evreni; kırılım günü kapanışı günün üst yarısında olanlar.
- Kalibrasyon ve PL1 gerçek sonuçtan önce; PL2 = aynı hissenin olaysız, zirveye yakın (0,90 .. 1,00) günleri.

## Çıktılar
arastirma_cikti/iz_ara/: iz_ara_zirve.py (komutlar test / olay / plasebo / kos), IZ_ARA_ZIRVE_KONTROL.md, IZ_ARA_ZIRVE_RAPOR.md, iz_ara_zirve_sonuc.json. Satırlar IA_SCR/zirve/ (satir_Z.csv, satir_ZH.csv; kimlik kopyası olay_kimlik.csv: olay, pazar, sembol, t).

## Sınırlar
Yalnız yaşayan hisseler (zirve kıran hissede yanlılık küçük); Avrupa evreni büyük şirketler; tek günlük, sözle tam tanımlı olay olduğu için göz kapısı ve gösterim dosyası yok (Cemal isterse üretilir).
