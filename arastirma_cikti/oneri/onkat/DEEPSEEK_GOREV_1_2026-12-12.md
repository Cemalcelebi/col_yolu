# DeepSeek görevi 1: ABD şirketleri için doğru temel veri tablosu (SEC'ten)

Yazan: Claude (ana model), 12 Aralık 2026. Denetim: Claude, Çarşamba 16 Aralık akşamı.

## Cemal için (DeepSeek'e vermeden önce, 4 madde)
1. Bu dosyanın TAMAMINI DeepSeek ajanına ver. DeepSeek'in Python çalıştırma ve internet yetkisi açık olmalı.
2. SEC, isteklerde iletişim bilgisi ister. DeepSeek'in ortamına `SEC_UA` adlı değişken olarak kendin gir: `Ad Soyad e-posta`. Bu bilgi koda, dosyaya, sohbete yazılmaz.
3. Önce yalnız ADIM 0'ı yaptır ve cevabını oku. "Kod çalıştıramıyorum" ya da "SEC'e ulaşamıyorum" derse DUR; devam ettirme (kodsuz yazılan tablo uydurma olur).
4. Teslim dosyalarını Drive'da `MyDrive/COLAB_VERILER/OUTPUT/DEEPSEEK/` klasörüne koy (ya da bu sohbete yükle). Claude Çarşamba akşamı denetler.

---

## DeepSeek için

### Sen kimsin, ne istiyoruz
Bir hisse araştırma projesinin VERİ İŞÇİSİSİN. İstenen tek şey: SEC'in resmî dosyalarından doğru sayıyı çıkaran, yeniden çalıştırılabilen bir Python kodu ve onun ürettiği tablolar.
İSTENMEYEN: hisse yorumu, öneri, "al / sat", tahmin, "10 kat olur", puan, sıralama, eşik denemesi.

Neden bu iş: önceki mekanik süzgecimizde üç kusur bulundu: (1) net borca kira, dönüştürülebilir tahvil ve bazı krediler girmedi; (2) tek seferlik vergi geliri net kârı şişirdi; (3) 4 Aralık'tan sonra açıklanan bilançolar görülmedi. Senin tablon bu üç alanı doğru kuracak.

### Kesin kurallar
1. UYDURMA YOK. Her sayı senin kodunun indirdiği SEC / Yahoo dosyasından gelir. Bulamadığın değer BOŞ kalır ve `eksik_neden` sütununa nedeni yazılır. Hatırladığın, tahmin ettiğin, "yaklaşık" sayı yazma.
2. Kaynak = gerçekten açtığın adres + SEC belge numarası (accession). Arama motoru özeti, haber sitesi, ezber kaynak DEĞİLDİR.
3. Kod çalıştıramıyorsan ya da SEC'e ulaşamıyorsan ADIM 0'da bunu yaz ve DUR.
4. SEC iletişim bilgisini yalnız `SEC_UA` ortam değişkeninden oku; koda, çıktıya, rapora yazma. Değişken yoksa dur ve söyle.
5. `data.sec.gov`'a saniyede en çok 8 istek. 403 / 429 gelirse yavaşla; yine olmazsa o sembolü boş bırak. Engeli dolanma (başka kimlik, vekil, TLS doğrulamasını kapatma YOK).
6. Ücretli veri, anahtar isteyen servis, giriş gerektiren site KULLANMA.
7. Aşağıdaki açık test değerlerine göre koda sembole özel ayar (`if sembol == ...`) koymak YASAK. Test tutmazsa tanımı düzelt; yine tutmuyorsa "tutmadı" yaz. Tutmayan test saklanmaz.
8. Bir proje deposuna erişimin varsa: hiçbir dosyayı değiştirme, commit / push yapma.

### Veri kaynakları (yalnız bunlar)
- Sembol -> CIK ve borsa: `https://www.sec.gov/files/company_tickers_exchange.json` (403 verirse `https://www.sec.gov/files/company_tickers.json`).
- Finansal tablolar (XBRL): `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` (CIK 10 haneye sıfırla doldurulur).
- Bildirim listesi: `https://data.sec.gov/submissions/CIK##########.json` (form türü, bildirim tarihi, 8-K madde numaraları).
- Fiyat ve bölünme geçmişi: Yahoo (`yfinance` kütüphanesi).

