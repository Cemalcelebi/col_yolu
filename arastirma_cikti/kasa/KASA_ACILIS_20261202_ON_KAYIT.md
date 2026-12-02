# KASA SÜREÇ AÇILIŞI — ANA ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara 2026): "Aç." (soru: "saklı 2023-2026 verisini, soruları önceden yazıp bir kereliğine açayım mı?"). Bu dosya, 2023-01-01 sonrası hiçbir fiyat okunmadan ÖNCE commit edilir; aşağıdaki sorular ve karar kuralları sonradan değişmez (eşik sonuca göre oynanmaz). Açılış bir kereliktir: bu tarihten sonra 2023-2026 verisi yeni fikirler için 'temiz' sayılmaz; son sınav 2027'nin yeni verisi olur.

AÇILIŞ BİÇİMİ: şifreli bloklar ÇÖZÜLMEDİ (gizli anahtar yolu ana modelin bağlamında yok; dosya sisteminde aranmadı). KASA.py'nin kendi notu gereği kasa bir süreç kapısıdır ve aynı veri islenmis-veri dalında şifresiz durur. Süreç kapısı şöyle işletildi: (1) bu ön kayıt commit; (2) Cemal'in açık kararı; (3) hipotez başına alt ön kayıt (K1-K14 tablosu) ve sayım; (4) ölçüm. KASA_DEFTERI.md makine defteridir, elle yazılmaz; açılışın kaydı bu dosya, alt ön kayıtlar ve IZ_KARNE'dir. Daha önce: 2023 blokları KART_TUR1, 2024 blokları KART_TUR2 için açılmıştı (yalnız o hipotezler için).

VERİ: /tmp/veri (islenmis-veri dalı: V_ABD 1.411 hisse, V_AVR 581 hisse; son tarih Ekim 2026) ve geniş ABD evreni /root/.kasa/ham/veri3/V_ABD2.pkl. Fon krizi kuralı: fiyatlar 2026-08-31'de kesilir; ölçüm penceresi bu tarihi aşan olay ölçülmez. Sınır: yaşayan evren; yalnız fiyat ölçüleri.

KARAR KURALI (CLAUDE.md, 2 Aralık 2026): hücreler birleşik tek fark, ay kümeli %95 alt uç > 0 ve n >= 30 olan hiçbir hücre anlamlı ters değil. Aşağıda her soru için hücreler ve etiketler ayrıca yazılıdır.

## Bu açılışta ölçülecek sorular

KASA_HIPOTEZ: SR_AVR
Sektör rüzgârı Avrupa'da da var mı. Tanım D9_YENIDEN 'yalnız sektör rüzgârı' kolu AYNEN (sepet − piyasa >= eşik, sepet > 0, uzun seri çölü değil; D9_PARAM); sektör = islenmis-veri avr/evren_avr_ham.csv 'sektor' sütunu (bugünkü liste; ABD'deki sınırın aynısı). Ölçü FI_OLCUT r60 eşli fark. Hücreler: AVR 2016-22 (bilgi), AVR 2023, AVR 2024-26. KARAR: 2023 + 2024-26 birleşik fark > 0, %95 alt uç > 0 ve anlamlı ters hücre yok -> 'DOĞRULANDI (ABD + Avrupa)'; birleşik üst uç < +1,9 puan (ABD 2023-26 sonucunun alt ucu) -> 'DOĞRULANMADI'; öteki -> 'ÖLÇÜLEMEDİ'. Bilgi: 2016-22 hücresi, üç hücre birleşik, dönem farkı z.

KASA_HIPOTEZ: BT_ILERI
Soba (Bollinger toparlanma) ileri testi. Tanımlar ve cetvel BT2_ON_KAYIT.md ile AYNEN (BT-2 N = 1 kapılı; BT-2D N = 3: büyük düşüş + daralma oranı + art arda 3 kapanış; giriş t+1 açılış, 15 mum, önce +%5 / önce -%5; eş kontrol aynı). Veri: geniş ABD evreni tam seri. t 2023-01-01'den, 15 mumu 2026-08-31 içinde bitenlere kadar. Hücreler: 2023-24 ve 2025-26. KARAR (ANA: BT-2D N = 3; BT-2 N = 1 bilgi): iki hücre birleşik Fark_K alt uç > 0 ve anlamlı ters hücre yok -> 'İLERİ TESTTE TUTTU'; birleşik üst uç < 5 puan -> 'İLERİ TESTTE TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'.

