# İŞ TANIMI — HAFTALIK KÜÇÜK MUM BÖLGESİ (v2), 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + koşu). Bu dosya koşudan ÖNCE yazıldı; tanım, eşik ve sıralama sonuca göre değişmez.

## NEYİ NEDEN YANLIŞ BULDUK (yöntem değişikliği gerekçesi; v1 = KUCUK_MUM_IS_TANIMI_2026-12-05.md)
Cemal (5 Ara 2026, OZYSR haftalık grafiğiyle): "senin dediğin günlük küçük, ancak haftalıkta desteklemeli."
Kusur: v1 sıralaması TEK haftanın mumuna göreydi (ORAN1). Bir haftalık küçük mum, haftalık grafikte küçük mum bölgesi değildir: OZYSR'de son hafta 0,44 ama önceki haftalar büyük yükseliş mumu. Cemal'in sözü 'haftalık mumlarda en küçük' bir BÖLGEYİ anlatıyordu (RKLB dairesi 7 hafta, TEHOL 10 hafta); söz şarta eksik çevrildi (hata; sayı sınırı yok kuralı).
Düzeltme: ölçü 4 haftalık pencereye çevrildi; eşikler Cemal'in üç örneğinde, tarama sonucu görülmeden sabitlendi (§2 kalibrasyon). Bu yine TARAMADIR: getiri ölçmez, hüküm vermez; hiçbir satır 'al' / 'öneri' değildir.

