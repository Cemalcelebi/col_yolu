# KÖR SET BETİMİ + YK5 ADAY KAPILARI: İŞ TANIMI (6 Aralık 2026 gece)

## 0. Ön uçuş kontrol listesi (python IZ_KARNE.py kontrol istanimi)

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

## 1. Neyi neden yanlış bulduk (kör onay seti sonucu; anahtar Cemal'in işaretleri commit edildikten sonra açıldı: d99890b)
Sonuç (ölçüt önceden yazılıydı): kodun SIKI kutuları (S kolu) ✓ 4 / 16 (gereken >= 13) -> TESPİT GEÇERSİZ. GEVŞEK (G) 1 / 8. Rastgele (R) 0 / 8: Cemal'in onayı ayırt ediyor, set ölçülebilir. ✓ sayfalar: 2, 13, 16, 19 (S) ve 9 (G). İki göz: ana modelin KUTU dediği 7 sayfanın 4'ü ✓; uyum 28 / 32, kappa 0,59.
Somut kusurlar (gerekçe 'sonuç tutmadı' değil; her biri Cemal'in daha önce söylediği bir söze dayanıyor):
- K-YER: YK4 kutunun grafikteki yerine bakmıyor. S kolundaki 12 ✗'nin 5'i (sayfa 6, 14, 21, 23, 28) yükselişin tepesindeki / üst bölgedeki raf. Cemal: "dip bölgesindeki küçük mumları arıyoruz" (6 Aralık), "tepede oluşan sıkışma dağıtımdır, çöl değildir" (çöl tanımı). 6 Aralık akşamı 'dip kapı olmaz' kararı geriye bakışlı 5 ✓'den çıkarılmıştı; kör sette 5 ✓'nin 5'i iki yıllık tepenin belirgin altında.
- K-SAVUNMA: aşağı kayma eşiği gevşek (YON >= -1,00 x S). S kolunda 4 ✗ (11, 17, 20, 32) -0,60 .. -0,97 arasında; ✓'lerin en düşüğü -0,33; Cemal'in çalışma örneğindeki ESAB ✗'si -0,54. Cemal: "dip savunulur", "aşağı kayan bant aday değil".
- K-BARİZ: 'küçük mum' sayımla ölçülüyor (0,75 x S altı mum sayısı); ✓ ve ✗ sayfalarında sayı aynı (7 - 8 / 9). Cemal: "mumlar bariz diğer bölgelere göre küçük", "o bölgede diğer bölgelerde olmadığı kadar fazla küçük mum". Hangi ölçünün 'bariz'i yakaladığı bilinmiyor: bu işte ÖLÇÜLÜR, eşik aranmaz.
- Açıklanamayan: S kolunda 15, 24, 30 (pencere içinde V / büyük mum).
- Gösterim hatası (ana model): çalışma örneği PDF'i kutuyu son haliyle ve sonrası görünür çizdiği için kodu olduğundan iyi gösterdi; kod aynı koddu.

## 2. İş (YALNIZ ÖLÇÜM; yeni kör set yok; kutudan sonraki getiri / hareket ÖLÇÜLMEZ ve yazılmaz)
Model: opus. Yeni kod dosyası: arastirma_cikti/oneri/kucuk_mum_kor_betim.py (tek dosya; komutlar test / olc / ornek / siklik; çakışma kapısı; loglama; `olc` başında IZ_KARNE.ik_kontrol_kapisi(KUCUK_MUM_KOR_BETIM_KONTROL.md)). kucuk_mum_yuruyen.py, kucuk_mum_kor_set.py, kucuk_mum_kesme_denetim.py DEĞİŞTİRİLMEZ, yalnız içe aktarılır.
Veri (yalnız okunur; yeni indirme yok): KM_SCR=<scratchpad>/oneri_kor; kor/fiyat_kor.pkl (40 hisse), kor/anahtar_kor.json (sayfa, sembol, kol, t, s, L, olcu), kor/kos_sonuc.pkl. Etiket: arastirma_cikti/oneri/kucuk_mum_ornekler.json `cemal_kor_set_2026_12_06.isaretler`. Ana modelin ön etiketi: KUCUK_MUM_KOR_SET_GOZ_2026-12-06.md. Önceki örnekler için eski kök: <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl (yalnız okunur; <scratchpad>/oneri/yuruyen/anahtar.json AÇILMAZ).
Karar anı: sayfanın t haftası (kodun kutuyu ilk gördüğü hafta); pencere = [s, t] geçerli haftalık barlar. BÜTÜN ölçüler yalnız <= t barlarıyla; veri t'de fiziksel kesilerek hesaplanır (`test` bunu sınar: kesik ve tam veriyle aynı sayı).

### 2.1 Ölçüler (haftalık geçerli bar: hacim > 0, H > L; b = (H - L) / C; S, YON_S, YUK_S modüldeki tanımla)
M1 KUCUKLUK = pencere b ortancası / S.
M2 GOVDE_K = pencere |C - O| / C ortancası / pencereden önceki 156 geçerli haftanın aynı ortancası.
M3 YUZDELIK = pencere mumlarının b'sinin, pencereden önceki 104 geçerli haftanın b dağılımındaki yüzdelik sıralarının ortancası (0 - 1).
M4 ONCE26 = pencereden hemen önceki 26 geçerli haftanın b ortancası / S.
M5 KARSITLIK = pencere b ortancası / önceki 26 haftanın b ortancası.
M6 DUSUS_S = ln(TEPE104 / P) / S; TEPE104 = pencere başından önceki 104 geçerli haftanın (en az 52; azsa eldeki, not düşülür) en yüksek H'si; P = pencere kapanış ortancası. Yanında DUSUS_YUZDE = 1 - P / TEPE104.
M7 KONUM104 = t'de biten 104 haftanın (pencere dahil) en düşük L - en yüksek H aralığında P'nin log konumu (0 dip, 1 tepe).
M8 DIPTEN_S = ln(P / pencereden önceki 104 haftanın en düşük L'si) / S.
M9 INCELIK = YUK_S / DUSUS_S (DUSUS_S <= 0 ise boş).
M10 YON_S; M11 YUK_S (gövdeden) ve FITIL_YUK_S (aynı tanım, H ve L ile).
M12 ONCE8_S = ln(pencereden önceki son kapanış / ondan 8 geçerli hafta önceki kapanış) / S.
M13 DIP_SAV_S = ln(pencerenin ikinci yarısının en düşük L'si / ilk yarısının en düşük L'si) / S.
M14 FITIL_ORAN = pencerede alt fitil toplamı / üst fitil toplamı.
M15 BB_YUZDE = t'deki 20 haftalık Bollinger genişliğinin (4 x std / ortalama), önceki 104 haftanın genişlikleri içindeki yüzdelik sırası.
M16 HACIM_K = pencere hacim ortancası / önceki 26 hafta hacim ortancası.
M17 KS_ORAN = 0,75 x S altı mum sayısı / L.

### 2.2 Ön kayıtlı aday kapılar (eşik ŞİMDİ sabit; sonuca göre oynatılmaz; in-sample olduğu raporda açıkça yazılır)
KY (YER, dip): DUSUS_S >= 3,00.
KS (DİP SAVUNMASI): YON_S >= -0,50 (YK4'teki -1,00'in yerine).
YK5a = YK4 (SIKI 0,75) + KY + KS: her haftada, YK4 kapılarını VE KY, KS'yi geçen EN UZUN pencere; dönem = art arda aktif haftalar; ▲ = dönemin ilk haftası.
M1 - M17 için EŞİK ARANMAZ: yalnız tablo ve sıra ayırma payı (AUC: rastgele bir ✓ sayfasının değerinin rastgele bir ✗ sayfasınınkinden küçük olma payı; 0,5 = ayırmıyor).

### 2.3 Çıktı tabloları (KUCUK_MUM_KOR_BETIM_2026-12-06.md + kucuk_mum_kor_betim_2026-12-06.csv; csv .gitignore altında, ana model ekler)
T1: 32 sayfa x (kol, Cemal, ana model etiketi, L, S, M1 - M17, KY, KS).
T2: KY, KS, KY + KS'den geçen sayfa sayısı ve içlerindeki ✓ sayısı; S / G / R ayrı ve toplam.
T3: her ölçü için ✓ ve ✗ ortanca, en küçük, en büyük ve AUC; (i) S kolu içinde (4'e 12), (ii) bütün sette (5'e 27). n küçük: betimleme, kural değil.
T4: Cemal'in önceki haftalık örnekleri (kucuk_mum_ornekler.json: `ornekler` içindeki haftalık olumlu / olumsuzlar; `cemal_isaret_2026_12_06` içinde Cemal'in çizdiği kutular ve ✓ / ✗ verdiği kod kutuları; `cemal_ornek_2026_12_06`): karar anı = kutunun SON haftası; aynı ölçüler + KY / KS geçiyor mu. Bu etiketler GERİYE BAKIŞLI (tabloda yazılır). Verisi eski kökte olmayan örnek 'VERİ YOK' (indirme yapılmaz). Özet satırı: Cemal'in olumlu kutularının kaçı KY'den, kaçı KS'den kalıyor (adlarıyla): 'örnek kapıdan kalıyorsa kusur kapıdadır' denetimi için.
T5: sıklık (40 hisse; ▲ 2016-01-01 .. 2026-05-29): YK4 SIKI dönem sayısı (149 çıkmalı) ve YK5a dönem sayısı, haftaların yüzde kaçı aktif, kaç ayrı hissede, pazar pazar; karıştırılmış seride (modüldeki yöntemle) YK5a aktif hafta payı. Kör setteki 4 ✓ S sayfasının (2, 13, 16, 19) ve 12 ✗ S sayfasının YK5a'da aktif olup olmadığı ve ▲'nin kaç hafta kaydığı.
`test`: (a) kesme: en az 3 hissede her hafta veriyi fiziksel keserek YK5a kararı = tam veriyle karar (fark 0); (b) YK4 yolu modülle aynı sonucu veriyor (149 dönem); (c) sentetik: tepe rafı KY'den, aşağı kayan şerit KS'den kalıyor, düşüş sonrası düz şerit ikisinden geçiyor.

### 2.4 Yasaklar ve teslim
- Defter dosyalarına (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md), .claude/ altına, kucuk_mum_ornekler.json'a, CEMAL_BOLGELER.json'a, commit'li iş tanımı dosyalarına DOKUNMA. Commit / push / dosya gönderme / Artifact YOK. Ham fiyat repoya girmez.
- t'den sonraki bar okunmaz; sonrası getirisi hesaplanmaz. Eşik sonuca göre değiştirilmez; yeni kapı önerin varsa rapora 'ÖNERİ' diye yaz, uygulama.
- Teslim: yukarıdaki kod + md + csv + KUCUK_MUM_KOR_BETIM_KONTROL.md (K1 - K14 EVET / UYGULANMAZ + kanıt) ve en son KM_SCR/kor/BITTI_BETIM.md (kısa rapor: T2, T3'ün en ayırıcı 6 ölçüsü, T4 özeti, T5; 'KONTROL LİSTESİ' ve 'HATA' başlıkları; koşulan komutlar ve EXIT kodları). BITTI dosyası her şey bittikten sonra yazılır.
