# KOŞMUŞ HİSSELERİN SONRASI — ön kayıt (1 Ocak 2027; sonuç görülmeden yazıldı)

Cemal, 1 Ocak 2027: "fiyat koşmuştu deyip de uzak durduğumuz hisseler aslında çok daha katlanarak büyüyenler de oluyor; onları nasıl ayıklayacağız" ve "evet yap, koşmuş hisselerin sonrasını ölç; koşmayı bırakan, ters dönenlerin sebeplerini biz darboğaza bağladık; bunu da eski verilerden bulursun: darboğazı neydi, darboğazı destekleyen yatırım / kredi var mı".

İki bölüm: A = sayım (kod; bu ön kayıt); B = konu dalgalarının olay okuması (web; betimleme, karar değil; ayrı iş tanımı).

## A. Sayım
- EVREN: ABD (islenmis-veri dalı V_ABD.pkl; yükleme arastirma_cikti/iz_ara/iz_ara4_oynak.py'deki gibi); karar günü = her ayın son işlem günü, 2014-01 .. 2025-08 (12 aylık pencere 31.08.2026 veri sonunu aşan karar günü ölçülmez). Uygun hisse: son 60 günün ortanca işlem değeri >= 1 M$; karar gününde fiyatı var; evren dışı liste (fonlar) uygulanır.
- OLAY (KOŞMUŞ): karar gününde son 126 işlem günü kapanıştan kapanışa getirisi >= +%50. Tekilleştirme: aynı hissede bir olaydan sonraki 126 işlem günü içinde yeni olay sayılmaz (ilk olay kalır).
- GİRİŞ: karar gününden sonraki ilk işlem günü açılışı. SONRASI (252 işlem günü): (i) herhangi bir kapanış >= 2 x giriş (İKİYE KATLADI); (ii) herhangi bir kapanış <= 0,5 x giriş (YARIYA İNDİ); (iii) 252. gün kapanışı / giriş - 1; (iv) 252. günde yarıda mı / iki katta mı.
- EŞ: aynı karar günü, aynı 250 günlük oynaklık beşte biri x likidite üçlüsündeki, KOŞMAMIŞ (126 gün getirisi < +%50) uygun hisseler; aynı ölçüler.
- İŞARETLER (karar gününde bilinen; SEC bildirim tarihi <= karar günü; seçim kuralı 'en erken bilinen'; kesme testi zorunlu):
  - S1 satış hızlanıyor: son açıklanan çeyrek geliri yıllık >= +%20 VE bu oran bir önceki çeyreğinkinden büyük.
  - S2 kârlı: son çeyrek faaliyet kârı > 0.
  - S3 seyrelme yok: pay sayısı 12 ayda <= +%5.
  - S4 nakit üretiyor: son dört çeyrek işletme nakdi toplamı > 0.
  - S5 dalga: aynı karar gününde aynı SIC 2 haneli sektörden en az 3 başka hisse de KOŞMUŞ.
  - SAYIYLA KOŞAN = S1 ve S2 ve S3. UMUTLA KOŞAN = S2 değil VE pay sayısı 12 ayda > +%20. Temel verisi olmayan olay 'veri yok' grubudur (ayrı sayılır; hiçbir gruba konmaz).
- BİRİNCİL SINAMALAR (3; çoklu sınama Bonferroni 3):
  - B1: KOŞMUŞ - EŞ: ikiye katlama payı farkı ve yarıya inme payı farkı (ayrı ayrı).
  - B2: KOŞMUŞ içinde SAYIYLA KOŞAN - öteki koşmuşlar (veri yok hariç): iki fark ayrı.
  - B3: KOŞMUŞ içinde UMUTLA KOŞAN - öteki koşmuşlar: iki fark ayrı.
- KARAR (2 Aralık 2026 kuralı; yeni kural değil): fark için ay kümeli bootstrap %95 aralığı (2.000 tekrar); dönem hücreleri 2014-19 / 2020-22 / 2023-25 ayrı yazılır; etiket AYIRIYOR = birleşik aralık sıfırı dışlıyor VE n >= 30 olan hiçbir dönemde anlamlı ters değil; değilse AYIRMIYOR (aralık +-5 puanın içindeyse) ya da ÖLÇÜLEMEDİ. Ulaşılabilecek en yüksek etiket ADAY'dır (açık veri; yalnız yaşayan hisseler).
- ZORUNLU EK SATIRLAR: şirket başına tek satır kolu; en güçlü iki takvim yılı hariç; en çok katkı veren 20 şirket hariç; 12 aylık momentum yerine oynaklık beşte biri içinde; işaret plasebosu: aynı S işaretleri KOŞMAMIŞ hisselerde ne ayırıyor (işaretin koşmuşa özgü payı = koşmuş içi fark - koşmamış içi fark, aralığıyla); her grubun ortancası ve en kötü %5'i; S1 .. S5 tek tek (bilgi).
- BİLGİ TABLOSU (karar değil): koşu büyüklüğü bantları (+%50-100 / +%100-200 / +%200 üstü); koşmuş hissenin sonraki 12 ayda eski zirvesini aşma payı; TERS DÖNENLER (yarıya inenler) içinde olaydan sonraki 12 ayda pay sayısı > %20 artanların payı (finansmanla biten koşu).
- SINIRLAR (rapora yazılır): yalnız ABD; yalnız bugün yaşayan hisseler (batan yok: yarıya inme eksik ölçülür, özellikle UMUTLA grubunda); düzeltilmiş fiyatla yalnız oran; SEC yapısal verisi olmayan şirketler dışarıda.

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş: aynı gün, aynı oynaklık x likidite hücresi, koşmamış; işaret plasebosu koşmamışlarda |
| K2 | geleceğe bakma | EVET | işaretler bildirim tarihi <= karar günü; kesme testi (veri karar gününde kesilince işaretler aynı) zorunlu |
| K3 | geçerli bar | EVET | işlem değeri süzgeci; karar gününde fiyat şartı |
| K4 | tekilleştirme | EVET | 126 gün; şirket başına tek satır kolu |
| K5 | giriş fiyatı | EVET | karar gününden sonraki ilk açılış |
| K6 | veri birimi | EVET | pay sayısı ve gelir birimleri iz_ara4 yükleyicisindeki denetimle; ters bölünme düzeltmeli seride oran |
| K7 | hayatta kalma | EVET | yalnız yaşayan evren; sınır her sonuçta yazılır; batan kol yok (Tiingo kotası) |
| K8 | örneklem ve dönem | EVET | üç dönem hücresi; n her hücrede yazılır; n < 30 hücre karar dışı |
| K9 | ön kayıt | EVET | bu dosya, koşudan önce commit |
| K10 | ayrıştırma | EVET | SEC kavram seçimi 'en erken bilinen'; çeyrek türetme kuralı koddan raporlanır |
| K11 | yeniden üretim | EVET | satır dosyası (olay başına bir satır) yazılır; ana model en az iki hücreyi yeniden hesaplar |
| K12 | ifade | EVET | ikiye katlama ve yarıya inme ayrı; 'aday' üstü etiket yok; öneri dili yok |
| K13 | süreç | EVET | kod alt modelde; defter dosyaları yalnız ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | ölçüm; öneri / alım yok |

## B. Konu dalgalarının olay okuması (betimleme)
Geçmişte koşup ters dönen ve koşup devam eden konu dalgalarında: koşuyu durduran neydi; bir darboğaz mıydı, hangisi; darboğazı açmaya dönük yatırım / kredi / devlet desteği var mıydı ve geldi mi. Sonuç tablo olarak yazılır; tek tek örnek okumasıdır, kural değildir; A bölümünün kararını değiştirmez.
