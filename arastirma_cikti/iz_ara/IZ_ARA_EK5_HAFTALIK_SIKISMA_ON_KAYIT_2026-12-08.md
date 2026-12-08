# İZ ARAMA DEVRİ 1f — EK ÖN KAYIT 5 (8 Aralık 2026): HAFTALIKTA BOLLINGER SIKIŞMASI + ÜST-ORTA BANT ARASI KONUM

Bu ek IZ_ARA_IS_TANIMI_2026-12-07.md'nin devamıdır; oradaki ORTAK KURALLAR (yasaklar, ağ, sıra, kontrol kapısı K1-K14, dil) aynen geçerlidir. Ölçümden ÖNCE commit edilir; tanım, eşik ve yön sonuca göre değişmez. Uygulanamayan şey "UYGULANAMADI + neden" diye yazılır.

## Neden
Cemal, 8 Aralık 2026, ASPN haftalık grafiğiyle (imleç 5 - 12 Nisan 2026 haftası): "Bu haftalık mumlarda bu denli çok bolingerin daralması ve üst ve orta band arasında kaldıktan sonra yüzde yüz yükseliş gelmiş bunuda ayrıca araştır". Ölçülmemiş bir tezdir: Ç348 yalnız bölge tespitiydi (sonrası ölçülmedi); Ç358 başka bir tanımdı (küçük mum bölgesi). Soru: haftalık Bollinger bandı hissenin kendi geçmişine göre çok daralmışken ve fiyat haftalarca orta ile üst bant arasında kapatırken, sonrası aynı bağlamdaki benzer hisselerden iyi mi; ikiye katlama olasılığı artıyor mu? Devrin 24. (H1) ve 25. (H2) sınamalarıdır.

