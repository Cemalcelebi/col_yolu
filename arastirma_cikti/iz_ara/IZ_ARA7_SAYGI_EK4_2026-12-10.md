# İZ ARAMA DEVRİ 7 EK 4 (10 Aralık 2026) — BANDA SAYGI / TAŞMA DERİNLİĞİ: İKİ YENİ ÖLÇÜ (BÖLÜM B) VE SAYGI GRUBUNA GÖRE AYAR (A-U7): ÖN KAYIT EKİ

Ana ön kayıt: IZ_ARA7_AYAR_UYUM_IS_TANIMI_2026-12-10.md (05b2d8c); ekler 28ca20b (A-U5), f84ae3c (A-U6). Bu ek aynı ORTAK tanımları, bölmeyi, ölçüleri, aşama düzenini ve yasakları AYNEN kullanır.

CEMAL'İN SÖZÜ (10 Aralık 2026, ölçüm sürerken, aynen): "Her zaman bir el büyüklüğü ve o elle göre eldiven (bolinger) band genişliği var bunu makina öğrenirse işlem daha İyi olabilir belki Zarar da azalır çünkü her hisse banda dokunuş saygı şekli başka bazı hisse bire bir banda dokunuş tahammül var bazı çok hassas değil dokunuş çok sert ve derin olur bunu da bilmek ona göre hisse seçmek de bir başka yol çok parametre olur sen bunları karıştırmada grup yapsan kontrol rahat olur sen nasıl yapmayı planladın bilmiyorum umarım karışıklık test kontrolü rahat olur senin seçtiğin plan"
OKUMA (ana modelin): (1) her hissenin banda dokunuş biçimi ('saygı') farklıdır: kimi banda tam dokunup döner, kimi bandı sert ve derin deler; (2) bu bilinirse iki yol açılır: ona göre HİSSE SEÇMEK (BÖLÜM B) ve ona göre BANT (eldiven) SEÇMEK (BÖLÜM A); (3) kollar karıştırılmasın, grup grup ve her biri kendi kontrolüyle sınansın.

