# İŞ TANIMI — HAFTALIK EN KÜÇÜK MUM TARAMASI (BIST + ABD), 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + koşu). Bu dosya koşudan ÖNCE yazıldı; tanım, eşik ve sıralama sonuca göre değişmez.

Cemal (5 Ara 2026, RKLB haftalık grafiğinden sonra): "yükselişlerin öncesinde küçük mum varsa bu yeterli zaten; gerisi sektör, rüzgâr, temel, proje, geri alım; bunlarda yön yukarı zaten; stoplu olursa büyük ihtimalle kazanılır; sen şimdi haftalık mumlarda en küçük olan hisseleri bul, yeterli."

Bu bir TARAMADIR: aday listesi üretir, getiri ölçmez, hüküm vermez. Hiçbir satır 'al' / 'öneri' değildir; karar Cemal'indir. Liste ileri teste kaydedilir (§6).

## 0. ÖNCE OKU
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt`. Raporda 'KONTROL LİSTESİ' ve 'HATA' başlıkları zorunlu.
- Dünkü tarama (bağlam sütunları buradan): arastirma_cikti/oneri/bist_tarama_2026-12-05.csv, abd_tarama_2026-12-05.csv, BIST_TARAMA_2026-12-05.md, ABD_TARAMA_2026-12-05.md.
- Hazır günlük fiyatlar (4 Aralık'a kadar; yeniden indirme gerekmeyebilir): scratchpad `oneri/bist/fiyat.pkl` (586 BIST sembolü) ve `oneri/abd/fiyat/` (yaklaşık 4.100 ABD sembolü). Geçmiş yetmiyorsa (en az 60 hafta gerekir) ya da sembol eksikse yfinance ile günlük, auto_adjust=False + Adj Close yeniden indirilir.

## 1. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, mevcut .py dosyaları, dünkü tarama / dosya raporları ve csv'leri, bu iş tanımı. git commit / push yok. Kullanıcıya dosya gönderme / yayın yok.
- E-posta, anahtar, kullanıcı / proje adı hiçbir isteğe yazılmaz. Ağ engeli dolanılmaz. Ücretli kaynak yok. Ham fiyat repoya konmaz (scratchpad'de kalır).
- 'Al' / 'öneri' / 'kesin' dili yok.

## 2. TANIMLAR (sabit)
- KARAR HAFTASI: 30 Kasım – 4 Aralık 2026 (son tamamlanmış hafta). Bilgi tarihi <= 4 Aralık 2026.
- HAFTALIK MUM günlük barlardan kurulur (pazartesi – cuma): O = ilk açılış, H = en yüksek, L = en düşük, C = son kapanış, V = toplam. Oranlar düzeltilmiş seriden (OHLC x Adj Close / Close), gösterilen fiyat ham.
- GEÇERLİ GÜN: V > 0 ve H > L. GEÇERLİ HAFTA: en az 4 geçerli gün VE haftada kilitli / hacimsiz gün (V = 0 ya da H = L) YOK. (Tatil haftası 3 gün ise geçersiz sayılır; normal hesabına girmez.)
- MUM BOYU (fitiller dahil): boy = (H - L) / C.
- NORMAL = karar haftasından önceki 26 GEÇERLİ haftanın boy ortancası (en az 20 geçerli hafta yoksa hisse taranmaz).
- ORAN1 = karar haftasının boyu / NORMAL. ORAN3 = son 3 geçerli haftanın boy ortalaması / NORMAL.
- ARDIŞIK = karar haftasından geriye doğru ORAN <= 0,70 olan ardışık geçerli hafta sayısı (her hafta kendi önceki 26 haftasına göre).
- GÖVDE = |C - O| / C (karar haftası; bilgi). ALT / ÜST FİTİL oranı (bilgi).

## 3. EVREN VE ŞART (sabit)
- BIST: dünkü tarama evreni (586). ŞART: karar haftası geçerli; 20 gün medyan işlem değeri evrenin alt %20'sinde değil; 'Uzak' listesi (TEHOL, PEKGY, ODINE, ANELE, MANAS, IEYHO, GUNDG, DSTKF, OZATD, TRHOL, SKYLP, HEDEF) hariç. Tasfiye fonu payı > %1 BAYRAK (dünkü csv; hariç değil, sütun).
- ABD: scratchpad `oneri/abd/fiyat/` içindeki bütün semboller (SEC'te geliri olan şirketler; piyasa değeri TAVANI YOK). ŞART: karar haftası geçerli; 20 gün medyan işlem değeri >= 5 M$; kapanış >= 2 $; fon / ETF (evren dışı listesi) hariç.
- SAHTE KÜÇÜK MUM SÜZGECİ (ikisi de ana listeden çıkarılır, ayrı tabloda sayılır):
  - DEVRALMA ŞÜPHESİ: son 120 işlem gününde tek günde |getiri| >= %15 olan bir gün var VE o günden sonraki günlük getiri oynaklığı, o günden önceki 60 günün oynaklığının 1/3'ünden küçük (fiyat teklif fiyatına yapışmış).
  - AŞIRI DAR: karar haftası boyu < %1,0 (nakit kabuk / sabitlenmiş fiyat / tek fiyat işlem).
- BİLİNEN CEVAP SINAMASI (koşudan önce; tutmazsa kod düzeltilir, koşulmaz): RKLB haftalık mumları Yahoo haftalık verisiyle aynı çıkmalı: 9 Mart 2026 haftası boy yaklaşık %8,6 ve oran yaklaşık 0,5; 31 Ağustos 2026 haftası boy yaklaşık %5,5 ve oran yaklaşık 0,3; 23 Mart 2026 haftası boy yaklaşık %24 ve oran yaklaşık 1,3.

## 4. SIRALAMA VE LİSTELER (sabit)
- LİSTE A (Cemal'in sözü: 'haftalık mumlarda en küçük olan'): şartı geçen ve süzgece takılmayan hisseler ORAN1'e göre küçükten büyüğe; eşitlikte ORAN3 küçük, sonra likidite yüksek. Her pazarda ilk 30.
- LİSTE B (RKLB dairesine en yakın görüntü; bilgi): ARDIŞIK >= 3 olanlar, ORAN3'e göre küçükten büyüğe; her pazarda ilk 20. B'de ayrıca 'RAF' işareti: kapanış > 50 haftalık ortalama VE 50 haftalık ortalama 8 hafta öncekinden yüksek.
- Mutlak boy (yüzde) her satırda yazılır; sıralama ölçüsü DEĞİLDİR (büyük ve durgun şirket her zaman küçük mumludur).

## 5. BAĞLAM SÜTUNLARI (bilgi; sıralamaya girmez; Cemal'in 'gerisi' dediği)
- Konum: 52 haftalık zirveden uzaklık; son 26 haftanın dip - tepe aralığındaki yer (0 = dip, 1 = tepe); kapanış / 50 haftalık ortalama; 50 haftalık ortalama eğimi (8 hafta); RAF işareti.
- Bollinger genişliği (günlük 20, 2 sigma; bant / orta) ve bunun hissenin son 250 gündeki yüzdelik sırası.
- STOP ADAYI: son 4 geçerli haftanın en düşük Low'u x 0,98 (ham fiyat) ve kapanışa uzaklığı (%); +%10 hedef fiyatı.
- Dünkü taramadan (varsa; yoksa 'yok'): profil puanı (0-8), kırmızı bayrak sayısı ve adları, sektör sepeti 50 günlük ortalamanın üstünde mi, bilanço günü tepkisi, BIST'te son 60 gün geri alım bildirimi sayısı, tasfiye fonu payı. ABD'de piyasa değeri 5 mlr $ üstü hisselerde bu sütunlar 'yok' olur; sektör adı yine yazılır (sektor_ABD.csv varsa).
- Son 8 haftanın getirisi (liste 'düşerken mi sakinleşti, çıkarken mi' okunsun).

## 6. İLERİ TEST KAYDI (ana model IK_ILERI'ye yazar; alt ajan yalnız gerekli sütunları üretir)
- Kayıt: her pazarda LİSTE A'nın ilk 20'si + ters uç (ORAN1'i en BÜYÜK 20) + şartı geçen bütün hisseler (taban).
- Giriş 7 Aralık 2026 açılışı; stop = STOP ADAYI (kapanış altına inerse çıkış); hedef +%10; ufuk 40 işlem günü (yaklaşık 8 hafta).
- Ölçü (Şubat 2027 başında, aynı kodla): +%10'u stop'tan önce gören pay; 40 gün sonu getirisi (stoplu ve stopsuz) ortalama + medyan; üç grup yan yana; LİSTE A içinde RAF işaretli olanlar ayrı satır.
- csv'de her hisse için: sembol, pazar, oran1, oran3, ardisik, boy, stop_aday, kapanis, raf, liste_a_sira, ters_uc_sira, sart.

## 7. ÇIKTI
- Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py (tek dosya; KURAL_MOTORU düzeni, eşikler tek sözlükte, tam hata yakalama, loglama, çakışma kapısı, e-posta sızıntı kapısı; komutlar: `test` (sentetik: gömülü küçük mum yakalanır; kilitli günlü hafta ve 3 günlük hafta geçersiz; devralma şüphesi süzülür; bilinen cevap RKLB), `kos`).
- Rapor: arastirma_cikti/oneri/KUCUK_MUM_HAFTALIK_2026-12-05.md: ÖZET (taranan, şartı geçen, süzgece takılan; ORAN1 dağılımı: ortanca, %10 ve %90 dilimleri; kaç hissede ORAN1 <= 0,5 / <= 0,7) · LİSTE A BIST ilk 30 · LİSTE A ABD ilk 30 · LİSTE B BIST / ABD · SÜZGECE TAKILANLAR (devralma şüphesi, aşırı dar; sayı + ilk 15 ad) · VERİ NOTU · KONTROL LİSTESİ · HATA. Başta: 'ölçülmüş sinyal değil; aday listesi; küçük mum yön söylemez (RKLB'de 14 küçük mumlu haftanın 6'sı sonra artı, 8'i eksi)'.
- csv: arastirma_cikti/oneri/kucuk_mum_haftalik_2026-12-05.csv (bütün taranan hisseler, bütün sütunlar).
- Öz denetim: LİSTE A'nın her pazarda ilk 5'i için haftalık mum (O, H, L, C) Yahoo'nun kendi haftalık (interval 1wk) verisiyle karşılaştırılır; ORAN1 bağımsız kısa kodla yeniden hesaplanır; ilk 10'un günlük barlarına elle bakılır (kilitli gün, bölünme, devralma var mı).
- Bitince scratchpad `oneri/kucuk/BITTI.md` (kısa özet: sayılar, her pazarda ilk 10 satır ana sütunlarla, hatalar).
