# İŞ TANIMI VE ÖN KAYIT — TARAMA v2 (5 Aralık 2026; öneri modülü TARAMA kapısı; BIST + ABD)

Cemal (5 Ara): "şimdi hisse taraması yapınca kimi almak gerekir; DGXX ve YEOTK alım stratejisi neydi, onun üzerine ne eklendi; eklenecek ekle ve tarama yap."
Yazan: ana model. Yapan: iki alt ajan (BIST, ABD; opus). Sonra iki ayrı alt ajan: DOSYA kapısı (KAP / SEC; sonnet). Ana model: RİSK kapısı, denetim, defter.
Bu dosya, tarama koşulmadan ÖNCE yazıldı; ŞART ve PUAN sabittir, sonuca göre değişmez.

DÜRÜSTLÜK: TARAMA kapısı için ÖLÇÜLMÜŞ SİNYAL YOK. 'Sıkı dosya' profili geçmişte eşlerini güvenilir biçimde geçmedi (K57 / K59: İZ DEĞİL); sektör rüzgârı (Ç315), yapı + rüzgâr (Ç312), dip + sağlam temel (Ç304-305), 200 günlük ortalama (Ç318), ana ortak alımı / geri alım yoğunluğu (Ç329) tutmadı. Bu tarama ADAY SIRALAMASIDIR, öneri değildir; alım-satım kararı Cemal'indir. Taban oranlar: 12 ayda ikiye katlanma %4-7, yarıya inme %6-7; oynak havuzda (60 gün oynaklığı üst %20) %9-16 / %17-21; 3 yılda 10 kat yaklaşık %1-2.

## 0. ÖN UÇUŞ KONTROLÜ
ÖN UÇUŞ KONTROLÜ (zorunlu; hata defterinden): kod yazmaya başlamadan önce oku, ön kayıt dosyasına KONTROL LİSTESİ tablosunu (`python IZ_KARNE.py kontrol`) doldurarak koy, raporunda 'HATA' başlığıyla bulduğun her hatayı ayrı listele.
- K1 kontrol grubu: Eşler aynı giriş günü, aynı momentum x likidite hücresi, aynı giriş / çıkış geometrisi mi; taban rastgele olay sağlamasıyla (200 eş portföy) mi? Mekanik üstünlük (sinyal tanımının kendiliğinden ürettiği fark) dışlandı mı? [geçmiş: 22 kez (H005, H006, H026-H032, H055, H064, H100...)]
- K2 geleceğe bakma: Her girdi alanının bilgi tarihi <= karar günü ve bu KODDA mekanik denetleniyor mu? Satır tarihi mi (sayfa / haber tarihi değil)? Etiket, evren listesi, sektör karar günündeki haliyle mi? [geçmiş: 12 kez (H003, H016, H034, H051, H130...)]
- K3 geçerli bar: H>L ve V>0 olmayan bar sinyal ya da ölçü üretmiyor mu; hacim 0 gün fiyatı bayat sayılıyor mu; seans açıkken yarım bar atılıyor mu? [geçmiş: 2 kez aynı hata (H004, H037), H134, H141]
- K4 tekilleştirme: Aynı hissede olay 60 günde bir mi; n bağımsız olay sayısı mı; aynı işlem bir kez mi sayılıyor; ortalama yanında medyan var mı? [geçmiş: H006 (n 4-5 kat şişkin), H014]
- K5 giriş fiyatı: Giriş = sinyalden (yayın saatinden) sonraki ilk işlem fiyatı mı (ertesi açılış), sinyal günü kapanışı değil mi? [geçmiş: H005, 60 gün ufuk itirazı]
- K6 veri birimi: Fiyat tek kipte mi (ekran fiyatı ya da düzeltilmiş, karışık değil); birim (lot / TL, peni / sterlin, 100x), bölünme marjı (12.03.2020 öncesi +-%20), bedelsiz denetlendi mi; yeni pazar birim denetiminden geçti mi? [geçmiş: veri 34 satır (H007, H017, H060...)]
- K7 hayatta kalma: Evren bugünün listesi mi? Batanlar / kottan çıkanlar yoksa raporda yazılı ve sonuç 'yukarı yanlı' okunuyor mu? [geçmiş: 8 kez (H008, H057, H142...)]
- K8 örneklem ve dönem: n < 30 'örneklem yetersiz' ve olaylar tek tek listeli mi; iki alt dönem aynı yönde mi; çoklu karşılaştırma BH ile mi; küçük örneklemden 'bulgu' denmiyor mu? [geçmiş: H010, Ç169 n 11, K1 / K2 n < 30]
- K9 ön kayıt: Tanım + eşik sözlüğü + kod sha ön kayıtta; ön kayıt commit zamanı < koşu zamanı; sonuçtan sonra yalnız gösterim değişti, aksi SAPMA; eşik sonuca göre oynanmadı mı? [geçmiş: H079, H097 (ön kayıt geç commit)]
- K10 ayrıştırma: Ham kaynaktan rastgele >= 3 satır elle doğrulandı mı; haber türü (günlük / aylık / dönemsel), kurum etiketi (çok kurumlu haber), kenar kuşağı çöpü, güncelleme damgası, kurum adı hisse satırı dört ayrı denetim maddesi olarak kontrol edildi mi? [geçmiş: 5 kez tek günde (H128-H132, H136)]
- K11 yeniden üretim: Raporlanan >= 2 hücre satır dosyasından bağımsız kodla yeniden üretildi mi; metindeki sıra / tarih / sayı ham kayıtla aynı mı? [geçmiş: H136 (PEKGY 1. / 4.), H137 (blok filtresi)]
- K12 ifade: Fiyat değişimi ile gerçekleşen kâr / zarar ayrı mı; aracı kurum akışı ile kurum pozisyonu ayrı mı; 'anlamlı / ters / iz / emare' sözü yalnız bu liste geçince mi; sayı ile yorum ayrı cümlede mi? [geçmiş: yanlış yorum 16 satır (H133, H135...)]
- K13 süreç: Çakışma kapısı korundu mu; kod değiştiyse 'çalışma zamanını yeniden başlat' yazıldı mı; e-posta / anahtar sızıntı taraması yapıldı mı; kota / ücret / yeni dal Cemal onayıyla mı; yasak defter dosyalarına dokunulmadı mı? [geçmiş: süreç 21 satır (H019, H021, H143...)]
- K14 boyut (gerçek para): Öneri işinde boyut tavanı, zarardaki isme ekleme yasağı, olay bazlı çıkış ve 2x kuralı alımdan önce yazılı mı; taban oranlar (10x ~%1) yazılı mı? [geçmiş: karar-boyut 6 satır (H012, H013)]