BU EK, HİÇBİR KOLUN SONUCU ANA MODELCE GÖRÜLMEDEN YAZILDI (alt ajanlar AŞAMA 1'de; sınama dönemi ve Avrupa açılmadı).

SAYGI ÖLÇÜLERİ (iki bölümde AYNI tanım; taban ayar (20; 2,0); hisse x karar günü D = her ayın son işlem günü; pencere D'ye kadar son 500 geçerli gün):
- ALT TEMAS OLAYI = Lf <= ALT olan günler; iki temas günü arasında en çok 4 temassız gün varsa aynı olaydır (yeni olay için en az 5 gün ara). Yalnız D'den önce BİTMİŞ olaylar sayılır (son temas günü <= D - 5 işlem günü). En az 4 olay; yoksa ölçü eksik.
- M15 tasma_derinlik = olay başına EN DERİN TAŞMA'nın ortancası; taşma (gün d) = (ALT_d - Lf_d) / (ORTA_d - ALT_d) (bant yarı genişliği birimi; 0 = tam dokunuş; 0,5 = yarı genişliğin yarısı kadar delme); olayın en derin taşması = olay günlerindeki en büyük değer.
- M16 tasma_gun = olay başına, kapanışı ALT'ın altında olan gün sayısının ortalaması.
- Düşük M15 / M16 = 'saygılı' (dokunup dönen); yüksek = 'sert ve derin delen'.

BÖLÜM B'YE EK: uyma ölçüsü listesi 14'ten 16'ya çıkar (M15, M16); B-U2 araması 16 ölçü x 2 yön = 32 aday olur (seçim kuralı AYNEN); B-U4 makinesinin özellik sayısı 48'den 50'ye çıkar (M15, M16 eklenir). Başka hiçbir şey değişmez. Sentetik test: elle kurulmuş seride M15 ve M16 elle hesaplanan değeri veriyor; bitmemiş olay sayılmıyor. Kesme testine M15 ve M16 dahildir. Keşif tablosu ve / veya eğitim bu ekten önce koşulduysa 32 aday ve 50 özellikle YENİDEN koşulur; teslimde yazılır (önceki koşunun sayıları silinmez, 'ek öncesi' diye ayrı kalır).

A-U7 SAYGI GRUBUNA GÖRE AYAR (A-U5 ile AYNI yapı; yalnız grup değişkeni farklı):
- SAYGI GRUBU (5; karar gününde bilinen): her ayın son işlem gününde L evrenindeki hisseler M15'e göre beşte birlere ayrılır (S1 en saygılı .. S5 en derin delen); hisse sonraki ay boyunca o gruptadır; M15'i eksik ya da o gün L evreninde olmayan hisse 'grupsuz'dur ve taban ayarla işlem açar. Avrupa'da gruplar Avrupa L evreninden.
- SEÇİM (yalnız ABD EĞİTİM): her grup ve 16 ayar için, sinyal gününde hissesi o grupta olan işlemlerle 10 yuvalı maliyetli portföyün toplam getirisi ortancası (50 dolum sırası); A*_s = en yüksek (eşitlikte tabana yakın); bir grupta eğitim işlemi 500'den az olan ayar aday olmaz. Mühüre 5 x 16 eğitim tablosu ve beş A*_s girer.
- KURAL SG: hisse, sinyal günündeki saygı grubunun ayarıyla işlem açar; açık işlem kendi ayarının çıkışıyla kapanır.
- KARAR (TEK BİRİNCİL U7; ABD sınama + AVRUPA birleşik): A-U5'teki (a) / (c) / etiket / p tanımı AYNEN (SEPET FARKI: SG - taban; maliyetli). Beş A*_s'nin hepsi taban çıkarsa birincil ölçülmez (p = 1).
- KARIŞIK ATAMA PLASEBOSU (zorunlu; 50 çekim): seçilen beş ayar gruplara rastgele dağıtılır; SG'nin SEPET yıllık getirisi çekimlerin kaçıncı yüzdeliğinde.
- ELDİVEN SORUSU (bilgi; Cemal'in 'el büyüklüğüne göre eldiven' sözü): A*_s'nin bant katı grup sırasıyla (S1 -> S5) artıyor mu (sıra korelasyonu; eğitim, sınama, Avrupa); 5 x 16 tablo x üç dönem; her grupta taban ayarın MUTLAK TABLOSU (r <= -%20 payı ve en büyük düşüş dahil: 'zarar da azalır' sözü); SG ile taban arasında r <= -%20 payı ve en büyük portföy düşüşü farkı; M15'in hisse düzeyinde kalıcılığı (bu yılki beşte bir ile gelecek yılki beşte bir; aynı grupta kalma payı, şansla %20).
- SENTETİK ve KESME TESTİ: A-U5'teki maddeler SG için de.
- AŞAMA: seçim ve eğitim tabloları AŞAMA 1'e ve mühüre; sınama ve Avrupa yalnız AŞAMA 2'de.

GRUP DÜZENİ (Cemal'in 'karıştırmadan grup yap' sözü; değişmez): her kol TEK şeyi değiştirir, gerisi taban kuraldır ((20; 2); stopsuz; bütün hisseler): GRUP 1 ÇIKIŞ = stop basamakları (ön kayıt 0f202c8); GRUP 2 AYAR = U1 herkese tek ayar, U5 oynaklık grubuna göre, U7 saygı grubuna göre, U3 hisseye özgü (iki yıl), U6 hisseye özgü (bir yıl); GRUP 3 HİSSE SEÇİMİ = U2 tek tek 16 ölçü, U4 makine (ağaç, LSTM) ve stop işindeki büyük zararı tanıma. Her kol aynı üç şeyle kıyaslanır: taban kural, kendi rastgele eşdeğeri, L evrenini hep tutmak. Kollar bu devirde BİRLEŞTİRİLMEZ (stop işindeki S3 dışında); birleştirme ancak tek tek geçen kollarla, ayrı ön kayıtla yapılır.
ÇOKLU SINAMA: Devir 7 ailesi 11 birincil olur (stop işi 3; U1, U3, U5, U6, U7; U2, Y-B, Y-C); BH'yi yalnız ana model kurar.