### ADIM 0: yetenek ve sağlama (5 dakika; sonucu hemen ver, sonra devam et)
a) Python çalışıyor mu; `data.sec.gov` ve Yahoo'ya ulaşabiliyor musun? (evet / hayır + hata metni)
b) GCT, TEN, EVER için SEC'ten: son 10-Q / 10-K'nin dönem sonu, bildirim tarihi, accession; o çeyreğin satışı ve esas faaliyet kârı (`OperatingIncomeLoss`), dolar cinsinden tam sayı. (Bu sayıları bizdeki tabloyla karşılaştıracağız.)
c) Bulamadığın varsa nedenini yaz.

### ADIM 1: 63 sembolde tablo
Semboller (63):
AIN, ANIP, ATEN, ATRO, CLMB, CRON, CSTM, CVI, DAVE, DCTH, DGII, DMLP, EVC, EVER, EZPW, FET, FLYW, FRD, FSTR, GCT, GNK, GRND, IMAX, INTT, JAKK, KALU, KLIC, KN, LEGH, LMB, LPG, NESR, NMAX, NMM, NPK, OOMA, PANL, PAYS, PLOW, PLX, PNTG, PPIH, PRG, QNST, REPX, RLGT, RVLV, SBC, SD, SND, TEN, TMDX, TRC, VECO, WINA, AUPH, LOVE, DBI, CAL, IMXI, WU, SHOE, SPB

Her sembol için tek satır. Bütün para değerleri ABD doları, tam sayı. Değerler son 10-Q / 10-K'den (son dönem sonu).

ÇEYREK VE 12 AY KURALI (en sık hata burada): 10-Q'daki gelir tablosu değerleri çoğu zaman yıl başından birikimlidir (6 ay, 9 ay). Çeyrek değeri = süresi 80 - 100 gün olan kayıt; yoksa birikimli farktan türet (ör. 3. çeyrek = 9 ay - 6 ay; 4. çeyrek = yıllık - 9 ay). 12 AY (ttm) = son yıllık değer + bu yılın birikimlisi - geçen yılın aynı birikimlisi. Kontrol olarak son dört çeyreğin toplamını da hesapla; ikisi %2'den fazla farklıysa `notlar`'a yaz.

Sütunlar:
- Kimlik: `sembol, cik, sic, borsa, son_form, son_bildirim_tarihi, donem_sonu, accession`
- Satış ve kâr: `gelir_q, gelir_q_gecen_yil` (bir yıl önceki aynı çeyrek), `gelir_ttm, faal_q, faal_ttm, vergi_oncesi_ttm, vergi_ttm, net_ttm, ocf_ttm, capex_ttm`
  (satış: `Revenues` ya da `RevenueFromContractWithCustomerExcludingAssessedTax`; faaliyet kârı: `OperatingIncomeLoss`; vergi öncesi: `IncomeLossFromContinuingOperationsBeforeIncomeTaxes...` ailesi; vergi: `IncomeTaxExpenseBenefit`; net: `NetIncomeLoss`; işletme nakit akışı: `NetCashProvidedByUsedInOperatingActivities`; yatırım harcaması: `PaymentsToAcquirePropertyPlantAndEquipment`)
- Borç (bilanço, dönem sonu): `nakit, kv_yatirim, borc_tam, donusturulebilir, finans_kira, faaliyet_kira, net_borc, net_borc_kira, borc_kurali`
  - `borc_tam` = bütün faizli borç: kısa ve uzun vadeli krediler, tahviller, DÖNÜŞTÜRÜLEBİLİR TAHVİLLER, kredi hattı bakiyesi. Faaliyet kirası HARİÇ.
  - AYNI BORCU İKİ KEZ SAYMA: bir toplam etiketi (ör. `LongTermDebt`) alt kalemleri (cari kısım, dönüştürülebilir) zaten içerebilir. Hangi etiketleri toplayıp hangilerini "içinde" saydığını `borc_kurali` sütununa kısaca yaz.
  - `net_borc = borc_tam + finans_kira - nakit - kv_yatirim`; `net_borc_kira = net_borc + faaliyet_kira`.
