# İZ ARAMA DEVRİ 2 — EK 1: T7 VERİ KAYNAĞI DÜZELTMESİ (ön kayıt; T7 ölçümünden ÖNCE commit edilir)

Ana ön kayıt: IZ_ARA2_IS_TANIMI_2026-12-08.md (0abdd56). Bu ek yalnız T7'nin (net nakit > piyasa değeri) bildirim değerlerini nereden aldığını değiştirir; olay tanımı, eşikler (NAKİT >= 5 M$, NN > 0, NN / PD >= 1,0, SIC 6000 - 6799 hariç, DV20 >= 200 bin $, şirket başına 250 barda bir olay), ufuk (250 birincil, 60 bilgi), plasebolar (PL1, PL2), doz, karar tavanı (en fazla EMARE) ve karar kuralı AYNEN kalır. T7 olay tablosu henüz kurulmadı; hiçbir T7 getirisi okunmadı.

## Neyi neden yanlış bulduk (adı konmuş kusur; gerekçe 'sonuç tutmadı' değil)

T0 veri raporu HATA 3: SEC frames API her (şirket, takvim dönemi) için değeri SON bildiren dosyanın accn'sini verir. Bilanço kalemi bir sonraki 10-Q / 10-K'da karşılaştırmalı sütun olarak yeniden bildirildiği için accn çoğu zaman SONRAKİ dosyadır. Ön kayıttaki 'accn 10-Q / 10-K VE kabul - end <= 120 gün' süzgeci bu yüzden ilk bildirimlerin çoğunu sistematik atıyor (CashAndCashEquivalentsAtCarryingValue: 317.625 satırdan 52.409 kalıyor; Liabilities 293.828 -> 85.649). Kalan satırlar rastgele değil (hangi şirketin değerinin sonradan karşılaştırmalı yeniden bildirilmediğine bağlı), yani olay kümesi hem küçülür hem yanlı seçilir. Bu bir VERİ / YÖNTEM HATASIDIR (CLAUDE.md 2 Aralık 'düzeltmeye sayı sınırı yok').

## Düzeltme (tek değişiklik)

Kaynak: `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` (panel CIK'leri; T0 EK indirmesi, `$SCR/iz_ara/veri2/companyfacts/`). Her olgu satırı val, end, accn, form, filed taşır.
- Her (cik, kavram, end) için değer, o olguyu bildiren dosyalar arasından form 10-Q ya da 10-K (/A hariç) ve filed - end <= 120 takvim günü olan EN ERKEN dosyadan (en küçük kabul zamanı; eşitlikte en küçük accn) alınır. O dosyanın KARAR GÜNÜ sec_tum'daki kabul zamanından (accn eşleşmesi; NY 16:00 kuralı) alınır; accn sec_tum'da yoksa filed tarihinden sonraki ilk işlem günü kullanılır (sayısı yazılır).
- Bir bildirim (accn) = o dosyanın İLK kez bildirdiği bilanço günü (end) için değerler: NAKİT, KVY, BORÇ kuralları ve yedek sırası ana ön kayıttaki gibi; değerlerin hepsi AYNI accn'den gelmelidir (karışık accn'li satır atılır, sayısı yazılır).
- PAY = aynı accn'nin dei EntityCommonStockSharesOutstanding olgusu; yoksa aynı CIK'in end - 30 gün .. karar günü arasında filed olan en son dei olgusu; yoksa bildirim atılır.
- frames.parquet yalnız iki iş için kalır: (1) sağlama (companyfacts'ten seçilen değer, aynı dönem frames değeriyle en az 20 rastgele satırda karşılaştırılır; eşit olmayanlar düzeltme / yeniden bildirim diye sayılır); (2) 'panelde fiyatı olmayan CIK' sayımı: frames'te (bütün filer'lar) NAKİT >= 5 M$ ve NN > 0 şartını sağlayan, panel dışındaki CIK sayısı ve payı (SIC panel dışında bilinmediği için SIC süzgeci olmadan; bu yazılır).

Kesme testi bu ek için zorunludur: bir olay gününden sonra gelen bildirimler (sonraki 10-Q, düzeltme) silinince o olayın NN, PD, t değerleri değişmemelidir.
