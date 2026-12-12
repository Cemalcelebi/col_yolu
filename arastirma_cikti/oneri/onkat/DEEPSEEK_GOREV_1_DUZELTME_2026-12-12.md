# DeepSeek görevi 1: düzeltme turu (kod incelemesinden sonra)

Yazan: Claude, 12 Aralık 2026. `deepseek_kapi.py` okundu. Sağlam olanlar: çeyrek ve 12 ay hesabı, hız sınırı, önbellek, sembole özel ayar yok, kimlik koda yazılmamış. Aşağıdaki yedi düzeltme gerekli. Hepsi GENEL kuraldır; ilk görevdeki yasaklar (uydurma yok, sembole özel ayar yok, yorum / öneri yok) aynen sürer.

## D1. BORÇ (en önemli)
Bugünkü kural iki yönde hata veriyor:
- İKİ KEZ SAYIM: toplam etiketi (`DebtLongtermAndShorttermCombinedAmount`, `LongTermDebt`) alındıktan sonra alt kalemler (`ShortTermBorrowings`, `Convertible...`, `LineOfCredit`, `SecuredLongTermDebt`, `LongTermNotesPayable` ...) yalnız değeri birebir aynıysa ayıklanıyor; farklıysa toplamın ÜSTÜNE ekleniyor. Toplam bu kalemleri çoğu zaman zaten içerir.
- HİÇ SAYMAMA: listede olmayan yaygın etiketler var; şirket yalnız onları kullanıyorsa borç 0 yazılıyor ("0 varsayıldı").
Yapılacak:
1. Etiket listesine ekle: `LongTermDebtAndCapitalLeaseObligations`, `LongTermDebtAndCapitalLeaseObligationsCurrent`, `LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities`, `DebtAndCapitalLeaseObligations`, `SeniorNotes`, `NotesPayable`, `LoansPayable`, `LongTermLoansPayable`, `ConvertibleNotesPayableCurrent`, `ConvertibleLongTermNotesPayable`, `SecuredDebt`, `UnsecuredDebt`, `OtherLongTermDebt`. Her etiketin "toplam mı, cari kısım mı, uzun vadeli kısım mı" olduğunu taksonomi tanımından kontrol et; emin olmadığını RAPOR'a yaz.
2. İki ayrı sütun üret:
   - `borc_dar`: yalnız EN KAPSAMLI tek toplam etiketi (varsa). Yoksa cari kısım + uzun vadeli kısım. Alt kalem eklenmez.
   - `borc_genis`: `borc_dar` + toplamın içinde olmayabilecek alt kalemler (bugünkü toplama mantığın).
   - `borc_tam` = `borc_dar`. İkisi %5'ten fazla farklıysa `borc_suphe` = 1.
3. Hiç borç etiketi bulunamazsa 0 YAZMA: `borc_tam` boş, `borc_suphe` = 1. Yalnız şu durumda 0 yaz: son 12 ayın faiz gideri etiketleri (`InterestExpense`, `InterestExpenseDebt`, `InterestPaidNet`) de yok ya da 0.
4. Sağlama: `borc_genis` > `Liabilities` (toplam yükümlülük) ise `borc_suphe` = 1.
5. `net_borc` ve `net_borc_kira` `borc_tam`'dan hesaplanır; `borc_tam` boşsa onlar da boş.

## D2. PAY SAYISI VE BÖLÜNME
`pay_gecen_yil` bölünmeye göre düzeltilmiyor: 1'e 2 bölünmeden sonra `pay_artis` +%100, ters bölünmeden sonra -%90 görünür. İki ölçüm tarihi arasına düşen Yahoo bölünmelerinin oranıyla `pay_gecen_yil`'i düzelt. `piyasa_degeri` için de: `pay_simdi`'nin tarihi ile `kapanis_tarihi` arasında bölünme varsa pay sayısını oranla düzelt. Düzeltme yapılan satırda `notlar`'a yaz. (`pay_artis` yüzde biriminde kalsın: 2,5 = %2,5.)

## D3. ETİKET DOSYASI EKSİK
`deepseek_etiketler.csv`'de bilanço kalemleri yok (nakit, kısa vadeli yatırım, HER borç etiketi, kira yükümlülükleri) ve ADIM 2 şirketleri hiç yok. Bilanço kalemlerini de yaz (başlangıç boş, bitiş = dönem sonu). ADIM 2 için ayrı dosya: `deepseek_etiketler_adim2.csv.gz`.

## D4. ADIM 2'DE SESSİZ ELEME
Hata veren ya da pay sayısı bulunamayan şirket iz bırakmadan atılıyor (`return None`). Elenen HER şirket için `deepseek_adim2_elenen.csv`'ye satır yaz: `sembol, cik, neden` (piyasa değeri aralık dışı / pay sayısı yok / fiyat yok / SEC hatası + kod / SPAC / son bildirim eski). RAPOR'a neden başına sayıları yaz.

## D5. KİMLİK YALNIZ SEC'E
`fetch()` `SEC_UA` değerini Yahoo isteklerine de koyuyor. `SEC_UA` yalnız `sec.gov` adreslerine gitsin; Yahoo'ya genel bir istemci adı kullan. Bunu RAPOR'un HATA bölümüne yaz.

## D6. 20-F / 6-K VEREN YABANCI ŞİRKETLER
SEC XBRL'de çeyrek verisi yoksa çeyrek ve 12 ay alanlarını BOŞ bırak, `eksik_neden`'e "20-F: çeyrek XBRL yok" yaz. Başka kaynaktan doldurma.

## D7. RAPOR'A EKLE
- İlk koşuda `SEC_UA` tanımlı değilken indirilen dosyalar (yaklaşık 189) hangi kimlikle indirildi? Uydurma ad / e-posta kullanıldıysa HATA bölümüne yaz ve o dosyaları yeniden indir.
- "DÜZELTME TURU" başlığı: her D için ne değişti; ADIM 1'de `borc_tam`'ı değişen semboller (eski / yeni değer); `borc_suphe` = 1 satır sayısı (ADIM 1 ve ADIM 2 ayrı); AÇIK TESTLER yeniden (tuttu / tutmadı + sayı).

## Sonra
`adim1` ve `adim2`'yi yeniden koş. Teslim: aynı dosyalar + `deepseek_etiketler_adim2.csv.gz` + `deepseek_adim2_elenen.csv`.