## Cemal'in örneği (ana model ölçtü; Yahoo, düzeltilmemiş; BİLİNEN CEVAP)
ASPN haftalık (Cuma kapanışlı hafta; Bollinger 20 hafta, 2 sapma, ana kütle sapması):
- 2026-04-10 haftası (Cemal'in imleci): orta 3,33; üst 3,84; alt 2,82 (uygulamadaki sayılarla aynı); bant genişliği 0,31; bu genişlik son 52 haftanın en dar %4'ünde; kapanış 3,34. Son üç haftanın (27 Mart, 3 Nisan, 10 Nisan) kapanışı orta ile üst bant arasında: S olayı İLK KEZ bu hafta ateşler.
- 2026-04-03 ATEŞLEMEZ (20 Mart kapanışı 3,06 orta bandın altında); 2026-03-13 ATEŞLEMEZ (bant geniş: 1,21; son 52 haftanın %63'ünde).
- 2026-05-01: kapanış 4,27 > üst bant 4,04 (kırılım; bilgi kolu B5 ateşler). Sonrası (gösterim): 29 Mayıs kapanışı 6,40; en yüksek 8,10 (7 Ağustos haftası).
- Kapı: kod, ayrı indirilen ASPN serisinde (Yahoo, 2022-06-01 .. 2026-12-08; IA_SCR/sikisma/aspn.csv) bu cevapları vermezse ölçüm KOŞMAZ. Tanım ASPN'ye bakılarak yazıldı: ASPN ölçüm örnekleminden ÇIKARILIR, sayıları ayrı yazılır.

## Sabit tanımlar
- Haftalık mum: düzeltilmiş (bölünme + temettü) günlük seriden Cuma kapanışlı hafta (açılış = ilk geçerli gün açılışı, kapanış = son geçerli gün kapanışı, en yüksek / en düşük, hacim toplamı). Geçerli gün: hacim > 0 ve en yüksek > en düşük; geçerli hafta: en az 1 geçerli gün.
- Bollinger(20; 2; ana kütle sapması) haftalık kapanıştan: ORTA, ÜST, ALT. GENİŞLİK BW = (ÜST - ALT) / ORTA.
- SIKIŞMA(t): son 52 haftanın (t dahil) BW değerleri içinde BW(t)'den küçük ya da eşit olanların payı <= 0,10 (52 BW değeri dolmadan olay yok).
- KONUM(t): t-2, t-1, t haftalarının her birinde ORTA <= kapanış <= ÜST.
- BİRİNCİL OLAY S: SIKIŞMA(t) VE KONUM(t). Tekilleştirme: aynı hissede bir olaydan sonraki 15 hafta içinde yeni olay yok (olay = şartın ilk tuttuğu hafta).
- Evren ve dönem: ABD = SCR/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl (3.749 yaşayan hisse; 2013 .. 2026-08-31); AVRUPA = /tmp/veri/V_AVR.pkl (581 hisse; işlem değeri Kur ile EUR; 2026-08-31'de kesilir). Likidite (t haftasında): son 20 işlem gününün günlük işlem değeri ortancası >= 1 M$ (AVR 1 M EUR) ve kapanış >= 1. Hücreler: ABD 2014-17, 2018-22, 2023-26; AVR 2016-19, 2020-22, 2023-26. BIST ölçülmez.
- Giriş = t+1 haftasının açılışı.
- H1 (KARAR ÖLÇÜSÜ; yapı ölçümü, 15 haftalık mum): z = ln(kapanış(t+15) / açılış(t+1)) / (s52 x kök 15); s52 = t'ye kadar son 52 haftalık getirinin standart sapması; M2r = z'nin kendi eşleri içindeki yüzdelik sırası - 0,50. Yön: YUKARI. Anlamlı etki +0,10. t+15. hafta 2026-08-31'i aşıyorsa olay ölçülmez.
- H2 (SAĞ KUYRUK; Cemal'in "%100" sözü): D2X = [giriş sonrası 26 hafta içinde en yüksek haftalık kapanış >= 2 x giriş olan olay payı] - [aynı pay, eşlerde; olay başına eş payının ortalaması]; D05 = aynı fark "en düşük haftalık kapanış <= 0,5 x giriş" için. 26. hafta kesiği aşıyorsa olay H2'de ölçülmez.
- Eş (aynı bağlamdaki ikiz): aynı pazar, aynı hafta, likit, aynı s52 beşte biri, KONUM(t) tutuyor, SIKIŞMA yok (pay > 0,25), önceki 15 haftada S olayı yok. En az 5 eş; yoksa komşu oynaklık dilimi eklenir; yine yoksa olay atılır (sayısı yazılır).
- İstatistik: küme = giriş ayı; bootstrap 2.000; birleşik = bütün hücreler, olay ağırlıklı.

## Sıra (değişmez)
1. Kontrol kapısı (IZ_ARA_SIKISMA_KONTROL.md). 2. ASPN bilinen cevap kapısı. 3. Olay tablosu (getiri okunmadan; pazar x hücre sayıları; atılanlar) + kimlik kopyası (IA_SCR/sikisma/olay_S_kimlik.csv: yalnız pazar, sembol, t). 4. Sentetik test: gömülü olay yakalanır; üç negatif (sıkışma var, kapanışlar orta bandın altında; konum var, bant geniş; konum yalnız 2 hafta) yakalanmaz; kesme testi (rastgele 200 olayda t'den sonrası silinince olay aynı). 5. PL1: her olay yerine aynı hafta kendi eş havuzundan rastgele hisse, aynı ölçüler, 200 tekrar; TEMİZ = H1'de |ortalama M2r| <= 0,005 ve "alt uç > 0" payı <= %10; H2'de |ortalama D2X| <= 0,5 puan ve "alt uç > 0" payı <= %10. 6. Kalibrasyon: H1 için PL1 olaylarına +%5 ve +%10 (15 haftada) gömülür; H2 için +3 ve +5 puanlık ikiye katlama payı gömülür; yakalama ve yanlış alarm oranları. 7. PL2: aynı hisse, olaysız rastgele hafta (KONUM tutuyor; hissenin her olayından en az 30 hafta uzak); "gerçek - PL2". 8. Gerçek ölçüm BİR KEZ. 9. Olasılık tablosu, portföy, bilgi kolları. 10. Rapor.

## Karar şartları (H1 ve H2 ayrı ayrı; ajan önerir, ana model verir)
(a) birleşik ölçünün (H1: M2r; H2: D2X) ay kümeli %95 alt ucu > 0; (b) n >= 30 olan hiçbir hücrede üst uç < 0; (c) PL1 temiz; (d) gerçek - PL2 farkının alt ucu > 0; (e) KULLANILABİLİRLİK: ham getiride (H1: 15 hafta; H2: 26 hafta) olay - eş ortalaması farkının ay kümeli alt ucu > 0 VE olay ortancası > 0 VE 10 yuvalı portföy (giriş t+1 açılışı; H1'de 15, H2'de 26 hafta tut; yuva doluysa olay atlanır) toplam getirisi, her olay yerine aynı hafta eş havuzundan rastgele hisse alınan 200 portföyün %90'ından büyük (ayrıca olay sırası karıştırmalı aralık); (f) en kalabalık takvim ayı çıkınca birleşik ölçünün işareti aynı VE en büyük 10 olay çıkınca ham fark işareti aynı; (g, yalnız H2) D05 üst ucu <= +2 puan (yarıya inme payı artmıyor).

| Durum | Etiket |
|---|---|
| (c) HAYIR | ÖLÇÜLEMEDİ (CETVEL KUSURLU); öteki şartlara bakılmaz |
| (a), (b), (d), (e), (f) [H2'de ayrıca (g)] hepsi EVET | ADAY (Avrupa ölçülemediyse ABD-ADAY); iz için ileri test |
| (a) ve (b) EVET; kalanlardan en az biri HAYIR | H1: GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL; H2: OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL (kalan şart yazılır) |
| (a) EVET; (b) HAYIR | TUTMADI (bir dönemde açıkça ters) |
| (a) HAYIR; birleşik üst uç < 0 | TERS (yeni iddia; ayrı ön kayıt ister) |
| (a) HAYIR; H1'de 0 <= üst uç < +0,10; H2'de 0 <= üst uç < +5 puan | TUTMADI (o büyüklükte üstünlük yok) |
| (a) HAYIR; üst uç daha büyük | ÖLÇÜLEMEDİ |

## Olasılık tablosu (olay / eş yan yana; mutlak paylar)
15 haftada: önce +%20 gören, önce -%20 gören, hiçbiri; 15. hafta getirisinin ortalaması, ortancası, artıda biten pay. 26 haftada: +%50 gören, +%100 gören, -%30 gören, -%50 gören; 26. hafta kapanışına göre ikiye katlamış / yarıda. 52 haftada (verisi yeten): +%100 gören, -%50 gören. Olaydan sonraki 8 hafta içinde ilk kırılım: üst bandın üstünde kapanış / alt bandın altında kapanış / hiçbiri (pay). Yönsüz hareket: |z| ortalaması olay / eş.

## Bilgi kolları (karar değil; her biri n, M2r ve aralığı, D2X ve aralığı, ham 15 hafta olay / eş)
B1 konum süresi 1 hafta ve 5 hafta. B2 sıkışma eşiği: pay <= 0,05; son 104 haftaya göre pay <= 0,10; mutlak BW < 0,15, 0,15-0,30, > 0,30. B3 ayrıştırma: yalnız sıkışma (SIKIŞMA var; son üç kapanış ORTA'nın altında) ve yalnız konum (KONUM var; SIKIŞMA yok; kendi eşi = aynı hafta, aynı oynaklık dilimi, olaysız sıradan hisse): sıkışmanın ve konumun ayrı katkısı; ayrıca S olaylarının sıradan hisselere (aynı hafta, aynı oynaklık dilimi, koşulsuz) göre M2r'si. B4 düşüş sonrası dip: kapanış / son 104 haftanın en yüksek kapanışı <= 0,5 olan (ASPN türü) / olmayan. B5 kırılım onayı: S olayından sonraki 8 hafta içinde kapanış ÜST'ün üstüne çıkan ilk hafta = olay SK; giriş sonraki hafta açılışı; eş = aynı hafta, aynı oynaklık dilimi, o hafta ÜST'ün üstünde kapatan sıkışmasız hisse. B6 son 4 hafta hacmi / önceki 20 hafta ortalaması < 0,75, 0,75-1,25, > 1,25. B7 kapanış 50 haftalık ortalamanın üstünde / altında; 200 haftalık ortalamanın altında. B8 işlem değeri >= 5 M$. B9 (ABD; IA_SCR/veri/eylem.parquet ve sec_bildirim.parquet uygunsa) kaçınma işareti olan (son 500 günde ters bölünme ya da son 250 günde geç bildirim) / olmayan. Bilgi kolundan seçilen sayı sonuç değildir.

## Çıktılar
- Ölçüm: arastirma_cikti/iz_ara/iz_ara_sikisma.py (tek dosya; test / kos; ortak cetvel modülü DEĞİŞTİRİLMEZ, haftalık cetvel kendi dosyanda), IZ_ARA_SIKISMA_KONTROL.md, IZ_ARA_SIKISMA_RAPOR.md (BULGU TABLOSU: pazar x hücre n; H1 ve H2 birleşik ölçü, aralık, p; hücreler; PL1; kalibrasyon; gerçek - PL2; ham getiri olay ortalama / ortanca, eş ortalaması, fark ve aralık; portföy; şartlar tek tek EVET / HAYIR; önerilen etiketler; olasılık tablosu; bilgi kolları; ASPN kapısı ve ASPN'nin kendi sayıları; SINIRLAR; HATA), iz_ara_sikisma_sonuc.json. Satır dosyaları IA_SCR/sikisma/ (repoya girmez).
- Denetçi (bağımsız; raporu ve ölçüm kodunu OKUMAZ; yalnız bu ön kayıt, iş tanımı, ham paneller ve kimlik kopyası): kendi koduyla (iz_ara_sikisma_denetim.py) (1) ASPN cevapları; (2) S olay listesini ham veriden kendisi kurar, kimlik kopyasıyla karşılaştırır; (3) H1 ve H2 birleşik ölçüleri, hücreleri ve ham farkı yeniden hesaplar; (4) geleceğe bakma: bant, pay ve s52 yalnız t'ye kadar mı, giriş t+1 açılışı mı, kesme testi; (5) çürütme: en kalabalık ay hariç, en büyük 10 olay hariç, yalnız >= 5 M$ evren, eş havuzu "sıradan hisse" olunca, bölünme haftalarında sahte hareket; (6) şartlar ve etiketler; sonuç json'u EN SON açılır. Çıktı: IZ_ARA_SIKISMA_DENETIM.md, iz_ara_sikisma_denetim.json. Ayrıştığı her sayı HATA başlığında.

## Sınırlar (rapora aynen yazılır)
ABD evreni yalnız yaşayan hisselerdir (batanlar yok: yarıya inme ve sıfırlanma payı eksik ölçülür; 26 ve 52 haftalık satırlarda etkisi daha büyük). Avrupa yalnız bugünün endeks üyeleri. Sıkışma payı hissenin kendi geçmişine göredir: sert düşüşten 20 hafta sonra bant kendiliğinden daralır (ASPN böyle); bu yüzden B4 ayrı yazılır. Eşikler (0,10; 3 hafta; 52 hafta) ana modelce ASPN'ye bakılarak yazıldı; Cemal itiraz ederse değişir. Maliyet düşülmedi. Sonuç bir olasılık tablosudur; öneri değildir.