## 0. ÖNCE OKU
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt`. Raporda 'KONTROL LİSTESİ' ve 'HATA' başlıkları zorunlu.
- v1 iş tanımı, v1 kodu (arastirma_cikti/oneri/kucuk_mum_haftalik.py), v1 raporu ve csv'si; scratchpad `oneri/kucuk/BITTI.md` (v1 hataları H1-H6).
- Veri: v1 ile aynı hazır günlük fiyatlar (scratchpad `oneri/bist/fiyat.pkl`, `oneri/abd/fiyat/fiyat.pkl`). Karar haftası 30 Kas – 4 Ara 2026; 4 Aralık'tan sonraki bar kullanılmaz.

## 1. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, arastirma_cikti/col_qwen/ altı, v1 raporu ve csv'si, iş tanımları, kucuk_mum_haftalik.py DIŞINDAKİ bütün .py dosyaları. git commit / push yok. Kullanıcıya dosya gönderme / yayın yok.
- E-posta, anahtar, kullanıcı / proje adı hiçbir isteğe yazılmaz. Ağ engeli dolanılmaz. Ücretli kaynak yok. Ham fiyat ve grafikler scratchpad'de kalır.
- 'Al' / 'öneri' / 'kesin' dili yok. Sonrası getirisi HESAPLANMAZ (geçmiş sıklık sayımı dahil).

## 2. TANIMLAR (sabit)
- Haftalık mum (pazartesi – cuma, günlük barlardan), GEÇERLİ GÜN, GEÇERLİ HAFTA, boy = (H − L) / C: v1 §2 ile aynı.
- PENCERE = karar haftası dahil son 4 GEÇERLİ hafta. Karar haftası geçerli değilse ya da son 6 takvim haftasında 4 geçerli hafta yoksa hisse taranmaz.
- NORMAL_B = pencereden ÖNCEKİ 26 geçerli haftanın boy ortancası (en az 20 geçerli hafta; yoksa taranmaz). [v1'den fark: normal, bölgenin kendi küçük mumlarıyla kirlenmez.]
- p_i = pencere haftasının boyu / NORMAL_B (i = 1..4).
- K4_SAY = p_i <= 0,75 olan hafta sayısı. K4_MED = p_i ortancası. K4_MAX = p_i en büyüğü.
- KUTU4 = (pencerenin en yüksek High'ı − en düşük Low'u) / karar haftası kapanışı / NORMAL_B (düzeltilmiş fiyat). [Dört haftalık kutunun yüksekliği, normal tek haftalık mumun kaç katı.]
- BÖLGE = K4_SAY >= 3 VE K4_MAX <= 1,50 VE KUTU4 <= 1,50.
- YAKIN (bilgi) = BÖLGE değil VE son 2 haftanın ikisinde de p <= 0,75 VE K4_MAX <= 1,50 (bölge oluşuyor olabilir; haftaya bakılır).
- TEK PENCERE UZUNLUĞU (4 hafta): uzunluk araması YAPILMAZ (birden çok uzunluk denemek yanlış alarmı şişirir).

KALİBRASYON (ana modelin hesabı; Yahoo günlükten pazartesi – cuma haftaları; tarama sonucu görülmeden). Kodda bilinen cevap sınaması olarak yer alır (K4_SAY aynı; K4_MAX ve KUTU4 ± 0,05); tutmazsa `bolge` koşmaz:

| Örnek | Hafta sonu | K4_SAY | K4_MED | K4_MAX | KUTU4 | BÖLGE |
|---|---|---|---|---|---|---|
| RKLB (Cemal'in dairesi) | 2026-03-13 | 3 | 0,66 | 0,98 | 1,08 | EVET |
| RKLB | 2026-03-20 | 3 | 0,67 | 0,97 | 1,15 | EVET |
| RKLB (silkeleme haftası) | 2026-03-27 | 2 | 0,82 | 1,28 | 1,59 | HAYIR |
| TEHOL (B02 haftalık) | 2024-11-22 | 3 | 0,62 | 1,11 | 1,08 | EVET |
| TEHOL | 2024-12-06 | 4 | 0,58 | 0,71 | 0,85 | EVET |
| TEHOL | 2024-12-13 | 4 | 0,53 | 0,72 | 0,82 | EVET |
| TEHOL (kırılım haftası) | 2024-12-20 | 3 | 0,64 | 2,58 | 2,88 | HAYIR |
| OZYSR (Cemal'in ret örneği) | 2026-12-04 | 2 | 0,68 | 1,48 | 1,41 | HAYIR |

(TEHOL 2024 verisi hazır sette yoksa yfinance ile indirilir; RKLB ve OZYSR hazır sette var.)

## 3. EVREN, ŞART, SÜZGEÇ
- Evren ve şart: v1 §3 ile aynı (BIST likidite alt %20 hariç, 'Uzak' listesi hariç, tasfiye fonu bayrağı sütun; ABD 20 gün medyan işlem değeri >= 5 M$, kapanış >= 2 $, fon hariç: v1'de kullanılan fon listesi + AGQ, USO, FXE, FXY).
- AŞIRI DAR: karar haftası boyu < %1,0 (v1 ile aynı).
- DEVRALMA ŞÜPHESİ (v1 H1 düzeltmesi; yeni yazım): J = son 250 işlem gününde |günlük getiri| >= %8 olan SON gün; J'den sonra en az 5 günlük getiri olmalı; ORAN_S = J'den sonraki günlük getirilerin standart sapması / J'den önceki 60 günlük getirinin standart sapması; ŞÜPHE = ORAN_S < 0,35.
  - BİLİNEN ÖRNEK SINAMASI (koşudan önce): BILL, SYNA, QGEN, VRNS, MG, SGRY, RXO, FULC'un en az 7'si ŞÜPHE; PGY, SSRM, KTB, LOGI, PRDO, RGEN, RKLB, LMB, DCTH'nin hiçbiri ŞÜPHE değil. Tutmazsa TEK izinli yedek: eşik 0,50 (aynı sınama). O da tutmazsa kural yazıldığı gibi (0,35) koşulur ve HATA başlığına SAPMA yazılır. Hangi eşiğin kullanıldığı raporda yazılır.
- Şüpheliler ve aşırı darlar ana listeden çıkar, ayrı tabloda gösterilir. BÖLGE şartını sağlayan her şüpheli için web'de (şirket duyurusu / SEC 8-K) devralma / birleşme aranır: TEYİT (kim, fiyat, tarih) ya da HABER YOK.

## 4. LİSTELER
- BÖLGE LİSTESİ: şartı geçen, süzgece takılmayan, BÖLGE = EVET hisseler; K4_MED'e göre küçükten büyüğe (eşitlikte KUTU4 küçük, sonra likidite yüksek). Her pazarda TAMAMI (30'dan fazlaysa ilk 30 raporda, hepsi csv'de).
- YAKIN LİSTESİ: sayı + her pazarda ilk 15 (son 2 haftanın ortalama p'sine göre).
- Her satırda: K4_SAY, K4_MED, K4_MAX, KUTU4, dört haftanın p değerleri, mutlak boy (%), kapanış, STOP ADAYI (pencerenin en düşük Low'u x 0,98; ham fiyat) ve uzaklığı, +%10 hedef, RAF işareti (kapanış > 50 haftalık ortalama VE ortalama 8 hafta öncekinden yüksek), 52 hafta zirveden uzaklık, 26 hafta aralığındaki yer, son 8 hafta getirisi, 4 haftalık net hareket; v1 §5 bağlam sütunları (dünkü puan / bayrak, sektör, sektör sepeti durumu, bilanço tepkisi, BIST geri alım sayısı, tasfiye payı).
- GEÇMİŞ SIKLIK (bilgi; getiri yok): son 26 karar haftasının her birinde, aynı şart ve süzgeçle, kaç hisse BÖLGE = EVET idi (pazar bazında; ortanca, en az, en çok ve bu haftanın yeri).

## 5. GRAFİK LEVHALARI (ana modelin göz kapısı için; scratchpad `oneri/kucuk/levha/`)
- BÖLGE listesindeki her hisse (her pazarda en çok 24; fazlası sırayla kesilir, sayısı yazılır) + her pazarda YAKIN'dan ilk 6: bir yıllık HAFTALIK mum grafiği, doğrusal fiyat ekseni (Cemal'in telefonda gördüğü gibi), 20 haftalık Bollinger bandı, 50 haftalık ortalama, altta hacim; pencerenin 4 haftası gölgeli; başlıkta sembol, K4_SAY, K4_MED, KUTU4. Altışarlı levhalar (2 sütun x 3 satır), PNG, dosya adında pazar ve sıra.

## 6. İLERİ TEST KAYDI (ana model IK_ILERI'ye yazar)
- Kayıt: her pazarda BÖLGE listesinin tamamı; taban = şartı geçen bütün hisseler (v1 ile aynı). Giriş 7 Aralık 2026 açılışı; stop = STOP ADAYI (kapanış altı); hedef +%10; ufuk 40 işlem günü. csv'de `bolge`, `yakin`, `bolge_sira`, `stop_aday_b` sütunları.

## 7. ÇIKTI
- Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py dosyasına `bolge` komutu EKLENİR (yeni dosya açılmaz; `test` ve `kos` davranışı ve v1 çıktıları değişmez; yeni eşikler aynı eşik sözlüğüne ayrı anahtarlarla; `test` komutuna §2 kalibrasyon ve §3 bilinen örnek sınamaları eklenir; `bolge` test geçmeden koşmaz).
- Rapor: arastirma_cikti/oneri/KUCUK_MUM_BOLGE_2026-12-05.md: başta 'ölçülmüş sinyal değil; aday listesi; küçük mum yön söylemez' · ÖZET (taranan, şartı geçen, süzgece takılan, BÖLGE ve YAKIN sayıları; K4_MED dağılımı) · KALİBRASYON SONUCU · BÖLGE LİSTESİ BIST · BÖLGE LİSTESİ ABD · YAKIN · SÜZGECE TAKILANLAR (teyit sütunuyla) · GEÇMİŞ SIKLIK · VERİ NOTU · KONTROL LİSTESİ · HATA.
- csv: arastirma_cikti/oneri/kucuk_mum_bolge_2026-12-05.csv (bütün taranan hisseler).
- Öz denetim: BÖLGE listesindeki her hisse için (pazar başına en çok 10) dört haftalık mum Yahoo'nun haftalık (interval 1wk; hafta pazartesi başlamalı, başlangıç tarihi pazartesi verilir) verisiyle karşılaştırılır; K4 ölçüleri bağımsız kısa kodla yeniden hesaplanır; günlük barlara bakılır (kilitli gün, bölünme, devralma, işlem durdurma).
- Bitince scratchpad `oneri/kucuk/BITTI_BOLGE.md` (sayılar; kalibrasyon ve süzgeç sınaması sonucu; her pazarda BÖLGE listesinin tamamı ana sütunlarla; YAKIN ilk 10; levha dosyalarının yolları; HATA / SAPMA).
