# İZ ARAMA DEVRİ 2 / K1 — EK ÖN KAYIT 6 (8 Aralık 2026): DİPTE HAFTALIK SIKIŞMA (ASPN TEZİ, DÜZELTİLMİŞ TANIM)

Bu dosya IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md'nin EKİDİR: orada yazılı bütün tanımlar (haftalık mum, Bollinger, SIKIŞMA, KONUM, evren, likidite, hücreler, giriş, H1, H2, istatistik, sıra, karar şartları (a) - (g), etiket tablosu, olasılık tablosu, sınırlar) AYNEN geçerlidir. Yalnız aşağıdaki farklar uygulanır. EK5'in ölçüm kodu (iz_ara_sikisma.py) değiştirilmez; yeni iş yeni dosyadadır (iz_ara_sikisma2.py) ve EK5 kodunun veri hazırlığı / ölçü işlevleri içe aktarılarak AYNEN kullanılır (bölünme günü ayıklama, hücre üyeliği günü, tekilleştirme - likidite sırası, fiyat eşiğinin para birimi, portföy toplama biçimi dahil; rapor her birini tek cümleyle yazar).

## Neden (adı konmuş kusur; ölçümden önce yazıldı)
Ç370: EK5 tanımının bulduğu bölgelere ana model sonradan baktı; 12 bölgenin yaklaşık 2'si Cemal'in ASPN örneğine (sert düşüş sonrası dipte dar bant) benziyordu, 9 - 10'u yükseliş içinde / sonrasında daralan banttı. Kusur 1: YER ŞARTI YOK. Kusur 2: eş grubu dipte değil (dipteki hisse 'piyango' profili taşır; dip olayını dipte olmayan eşle kıyaslamak kuyruk paylarını yanıltır). Bu ek ikisini düzeltir. 'Sonuç tutmadı' gerekçe değildir: EK5 sonucu 'tanımın bulduğu yerlerde üstünlük yok' diye kayıtlıdır ve değişmez.

## Cemal'in örneği (ana model ölçtü; Yahoo; BİLİNEN CEVAP)
ASPN, 10 Nisan 2026 haftası: kapanış 3,34; BW 0,306; 52 haftalık pay 0,04; kapanış / son 104 haftanın en yüksek haftalık kapanışı = 0,111. Haftalık mum boyu o haftalarda %13 - 25 (mumlar küçük DEĞİL; daralma, çöküş haftasının 20 haftalık pencereden çıkmasıyla oluştu: BW 13 Mart 1,21 -> 20 Mart 0,34). ASPN ölçüm örnekleminden ÇIKARILIR; yeni tanımın ASPN'nin kendi geçmişinde kaç kez ateşlediği ve sonrası ayrı yazılır.

## Farklar
- YER(t): kapanış(t) <= 0,50 x son 104 haftanın (t dahil; en az 52 hafta veri) en yüksek haftalık kapanışı. [0,50 sayısı EK5 raporunun bilgi kolunda kullanılan sayıdır; yeni ayar yapılmadı.]
- BİRİNCİL OLAY S2: SIKIŞMA(t) VE KONUM(t) VE YER(t); olay = bileşik şartın tuttuğu ve aynı hissede önceki 15 haftada S2 olayı olmayan hafta.
- DERİNLİK DİLİMİ: kapanış / tepe <= 0,25 (derin) ve 0,25 - 0,50 (orta).
- EŞ A (BİRİNCİL; aynı bağlamdaki ikiz): aynı pazar, aynı hafta, likit, YER(t) tutuyor, aynı derinlik dilimi, KONUM(t) tutuyor, SIKIŞMA yok (pay > 0,25), önceki 15 haftada S2 olayı yok, aynı oynaklık üçte biri (s52; üçte birler o hafta o pazarda YER tutan likit hisseler içinde hesaplanır). En az 5 eş; yoksa önce komşu oynaklık dilimi, sonra öteki derinlik dilimi eklenir; yine yoksa olay atılır (her adımın sayısı yazılır).
- EŞ B (BİLGİ; 'bağlamın kendisi'): EŞ A'dan KONUM şartı çıkarılır (dipteki, sıkışmasız sıradan hisse).
- EŞ C (BİLGİ): EK5'in eş tanımı (dipte olma şartı yok).
- Karar yalnız EŞ A ile verilir; B ve C aynı ölçülerle yan satırda yazılır.
- DOZ (bilgi; eşiksiz): S2 olayları BW(t) üçte birlerine ve şerit inceliğine ((ÜST - ALT) / (104 haftalık tepe - kapanış)) göre üçe bölünür; H1 ve H2 her dilimde yazılır; sıra ilişkisi (Spearman) verilir.
- Kullanılabilirlik şartındaki rastgele portföyler EŞ A havuzundan çekilir.

