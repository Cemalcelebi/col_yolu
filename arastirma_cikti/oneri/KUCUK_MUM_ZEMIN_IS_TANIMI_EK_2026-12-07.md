## 0. Ön uçuş kontrol listesi (kod yazmadan önce oku; ön kayıtta doldur)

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

# KÜÇÜK MUM "ZEMİN" v3 (EK 1): KUTU YÜKSEKLİĞİ + KUTUYA SIĞAN DEVAM; TEHOL + 6 YENİ + 6 ÖNCEKİ HİSSE, İŞ TANIMI (7 Aralık 2026)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Ana iş tanımı: KUCUK_MUM_ZEMIN_IS_TANIMI_2026-12-07.md (v2; aynen geçerli olan bölümleri: §2 veri kuralları, §6 çizim dili, §8 yasaklar). Bu EK yalnız aşağıda yazılanları değiştirir.

## E1. Neyi neden yanlış bulduk (değişiklikten ÖNCE yazıldı; gerekçe 'sonuç tutmadı' değil, somut kusur)
v2 koşusu (14. iş) ve ana modelin göz ön etiketi (KUCUK_MUM_ZEMIN_GOZ_2026-12-07.md):
- Z1 KUTU YÜKSEKLİĞİ YOK (HATA: Cemal'in 6 Aralık kuralı 'kutu yüksekliği küçük mum gibi ŞARTTIR, gövdeden ölçülür; <= 2,50 x S, S = hissenin normal HAFTALIK mumu' v2'ye yazılmamıştı): devam zinciri kutuyu sınırsız büyüttü (ISFIN 426 mum, iki tepe; TEHOL günlük G2 Nisan 2025 tepesini içine aldı).
- Z2 DEVAM ŞARTI DAR: 'kapanış bölgenin o anki [en düşük L; en yüksek H] aralığında' şartı aynı zeminin biraz farklı düzeydeki devamını bağlamadı (TEHOL 2024 zemini: ilk 11 gün bulundu, Cemal'in ✓ dediği G24 kaçtı).
- Z3 TIRMANIŞ KAPISI KUSURLU: Cemal'in kendi 2026 kutusunu günlükte eledi (kutunun son haftaları yükseliyor); 'örnek kapıdan kalıyorsa kusur kapıdadır'. Kapı KALDIRILIR; yukarı kayma BİLGİ notu olur (kapı değil; Cemal'in işaretleri okunacak).
DÜRÜSTLÜK NOTU: ana model bu yazımı TEHOL'de kendi kısa koduyla denedi (kural: bir söz kapıya çevrilmeden önce Cemal'in tarihli örneğinde sınanır). TEHOL sonucu ön kayıt anında ana modelce BİLİNİYOR; TEHOL bir sınav DEĞİLDİR. Sınav = hiç bakılmamış 6 YENİ hisse + ana modelin gözü + Cemal'in işareti. Alt ajana TEHOL beklentisi verilmez (bağımsız iki yazım karşılaştırılacak).
ÇALIŞMA TANIMIDIR: geçerli dedektör DEĞİL; sayılar Cemal'in sözlerinden / 6 Aralık kuralından (2,50), etiketlere uydurulmadı; eşik sonuca göre OYNATILMAZ; getiri / isabet / sonrası ÖLÇÜLMEZ.