KASA_HIPOTEZ: BT_RUZGAR
Sektör rüzgârı varken soba daha mı iyi. Soba = BT-2 N = 1 (kapılı); rüzgâr bayrağı D9_YENIDEN tanımıyla olay günü t kapanışına kadarki veriyle (sektor_ABD.csv kapsamındaki hisseler; öteki 'bilinmiyor'). Dönem 2016-2026; hücreler 2016-19, 2020-22, 2023-24, 2025-26. Ölçü: rüzgâr VAR soba olaylarının Fark_K'si; kontrol = kapılı, orta üstü ilk kapanış, karar gününde rüzgâr VAR barları; eş hücre takvim çeyreği (< 10 kontrol -> eşsiz). KARAR: rüzgâr VAR soba olayı toplam < 60 ise ÖLÇÜLMEZ ('örneklem yok' yazılır). Değilse n >= 30 hücreler birleşik, alt uç > 0 ve anlamlı ters hücre yok -> 'ADAY (birleşik)'; üst uç < 5 puan -> 'TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'. Bilgi: rüzgâr VAR − rüzgâr YOK farkı.

KASA_HIPOTEZ: DIP_TEMEL_ILERI
Dip kurulumu + sağlam temel, 2023-2026. Tanım DIP_TEMEL2_ON_KAYIT.md ile AYNEN (T1 gelir artıyor, T2 nakit yeter, T3 seyrelme yok; SAĞLAM = üçü; ANA = SAĞLAM dip − SAĞLAM eşler, r60). Temel veri: SEC şirket bazlı hizmet, yalnız olay gününden önce yayımlanmış bildirimler. Hücreler: 2023-24, 2025-26 (r60 penceresi 2026-08-31 içinde). KARAR: SAĞLAM ölçülebilir < 30 ise ÖLÇÜLMEZ; değilse iki hücre birleşik fark alt uç > 0 ve anlamlı ters hücre yok -> 'ADAY'; üst uç < 5 puan -> 'TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'. İkinci: SAĞLAM − ZAYIF farkı. (Bu soru ilk üçünden sonra koşulur; tanım ve kod bugünkü hâliyle sabit.)

## Bu açılışta kaydedilen, ölçümü ERTELENEN sorular (tanım bugünkü hâliyle sabit)

KASA_HIPOTEZ: COLB2
Net şartlı çöl (ÇÖL-B2; COL_B.py bugünkü hâli). ÖN ŞART: Cemal'in görsel onayı (COLB_ONAY) >= %80. Giriş (Cemal'in alım mumu kuralı): tespit anından sonraki 20 barda kapanışı bölgenin en yüksek kapanışının üstünde olan ilk barın ertesi açılışı; daha önce kapanış bölge DİP'inin altına inerse giriş yok. Cetvel 15 mum, önce +%5 / önce -%5. Kontrol: büyük düşüş kapısından geçen, çöl bölgesi dışındaki hisselerde 'önceki 60 barın en yüksek kapanışının üstüne ilk kapanış' barları; eş hücre takvim çeyreği. Hücreler 2016-19, 2020-22, 2023-24, 2025-26; yeni karar kuralı; anlamlı etki 5 puan. Onaydan sonra tanım değişirse bu soru 'kör değil' diye işaretlenir.

KASA_HIPOTEZ: COLB2_SOBA
ÇÖL-B2 bölgesiyle kesişen soba (BT-2 N = 1) olayları; cetvel ve kontrol Ç296 düzeniyle (çöl içi kontrol barları); aynı hücreler ve kural. ÖN ŞART: COLB2 ile aynı.

## Kod (bugünkü özetler; ölçüm kodu bu dosyalara dayanır, yeni sürücüler alt ön kayıtlarda yazılır)

KASA_KOD: D9_YENIDEN.py a759d916915f2fc97f8258933fc5ce7d1b2cb8f6036691e1531e5d140c6bb80c
KASA_KOD: BOLLINGER_TOPARLANMA.py 45bbfbb94ca53a55869f81dac52b658ef1ff98c8deb53b5cedea2787250b7977
KASA_KOD: arastirma_cikti/bollinger_toparlanma/bt2_olcum.py 3e7f721850aaaddcbea612906d2677616c064805c990c7e86c086165565d4761
KASA_KOD: arastirma_cikti/dip_temel/dip_temel.py de96253e44e4118e727095d27ac12f1f537837f9f32d216d7232078f4913323f
KASA_KOD: COL_B.py c3c1bc086fef058266471003ed9610e62e70b5ea71a4aad4b28f754c926851a1
KASA_KOD: FON_IZI.py ce23940da7eb38a5f3a0fd0b14716869dd2d309aaa0a334785f373e365149afb

## Bu açılışa GİRMEYENLER
Kutu çıkışı (Ç124): olay listesi 2015-2026 havuz yüzdeliğiyle seçilmiş (geleceğe bakma); liste yalnız geçmiş veriyle yeniden kurulmadan ölçülmez. K47 T: daha önce kasa körü yapılmış (Ç224). Her alt ön kayıt K1-K14 kontrol tablosunu taşır ve `IZ_KARNE.ik_kontrol_kapisi` ile denetlenir.