## Göz kapısı (25 Kasım sırası; ölçümden ÖNCE; AŞAMA A)
Aşama A'da getiri / sonrası HİÇ hesaplanmaz ve okunmaz. Ajan: (1) kontrol kapısı; (2) ASPN bilinen cevap; (3) S2 olay tablosu (pazar x hücre x derinlik sayıları; EŞ A bulunamayan olay sayısı) + kimlik kopyası (IA_SCR/sikisma2/olay_S2_kimlik.csv: pazar, sembol, t); (4) sentetik test (gömülü dip + sıkışma + konum yakalanır; üç negatif: aynı sıkışma tepede [YER tutmuyor], dipte ama konum yok, dipte ama bant geniş; kesme testi 200 olayda fark 0); (5) ADSIZ LEVHA: tohum 20261208 ile rastgele 24 S2 olayı (pazar payı nüfustaki gibi); her hücre: olay haftasında KESİK haftalık mum grafiği (önceki 104 hafta; doğrusal eksen; gri Bollinger(20, 2); hisse adı, tarih, pazar YOK; yalnız sıra numarası), 6'lı levhalar halinde PNG (IA_SCR/sikisma2/levha_A_01..04.png) + anahtar (IA_SCR/sikisma2/levha_A_anahtar.json; ana model yargısını yazmadan açmaz).
Ana model 24 hücreye bakar: EVET (sert düşüş sonrası dipte, dar ve yatay bant; ASPN görüntüsü) / KISMEN / HAYIR + neden. ÖLÇÜT (önceden yazılı): EVET + KISMEN >= 12 / 24 ise AŞAMA B (ölçüm) aynı tanımla koşar. Değilse ölçüm KOŞMAZ; HAYIR nedenlerinden adı konmuş kusur çıkarılır ve tanım yeni ekle düzeltilir (sonrası görülmeden).

## AŞAMA B (göz kapısı geçerse)
EK5 sırasının 5 - 9. adımları (PL1, kalibrasyon, PL2, ölçüm, olasılık tablosu) EŞ A ile; birincil sınama sayısı 2 (H1, H2). Güç: n ve kalibrasyon yakalama oranı raporun başında; H1'de +%10 (15 hafta) gömülü etkinin yakalanma oranı < %80 ise H1 için 'İZ DEĞİL' yazılmaz, en fazla ÖLÇÜLEMEDİ.

## Çıktılar
arastirma_cikti/iz_ara/: iz_ara_sikisma2.py (komutlar: test / olay / levha / plasebo / kos), IZ_ARA_SIKISMA2_KONTROL.md, IZ_ARA_SIKISMA2_RAPOR.md, iz_ara_sikisma2_sonuc.json. Satır verisi IA_SCR/sikisma2/ altında (satir_H1.csv, satir_H2.csv; repoya girmez).

## Sınırlar (rapora aynen)
Yalnız yaşayan hisseler (dipteki hissede yarıya inme / sıfırlanma eksik ölçülür; olay ve eş aynı yanlılığı taşır ama mutlak paylar iyimserdir). Avrupa'da dip olayı az olabilir (büyük şirket evreni). Tanım bir örneğe (ASPN) bakılarak yazıldı; ASPN örneklemde değil. Göz kapısı ana modelin gözüdür; Cemal'in görsel onayı değildir.