Raporda 'KONTROL LİSTESİ' (K1-K14: EVET / UYGULANMAZ / HAYIR + kanıt) ve 'HATA' başlıkları zorunludur.

## 1. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, arastirma_cikti/col_qwen/CEMAL_BOLGELER.json, bu iş tanımı ve mevcut .py modülleri (yalnız içe aktar / oku). git commit / push, kullanıcıya dosya gönderme, Artifact YOK.
- E-posta, kullanıcı / proje bilgisi hiçbir isteğe, koda, dosyaya yazılmaz; ortam değişkeninden e-posta okunmaz; anahtar / token aranmaz. Ücretli veri yok. Tiingo kullanılmaz.
- SEC istekleri yalnız genel istemci adıyla (col-yolu-arastirma/1.0); 403 gelirse dolanılmaz, 'yapılamadı' yazılır ve yedek yola geçilir. KAP / Yahoo / toplayıcı sitelerde hız sınırı gelirse beklenir, engel dolanılmaz.
- Ham fiyat / ham bilanço dosyaları repoya girmez (scratchpad'de kalır). /tmp/veri, /tmp/veri2, /tmp/iv yalnız okunur. V_BIST.pkl getiri için kullanılmaz (kusurlu); fiyat yfinance'tan yeniden.
- Sonuç görüldükten sonra ŞART / PUAN / eşik değiştirilmez. Belirsiz tanımda en yalın okuma seçilir ve 'OKUMA KARARI' diye yazılır.
- 'İzin reddedildi' alınırsa başka yoldan yapılmaz; rapora yazılır.

## 2. ORTAK TANIMLAR
- KARAR GÜNÜ: son TAM bar = 4 Aralık 2026 (Cuma). Bir pazarda sembollerin < %90'ında 4 Aralık barı yoksa karar günü 3 Aralık olur ve raporun başına yazılır. Her ölçü yalnız karar günü ve öncesinden.
- FİYAT: yfinance günlük, en az 300 işlem günü. Getiri ve oranlar düzeltilmiş (auto_adjust=True) seriden; raporda gösterilen son kapanış ham. Geçerli bar: V > 0 ve H > L. İndirme hataları listelenir.
- BİLANÇO: son açıklanan çeyrek (BIST 3Ç26; ABD takvim 2026 3. çeyrek ya da şirketin en son çeyreği) ve bir yıl önceki aynı çeyrek, önceki iki çeyrek. Her bilanço satırının yayın tarihi <= karar günü (K2). Kaynak raporda satır satır yazılır.
- BİLANÇO GÜNÜ TEPKİSİ: son bilanço yayınından sonraki ilk işlem gününün getirisi (önceki kapanıştan o günün kapanışına). Yayın günü bulunamıyorsa vekil: 20 Ekim - 20 Kasım 2026 arasındaki en yüksek hacimli günün getirisi; vekil kullanıldığı sütunda işaretlenir.
- OYNAK HAVUZ: 60 günlük günlük getiri oynaklığı o pazar evreninin üst %20'sinde mi (evet ise taban oran satırı 'oynak havuz').

## 3. ŞART (hepsi; biri tutmazsa sıralama dışı, 'hariç' tablosunda nedeniyle)
- S1 Likidite: 20 günlük ortalama işlem değeri evrenin alt %20'sinde değil.
- S2 Leke yok: BIST'te ONERI_DEFTERI 'Uzak' listesi (TEHOL, PEKGY, ODINE, ANELE, MANAS, IEYHO, GUNDG, DSTKF, OZATD, TRHOL, SKYLP, HEDEF) HARİÇ; tasfiyedeki fonların payı (K25 tabloları /tmp/veri G / oran / dol; tasfiye fonu = fon adı / durumu tasfiyede olan; fon YÖNETİCİSİ adıyla eşleme YAPILMAZ: 16 Kas'taki tanım hatası) > %1 ise HARİÇ, %0-1 ise bayrak. ABD'de son 12 ayda ters bölünme HARİÇ.
- S3 Veri: son çeyrek satışı ve bir yıl önceki aynı çeyrek satışı var; banka / sigorta / aracı kurum / yatırım ortaklığı sıralama dışı (profil ölçüleri uymaz), ayrı sayılır.
- S4 Geçerli fiyat: karar gününde geçerli bar var; son 20 günde en az 15 geçerli bar.

