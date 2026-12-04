# ÖN KAYIT — ÇÖL KURALI ARAMA-1: 37 çölü 400 sözde-bölgeden ayıran BASİT bölge kuralı + çapasız bölge bulucu (yalnız eğitim paketi)

Tarih: 4 Aralık 2026. İş tanımı: ana model. Kod, yorum kararları (Y1-Y34) ve ön kayıt metni: alt ajan (Opus); ana model itiraz ederse değişir.

## Amaç ve okuma kuralı

- Amaç: Cemal'in kütüphanesindeki 37 çölü (LIB_YES) 400 arka plan sözde-bölgesinden ayıran basit bir bölge kuralı ve bu kuralı kullanan, mutlak dibe çapalanmayan bir bölge bulucu aramak.
- KEŞİF: iz hükmü yok, getiri yok, karar etiketi yok. Sonuç yalnız 'bu sabit arama alanının eğitim paketindeki kat-dışı sayımı'dır.
- Veri: yalnız eğitim paketi /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx (sha256 e76e13d4…, kodda K1.QK_PAKET_SHA ile tam denetlenir). Hisse kimliği paket_anahtar.pkl'den YALNIZ katlara gruplama için bellekte okunur; hiçbir çıktıya sembol, tarih, lib_key yazılmaz.
- Saklı sınav AÇILMAZ (sınav barları dosyası ve COL_QWEN_BOLME.json'un sınav bölümleri). Ağ yok.
- Arama alanı SABİTTİR (17 özellik ve dört zorunlu kapı (AŞAMA 1b, 1c), iki biçim, ızgara, kabul). Sonuç görüldükten sonra hiçbir şey eklenmez ya da değişmez; görülen boşluklar raporda 'sonraki tur önerisi' diye yazılır.

**UYARI: özellik listesi önceki dört turda AYNI 37 çöle bakılarak seçildi; kat-dışı sayılar iyimserdir. Gerçek sınama saklı sınavdır.**

## TASARIM DÜZELTMESİ, commit öncesi, gerçek veri sonucu görülmeden (AŞAMA 1b, 4 Aralık 2026; ana model)

GEREKÇE (ana modelin metni, aynen): CLAUDE.md 'Tespit geçerliliği' kuralı: benzerlik puanı yalnız toplamla kurulmaz (bir özelliğin varlığı ötekinin yokluğunu telafi eder); kalıbın ayırt edici özellikleri ZORUNLU KAPI olur. İlk tasarımdaki 12 kapılı sayım puanı bu kuralı çiğniyordu; alt ajanın NEG-a uyarısı (mum 2,5 kat büyüse de 9 kapı aynı kalır) bunu gösterdi. Değişiklik yapay kuru koşu ve tanım okumasıyla yapılmıştır; gerçek pakette hiçbir kural sonucu görülmedi.

- D1 ZORUNLU KAPILAR (iki biçimde de): F1 tr_oran (mum boyu), F3 govde_oran (gövde), F11 alt_ust (alt / üst fitil; Cemal 4 Ara), F5 dip_savunma (dizilim). F1, F3, F11 eşiği = eğitim katındaki çöllerin %90'ının geçtiği değer (gerek şart); F5 sabit mantıksal. Bölge kuralı = dört zorunlu kapının HEPSİ VE puan kesimi. BASİT: puan = kalan 8 kapıdan (F2, F4, F6, F7, F8, F9, F10, F12; %85 eşik kuralı aynen) geçen sayı (0-8); k* = eğitim katı rastgelelerinde (zorunlu dahil) geçme <= %5 olan EN KÜÇÜK k (0 olabilir: kural yalnız zorunlu kapılar). AĞIRLIKLI: lojistik 12 özellikle aynen; geçme = dört zorunlu kapı VE puan >= kesim; kesim = eğitim rastgelelerinde (zorunlu dahil) geçme <= %5 olan en düşük puan. Bulucu ve yapı sınaması bu kuralı kullanır. k tablosu: her k için 'zorunlu + k' geçme payı; k = 0 satırı 'yalnız zorunlu kapılar'; her zorunlu kapının tek başına payı ve dördünün birlikte payı (ZORUNLU_HEPSI) tek özellik tablosunda.
- D2 NEG-b OKUMASI: KABUL-3'ün b ayağı yalnız üreticinin gerçekten 'sonda yeni dip' ürettiği bölgelerde okunur (bölge dibi son %20'de); bu sayı < 15 ise b ayağı 'ÖLÇÜLEMEDİ' yazılır ve KABUL-3 yalnız NEG-a ile okunur (rapor bunu açıkça söyler). Bütün NEG-b bölgelerindeki pay bilgi satırı.
- D3 BİLGİ KIRILIMI (kabul dışı): bütün tablolarda çöl sütununa ek olarak kaynak kırılımı: Cemal'in kendi çizdiği kitaplık çölleri (12) ve 18 Eylül göz setinden onayladıkları (25). Kaynak: COL_QWEN_BOLME.json 'library' bölümü kaynak_liste ('kitaplik' 12, 'kalibre_etiketler' 25; LIB_NO 7'si 'kalibre_etiketler'); pencereye lib_key (paket eşlemesi) ile bağlanır; sınav bölümleri bellekte tutulmaz; çıktıya kimlik yazılmaz, yalnız iki sayım.
- D4 REFERANS NOTU (aynen): Cemal (4 Aralık, iş sürerken): 'esas alınan çöl kutularını tartışmalı buluyorum; bölgeleri ben vereyim, metrik onlara bakılarak yazılsın'. Bu yüzden ARAMA-1 REFERANS koşusudur: sonuç ne çıkarsa çıksın saklı sınav bu kuralla AÇILMAZ; 'SINAVA GİDER' yerine sonuç etiketi 'KABUL ŞARTLARI SAĞLANDI (referans)' / 'BU YÖNTEMLE KURAL YOK (referans)' olur. Aynı kod Cemal'in vereceği bölgelerle (yeni ön kayıtla) yeniden koşulacak; etiket kaynağı kodda tek yerdedir (A1_ETIKET + etiket_bolgeleri).
- Kabul şartlarının sayıları (KABUL-1, -2, -3 eşikleri) DEĞİŞMEDİ.
- Aşağıdaki bölümler bu düzeltmeyle güncellendi; ilk tasarımın 12 kapılı sayım puanı ve 'SINAVA GİDER' etiketi geçersizdir. (D1'in zorunlu kapı LİSTESİ TASARIM EKİ 2 ile değişti; D1'in kural yapısı aynen geçerli.)