## E2. ZEMİN v3 tanımı (sabit; günlükte ve haftalıkta aynı; her karar yalnız o muma kadarki veriyle)
Aynen kalan (v2 §3): geçerli mum; a_t = H_t - L_t; b_t = a_t / C_t; M250_t (t dahil son 250 geçerli mumun b ortancası; en az 60). KÜÇÜK(u; REF): a_u <= 0,50 x REF VE b_u <= M250_u.
YENİ ölçü, NORMAL HAFTALIK MUM: SW_t = t'nin içinde bulunduğu haftadan ÖNCEKİ tamamlanmış son 156 haftanın haftalık (H - L) / C ortancası (haftalık seri düzeltilmiş günlükten, yr_haftalik ile aynı tanım; en az 52 hafta, yoksa tanımsız ve t'de başlangıç olmaz). Günlük seride de haftalık seride de AYNI ölçü (kutu iki grafikte aynı fiyat yüksekliğidir).
- BAŞLANGIÇ (bölge dışındayken, t >= 20. mum): REF_t = t'den önceki 20 geçerli mumun a ortancası; KÜÇÜK(t; REF_t) ve M250_t, SW_t tanımlı ise bölge t'de başlar. Dondurulur: REF = REF_t; LIM = 2,50 x SW_t x C_t (fiyat birimi). KUTU = bölgeye giren KÜÇÜK mumların gövdeleri: lo = en düşük min(O, C), hi = en yüksek max(O, C). ilk = son = t.
- SONRAKİ MUM u (sırayla):
  (a) KÜÇÜK(u; REF) ise: lo' = min(lo, min(O_u, C_u)), hi' = max(hi, max(O_u, C_u)); hi' - lo' <= LIM ise mum kutuya girer (lo, hi güncellenir; son = u). DEĞİLSE bölge 'son' mumunda KAPANIR; arama u'dan sürer (u yeni başlangıç adayı olabilir).
  (b) KÜÇÜK değilse: C_u, [hi - LIM; lo + LIM] aralığının DIŞINDAysa bölge 'son'da KAPANIR, arama u'dan sürer. İçindeyse ve u - son >= 20 ise (20 mumdur kutuya giren küçük mum yok) bölge 'son'da KAPANIR, arama u'dan sürer. Aksi halde mum beklenir (sonradan bir küçük mum kutuya girerse aradakiler bölgenin küçük olmayan üyeleri olur; 'bir iki uzun mum bozmaz').
  Bölge kapanınca son + 1 .. u - 1 arasındaki mumlar yeniden başlangıç adayı OLMAZ. Seri biterse bölge 'son'da açık kalır (o haliyle değerlendirilir).