## 4. PUAN ('sıkı dosya' profili = YEOTK / DGXX mantığı; her madde 1 puan; en çok 8)
- D1 Satış büyümesi: son çeyrek satışı / bir yıl önceki aynı çeyrek >= 1,20 (BIST'te TMS 29 düzeltmeli karşılaştırma sütunu varsa o; yoksa nominal ve işaretli).
- D2 Çeyrek ivmesi: son çeyrek satışı / önceki iki çeyreğin ortalaması >= 1,15.
- D3 Kâr: son çeyrek esas faaliyet kârı > 0 VE bir yıl önceki aynı çeyrekten yüksek (ana ortaklık net kârı ayrıca bilgi sütunu; 16 Kas dersi: parasal kazanç / azınlık payı yanıltıyor).
- D4 Nakit: son 12 ay (ya da yılbaşından beri) işletme faaliyetlerinden nakit akışı > 0.
- D5 Seyrelme yok: pay sayısı (ödenmiş sermaye) son 12 ayda bedelli / tahsisli / ihraçla en çok %5 artmış (bedelsiz ve bölünme sayılmaz).
- D6 Bilanço: net finansal borç / özkaynak < 1 ve özkaynak > 0.
- D7 Bilanço günü tepkisi >= +%5.
- D8 Tepeden düşmüş: karar günü kapanışı 250 günlük en yüksek kapanışın %30 - %70 altında.
Eşitlik bozma (sırayla): kırmızı bayrak sayısı az olan; D7 tepkisi büyük olan; likiditesi yüksek olan.
Hesaplanamayan madde 0 puan sayılır ve 'veri yok' diye işaretlenir (uydurma değer yok).

## 5. EKLENENLER (9 Kasım'dan sonra ölçülenler; BİLGİ sütunları, puana GİRMEZ)
- E1 Risk bayrakları (K60 / K60-B; yarıya inme olasılığını artıranlar): zarar eden (son 12 ay net zarar), nakit yakan (D4 tutmuyor), pay ihraç eden (D5 tutmuyor), raf kaydı / raftan satış (ABD: son 12 ayda S-3 / 424B5; bakılamadıysa 'bakılamadı'), zirveden en uzak (>= %70 aşağıda), en küçük (piyasa değeri evrenin alt %20'si), en düşük fiyat (ABD < 2 $; BIST evrenin alt %10'u), ters bölünme. KORUMA: kârlı + seyreltmeyen + bilanço tepkisi iyi (D3, D5, D7 üçü birden); likit (işlem değeri üst yarı). Bayrak ve koruma SAYISI yazılır.
- E2 Sektör bağımlılığı: son 100 günde hissenin günlük getirisinin kendi sektör sepetine (BIST: sektor_BIST.csv alt_bist; ABD: sektor_ABD.csv sektor; eş ağırlık, hissenin kendisi hariç) betası ve açıklanan payı (R kare).
- E3 Sektör durumu: sepetin son 20 gün getirisi; sepet düzeyi 50 günlük ortalamasının üstünde mi; pazarın (XU100 / IWM) 20 ve 60 gün getirisi.
- E4 Göreli güç: son bilanço gününden beri hisse - sektör sepeti farkı (puan) ve hisse - pazar farkı.
- E5 Yoğunlaşma: DGXX'in sektör sepetine (IREN, CIFR, WULF, HUT, APLD, CORZ eş ağırlık) 100 günlük R kare >= 0,30 ise 'DGXX ile aynı sektör: yoğunlaşma uyarısı' (Ç287: aynı sektörde toplanmak yarıya inme olasılığını artırıyor). BIST'te YEOTK ile aynı alt sektör ise aynı uyarı.
- E6 (yalnız BIST) Geri alım / ana ortak alımı (Ç329; bilgi): son 60 günde KAP 'Payların Geri Alınmasına İlişkin Bildirim' var mı (var ise 'geri alımcı: düşüşü biraz az, işaret değil'); son 60 günde ana ortak / yönetici net alımı var mı ('işaret değil; ölçümde eşlerin gerisinde'). Veri: arastirma_cikti/alim_yogunluk/alim_yogunluk.py'nin KAP liste indiricisi okunup aynı yöntemle 2026-09-01 sonrası liste çekilebilir; çekilemezse 'bakılamadı'.
- E7 Stop adayı: son 60 günün en düşük kapanışı x 0,98 ve karar günü kapanışına uzaklığı (%); ATR(14) / kapanış; 2 kat fiyatı (karar günü kapanışı x 2).
- E8 Piyasa bağlamı (rapor başı): BIST'te XU100 20 / 60 / 120 gün, hisse medyanı 60 gün getirisi, rüzgârlı sektör sayısı (rapor/son_rapor.txt 4 Aralık: rüzgârlı sektör 0, piyasa medyanı 60 günde -%37,9); ABD'de SPY / IWM aynı pencereler, evren medyanının tepeden uzaklığı.

## 6. ÇIKTI
- Her pazarda: puana göre ilk 15 (bütün D ve E sütunları) + DOSYA için ilk 5 aday + 'hariç tutulanlar' sayımı (neden başına) + puan dağılımı (kaç hisse 8, 7, 6 ... puan).
- MEVCUT POZİSYON VE İZLEME TABLOSU (aynı sütunlarla, şarttan kalsa da): BIST: YEOTK, PNLSN, FORTE, GWIND, EUPWR, VBTYZ, SEGMN, TKNKA, GIPTA, SVGYO, KARCL, EKGYO, EFOR, EKSUN. ABD: DGXX, QMLS, CENX, AEHR, DUOT, AIB, IREN, CIFR, WULF, HUT, APLD, CORZ.
- Dosyalar: BIST ajanı -> arastirma_cikti/oneri/BIST_TARAMA_2026-12-05.md, bist_tarama_2026-12-05.csv, tarama_v2_bist.py. ABD ajanı -> arastirma_cikti/oneri/ABD_TARAMA_2026-12-05.md, abd_tarama_2026-12-05.csv, tarama_v2_abd.py. Koşu betiği tek dosya, hata yakalama, log; çakışma kapısı (yüklenirken bellekteki adı ezerse durur). Ham veri scratchpad'de.
- Rapor düzeni: ÖZET (bulgu dili: kaç hisse tarandı, kaç şartı geçti, ilk 5 ve puanları, piyasa bağlamı) · İLK 15 TABLOSU · MEVCUT POZİSYON / İZLEME TABLOSU · HARİÇ TUTULANLAR · VERİ NOTU (kaynak, eksik, indirme hatası, vekil kullanılan yerler) · OKUMA KARARLARI · KONTROL LİSTESİ · HATA · 'ÖLÇÜLMÜŞ SİNYAL YOK' uyarısı ve taban oranlar.
- ÖZ DENETİM: ilk 5 adayın her birinde en az 3 bilanço sayısı (son çeyrek satışı, bir yıl önceki satış, faaliyet kârı) ikinci bir kaynaktan ya da birincil kaynaktan (KAP / SEC / şirket duyurusu) doğrulanır; tutmayan aday işaretlenir. İlk 5'in puanı satır verisinden bağımsız kısa kodla yeniden hesaplanır.

## 7. PAZARA ÖZEL
- BIST: evren sektor_BIST.csv (583 sembol, '.IS'). Bilanço kaynağı sırası: (1) 9 Kasım canlı taramasındaki yol (arastirma_cikti/k57_yeotk_profili/canli_bist_3c26.md yöntem bölümü: KAP XBRL toplayıcı API'si, 3 aylık sütun, TMS 29 karşılaştırma sütunu); (2) erişilemezse yfinance çeyreklik tablolar; (3) repo temel_duz.csv (eski çeyrekler için). Hangi yol kullanıldıysa yazılır; iki yol arasında rastgele 10 şirkette satış karşılaştırılır.
- ABD: evren, erişilebilen en geniş yol: (A) SEC XBRL frames (CY2026Q3 gelir / net kâr; genel istemci adıyla) + Yahoo fiyat, 20 gün medyan işlem değeri >= 1 milyon $ ve piyasa değeri 100 milyon - 5 milyar $ (9 Kasım taramasının evreni); (B) SEC erişilemezse V_ABD evreni (/tmp/veri/V_ABD.pkl sembolleri; evren_disi_ABD.csv çıkarılır) + izleme adları, bilanço yfinance çeyreklik tablolardan. Yahoo hız sınırı yüzünden hepsi çekilemezse önce S1 + S4'ü geçenler, sonra D8 ya da D7 tutanlar çekilir ve kapsam raporda sayıyla yazılır (K7 / K8). Fon / ETF / SPAC / biyoteknoloji tek seferlik lisans geliri (9 Kasım dersi: D2 mevsimsellik ve tek seferlik geliri ayıklamıyor) ilk 15'te işaretlenir; işaret puanı değiştirmez, DOSYA aşamasına nottur.

## EK (10 Aralık 2026): S5 KAÇINMA KAPISI (yalnız ABD)
Kaynak kural: CLAUDE.md 'KAÇINMA KAPISI (ABD)' (Cemal, 10 Aralık 2026: 'sen biliyorsun yaz'). Bu EK, bölüm 3'teki şartlara S5'i ekler; bölüm 5'teki bilgi sütunları aynen kalır.
- S5 (yalnız ABD) Kaçınma kapısı: şu üç işaretten birini taşıyan ad sıralama dışıdır ve 'kapıdan kalanlar' tablosunda işaretiyle yazılır (gizlenmez):
  - K1: karar gününden önceki 500 işlem gününde ters bölünme (bölünme oranı < 1; Yahoo'nun ayrılma düzeltmeleri ayıklanır; oran dağılımına bakılarak yazılır).
  - K2: karar gününden önceki 250 işlem gününde SEC'e NT 10-K ya da NT 10-Q bildirimi (bildirim tarihi <= karar günü).
  - K3: karar günü piyasa değeri < 50 M$ (pay sayısı karar gününde bilinen son değer; düzeltilmiş fiyatla fiyat düzeyi hesaplanmaz).
- Bilgi sütunu olarak kalanlar (kapı değil): son 250 günde denetçi değişikliği; son yıllık raporda varlık %50+ büyümüş; son 5 günde SEC bildirimsiz büyük hacimli sıçrama; raf satışı (S-3 / 424B5); seyrelme.
- Test (koşudan önce): bilinen işaretli ad kapıdan kalmalı (EMPD: ters bölünme), temiz ad geçmeli (LMB, DCTH); her bilgi tarihi <= karar günü (kesme testi).
- Karne: kapıdan kalan adlar tarama çıktısında ayrı dosyaya yazılır (ad, işaret, karar günü, kapanış); bir yıl sonra yarıya inen / ikiye katlayan payı kalan listeyle yan yana okunur (IK_ILERI 'KAÇINMA KAPISI').
- Kapı öneri değildir, yükselişi göstermez; açık pozisyonlar (DGXX, QMLS, YEOTK) için satış çağrısı değildir: pozisyonda işaret çıkarsa bilgi satırı olarak yazılır.