## TASARIM EKİ 2, commit öncesi, gerçek veri sonucu görülmeden (AŞAMA 1c, 4 Aralık 2026; ana model)

GEREKÇE (ana modelin metni, aynen): Cemal (4 Aralık, iş sürerken) dört örnek gösterdi (bir günlük, üç haftalık grafik; kitaplıktaki hisselerden) ve çölü şöyle tarif etti: 'bir dip savunması var; mumlar bariz diğer bölgelere göre küçük; Bollinger çok daralmış; alt fitil çok kısa'. Ana model dört görsele bakıp ek tarif yazdı (Cemal'e de yazıldı): şerit sert bir düşüşün dibinde başlıyor ve düşüşün yanında çok ince; taban cetvelle çizilmiş gibi (dipler aynı fiyatta, taşma yalnız yukarı); mumlar düşüş mumlarına göre çok küçük; eğim yatay. Bu ek, o tarifin ölçü karşılığıdır; ARAMA-1'in gerçek veri sonucu görülmeden yazılmıştır (önceki dört turun betimleme sayıları biliniyor; ön kayıttaki UYARI geçerli).

- E1 YENİ ÖZELLİKLER (hepsi yalnız <= e barlarından; Z geçerli barları; P60 = s'den önceki son 60 geçerli bar, en az 10; P15 = son 15 geçerli bar, en az 5; ÖNCE = pencerede s'den önceki BÜTÜN geçerli barlar, en az 30): F13 serit_dusus = (max high(Z) - min low(Z)) / (max high(P60) - min low(Z)) [düşük], payda <= 0 ise tanımsız; F14 dip_duzluk = (low(Z)'nin 90. yüzdeliği - 10. yüzdeliği) / medyan close(Z) [düşük]; F15 dusus_kontrast = medyan TR(Z) / (P15'teki en büyük 3 TR'nin ortalaması) [düşük]; F16 egim = |close(Z)'ye doğrusal uyumun eğimi| x (m - 1) / medyan close(Z) [düşük]; F17 mum_genel = medyan(TR / close, Z) / medyan(TR / close, ÖNCE) [düşük].
- E2 ZORUNLU KAPILAR DEĞİŞTİ = Cemal'in bugünkü dört sözü: F17 (mumlar diğer bölgelere göre küçük), F2 (Bollinger daralmış), F5 (dip savunması), F11 (alt fitil kısa). Eşik kuralı aynı (F17, F2, F11: eğitim çöllerinin %90'ı; F5 mantıksal). F1 ve F3 puan kapısına iner. Puan kapıları (13): F1, F3, F4, F6, F7, F8, F9, F10, F12, F13, F14, F15, F16 (%85 kuralı). BASİT'te k 0..13; AĞIRLIKLI lojistik 17 özellikle. Gerisi (k* seçimi, kesim, seçim kuralı, bulucu, yapı sınaması, KABUL eşikleri, referans etiketi) AYNEN.
- E3 KOL-12 (bilgi, kabul dışı): eşikler ve k* yalnız Cemal'in kendi çizdiği kitaplık çöllerinden (12) + rastgele eğitim katlarından; 12'nin kendi geçme payı 'biri dışarıda' (o hisse eğitimde yok) ile; bu kural kalibre 25'e, 'değil' 7'ye ve rastgele test katlarına uygulanır. Soru: 'Cemal'in kendi çizdiği 12 çölden çıkan kural, gözle onayladığı 25'in kaçını çöl sayıyor?' Örneklem küçük notuyla.
- E4 ÖZELLİK DAĞILIMI TABLOSU (bilgi): 17 özelliğin her biri için %25 / ortanca / %75: kitaplık 12, kalibre 25, 'değil' 7, rastgele 400.

## Gruplar (paket şeması denetlendi; yalnız sayım, kural denemesi yok)

| grup | n | tanım |
|---|---|---|
| çöl (LIB_YES) | 37 | Cemal'in çizdiği bölge [region_start, region_end]; sınıf (reader2_view = COL_QWEN_GOZ etiketi): B 23, S 7, R 4, X 3; 31 hisse |
| değil (LIB_NO) | 7 | kütüphanedeki 'çöl değil' bölgeleri |
| rastgele (BG sözde) | 400 | R1-R4'teki AYNI sözde-bölgeler: L = K2.sozde_uzunluk(W), [N-L, N-1]; R1 SATIR.csv BG_SOZDE ile eşitlik denetlenir (şema denetiminde: eşit, 400) |
| öncesi | 30 | aynı hissenin öncesi (R1 kuralı): L = bölge uzunluğu, e2 = rs-60, s2 = e2-L+1, s2 >= 30 ise; R1 SATIR LIB_ONCESI ile eşitlik denetlenir (şema denetiminde: eşit, 30) |
| NEG-a / NEG-b | 37 / 37 | her çöl bölgesinden üretilen yapı negatifleri (aşağıda) |

Hisse sayısı 365 (pencerelerin bağlı olduğu market x sembol). LIB_YES bölge uzunlukları (sıralı): 5, 16, 17, 20, 22, 22, 23, 23, 24, 26, 26, 27, 27, 28, 29, 29, 30, 30, 30, 32, 34, 34, 35, 35, 37, 38, 43, 48, 51, 53, 59, 60, 61, 64, 80, 113, 128.

## Özellikler (yalnız <= e barları; Z = [s, e] içindeki geçerli barlar, m = |Z|; P30 = s'den önceki son 30 geçerli bar, en az 10; F13-F17 için P60 / P15 / ÖNCE yukarıda E1)

Hesaplar önceki modüllerden içe aktarılır: K1.dizi (TR: önceki GEÇERLİ kapanış; geçerli bar = paketteki ok bayrağı, h > l ve v > 0 ile 0 fark), K1._gec, K1.yapi, K1.atr30, K3.Q3_ESIK (K4-K5), K4.gosterge (EMA20 adjust=False, Bollinger(20, 2) genişliği = 4·std(ddof=1)/ortalama; bütün barlardan, nedensel).

| kod | ad | tanım | iyi yön |
|---|---|---|---|
| F1 | tr_oran | medyan TR(Z) / medyan TR(P30) | düşük |
| F2 | bb_oran | Z'nin son min(10, m) geçerli barında Bollinger genişliği ortalaması / P30'da ortalaması | düşük |
| F3 | govde_oran | ort(|c-o|/c) Z / aynısı P30 | düşük |
| F4 | dusus | max(kapanış, P30) / min(dip, Z) | yüksek |
| F5 | dip_savunma | 1,000 < min(dip, Z'nin son ceil(0,20·m) geçerli barı) / min(dip, Z) <= 1,20 (R3 K4-K5 aynen) | mantık (1 geçer) |
| F6 | dip_erken | en düşük dibin bölge içindeki yeri: (indeks - s) / (n - 1), n = e - s + 1 | düşük |
| F7 | son10_dip_yok | R1 son10: son 10 barın (e-9..e) geçerlilerinde min dip / min(dip, Z) > 1,001 | mantık (1 geçer) |
| F8 | boy_atr | (max yüksek - min dip, Z) / ATR30 (R1 yukseklik_v; ATR30 = s'den önceki 30 bar içindeki geçerli barların TR ortalaması, en az 10) | düşük |
| F9 | konum120 | R1 pos120_v: (medyan kapanış Z - min dip) / (max yüksek - min dip), pencere [e-119, e] geçerli barları; en az 40 geçerli bar | düşük |
| F10 | ema_ustu | Z'nin son 5 geçerli barında kapanış > EMA20 sayısı (m >= 5) | yüksek |
| F11 | alt_ust | ort(alt fitil) / ort(üst fitil), Z | düşük |
| F12 | hacim_oran | ort(v, Z) / ort(v, P30) | düşük |
| F13 | serit_dusus | (max yüksek(Z) - min dip(Z)) / (max yüksek(P60) - min dip(Z)); P60 >= 10, payda <= 0 tanımsız | düşük |
| F14 | dip_duzluk | (dip(Z) 90. yüzdelik - 10. yüzdelik) / medyan kapanış(Z); m >= 2 | düşük |
| F15 | dusus_kontrast | medyan TR(Z) / ort(P15'in en büyük 3 TR'si); P15 >= 5 | düşük |
| F16 | egim | |kapanış(Z) doğrusal uyum eğimi| x (m - 1) / medyan kapanış(Z); x = geçerli bar sırası 0..m-1; m >= 2 | düşük |
| F17 | mum_genel | medyan(TR/c, Z) / medyan(TR/c, ÖNCE); ÖNCE >= 30 | düşük |

Hesaplanamayan özellik GEÇMEZ (NaN); kaç bölgede olduğu grup x özellik tablosu olarak ayrı yazılır.

## Kural biçimleri

- ZORUNLU KAPILAR (D1 yapısı, E2 listesi; iki biçimde de): F17, F2, F11 (eşik = eğitim katı çöllerinin %90'ının geçtiği değer: düşük-iyi 90. yüzdelik) ve F5 (mantık). Dördünden biri kalırsa bölge, puanı ne olursa olsun geçmez.
- BASİT: puan kapıları F1, F3, F4, F6, F7, F8, F9, F10, F12, F13, F14, F15, F16; eşik = eğitim katındaki çöllerin %85'inin geçtiği değer (düşük-iyi: 85. yüzdelik; yüksek-iyi: 15. yüzdelik; np.percentile doğrusal, tanımlı değerlerden); F7 mantık (1 geçer). Puan = geçilen puan kapısı sayısı (0-13). Geçme = zorunlu dördü VE puan >= k*. k* = eğitim rastgele bölgelerinde (zorunlu dahil) geçme payı <= %5 olan EN KÜÇÜK k (0..14; 0 = yalnız zorunlu kapılar; 14 = hiç geçmez).
- AĞIRLIKLI: 17 özellik eğitim katı dağılımına göre sıra dönüşümü (0-1; tanımsız: düşük-iyi 1, yüksek-iyi 0, mantık 0), L2 lojistik C = 1 (kesişim cezasız; sklearn kurulu değil, aynı amaç işlevi scipy L-BFGS ile). Geçme = zorunlu dördü VE puan >= kesim. Kesim = eğitim rastgelelerinde (zorunlu dahil) geçme <= %5 olan EN DÜŞÜK puan (a = floor(0,05·n_rastgele); zorunluyu geçen rastgele a'dan azsa kesim -sonsuz, değilse zorunluyu geçenlerin (a+1). en yüksek puanının hemen üstü).
- SEÇİM (20 tohum ortancası): AĞIRLIKLI ancak kat-dışı AUC'si BASİT'ten >= 0,03 yüksek VE çöl geçme payı (kendi <= %5 kesiminde) >= 10 puan yüksekse; yoksa BASİT.

## Sınama

- 5 kat, hisseye göre gruplu (aynı hisse iki kata düşmez); eşik, k*, ağırlıklar, kesim YALNIZ eğitim katlarından.
- 20 tohum (20261203 + 0..19); her sayı ortanca + en düşük / en yüksek.
- Negatifler = aynı 400 sözde-bölge.
- Kat-dışı raporlananlar: AUC (çöl 37 vs rastgele 400; puanın kendisiyle, zorunlu kapı ayrımı AUC'ye girmez); k'ya göre tam tablo, her k için 'zorunlu + puan >= k' (çöl / kitaplık 12 / kalibre 25 / B / S / R / X / değil 7 / rastgele 400 / öncesi 30 / NEG-a / NEG-b / NEG-b sonda yeni dipli); her özelliğin tek başına geçme payı (BASİT kat eşiğiyle; zorunlular %90 eşiğiyle) ve dört zorunlunun birlikte payı; tek başına AUC (bütün veride, yön sabit, tanımsız en kötü; eğitim yok).
- BİLGİ SATIRI: R2 (G1-G4 dördü, K2.g_hepsi) ve R3 (K1-K6 hepsi, K3.d_kapilar) aynı bölgelerde, aynı grup tablosunda.
- KOL-12 (E3, bilgi; BASİT): her tohumda (a) kat f kuralı = kat f dışındaki hisselerin kitaplık çölleri + kat f dışındaki rastgeleler; kalibre 25, değil 7, rastgele 400, öncesi 30 kendi hissesinin katının kuralıyla; (b) kitaplık çölü i için kural = i'nin hissesi dışındaki kitaplık çölleri + o hissenin katı dışındaki rastgeleler ('biri dışarıda'). k* KOL-12 eğitim rastgeleleriyle aynı kuralla. 20 tohum ortancası + min / maks.
- ÖZELLİK DAĞILIMI (E4, bilgi): 17 özellik x (kitaplık 12, kalibre 25, değil 7, rastgele 400) için %25 / ortanca / %75 (np.nanpercentile; tanımsızlar dışarıda).

## Bölge bulucu (çapasız)

- Aday uzunluklar = LIB_YES uzunluklarının 5/20/35/50/65/80/95. yüzdelikleri (np.percentile doğrusal, yuvarlanmış): **17, 23, 28, 30, 36, 53, 87**. kos yeniden hesaplar; farklıysa DURUR.
- T'de her n için Z = [T-n+1, T]; herhangi bir n kesimi geçerse T'de ateş. Seçilen n = en yüksek puan, eşitlikte uzun olan.
- 250 bar şartı yok; P30 >= 10 yeter; konum120 eldeki barlarla, en az 40 geçerli bar.
- Ölçüler (o hisseyi GÖRMEMİŞ kat kuralıyla):
  - (a) çöl, T = bölge sonu: ateş payı; ateşleyenlerde IoU dağılımı (K1.iou; ortanca), IoU >= 0,3 ve >= 0,5 payları (37'ye ve ateşleyenlere göre);
  - (b) çöl, bölgeden önceki 30 bar (T = rs-1, rs-6, ..., rs-26; 6 T): ateş payı;
  - (c) değil 7, bölge sonu: ateş payı;
  - (d) arka plan: pencere sonunda ateş payı; son 100 barda 5 barda bir T (T = N-1, N-6, ..., N-96; 20 T, pencere başına): 1.000 T başına ateş;
  - (e) 200 rastgele yürüyüş (R3 üreticisi K2.rastgele_seri, 600 bar, oynaklık 0,03, tohum 0..199) ve 200 'karıştırılmış gerçek' seri: seri sonunda ateş payı.

## Yapı sınaması (her çöl bölgesinden)

- NEG-a 'aynı gidiş, büyük mum': [s, e] içinde kapanış aynı; gövde (c-o) ve iki fitil 2,5 kat (aralık 2,5 kat); bölge dışı aynı.
- NEG-b 'aynı mumlar, farklı gidiş': bölge barlarının getirisi (önceki kapanışa göre) ve biçimi (o/c, h/c, l/c, hacim, geçerlilik) korunur; sıra getiriye göre azalan (en olumsuz getiriler sona); kapanış s-1'den yeniden zincirlenir; bölge sonu kapanışı aynı.
- Kat-dışı geçme payları (çölün kendi hissesini görmemiş kat kuralıyla).

## KABUL (iş tanımından aynen; sonuçtan sonra değişmez)

- KABUL-1 (20 tohum ortancası): rastgele geçme <= %8 iken çöl geçme >= %50 (>= 19/37) VE AUC >= 0,80.
- KABUL-2: çöl bölge sonunda ateş >= %50 ve ateşlerin en az yarısında IoU >= 0,3; arka plan pencere sonu <= %8; rastgele yürüyüş ve karıştırılmış gerçek seri sonu <= %8.
- KABUL-3: NEG-a <= %15 ve NEG-b <= %15. (D2: NEG-b yalnız sonda yeni dipli bölgelerde okunur; bu bölge sayısı < 15 ise NEG-b ÖLÇÜLEMEDİ ve KABUL-3 yalnız NEG-a ile okunur.)
- (D4) Üçü de sağlanırsa etiket 'KABUL ŞARTLARI SAĞLANDI (referans)'; kural BÜTÜN veride dondurulur: arastirma_cikti/col_qwen/COL_KURAL_V1.json (özellikler, zorunlu kapılar, eşikler, k* / kesim, uzunluk ızgarası; fiyat / kimlik yok). Saklı sınav bu kuralla AÇILMAZ.
- Değilse 'BU YÖNTEMLE KURAL YOK (referans)' + hangi şart kaç puanla sağlanmadı; dondurulmuş parametreler yine 'kabul edilmedi (referans)' işaretiyle yazılır.

## Yorum kararları (kodda bunlar uygulanır)

- Y1 Bar dizisi K1.dizi(o, h, l, c, v, ok = paketteki ok bayrağı); TR önceki GEÇERLİ kapanışla (R1 / R2 kuralı). Şema denetimi: ok bayrağı h > l ve v > 0 ile 0 fark.
- Y2 EMA20 ve Bollinger genişliği K4.gosterge ile pencerenin BÜTÜN barlarından (geçersiz barlar dahil, ardışık 20 bar; R4 ile aynı); yalnız 0..e barlarını kullanır (nedensel; öz sınamada denetlenir).
- Y3 F1-F4, F12 için P30 = s'den önceki son 30 GEÇERLİ bar (pencere başına kadar); 10'dan azsa bu beş özellik tanımsız.
- Y4 F2 pay: Z'nin son min(10, m) geçerli barı; NaN Bollinger değerleri ortalamaya girmez; payda 0 ya da tanımsızsa F2 tanımsız. Aynı payda kuralı F1, F3, F4, F11, F12 için de geçerli.
- Y5 F3 bar başına |c-o|/c, ortalama.
- Y6 F5 sabitleri K3.Q3_ESIK'ten (son_pay 0,20, K45_alt 1,000, K45_ust 1,20); son ceil(0,20·m) GEÇERLİ bar; P30 gerekmez.
- Y7 F6 payda n-1 (n = takvim bar sayısı e-s+1); eşit diplerde ilk oluşum; n = 1 ise tanımsız.
- Y8 F7 = K1.yapi son10 (R1 tanımı): son 10 TAKVİM barının (e-9..e) geçerlileri; m < 10 olan bölgede bu pencere bölge öncesine taşar (LIB_YES'te uzunluğu 5 olan bir çöl; ızgarada en kısa 17).
- Y9 F8 = K1.yapi yukseklik_v; ATR = K1.atr30 (s'den önceki 30 bar penceresindeki geçerli barların TR ortalaması, en az 10). İş tanımı ATR'nin penceresini yazmıyordu; R1 tanımı alındı.
- Y10 F9 = K1.yapi pos120_v; ek şart [e-119, e] içinde en az 40 geçerli bar (iş tanımı: 'eldeki barlarla, en az 40'); yüksek = düşük ise tanımsız.
- Y11 F10: m < 5 ise tanımsız.
- Y12 F11 alt fitil = min(o, c) - l, üst fitil = h - max(o, c); ortalama; üst fitil ortalaması 0 ise tanımsız.
- Y13 Mantık kapılarında tanımsız = geçmez; AĞIRLIKLI'da 0.
- Y14 BASİT eşik eğitim katı çöllerinin TANIMLI değerlerinden; bir özellik eğitim katında hiç tanımlı değilse o kapı kimseye geçmez.
- Y15 Sıra dönüşümü: eğitim katının (çöl + rastgele) tanımlı değerlerine göre searchsorted(sağ)/n; yön dönüşümü yapılmaz (lojistik işareti öğrenir), tanımsız değer 'kötü uç'a konur.
- Y16 Lojistik: kayıp = Σ log(1 + e^u) - y·u + ||w||²/(2C), kesişim cezasız (sklearn LogisticRegression(C = 1) amaç işlevi). scipy L-BFGS-B, gtol 1e-9.
- Y17 Katlar: tohum başına hisseler karıştırılır; çöl içeren hisseler sırayla en az çöllü kata, sonra öteki hisseler en az rastgeleli kata. Hisse kimliği = (market, sembol), yalnız bellekte.
- Y18 Kat-dışı: her madde (çöl, değil, rastgele, öncesi, NEG-a, NEG-b; bulucu T'leri) kendi hissesinin BULUNMADIĞI katın eğitildiği kuralla puanlanır. Eğitim kümesi yalnız çöl 37 + rastgele 400 (değil, öncesi, NEG eğitime girmez).
- Y19 KABUL-1 eğitim kesiminde (BASİT k*, AĞIRLIKLI kesim) okunur; test katında k seçilmez. k tablosu bilgi içindir.
- Y20 Biçim seçimi ve kabul 20 tohum ortancalarıyla; AUC kat-dışı puanların birleşik sırasından (Mann-Whitney, eşitlik ortalama sıra).
- Y21 'Ateşlerin en az yarısında IoU >= 0,3' = ateşleyen çöller içinde IoU >= 0,3 payı (her tohumda), ortanca >= 0,50. Hiç ateş yoksa 0.
- Y22 Bulucu IoU: seçilen Z = [T-n+1, T] ile çizilen [rs, re] arası K1.iou (bar aralığı).
- Y23 (d) 20 T'nin ilki pencere sonudur (T = N-1); 'pencere sonu' payı yalnız onunla, '1.000 T başına' 20 T'nin hepsiyle.
- Y24 (e) sentetik seriler kat yapısına girmez (hisse yok): BÜTÜN veride eğitilmiş, dondurulmuş seçili kuralla değerlendirilir.
- Y25 Karıştırılmış gerçek: arka plan pencerelerinden WINDOWS sırasıyla ilk 200'ü (en az 150 bar; 316 aday); bar getirisi + biçim (o/c, h/c, l/c) + hacim + geçerlilik birlikte karıştırılır (tohum 20261203 + i), ilk kapanıştan yeniden zincirlenir; tanımsız getiri 0.
- Y26 NEG-a: o' = c - 2,5(c - o), h' = max(o', c) + 2,5·üst fitil, l' = min(o', c) - 2,5·alt fitil (l' >= 1e-9); P30 ve ATR30 bölge dışından olduğu için değişmez.
- Y27 NEG-b: getiriler azalan sırada (stable); sonda yeni dip yalnız net getirisi eksi bölgede kesindir (net artı bölgede en düşük nokta başlangıçta kalır). D2: 'sonda yeni dipli' = üretilen bölgede en düşük dibin yeri >= int(0,8·n) (negb_son_dip); KABUL-3 b ayağı yalnız bunlarla (kabul3).
- Y35 (1b) Zorunlu kapı eşiği %90 eğitim katı çöllerinin tanımlı değerlerinden; tanımsız zorunlu özellik = zorunlu kapıdan kalır.
- Y36 (1b) AUC puanın kendisiyle hesaplanır (BASİT: puan kapısı sayısı, AĞIRLIKLI: lojistik olasılığı); zorunlu kapılar geçme kararında. Bulucuda ateş = herhangi bir n'de zorunlu VE kesim; seçilen n = ateşleyenler içinde en yüksek puan, eşitlikte uzun.
- Y37 (1b) D3 kaynağı BOLME 'library' bölümünden json ile okunur; dosyanın yalnız 'library' anahtarı alınıp geri kalanı hemen bırakılır (sınav bölümlerine erişilmez, kullanılmaz). R1 paket_yukle de aynı dosyayı lib_key denetimi için okuyor.
- Y38 (1b, 1c) Öz sınamadaki yapay çölde gövde aralığın 0,2'si (R4 yapay çölünde açılış = kapanış, F3 tanımsız oluyordu); 1c'de şeritteki (250. bardan sonra) mum aralığı yarıya indirildi (F17 'diğer bölgelere göre küçük mum' yapay çölde de bariz olsun). Bulucu öz sınaması eğitimde olmayan 10 yapay çölde: ateşleyenlerin hepsi IoU >= 0,5, en az biri ateşler, ateşlemeyenlerin her n'si kesimin altında (zorunlu eşik %90 olduğundan bazı örnekler kenarda kalır).
- Y39 (1c) F13-F17 tanımları E1'deki gibi; F16'da x ekseni geçerli bar sırası (0..m-1), np.polyfit 1. derece; F14 np.percentile doğrusal; F15'te P15'te 3'ten az bar olamaz (en az 5 şartı); ÖNCE = pencere başından s-1'e kadar BÜTÜN geçerli barlar (pencere uzunluğu farklı olduğundan ÖNCE uzunluğu pencereye göre değişir).
- Y40 (1c) KOL-12'de 'rastgele eğitim katları': kat f kuralında kat f dışındaki rastgeleler; 'biri dışarıda' kuralında çölün hissesinin katı dışındaki rastgeleler (o hissenin rastgele penceresi de eğitimde olmaz). KOL-12 yalnız BASİT biçimle (iş tanımı 'eşikler ve k*').
- Y41 (1c) KOL-12'de 12 çölün bulunduğu hisse sayısı tohumdan bağımsızdır; 'biri dışarıda' bir hissedeki bütün kitaplık çöllerini birlikte dışarıda bırakır.
- Y28 Sözde-bölge uzunluğu tanımsız (None) arka plan penceresi olursa dışarıda kalır (şema denetiminde 0).
- Y29 Bilgi satırı R2 / R3: kural sabit olduğundan eğitim yok; grup başına geçme payı. R3: K3.d_kapilar(K3.hazirla(df), s, e)['hepsi'] (T = e).
- Y30 Tek özellik AUC'si bütün veride (eğitimsiz, yön sabit, tanımsız en kötü); mantık kapılarında 1 / 0.
- Y31 Dondurulmuş kural: seçili biçim çöl 37 + rastgele 400'ün tamamında eğitilir; BASİT ise eşikler + k*, AĞIRLIKLI ise eşikler (zorunlular) + ağırlıklar + kesim + sıra referansları (yalnız özellik değerleri, fiyat yok); 'referans: saklı sınav açılmaz' işaretli.
- Y32 kos ön kapısı: paket sha, R1-R4 kod sha'ları, IZ_KARNE.ik_kontrol_kapisi(bu dosya), bu dosya commit'li ve değişmemiş, aşağıdaki kod sha'sı = dosya; sonra ızgara, sözde-bölge ve öncesi eşitlikleri.
- Y33 SATIR.csv: win_id, tür, etiket, sınıf, grup, s, e, F1-F17 değerleri, kaynak (kitaplık / kalibre), negb_son_dip, R2 / R3 bilgi; fiyat / kimlik sütunu yok (kod denetler; *.csv gitignore'da).
- Y34 Koşu süresi için T'ler 5 barda bir (yukarıdaki paydalar); başka seyreltme yok.

## Belirsiz noktalar ve okuma biçimim

- 'ATR' (F8) penceresi yazılmamıştı: R1 ATR30 (bölge öncesi) alındı (Y9).
- 'son 10 geçerli bar' (F7): iş tanımı 'R2/R1 tanımı' diyor; R1 kodu son 10 TAKVİM barındaki geçerlileri alıyor; R1 kodu aynen kullanıldı (Y8).
- 'konum120 eldeki barlarla en az 40': geçerli bar sayısı olarak okundu (Y10).
- NEG-b 'sonda yeni dip': sıralamayla yalnız net eksi bölgede garanti; yazıldığı gibi uygulandı, gerçekleşme sayısı bilgi olarak yazılır (Y27).
- 'Ateşlerin en az yarısında IoU >= 0,3': ateşleyenler içindeki pay (Y21).
- AĞIRLIKLI'da 'çöl geçme payı ... kesiminde' kendi %5 kesiminde okundu.
- Karıştırılmış gerçek kaynağı seçimi (ilk 200, >= 150 bar) iş tanımında yoktu (Y25).

## Çıktılar (AŞAMA 2)

- arastirma_cikti/col_qwen/COL_KURAL_A1_SONUC.json, COL_KURAL_A1_RAPOR.md (yalnız sayı), COL_KURAL_A1_SATIR.csv (gitignore), COL_KURAL_V1.json (dondurulmuş parametreler, 'kabul edildi / edilmedi' işaretli).

## Öz sınama (ölçümden önce; yalnız yapay veri)

`python arastirma_cikti/col_qwen/col_kural_a1.py ozsinama` (iddia sayısı çıktıda basılır; buraya elle yazılmaz):
- elle hesaplanmış küçük örnekte F1, F3-F12; F2 ve F10 bağımsız döngüyle; P30 < 10'da tanımsızlık;
- geleceğe bakma: T sonrası barlar değişince T'deki bütün aday özellikleri aynı;
- eşik / k* / ağırlık / kesim yalnız eğitim katından (test satırları değişince aynı); k* en küçük k (zorunlu dahil); zorunlu %90 / öteki %85 eşikleri; ağırlıklı kesim <= %5 ve en düşük;
- (1b / 1c) zorunlu kapıdan kalan bölge en yüksek puanla da geçmez (iki biçim, dört zorunlunun her biri); k* = 0 durumu (kural yalnız zorunlu kapılar);
- (1c) NEG-a örneği F17 zorunlu kapısından kalır, gömülü çölün kendisi zorunlu kapıları geçer;
- (1c) F13-F17 elle hesaplanmış küçük örnekte ve bağımsız döngüyle (gürültülü örnek); öncesi 5 barda F13 / F17 tanımsız, F15 tanımlı;
- (1c) zorunlu listesi (F17, F2, F5, F11) ve %90 eşiği; KOL-12 eğitim yalıtımı (bir hissenin çölleri değişince 'biri dışarıda' kuralı aynı; bir kattaki rastgeleler değişince o katın kuralı aynı; eğitimdekiler değişince kural değişir);
- (1b) D2 alt küme seçimi (net eksi bölge alınır, net artı alınmaz) ve KABUL-3 okuması (< 15: ÖLÇÜLEMEDİ, yalnız NEG-a);
- gruplama: her hisse tek katta, çöller katlara dengeli;
- bulucu: eğitimde olmayan 10 gömülü yapay çölde ateşleyenler gömülü şeritle IoU >= 0,5 (en az biri ateşler; ateşlemeyenlerin her n'si kesimin altında) ve düz rastgele yürüyüşte seri sonu ateşi düşük;
- NEG-a aralık / gövde 2,5 kat, kapanış aynı; NEG-b biçimler aynı, getiriler azalan, net eksi bölgede dip son %20'de;
- kaynakta sınav dosyası adı yok.
Test: `python test_col_qwen.py a1` (öz sınama, sınav kapalı / ağ yok, sabitler, sha, dokunulmaz dosyalar, defter).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma R1-R4 ile AYNI 400 sözde-bölge (R1 SATIR eşitliği kos'ta denetlenir; şema denetiminde eşit), aynı hissenin öncesi 30 (R1 eşitliği), değil 7, yapay rastgele yürüyüş 200, karıştırılmış gerçek 200, yapı negatifleri NEG-a / NEG-b (aynı gidiş-farklı mum; aynı mum-farklı gidiş) |
| K2 | geleceğe bakma | EVET | Özellikler yalnız <= e barları (ozellik; EMA / Bollinger nedensel); öz sınamada T sonrası barlar değiştirilince T'deki aday özellikleri aynı; eşik / k* / ağırlık yalnız eğitim katından (öz sınama); hisse gruplu kat (bir hissenin bütün maddeleri tek katta; o hissenin maddeleri o hisseyi görmemiş kuralla puanlanır) |
| K3 | geçerli bar | EVET | K1.dizi geçerli bar (paket ok bayrağı = h > l ve v > 0, şema denetiminde 0 fark); Z, P30, TR yalnız geçerli barlar; TR önceki geçerli kapanışla |
| K4 | tekilleştirme | EVET | Her pencere bir bölge (çöl / değil / sözde); aynı hissedeki birden çok pencere aynı katta (gruplu kat); bulucu T'leri 5 barda bir ve paydası yazılı; ortanca + min / maks |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş yok; bölge kuralı sayımı |
| K6 | veri birimi | EVET | Tek paket, ölçekli fiyat; bütün özellikler oran (birimden bağımsız); hacim yalnız aynı pencere içinde oran (F12) |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; evren eğitim paketi (Cemal'in kütüphanesi + arka plan) aynen |
| K8 | örneklem ve dönem | EVET | n = 37 çöl küçük: tohum dağılımı (min / maks) yazılır; UYARI (aynı 37 çöle bakılarak seçilmiş liste, kat-dışı iyimser) ön kayıtta ve raporda; sonuç keşif, hüküm yok; gerçek sınama saklı sınav |
| K9 | ön kayıt | EVET | Arama alanı, ızgara (17, 23, 28, 30, 36, 53, 87), kabul eşikleri ve kod sha bu dosyada; kos ön kaydın commit'li ve değişmemiş olduğunu ve kod sha'sını denetler; sonuçtan sonra arama alanı değişmez |
| K10 | ayrıştırma | EVET | Paket K1.paket_yukle ile (şema denetlenir); bar numaraları ardışıklık denetimi; sözde-bölge ve öncesi R1 SATIR ile eşitlik; koşudan sonra SATIR.csv'den >= 3 satır ham barlardan bağımsız yeniden hesaplanır |
| K11 | yeniden üretim | EVET | Öz sınamada özellikler elle / bağımsız döngüyle; koşudan sonra en az iki hücre (ör. bir özelliğin tek başına geçme payı, k tablosundan bir satır) bağımsız kodla yeniden üretilir |
| K12 | ifade | EVET | Karar etiketi yok ('iz / aday / anlamlı / tuttu' sözü yok); kabul şartları yalnız 'şart sağlandı / sağlanmadı' sayısıyla; sonuç etiketi '(referans)' ve saklı sınav açılmaz (D4); rapor yalnız sayı |
| K13 | süreç | EVET | Saklı sınav kapalı (K1._kapi_yol; kaynakta sınav dosya adı yok; test); ağ / süreç modülü yok (test); dokunulmaz dosyalar değişmedi (test); defter dosyalarına dokunulmadı (test); commit / push yok; çakışma kapısı _cakisma_kontrol_a1; kod değişirse 'çalışma zamanını yeniden başlat' |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif ölçümü |

- Kod: arastirma_cikti/col_qwen/col_kural_a1.py
- Kod sha256: `abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40`
