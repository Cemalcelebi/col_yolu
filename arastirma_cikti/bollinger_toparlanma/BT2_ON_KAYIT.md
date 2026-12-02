# BT-2 — ÖN KAYIT (2 Aralık 2026): büyük düşüş zorunlu + S'de kalıcılık

Cemal (2 Ara; işaretli BT_ONAY seti): "Çoğu kalıp iyi; ancak S bölümü: yalnız orta bandın üstüne çıkış yetmiyor; orada en az 3-5 mumun kapanış şartı koy ki bölgede kalıcı olduğunu göstersin; öteki rastgele bölgeden bir ayrımı olmalı." ve "Tepede olan vardı, değil dedim; Bollinger daralması şartı var; bazılarında net daralma yok; bunlar önemli."
İşaret sonucu (cemal_bt_onay.json): olay 20 sayfa: ✓ 13, K 3, × 4; büyük düşüş kapısından geçen 13 olay sayfası: ✓ 12, K 1 (%92); geçmeyen 7: ✓ 1, K 2, × 4; kontrol 4 sayfa: ✓ 0. Yani 'tepede olan'ları büyük düşüş kapısı ayırıyor. Daralma: ana model üç ölçüyle (soba sonu genişliğinin önceki 120 / 52 bardaki sırası; ortancaya oranı; S'deki genişlik) baktı, hiçbiri Cemal'in ✓ / K ayrımını vermedi; bu yüzden daralma eşiği DEĞİŞMEDİ (mevcut: soba sonu genişliği <= sobadan önceki 20 barın en büyüğünün 0,70'i); daralma gücü yalnız bilgi satırı.

## Tanım BT-2 (değişenler)
- ÖN KOŞUL (ZORUNLU; soba başı s'de; yalnız geçmiş): eski ön koşul + BÜYÜK DÜŞÜŞ KAPISI (bt_kapi_bayrak.bayrak ile AYNI): a) kapanış <= 0,50 x önceki 500 günlük (haftalıkta 104) barın en yüksek High'ı; b) o zirve en az 120 günlük (26 haftalık) bar önce; c) kapanış <= 0,70 x 250 günlük (52 haftalık) bar önceki kapanış.
- Soba, (1), (2), dokunuş toleransları, dip şartı (b1..b2s kapanış >= soba dibi), likidite, fiyat >= 1: AYNI.
- S-N (KALICILIK): b2s'den sonra başlayan, kapanışı orta bandın üstünde olan ART ARDA N barın N'incisi = t; t <= b2s + 15. (N = 1 eski S.) ANA: N = 3. İKİNCİ: N = 5.
- t dönemi 2016-2022, t'den sonra >= 15 bar, hisse içi çakışmasızlık ([s, t]; önce gelen tutulur): yeni t ile.
- V1 = dip korundu (ANA). V2 = dip kırık (yalnız N = 3 için; bilgi).

## Cetvel ve eşli kontrol (Ç293 ile aynı yöntem)
- Giriş E = t+1 açılışı; 15 mum (haftalıkta 15 haftanın günlük barları); önce +%5 / önce -%5 / aynı mum / hiçbiri. KP = önce kâr payı; ZP = önce zarar payı.
- Kontrol barı u (aynı zaman dilimi, bütün hisseler): Close[u-N+1..u] her biri kendi orta bandının üstünde ve Close[u-N] <= orta[u-N] (u, bir 'orta üstü' koşusunun tam N'inci barı); u'da BÜYÜK DÜŞÜŞ KAPISI sağlanır; likidite ve fiyat şartı aynı; u'dan sonra >= 15 bar; u dönem içinde; u hiçbir ham BT olayının (eski tanım ve BT-2; N = 1 / 3 / 5; V1 / V2; filtresiz) [s, t] aralığında değil.
- Eş hücre = aynı takvim ayı x düşüş kovası (t / u'da; Ç293 kovaları). Eş hücresinde < 10 kontrol olan olay 'eşsiz' (ölçü dışı; sayısı raporlanır).
- Fark_K, Fark_Z; ay kümeli bootstrap %95 (2.000; tohum 2921); güç = Φ(0,05 / se - 1,96); plasebo 200 sahte set.

## Hücre ve karar (önceden; değişmez)
- Hücre = N x zaman dilimi x dönem (2016-2019 / 2020-2022). HÜCRE TUTAR: n >= 100, Fark_K > 0, GA alt ucu > 0, Fark_Z <= 0.
- ANA KARAR (V1, günlük, N = 3): iki dönemde TUTAR -> 'AÇIK VERİDE ADAY (BT-2)'; en az bir dönemde tutmuyor ve o dönemde güç >= 0,80 -> 'TUTMADI (BT-2)'; öteki -> 'ÖLÇÜLEMEDİ'. İkincil kararlar aynı kuralla ayrı: günlük N = 5; haftalık N = 3; haftalık N = 5.
- Çoklu deneme: bu, aynı kalıbın üçüncü ölçümü (Ç293 kapısız, Ç294 kapılı, BT-2). Yalnız N = 5'te tutarsa EMARE sayılır. ADAY çıkarsa bağımsız denetim + yeni kör set + ileri test şart; kasa açılmaz.
- Bilgi satırları (karar değil): N = 1 (eski S; kapılı) aynı tabloyla yan yana; ±%10 payları; R15 ortanca ve eşli farkı; GEÇ GİRİŞ MALİYETİ: N = 3 / 5 girişinin (E) eski S kapanışına göre ortanca farkı; DARALMA: soba sonu genişliğinin önceki 120 günlük (52 haftalık) bardaki sırası <= 0,25 olan / olmayan olaylar ayrı (n, KP, KPk, Fark_K); V2 (N = 3).
- Sınır: yalnız ABD; yaşayan evren; 2023+ yok; Cemal'in görsel onayı eski S ile alındı (kapılı sayfalarda %92 ✓), S-N için ayrı onay yok.

## Uygulama notları (alt ajan; ölçümden ve koddan ÖNCE yazıldı; yukarıdaki tanımı değiştirmez, yalnız belirsizliği çözer)
- U1 Kapının yeri: dedektörün soba araması DEĞİŞMEZ; kapı, ham olayın seçilmiş soba başı s'sinde bayrak() formülüyle (lo = max(0, s - 500 / 104); zirve = H[lo:s] en büyüğü, ilk en büyük; s - 250 / 52 >= 0 şartı) hesaplanır ve ham olay listesine dönem / likidite / çakışma süzgecinden ÖNCE uygulanır. Bu yüzden N = 1 + kapı olay sayısı, Ç294'teki 'önce çakışma ayıkla, sonra kapı' sayısından (günlük 1.264, haftalık 187) farklı olabilir (kapıdan geçmeyen bir olayın ayıkladığı kapılı olay artık kalır); fark sayıyla raporlanır. Seri: bt_veri süzgeci (H > L, V > 0, L > 0, sonlu OHLC) ve bt_haftalik; denetim (a): eski V1 olaylarının (bt_olay.pkl, 2.169) s'sinde hesaplanan kapı sat_kapi.pkl KAPI sütunuyla birebir.
- U2 S-N: t = b2s + N .. min(b2s + 15, son bar) aralığında, Close[t-N+1..t] her biri > orta olan İLK bar (koşunun ilk barı >= b2s + 1). t1 = aynı olayın N = 1 t'si (ilk orta üstü kapanış). N = 1 eski S ile birebir aynıdır (varsayılan).
- U3 Çakışmasızlık her N listesi için ayrı (N = 1 / 3 / 5 olay listeleri birbirinden bağımsız). V2 (N = 3): kendi içinde çakışmasız; aynı hissede N = 3 V1 olayıyla [s, t] kesişen V2 olayı atılır (Ç293 kuralı).
- U4 Kontrol: her N için ayrı kontrol kümesi (N = 1: orta üstüne dönüş barı). u >= 270. bar (haftalık 124.; Ç293 ile aynı); dd sonlu; likidite = önceki 20 barın Close x Volume ortalaması >= 500 bin USD (haftalık 2,5 milyon), Close >= 1. Dışlama maskesi: N = 1 / 3 / 5 x korundu / kırık ham olayların (kapısız ve filtresiz; kapılılar bunların alt kümesi) [s, t] birleşimi. Eş hücre ayrıca aynı zaman dilimi ve aynı N.
- U5 Kova: dd = Close / (önceki 250 günlük / 104 haftalık bar en yüksek High) - 1; kovalar dd <= -0,70; (-0,70, -0,50]; (-0,50, -0,30]; > -0,30 (Ç293 bts_kova).
- U6 Daralma sırası = soba sonu e'de genişlik gen[e]'den KÜÇÜK olan önceki 120 günlük (52 haftalık) barın (e-120 .. e-1) payı (0 = en dar); <= 0,25 'net daralma'. Yalnız geçmiş.
- U7 Geç giriş maliyeti = ortanca(E_N / Close[t1] - 1), N = 3 / 5, ölçüye giren (eşi olan) V1 olaylarında (t1 = aynı olayın ilk orta üstü kapanış barı).
- U8 Bootstrap, güç, plasebo, R15 eşli farkı: bt_sonrasi.py fonksiyonları (bts_boot_ort, bts_guc, bts_plasebo, bts_sinif, bts_yol) aynen çağrılır; tohum 2921.
- U9 Dönem ataması t'nin takvim yılına göre (<= 2019 -> 2016-2019).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşli kontrol: aynı zaman dilimi ve aynı N, aynı tür bar (orta üstü koşusunun tam N'inci barı), aynı büyük düşüş kapısı, aynı likidite / fiyat şartı, aynı takvim ayı x düşüş kovası, aynı giriş (t+1 açılış) ve 15 mumluk ±%5 cetveli; şans tabanı 200 plasebo setiyle sayıyla; momentum yerine düşüş kovası (Ç293 ile aynı kurgu, raporda yazılır) |
| K2 | geleceğe bakma | EVET | kapı (H[lo:s], C[s-250]), bant, dd, likidite, daralma sırası yalnız <= s / t / u (rolling + shift); öz denetimde rastgele barlar kesik seride yeniden hesaplanıp eşitlik denetlenir; t sonrası yalnız sonuç yolu okunur |
| K3 | geçerli bar | EVET | bt_veri süzgeci: H > L, Volume > 0, L > 0, sonlu OHLC olmayan bar atılır (dedektörle aynı); haftalık boş hafta yok; sonuç yolu aynı süzülmüş günlük barlar |
| K4 | tekilleştirme | EVET | her N listesi hisse içi çakışmasız ([s, t], önce gelen tutulur); V2 N = 3 V1 ile kesişirse atılır; kontrol barları bütün ham olay aralıklarının dışında; ortalama yanında ortanca R15 |
| K5 | giriş fiyatı | EVET | E = t+1 barının açılışı (haftalık: t+1 haftasının ilk işlem günü açılışı); S-N barının kapanışı değil; kontrolde u+1 açılışı; geç giriş maliyeti ayrıca raporlanır |
| K6 | veri birimi | EVET | yalnız ABD, USD, MUM_IZI açık kopya tek kip (<= 2022-12-31); likidite Close x Volume x Kur (Kur = 1); bölünme düzeltmesi kaynakta |
| K7 | hayatta kalma | EVET | evren bugün işlem gören ABD hisseleri (batanlar yok); olay ve kontrol aynı evrenden; raporda sınır olarak yazılır, mutlak paylar yukarı yanlı okunur |
| K8 | örneklem ve dönem | EVET | iki dönem (2016-2019 / 2020-2022) ayrı hücre; n >= 100 şartı; güç Φ(0,05/se - 1,96) >= 0,80 olmadan TUTMADI denmez; aynı kalıbın üçüncü ölçümü olduğu yazılı, yalnız N = 5 tutarsa EMARE |
| K9 | ön kayıt | EVET | bu dosya dedektör değişikliğinden, ölçüm kodundan ve koşudan önce ayrı commit + push; eşikler sabit; kod / olay sha bt2.json'da; sonuçtan sonra eşik değişmez |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız fiyat serisi (öz denetimde 5 olayın S-N barı ve sınıfı ham seriden ayrı kodla yeniden hesaplanır) |
| K11 | yeniden üretim | EVET | kapı bayrakları sat_kapi.pkl KAPI ile birebir (2.169); N = 1 V1 kapısız yeniden üretimi bt_olay.pkl ile birebir; 2 hücre satır dosyasından bağımsız kısa kodla yeniden üretilir |
| K12 | ifade | EVET | sonuç 'dedektör (BT-2) bölgeleri' için; S-N için Cemal'in ayrı görsel onayı yok; sayı ile yorum ayrı cümle; 'iz' sözü kullanılmaz |
| K13 | süreç | EVET | kontrol kapısı bt2_olcum.py kos başında (ik_kontrol_kapisi); çakışma kapısı korunur; yasak defter dosyalarına ve mevcut çıktılara dokunulmaz; yalnız kendi dosyaları adıyla commit; sızıntı taraması bt_yaz; dedektör değişince çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |

## DEĞİŞİKLİK 1 (Cemal, 2 Ara; ÖLÇÜMDEN ÖNCE): DARALMA ORANI zorunlu

Cemal: "Sabit bir eşik yok; düşüş bölgesindeki Bollinger bant genişliği ile sobadan sonraki bölge arasındaki farkı esas almalısın; oradan bir eşik oluştur; yarıya düşüş gibi. Her enstrümanın kendine has bant genişliği vardır."

- Genişlik gen = (üst − alt) / orta. DARALMA ORANI (olay) DO = ortanca(gen[e+1 .. t]) / en büyük(gen[s−60 .. s−1]) (sobadan sonraki bölgenin tipik genişliği / sobadan önceki 60 barın, yani düşüş bölgesinin en geniş bandı). ŞART: DO <= 0,50 (Cemal'in 'yarıya düşüş'ü). Yalnız <= t verisi.
- Sonuç okunmadan sayfa denetimi (eski S ile; ana model): Cemal'in 'daralma yok' yazdığı sayfa 6'da DO 0,62 (elenir); büyük düşüş kapısından geçen 13 olay sayfasında DO <= 0,50 olan 12 sayfa: 11 ✓, 1 K; DO > 0,50 olan 1 sayfa ✓ (0,53). Eski S ile kapılı olaylarda DO <= 0,50 payı günlük %72 (912), haftalık %64 (120).
- TANIM BT-2D = BT-2 + DO <= 0,50. ANA KARAR artık BT-2D, V1, günlük, N = 3 (kural aynı: iki dönemde TUTAR -> ADAY; bir dönemde tutmuyor ve güç >= 0,80 -> TUTMADI; öteki -> ÖLÇÜLEMEDİ). İkinciller: BT-2D günlük N = 5; BT-2D haftalık N = 3 / N = 5. DO şartsız BT-2 hücreleri ve N = 1 satırları BİLGİ olur.
- Çakışmasızlık BT-2D olayları üzerinde (DO şartı çakışma ayıklamasından ÖNCE uygulanır).
- KONTROL (aynı bağlam): kontrol barı u için DOk = ortanca(gen[u−24 .. u]) / en büyük(gen[u−84 .. u−25]) <= 0,50 de aranır (olaylarda sobadan sonraki bölge ortanca 25 bar; düşüş penceresi 60 bar). BT-2D olayları yalnız DOk şartlı kontrollerle eşlenir (ay x düşüş kovası; < 10 -> eşsiz). DO şartsız BT-2 bilgi satırları DOk şartsız kontrollerle (ilk metindeki gibi).
- Bilgi satırı: DO > 0,50 olaylar (n, KP, eşli fark; DOk şartsız kontrolle).