- Pay: `pay_simdi` (`dei:EntityCommonStockSharesOutstanding`, en son), `pay_gecen_yil` (bir yıl önceki aynı ölçü), `pay_artis`
- İşaretler (son ~2 yıl ve son ~1 yıl, takvim günüyle):
  - `ters_bolunme_730g`: Yahoo bölünme geçmişinde son 730 günde oranı 1'den küçük bölünme var mı (1 / 0) + tarih ve oran.
  - `gec_bildirim_365g`: submissions'ta son 365 günde NT 10-K ya da NT 10-Q var mı (1 / 0) + tarih.
  - `pay_satisi_302_365g`: son 365 günde 8-K madde 3.02 var mı (1 / 0) + sayı.
  - `denetci_degisimi_365g`: son 365 günde 8-K madde 4.01 var mı (1 / 0).
  - `kapanis, kapanis_tarihi, piyasa_degeri` (= pay_simdi x kapanis).
- Bayraklar:
  - `tek_seferlik_vergi`: `vergi_ttm < 0` ya da `net_ttm > vergi_oncesi_ttm` ise 1. `vergi_geliri` = `-vergi_ttm` (eksiyse). `net_normal` = `vergi_oncesi_ttm x 0,79`.
  - `yeni_bilanco`: `son_bildirim_tarihi` 2026-12-04'ten SONRA ise 1.
- `kaynak` (kullandığın companyfacts ve submissions adresleri), `eksik_neden`, `notlar`.

AÇIK TESTLER (kodunu bunlarla dene; sembole özel ayar yasak, kural 7):
- IMAX: `net_borc` ARTI ve +20 ile +60 milyon $ arasında (dönüştürülebilir tahvil, yaklaşık 244 milyon $, `borc_tam` içinde olmalı).
- TEN: `net_borc` ARTI ve 1.400 ile 1.900 milyon $ arasında.
- EVER: `tek_seferlik_vergi` = 1 (12 ay net kârın yaklaşık 38 milyon $'ı vergi geliri).
- LOVE: `yeni_bilanco` = 1 (Aralık 2026 başında yeni 10-Q).
Başka sembollerde de gizli testler var; Claude denetimde bakacak.

### ADIM 2: bütün ABD evreni (yalnız ADIM 1 bitti ve açık testler tuttuysa)
- Evren: `company_tickers_exchange.json`'da borsası NYSE ya da Nasdaq olan, son 15 ayda 10-Q ya da 10-K vermiş, `piyasa_degeri` 50 milyon $ ile 5 milyar $ arasında olan BÜTÜN şirketler: KÂRDA OLANLAR VE ZARARDA OLANLAR BİRLİKTE (eleme yok).
- Dışarıda bırak: SIC 6770 (boş çek / SPAC). 20-F / 40-F veren yabancı şirketleri dışarıda bırakma; `son_form` sütununda görünsün.
- Sütunlar ADIM 1 ile aynı, bir ek: `nakit_pisti_ay` = (nakit + kv_yatirim) / ((-(ocf_ttm - capex_ttm)) / 12), yalnız serbest nakit akışı eksiyse; artıysa boş.
- Beklenen satır sayısı kabaca 1.500 - 3.000. Çok farklıysa nedenini yaz.

### Teslim (hepsi tek klasörde)
1. `deepseek_kapi.py`: tek dosya; komutlar `adim0`, `adim1`, `adim2`; `SEC_UA` ortamdan; ham SEC dosyalarını bir önbellek klasörüne yazar, ikinci çalıştırmada yeniden indirmez.
2. `deepseek_adim1.csv` (63 satır), `deepseek_adim2_evren.csv`.
3. `deepseek_etiketler.csv`: uzun biçim ham kayıt: `sembol, etiket, deger, baslangic, bitis, form, accession, bildirim_tarihi`. Kullandığın her XBRL değeri burada olmalı (denetim bununla yapılır).
4. `RAPOR.md`, şu başlıklarla:
   - YETENEK (ADIM 0 a)
   - SAĞLAMA (ADIM 0 b sayıları)
   - AÇIK TESTLER (her biri: tuttu / tutmadı + senin sayın)
   - TANIMLAR (`borc_kurali` ve 12 ay kuralını kendi cümlenle, birer cümle)
   - EKSİK (boş kalan sembol ve alanlar + neden)
   - HATA (bulduğun her hata, kendi hataların dahil; düzelttiklerin de)
   - Rapora yorum, öneri, "en iyi hisseler" listesi YAZMA.
