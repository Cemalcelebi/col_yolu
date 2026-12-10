# İŞ TANIMI VE ÖN KAYIT — SEÇİLMİŞ LİSTE + YALNIZ BOLLINGER AL-SAT (10 Aralık 2026; ABD)

Cemal (10 Ara): "boktan hisse tam düşüş trendi içinde almış, kod hiçbir şey gözetmeden girmiş; bu yüzden biz gireceğimiz hisseleri belli bir kriterden geçireceğiz; örneğin 2026 hisseleri için alınacak hisse listesi yapıp bu hisselerde sadece Bollinger bandın al sat sinyalleri ile giriş çıkış yapılsa sonuç ne olurdu; bunu yapmak için de önce DGXX seçimi gibi seçim ile liste yap, sonra bak; alt model işleri yapsın, kontrol sende olsun."

Yazan: ana model. Yapan: bir alt ajan (kod + ölçüm). Denetim: ana model + bağımsız denetçi. Bu dosya ölçümden ÖNCE commit edildi; liste tanımı, puan, liste boyu, kural, karşılaştırmalar ve etiket tablosu sabittir, sonuca göre değişmez.

DÜRÜSTLÜK: 'sıkı dosya' puanı için ölçülmüş sinyal yok (K57 / K59, Ç378: temel kaybedeni ayırıyor, kazananı ayırmıyor). Geçmişe DOSYA kapısı (birincil kaynak okuma; DGXX'te yapılan) geriye bakış olmadan uygulanamaz: bu ölçüm yalnız taramanın MEKANİK kısmını sınar. Veride batan şirket yok. Açık veri: sonuç en fazla ADAY; öneri değildir.

## 1. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/skills, bu iş tanımı ve mevcut bütün .py dosyaları (yalnız içe aktar / oku). git commit / push YOK. Kullanıcıya dosya gönderme YOK.
- Yeni dosyalar yalnız: arastirma_cikti/iz_ara/para_denetim/liste_boll.py, liste_boll_sonuc.json; arastirma_cikti/iz_ara/IZ_ARA7_LISTE_BOLL_RAPOR.md, IZ_ARA7_LISTE_BOLL_2026_ISLEMLER.md. Ham / ara veri (parquet, npz, csv) yalnız $SCR/denet_para/liste_boll/ altına.
- E-posta, anahtar, token aranmaz, yazılmaz. İnternet / indirme YOK (eldeki veriyle). Tiingo yok. /root/.kasa açılmaz.
- Sonuç görüldükten sonra tanım / eşik değişmez. Belirsizlikte en yalın okuma seçilir ve raporda 'OKUMA KARARI' diye yazılır. 'İzin reddedildi' gelirse başka yoldan yapılmaz.
- Getiri içeren hiçbir sayı, 3. bölümdeki mekanik denetimler geçmeden basılmaz.

## 2. VERİ (hepsi elde; SCR=/tmp/claude-0/s/332912054668/scratchpad)
- Panel: $SCR/iz_ara/cetvel/panel.npz (AO, ACf, gec, dv20, oyn60 ...), panel_meta.json (tarih, sem); $SCR/iz_ara/t7b/hl.npz (Hf, Lf). 2013-01-02 .. 2026-08-31; yalnız bugün yaşayan ABD hisseleri.
- Havuz ay sonu satırları (Ç378; kesme testinden geçmiş): $SCR/iz_ara/t4/satir_k2_tam.parquet (2020-01 .. 2025-08) ve satir_k1.parquet; kurucu kod arastirma_cikti/iz_ara/iz_ara4_oynak.py; grup etiketleri para_denetim/temel_genis.py (gruplar, SUT, T4).
- Düzeltilmiş Bollinger kuralı (Ç394; yeniden giriş için satıştan sonra yeni alt bant teması şart): para_denetim/temiz_kos.py, hedef20.py, hedef_stop.py içindeki giriş makinesi; para kuralı iz_ara7_para.py (PAVeri, pa_yol_kur, pa_sim 'V1', pa_sira_rastgele). Çalıştırma: cd arastirma_cikti/iz_ara && SCR=$SCR IA_SCR=$SCR/iz_ara python -I para_denetim/liste_boll.py <komut>.

## 3. ADIM 0 — VERİ HAZIRLIĞI VE MEKANİK DENETİM (getirisiz)
- A0.1 Karar günleri: T(Y) = Y-1 yılının son panel işlem günü; Y = 2021 .. 2026. Her T için havuz ay sonu satırı gerekir (ay = (Y-1) Aralık). 2020-12 .. 2024-12 satırları satir_k2_tam'da var. 2025-12 satırı YOK: kurucu kodun özellik işlevleri DEĞİŞTİRİLMEDEN çağrılarak 2025-12 (ve 5.4 için 2025-09 .. 2026-06 çeyrek sonları) satırları kurulur; ileri getiri sütunları kurulmaz / kullanılmaz.
- A0.2 Kurucu sağlaması: aynı yolla 2024-12 ve 2022-12 ay sonu satırları yeniden kurulur; aşağıdaki liste alanları (b_tb, b_gb, t_pd_alt50, t_veri_yok, t_finans, q_gelir, q_gelir_once, q_fk, ttm_ocf, pay_t, pay_once, ozk, borc, nakit, pd, tepe_oran, dv20, sg60, b_raf, b_s3, t_seyrelme20, t_ozkaynak_eksi) kayıtlı satırlarla karşılaştırılır; fark sayısı raporda yazılır. Fark 0 değilse neden bulunur; giderilemiyorsa 2026 listesi 'YAPILAMADI' yazılır ve yedek: 2026 listesi 2025-08 satırından kurulur ('liste 4 ay bayat' notuyla; ayrı etiketli).
- A0.3 Kesme denetimi: 2025-12 satırları, panel ve temel kaynağı 2025-12-31'de fiziksel kesilerek yeniden kurulur; liste alanlarında fark 0 olmalı. Her temel değerin bilinme (bildirim) tarihi <= T olduğu kodda assert ile denetlenir.
- A0.4 Alan tanımları koddan okunur ve raporda birer cümleyle yazılır: havuz satırına girme şartı (oynaklık, likidite), pay_once'nin kaç ay öncesi olduğu, borc alanının ne olduğu (finansal borç mu, toplam yükümlülük mü), tepe_oran'ın tanımı, dv20'nin birimi.
- A0.5 Kural makinesi sağlaması: liste_boll.py'deki hisse başına makine, listesiz (bütün hisseler) koşulunca 2015-24 girişlerinde Ç394'ün düzeltilmiş işlem tablosunu satır satır vermeli (fark 0; hangi tabloyla karşılaştırıldığı yazılır). Sentetik birim testleri: en az 8 (liste dışı hissede giriş yok; yıl başında düz başlama; listeden çıkan hissede açık işlem kuralla kapanır, yeni giriş olmaz; kilit kuralı; son gün açık işlem).

## 4. LİSTE TANIMI (sabit)
UYGUN HAVUZ (karar günü T'deki ay sonu satırı; hepsi):
- H1 havuz satırı var (Ç378 oynak havuzu: tanımı A0.4'te yazılır) ve karar gününde geçerli bar var; son 20 günde en az 15 geçerli bar.
- H2 kaçınma kapısı: b_tb == 0 (son 500 günde ters bölünme yok), b_gb == 0 (son 250 günde geç bildirim yok), t_pd_alt50 == 0.
- H3 veri: t_veri_yok == 0; q_gelir ve q_gelir_once var, q_gelir_once >= 1.000.000 $; t_finans == 0.
- H4 büyüklük ve likidite (5 Aralık tarama evreni): pd 100 milyon $ .. 5 milyar $; dv20 >= 1.000.000 $.
PUAN (her madde 1 puan; en çok 6; 5 Aralık 'sıkı dosya' puanının satırlardan hesaplanabilen maddeleri):
- P1 satış büyümesi: q_gelir / q_gelir_once >= 1,20.
- P2 kâr: q_fk > 0.
- P3 nakit: ttm_ocf > 0.
- P4 seyrelme yok: pay_t / pay_once <= 1,05 (ikisi de var).
- P5 bilanço: ozk > 0 ve (borc - nakit) / ozk < 1.
- P6 tepeden düşmüş: karar günü kapanışı 250 günlük en yüksek kapanışın %30 - %70 altında.
Hesaplanamayan madde 0 puan. 5 Aralık puanındaki çeyrek ivmesi (D2) ve bilanço günü tepkisi (D7) satırlarda yok: puana GİRMEZ (sınır olarak yazılır).
SIRA: puan büyükten küçüğe; eşitlikte (1) kırmızı bayrak sayısı az olan (b_raf, b_s3, t_seyrelme20, t_ozkaynak_eksi), (2) q_gelir / q_gelir_once büyük olan, (3) dv20 büyük olan, (4) sembol alfabetik.
LİSTE(Y) = uygun havuzun ilk N = 20 adı. Yıl boyunca değişmez. Uygun havuz 20'den azsa hepsi alınır ve yazılır.

## 5. AL-SAT VE PARA
- 5.1 Kural: yalnız düzeltilmiş Bollinger kuralı (20 gün; 2 sapma). Sinyal günü t: son 5 günde alt banda temas + kapanış alt bandın üstünde + yeşil mum + kapanış önceki kapanıştan yüksek; giriş t+1 açılışı. Çıkış: girişten sonra üst banda ilk temasın ertesi açılışı. Stop yok. Yeniden giriş: satıştan sonra oluşan yeni alt bant temasıyla. 'Likit evren' şartı (ev) Ç394'teki gibi.
- 5.2 Liste bağı: hisse j'de giriş yalnız giriş günü g'nin takvim yılı Y iken j ∈ LİSTE(Y) ise yapılır (ilk olası sinyal günü T(Y); liste T(Y) kapanışında bilinir). Çıkış her zaman kuralla. Hisse düz başlar (liste dışındayken oluşmuş sanal işlem yoktur).
- 5.3 Para: 1.000 $; her alım 100 $; 10 yuva; depo kuralı V1; maliyet %0,2 (iz_ara7_para.py aynen). Aynı gün yuvadan çok sinyal varsa sıra kurayla: 200 sıra (PA_TOHUM_TABAN + k); ortanca [5; 95]. İki hesap: SÜREN HESAP (2021 başı .. 2026-08-31; açık işlem son kapanışla değerlenir) ve HER YIL BAŞTAN (her yıl 1.000 $; yıl sonunda açık işlem son kapanışla değerlenir; 2026: 31 Ağustos'a kadar).
- 5.4 Veri temizliği: x3 kuralı (ia_sicrama_cs) Ç394 - Ç399'daki gibi; atılan işlem sayısı yazılır.

## 6. KARŞILAŞTIRMALAR (hepsi aynı tarihlerde, aynı para kuralıyla)
- K-A LİSTEYİ BEKLEMEK: LİSTE(Y) adları T(Y)+1 açılışında eşit ağırlık alınır, yılın son kapanışına kadar tutulur (2026: 31 Ağustos); süren hesapta her yıl yeni listeye geçilir; alım ve satımda maliyet %0,2.
- K-B RASTGELE LİSTE + AYNI KURAL: her yıl uygun havuzdan (H1 - H4; puansız) kurayla 20 ad; 200 rastgele liste dizisi (tohum 20261210 + k; her dizi 6 yılın listesini taşır); her biri tek kura sırasıyla aynı kural ve para. Yazılan: rastgele listelerin ortancası [5; 95] ve puanlı listenin ortancasının bu dağılımdaki yeri (yüzdelik).
- K-C RASTGELE LİSTEYİ BEKLEMEK: aynı 200 dizi, K-A gibi tutulur; puanlı listeyi beklemenin bu dağılımdaki yeri.
- K-D BÜTÜN UYGUN HAVUZ + AYNI KURAL (liste yok; 200 kura sırası) ve BÜTÜN UYGUN HAVUZU BEKLEMEK (eşit ağırlık, yıllık yenileme).
- K-E BİLGİ: kaçınma işaretli havuz (H1, H3, H4 tutuyor; H2 tutmuyor) + aynı kural; işaretli havuzu beklemek.
- İşlem düzeyi tablo (puanlı liste / uygun havuz / işaretli): işlem sayısı, kârlı pay, ortalama, ortanca, en kötü %5, -%20 ve altı pay, +%20 ve üstü pay, ortanca tutma süresi; ve Cemal'in itirazı için: girişte kapanışı 200 günlük ortalamanın altında olan pay, girişte son 60 günde %20'den çok düşmüş olan pay.
- Parada kalma: puanlı listede yuvaların ortalama doluluk payı.

## 7. KARAR (birincil = puanlı liste, N = 20, yıllık liste, 2021 .. 2026 süren hesap)
- A (seçim): puanlı listenin kuralla son parası (ortanca) K-B dağılımının %90'ından büyük.
- B (al-sat): puanlı listenin kuralla son parası (ortanca) > listeyi beklemek (K-A) VE 'her yıl baştan' hesabında 6 yılın en az 4'ünde kural >= beklemek.
- Etiket: A EVET + B EVET -> 'LİSTE + BOLLINGER: ADAY' (açık veri; ileri test 2027 listesi). A EVET + B HAYIR -> 'SEÇİM AYIRIYOR, AL-SAT BEKLEMEYİ GEÇMİYOR'. A HAYIR + B EVET -> 'AL-SAT BU LİSTEDE BEKLEMEYİ GEÇİYOR, SEÇİM RASTGELE LİSTEDEN İYİ DEĞİL (KIRILGAN; BİLGİ)'. A HAYIR + B HAYIR -> 'TUTMADI'.
- Yanında her zaman yazılır (karar değil): K-C yeri (seçim, beklerken ayırıyor mu), en derin düşüş (kural / beklemek), en kötü yıl, 2026'nın tek başına sonucu, bütün uygun havuzu beklemek.
- BİLGİ KOLLARI (karar değil; her biri tek şeyi değiştirir): N = 10 ve N = 40; çeyreklik yenilenen liste (Mart, Haziran, Eylül sonu satırlarıyla yeniden kurulur; 2026 için satırlar kurulabildiyse); en iyi aday atlanınca (sıra 2 .. 21); ikinci blok 2015 .. 2020 (Aralık 2014 .. 2019 ay sonu satırları kurucu kodla düşük maliyetle tam kurulabiliyorsa; kurulamıyorsa 'YAPILMADI' yazılır, zorlanmaz).

## 8. ÇIKTI
- liste_boll.py komutları: test (A0.5 + birim testleri) / hazirla (A0.1 - A0.4; getirisiz) / liste (6 yılın listesi; getirisiz; liste dosyası yazılır) / kos (hepsi; liste dosyası yazılmadan çalışmaz). Tek dosya, hata yakalama, log, çakışma kapısı.
- IZ_ARA7_LISTE_BOLL_RAPOR.md: ÖZET (bulgu dili, düz sayı) · 6 yılın listeleri (ad, puan, maddeler) · karar tablosu · karşılaştırmalar · işlem düzeyi tablo · bilgi kolları · A0.4 alan tanımları · OKUMA KARARLARI · SAPMA · KONTROL LİSTESİ (K1 - K14) · HATA · SINIRLAR ('veride batan şirket yok'; DOSYA kapısı uygulanmadı; D2 / D7 yok; açık veri).
- IZ_ARA7_LISTE_BOLL_2026_ISLEMLER.md (Cemal okuyacak; düz dil, terim yok): 2026 listesi (20 ad; puanı; hangi maddeleri tuttu); her adda kuralın 2026 işlemleri (alış günü ve fiyatı, satış günü ve fiyatı, yüzde; açık olan 'açık' diye) ve aynı adı yıl başından 31 Ağustos'a beklemenin yüzdesi; altta 1.000 $'lık hesabın bir kura sırasındaki (k = 0) işlem sırası. DGXX satırı ayrıca: 2025 sonunda uygun havuzda mıydı, puanı, listede miydi, kural 2026'da DGXX'te ne yaptı (bilgi; öneri ya da çıkış çağrısı değildir).
- liste_boll_sonuc.json: raporun bütün sayıları + listeler + mekanik denetim sonuçları.
- Teslim mesajı: dosya yolları, mekanik denetim sonuçları, etiket, SAPMA ve HATA listesi; önerilen defter metni (defter dosyalarına dokunmadan).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | aynı havuzdan 200 rastgele liste + aynı kural; listeyi beklemek; bütün uygun havuz; işaretli havuz ayrı |
| K2 | geleceğe bakma | EVET | liste T(Y) ay sonu satırından; giriş T(Y)+1 açılışından sonra; A0.3 kesme denetimi; bildirim tarihi <= T assert |
| K3 | geçerli bar | EVET | giriş / çıkış / bant yalnız gec geçerli barlarda; H1 son 20 günde en az 15 geçerli bar |
| K4 | tekilleştirme | EVET | hisse başına aynı anda tek işlem (makine kilidi); ortalama yanında ortanca ve en kötü %5 |
| K5 | giriş fiyatı | EVET | giriş sinyalden sonraki açılış AO[t+1]; çıkış temasın ertesi açılışı; beklemek T+1 açılışından |
| K6 | veri birimi | EVET | tek kip düzeltilmiş seri (AO, ACf, Hf, Lf); x3 veri temizliği Ç394 - Ç399 ile aynı |
| K7 | hayatta kalma | EVET | veride batan şirket yok: raporda ve her zarar sayımında yazılır; liste ve havuz aynı yanlılığı taşır |
| K8 | örneklem ve dönem | EVET | 6 yıl ayrı ayrı + süren hesap; 2026 tek başına; birincil tek (N = 20); bilgi kolları ayrı etiketli |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit; liste dosyası kos'tan önce yazılır; etiket tablosu önceden yazılı |
| K10 | ayrıştırma | UYGULANMAZ | yeni ham kaynak ayrıştırılmıyor; ay sonu satırları Ç378'de denetlendi; A0.2 yeniden kurma sağlaması |
| K11 | yeniden üretim | EVET | A0.5 makine = Ç394 tablosu; bağımsız denetçi 2026 listesini ve iki para hücresini ham veriden üretir |
| K12 | ifade | EVET | etiket tablosu önceden yazılı; açık veri en fazla ADAY; öneri dili yok; DOSYA kapısı yok diye yazılır |
| K13 | süreç | EVET | mevcut dosya değişmez; yasak dosya listesi; gizli bilgi yok; indirme yok; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil; liste öneri değildir; DGXX satırı bilgi, öneri ya da çıkış çağrısı yazılmaz |

## EK — ÖN UÇUŞ KONTROLÜ METNİ (alt ajan kod yazmadan önce okur)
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