- BÖLGE = ilk .. son (bütün). n = son - ilk + 1; k = kutuya giren küçük mum sayısı.
- GEÇERLİ (üç şart; kapanmış ya da seri sonunda açık bölgenin son haline): (1) n >= 10; (2) k >= n / 2; (3) DİP SAVUNMASI: y = floor(n / 2); [ilk + y .. son] en düşük L >= [ilk .. ilk + y - 1] en düşük L x 0,99. v2'deki 'tırmanış / iniş' kapısı KALDIRILDI.
- ▲ = bölgenin, 'son'u o mum olan haliyle üç şartı ilk kez sağladığı küçük mum.
- BİLGİ (kapı DEĞİL; csv + sayfa notu): YUK = (hi - lo) / (SW x C_ilk); NET = (son u mumun gövde ortası ortancası - ilk u mumun gövde ortası ortancası) / (SW x C_ilk), u = max(1, floor(n / 3)); NET >= +1,00 ise not 'yukarı kayıyor', NET <= -1,00 ise 'aşağı kayıyor'; YER = (C_ilk - önceki 60 geçerli mumun en düşük L'si) / (o 60 mumun en yüksek H'si - en düşük L'si): <= 1/3 'düşüş sonrası dip', >= 2/3 'yükseliş sonrası üst bölge', arası 'orta'; küçük mum payı k / n; v2 bilgi sütunları (Bollinger bant genişliği son / ilk; önceki 60 mumun aralığı / bölgenin aralığı).
Başka şart EKLENMEZ. Gördüğün kusurlar raporda ÖNERİ'ye.

## E3. Yapay test (önce; tutmazsa DUR, beklentiyi değiştirme; EXIT 1)
Mum kurgusu: O = C = P; H = P + a / 2; L = P - a / 2; hacim 1; iş günü takvimi (haftada 5 mum). Önce 300 mum P = 100, a = 4 (haftalık mum: H 102, L 98, C 100; SW = 0,04; LIM = 2,50 x 0,04 x 100 = 10). Sonra:
 (i) ZEMİN: 30 mum P = 100, a = 1; 30 normal. Beklenti: tek geçerli bölge 301..330; n 30; k 30; YUK 0; NET 0.
 (ii) AYNI BOY: 100 normal mum. Beklenti: bölge 0, aday 0.
 (iii) AŞAĞI KAYAN: 30 mum a = 1, P = 100,0; 99,5; ...; 85,5; sonra 30 normal (P = 85,5). Beklenti: geçerli 0; 1 aday 301..321 (n 21, k 21; 22. mumda kutu 10,5 > 10 olur), 'dip savunması'ndan kalır (ilk yarı en düşük L 95,0; ikinci yarı 89,5).
 (iv) YUKARI KAYAN: 30 mum a = 1, P = 100,0; 100,5; ...; 114,5; sonra 30 normal (P = 114,5). Beklenti: 1 GEÇERLİ bölge 301..321 (n 21, k 21), NET = 7,0 / 4,0 = 1,75 ve notu 'yukarı kayıyor' (v3 yavaş tırmanışı ELEMEZ, işaretler; bu bilinen sınırdır).
 (v) İKİ PARÇA: 15 mum a = 1 (P = 100); 5 normal; 15 mum a = 1; 30 normal. Beklenti: TEK geçerli bölge 301..335; n 35; k 30.
 (vi) ÇÖKÜŞ SONRASI BÜYÜK MUM: 5 mum P = 85, 70, 55, 45, 40 ve a = 10; sonra 30 mum P = 40, a = 1,8. Beklenti: bölge 0, aday 0.
 (vii) İKİNCİ KAT: 15 mum a = 1 (P = 100); 15 mum a = 1 (P = 112); 30 normal (P = 112). Beklenti: tek geçerli bölge 301..315 (n 15, k 15); 316. mum kutuyu 12 > 10 yaptığı için bölge kapanır; 316 ve sonrası hiçbir bölgede değil.
 (viii) KAÇIŞ: 12 mum a = 1 (P = 100); 3 normal mum P = 115; 30 normal (P = 115). Beklenti: tek geçerli bölge 301..312 (n 12, k 12); 313. mumun kapanışı 115 > lo + LIM = 110 olduğu için kapanır.
 (ix) KESME: (v) serisinde t = 301..365'in HEPSİNDE: seri t'de kesilince durum (bölge açık mı; ilk; son; n; o anki geçerlilik) tam seride t anında kaydedilen durumla aynı (fark 0); 'bölgenin son halinden okuyan' sızıntılı kopyada fark > 0 (en az t = 316..320).

## E4. Koşu
E4.1 TEHOL günlük + haftalık (v2 §2 verisi, aynı düzeltme): bölge listesi; özet; aday tablosu (hangi şarttan kaldı). Cemal'in 13 işaretiyle karşılaştırma (kucuk_mum_ornekler.json `cemal_bollinger_2026_12_07` 12 satır + TEHOL_B02 2024-10-07..2024-12-13): her öğe için kendi periyodunda VE öteki periyotta geçerli v3 bölgesiyle kesişen mum / öğe mum; kesişen bölgenin uçları; kesişme yoksa aralıktaki aday ve neden.
E4.2 YENİ 6 HİSSE (hiç bakılmamış): v2 §2'deki evren, dışlama ve sıra AYNI (tohum 20261207 permütasyonu); 14. işte alınan 6 hisse (KFEIN, ASUZU, TCELL, ISFIN, HEDEF, YBTAS) de dışlanır; sıradaki hisselerden en az 750 geçerli günlük mumu olan ilk 6 (en çok 20 deneme). Veri düzeltmesi kuralı v2 §2 ile aynı. Günlük + haftalık bölge listesi; özet tablo.
E4.3 ÖNCEKİ 6 HİSSE (14. işin fiyat dosyası <scratchpad>/oneri_zemin/zemin/fiyat_zemin.pkl; yeniden indirme yok): v3 bölge listesi; v2 ile yan yana özet (bölge sayısı, en uzun bölge n; ISFIN 426 mumluk bölgeye ne oldu).
E4.4 KESME: TEHOL ve bir yeni hissede, her periyotta 50 rastgele t (fark 0).
E4.5 TABAN: TEHOL günlük b sırası karıştırılmış kopya (tohum 7): geçerli bölge payı.

## E5. Gösterim (v2 §6 çizim dili: doğrusal eksen, gri Bollinger(20, 2), y sınırı mumlardan, yakın plan = bölgeden önceki 60 mum (günlükte 90) .. bölgenin SON mumu, sonrası çizilmez)
- Turuncu dikdörtgen: yatayda ilk .. son; düşeyde bölgenin KÜÇÜK mumlarının [en düşük L; en yüksek H] aralığı (küçük olmayan üyeler kutudan taşabilir). Büyük numara; ▲.
- Başlık: "<no> · <hisse> · <periyot> · <n> mum (küçük <k>)". Alt satır: tarih aralığı + YER notu ('düşüş sonrası dip' / 'orta' / 'yükseliş sonrası üst bölge') + varsa 'yukarı kayıyor' / 'aşağı kayıyor'.
- PDF: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V3_2026-12-07.pdf. Kapak: soru "Turuncu bölge senin gözünle çöl zemini mi? OLMAYANLARIN numarasını yaz."; tanım beş satır düz dille (1: mum, hemen önceki 20 mumun yarısından ve hissenin kendi normalinden küçükse bölge başlar; 2: küçük mumların gövdeleri tek bir alçak kutuya sığdıkça bölge sürer, kutu en çok iki buçuk normal haftalık mum yüksekliğinde; 3: araya giren büyük mumlar fiyat kutudan çıkmadıkça bozmaz; 4: en az 10 mum, en az yarısı küçük, dip savunulmuş; 5: yukarı kayan bölge elenmedi, sayfada 'yukarı kayıyor' diye yazıyor); "Çalışma örneğidir, onay seti değildir; sayfalar bölgenin son mumunda kesik."
  BÖLÜM 1 TEHOL (T1..): haftalık geçerli bölgeler (en yeni 6) + günlük geçerli bölgeler (ilk mumu 2024-01-01 ve sonrası; en yeni 8); Cemal'in iki tarihli kutusu (2024-10-07..2024-12-13; 2026-01-30..2026-04-03) kesişen sayfalarda ince mavi kesik çerçeve.
  BÖLÜM 2 YENİ 6 HİSSE (N1..): hisse başına son mumu 2026-08-31 ve öncesi olan EN YENİ 2 günlük + EN YENİ 1 haftalık geçerli bölge (yoksa atla).
  BÖLÜM 3 ÖNCEKİ 6 HİSSE (M1..): hisse başına son mumu 2026-08-31 ve öncesi olan EN YENİ 1 günlük geçerli bölge (yoksa atla).
- Levhalar (4'er sayfa): <KM_SCR>/zemin3/levha_ZEMIN3_NN.png. PDF metninde e-posta / kullanıcı adı / getiri sözü olmadığını tara.

## E6. Çıktı
- Kod (YENİ dosya; kucuk_mum_zemin.py DEĞİŞTİRİLMEZ, import edilebilir): arastirma_cikti/oneri/kucuk_mum_zemin3.py; komutlar `test`, `indir`, `kos`, `pdf`. KM_SCR=<scratchpad>/oneri_zemin (alt klasör zemin3/).
- arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V3_2026-12-07.md (yapay test; TEHOL listesi + 13 işaretle karşılaştırma; yeni 6 ve önceki 6 hisse özeti; v2 / v3 yan yana; kesme; taban; veri düzeltmeleri; KONTROL LİSTESİ; HATA; ÖNERİ) ve kucuk_mum_zemin_v3_2026-12-07.csv (bütün geçerli bölgeler + bilgi sütunları).
- <KM_SCR>/zemin3/BITTI_ZEMIN3.md (EN SON; en fazla 70 satır): EXIT kodları, sha256'lar, yapay test (9 beklenti), TEHOL geçerli bölgeler (uçlar, n, k, YUK, NET) + 13 işaretle karşılaştırma (öğe öğe tek satır), yeni 6 hissenin adları ve özet tablosu, önceki 6 hisse v2 / v3 özeti, veri düzeltmeleri, kesme, taban, PDF sayfa listesi (no -> hisse, periyot, tarih aralığı, n, k, YER, kayma notu), levha yolları.

## E7. Yasaklar
v2 §8 aynen. Ek: kucuk_mum_zemin.py ve 14. işin çıktıları (md, pdf, csv) DEĞİŞTİRİLMEZ; KUCUK_MUM_ZEMIN_GOZ_2026-12-07.md'ye DOKUNMA.
