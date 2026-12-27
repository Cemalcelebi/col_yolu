# PARA TAKİBİ: para güvenliden riskliye dönünce piyasa ne yapıyor - ÖN KAYIT (27 Aralık 2026; ölçümden ÖNCE)
Cemal (27 Aralık 2026): "piyasa birlikte hareket ediyor; para nereye giriyor; bu paranın takibini yapmak aslında iz bulmaktır" ve "Başlat". Dayanak: DIP_SEPETI_RAPOR.md (kazanç piyasa dibi dönemlerinden; 8 dönemin 2'si yanılttı). Tanımlar ve eşikler ana modelin yazımıdır, sonuç görülmeden; Cemal'in sözü değil. Kapalı 'VIX / DXY' konusu BIST çölü içindi; bu soru (ABD piyasa yönü, para akışı) ilk kez ölçülüyor (29 Kasım: aynı anda tek konu).
KARAR UFKU: 15 hafta (haftalık çalışma). ÜCRETLİ KAYNAK YOK.

## Veri
- Yahoo, haftalık (Cuma kapanışı; düzeltilmiş kapanışla getiri): SPY, IWM, HYG, LQD, IEF, TLT, SHY, XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU, XLB, ^VIX. Ortak dönem HYG'nin başından (2007) veri sonuna. İndirilen her serinin ilk / son tarihi ve satır sayısı rapora.
- FINRA kredili alım (margin) istatistiği (aylık; yayın gecikmesi 2 ay varsayılır): yalnız bilgi.
- Hisse evreni: V_ABD (2016+), dip sepeti olayları (arastirma_cikti/goz_ogren/dip_sepeti_olay.csv.gz).

## Ölçüler (her hafta, yalnız o haftaya kadarki veri)
Üç oran: K = HYG / IEF (riskli kredi / devlet tahvili); Z = IWM / SPY (küçük / büyük şirket); T = SPY / IEF (hisse / tahvil).
Bir oranda DÖNÜŞ = oranın son 8 hafta içinde 26 haftalık en düşük kapanışını görmüş olması VE oranın bugünkü değeri 4 hafta öncekinden yüksek olması.
PARA = dönüşteki oran sayısı (0 - 3). PARA DÖNDÜ = PARA >= 2.
DÜŞMÜŞ PİYASA haftası = IWM, son 8 haftanın herhangi birinde 52 haftalık en yüksek kapanışının en az %15 altında kapanmış.

## Birincil (tek)
DÜŞMÜŞ PİYASA haftalarında, IWM'in sonraki 15 haftalık getirisi (sonraki haftanın açılışı -> 15. hafta kapanışı): PARA DÖNDÜ haftaları eksi öteki haftalar (ortalama fark). Belirsizlik: kaydırma plasebosu (PARA serisi takvimde dairesel kaydırılır; en az 26 hafta; 1.000 kaydırma) ile tek yanlı p; ayrıca 26 haftalık blok bootstrap %90 aralık. TUTTU (ADAY): fark > 0, kaydırma p < 0,05 ve blok aralığının alt ucu > 0, VE dönemin iki yarısında (ilk yarı / ikinci yarı; takvimin ortasından) fark aynı yönde. Aynısı SPY ile ve V_ABD evren ortancasıyla (2016+) bilgi satırı.
BAĞIMSIZ DÖNEM ŞARTI: düşmüş piyasa dönemi = art arda düşmüş haftalar (aradaki boşluk <= 8 hafta ise aynı dönem). Hem DÖNDÜ hem öteki hafta içeren dönem sayısı < 6 ise etiket ÖLÇÜLEMEDİ (dönem sayısı sonuçtan ÖNCE sayılır ve yazılır). TUTMADI: şart sağlanıyor, güç yeterli (aşağıdaki kalibrasyonda +5 puan %80 yakalanıyor) ve fark tutmuyor; güç yetersizse ÖLÇÜLEMEDİ.

## Kalibrasyon ve plasebo (gerçek sonuçtan önce)
- Gömülü etki: DÖNDÜ haftalarından sonraki 15 haftalık getiriye +5 puan (ve +10) eklenince birincil kuralın yakalama oranı; etki yokken (kaydırılmış seriler) yanlış alarm oranı.
- Aynı tanım rastgele iki oranla (ör. XLP / XLU, LQD / IEF) çalıştırılır: 'her oran dönüşü aynı şeyi veriyor mu' (bilgi).

## Kullanılabilirlik (ADAY olsa bile ayrı satır)
Kural: PARA DÖNDÜ olduğu haftadan itibaren 15 hafta IWM tut (sinyal yinelenirse süre uzar), öteki zaman nakit (getiri 0). Karşı: IWM'i hep tutmak. İki yarıda ayrı: son para, en derin düşüş, piyasada kalınan hafta payı. KULLANILABİLİR = iki yarıda da son para hep tutmanın en az 0,8 katı VE en derin düşüş en az 10 puan sığ; ya da iki yarıda da son para hep tutmadan büyük. Aynı sayıda haftayı rastgele seçen 500 kuralın dağılımı yanında.

## Yan tablolar (bilgi; hüküm değil)
1. Dönem dönem tablo: her düşmüş piyasa dönemi için başlangıç / dip / bitiş, dipte ve dipten 4 hafta sonra PARA ve üç oranın durumu, IWM'in sonraki 15 hafta getirisi. Dip sepeti raporundaki 8 yığılma dönemi (2018 - 2026) ayrıca işaretlenir: PARA, yanıltan iki dönemi (2022 başı ve ortası) ötekilerden ayırıyor mu (yalnız betimleme).
2. Dip sepeti olayları, karar haftasındaki PARA'ya göre (0 - 1 / 2 - 3): olay sayısı, 15 hafta ortancası, önce +%20 / önce -%20, evren ortancası yanında.
3. Her oran tek başına (K, Z, T) birincil cetvelle; PARA = 3; PARA'nın düzeyi yerine 'ilk DÖNDÜ haftası' (dönem başına tek olay).
4. Sektörler: DÖNDÜ haftalarında son 4 haftada IWM'e göre en güçlü / en zayıf üç sektör fonunun sıklığı (para önce nereye giriyor; betimleme).
5. Kredili alım (FINRA): yıllık değişimi artı / eksi iken birincilin aynısı (bilgi). VIX düzeyi üçte birlerine göre birincil (bilgi).
6. Düşmüş olmayan haftalarda PARA (bağlam dışı; bilgi).
7. Kesme denetimi: karar haftasından sonraki veri silinince PARA ve DÜŞMÜŞ değişmiyor (bütün haftalar).

## Sınırlar
Tek pazar (ABD): en fazla ABD-ADAY / EMARE. Dönem sayısı az; çakışan 15 haftalık pencereler bağımsız değil (bu yüzden kaydırma ve blok). Fon fiyat oranı paranın YÖNÜNÜN vekilidir, akışın kendisi değil (para piyasası fonu büyüklüğü ve fon akış verisi bu ortamdan açılmadı; bilgisayar gelince). Açık veri. Öneri değildir.
