# İŞ TANIMI: Bollinger kuralı PARA HESABI — 1.000 $, 10 yuva x 100 $, kârın yarısı depoya (10 Aralık 2026)

Tür: BİLGİ / gösterim (dolar muhasebesi). Yeni sinyal sınaması DEĞİLDİR; hüküm, aday, öneri üretmez. Kural ailesi Ç386 - Ç390'da ölçüldü;
burada aynı işlemler Cemal'in para kuralıyla dolara çevrilir. Tanımlar sonuç görülmeden bu dosyada sabitlendi.

## Cemal'in sözü (10 Aralık 2026)
"Bu çok iyi her 12 günde karlı bir işlem zararına kslsn işlemlerde ki zararı da kapatır karada geçer yıl boyunca bin dolara 100 lik 10 hise İle alım
yapıldığında yıl sonunda kar zararı ve her kazanılan 200 doların 100 işlem yapılmadan depo atmak diger 100 dolar ile tekrâr hise apmak devreye sokmak
yılda ne olur merak ettim tamamıyla lstm makina bırakmak ama insan psikolojisi yok işin içinde"

Ana modelin okuması (Cemal itiraz ederse değişir): başlangıç 1.000 $; her alım 100 $; aynı anda 10 hisse (10 yuva); kural tamamen mekanik.
Gerçekleşen net kâr biriktikçe her 200 $'ın 100 $'ı DEPOYA gider (bir daha işleme girmez), öteki 100 $ ile YENİ BİR YUVA açılır (11., 12. ...).
'LSTM'e bırakmak' = yuva darken hangi adayın alınacağını makinenin puanı seçer (insan seçimi yok).

## Veri (yalnız okuma; hepsi hazır)
- SCR = /tmp/claude-0/s/332912054668/scratchpad ; IA_SCR = $SCR/iz_ara
- İşlemler (kural Ç386 SIKI; ayar 20, 2; stop yok; ABD; giriş 2014-01 .. 2026-05; 129.768 işlem): $SCR/iz_ara/t7b/islem_C1.parquet
  sütunlar: sembol, sinyal_gunu, giris_gunu, cikis_gunu, giris, cikis, r, sure, acik, j (panel sütunu), t (sinyal günü satırı), g (giriş günü satırı), x (çıkış günü satırı).
  Giriş = g günü AÇILIŞI; çıkış = x günü AÇILIŞI (üst banda temastan sonraki açılış); acik = veri sonunda kapanmamış (son kapanışla değerlenmiş).
- Panel: $SCR/iz_ara/cetvel/panel.npz (AO düzeltilmiş açılış, ACf düzeltilmiş kapanış (ileri doldurulmuş), gec geçerli bar) + panel_meta.json (tarih, sem); evren $SCR/iz_ara/cetvel/kova_500000.npz ('ev').
- Makine puanları (Ç387; eğitim 2014-19, sınama 2021-26): $SCR/iz_ara/t7m/tahmin.parquet (i, sembol, sinyal_gunu, bolme, tahmin_M-B (ağaç), tahmin_M-C (LSTM), secilen_*).
  İşlem dosyasıyla eşleme (sembol + sinyal_gunu) kodu arastirma_cikti/iz_ara/iz_ara7_makine.py okunarak kurulur; eşleşmeyen satır sayısı raporda yazılır.
  Makine kolu YALNIZ bolme == sınama (giriş 2021-01-04 ve sonrası) işlemlerinde koşar; eğitim döneminde makine sonucu YAZILMAZ (ezber).
- Kıyas 'hep tut': arastirma_cikti/iz_ara/iz_ara7_boll.py b7_hep_tut_L (SCR ve IA_SCR ortam değişkenleriyle içe aktarılabilir) ya da aynı tanım panelden:
  evrendeki bütün hisseler eşit ağırlık, günlük. Hangi yol kullanıldıysa raporda yazılır.

## Para kuralı (tek işlev; bütün kollar aynı işlevi kullanır)
Durum: nakit (işlem hesabı), açık pozisyonlar, yuva sayısı N (başlangıç 10), depo D (başlangıç 0), kâr havuzu H (başlangıç 0).
Her işlem günü d, sırayla:
1. ÇIKIŞLAR (x == d): tahsilat = 100 x (1 + r) x (1 - 0,002) [tur başına %0,2 maliyet; B7_MALIYET ile aynı]. Nakit += tahsilat; H += tahsilat - 100.
2. DEPO KURALI (koluna göre): 
   - V0 SABİT: hiçbir şey yapılmaz (N hep 10; kâr nakitte bekler, yeniden yatırılmaz).
   - V1 CEMAL (birincil): H >= 200 oldukça: H -= 200; nakit -= 100; D += 100; N += 1.
   - V2 HEPSİ YENİDEN: H >= 100 oldukça: H -= 100; N += 1 (depo yok).
3. GİRİŞLER (g == d): boş yuva = N - açık pozisyon sayısı. Adaylar = o gün girişli işlemler. Alım ancak boş yuva VARSA ve nakit >= 100 ise; her alım tam 100 $.
   Aday sayısı boş yuvadan çoksa SEÇİM: (R) rastgele sıra (tohumlu); (M-C) LSTM puanı büyükten küçüğe; (M-B) ağaç puanı büyükten küçüğe.
   Zarar yüzünden nakit 100 $'ın altındaysa yuva boş bekler (eksik alım yapılmaz).
Değerleme (herhangi bir gün sonu Y): toplam = nakit + D + açık pozisyonların değeri (100 x ACf[Y, j] / AO[g, j]); açık pozisyona maliyet yazılmaz.
Kesme: seçim yalnız o güne kadarki bilgiyi kullanır (rastgele sıra ya da sinyal günü puanı); r ve çıkış günü seçimde KULLANILMAZ.

## Koşular
A. TAKVİM YILI (her yıl sıfırdan 1.000 $): 2014, 2015, ..., 2025 (tam yıl) + 2026 (2 Ocak .. 31 Ağustos; 'kısmi' diye işaretli). Başlangıç = yılın ilk işlem günü;
   o günden önce girilmiş işlemler alınmaz; yıl sonunda açık pozisyon yıl sonu kapanışıyla değerlenir. Kollar: V0-R, V1-R, V2-R (her biri 500 tohum);
   2021+ yıllarda ayrıca V1-(M-C) ve V1-(M-B) (seçim belirlenimci; eşit puanda tohumlu rastgele).
   Her yıl x kol için (500 tohumun ortancası ve %5 - %95): yıl sonu toplam $ ve kâr / zarar $; işlem sayısı; kârlı işlem sayısı ve payı; kârların toplamı $, zararların toplamı $;
   en büyük tek işlem zararı $; yıl içinde toplamın gördüğü en düşük değer $ (gün sonu değerlemesiyle); yıl sonunda D ve N; yuvaların ortalama doluluk payı;
   zararda biten tohum payı. Kıyas: aynı 1.000 $ aynı yıl 'hep tut' (evren eşit ağırlık).
B. SÜREKLİ KOŞU: (B1) 2014-01-02 .. 2026-08-31 ve (B2) 2021-01-04 .. 2026-08-31; kollar V0-R, V1-R, V2-R (500 tohum); B2'de ayrıca V1-(M-C), V1-(M-B).
   Çıktı: her yıl sonu toplam / D / N / işlem hesabı; dönem sonu toplam, yıllık bileşik getiri (toplam üzerinden), D, N; en büyük düşüş (tepeden dibe, $ ve %); 'hep tut' kıyası.
C. YUVA ARİTMETİĞİ (Cemal'in 'her 12 günde kârlı bir işlem zararı kapatır' sözü için; A'nın V0-R kolundan, yıllar birleşik ve 2021-26 ayrı):
   bir yuvanın yılda yaptığı işlem sayısı (ortalama); bunların kaçı kârlı; kârlı işlemin ortalama $ kazancı, zararlı işlemin ortalama $ kaybı; maliyet $; yuva başına yıllık net $.
D. DUYARLILIK (yalnız V1-R, koşu A ve B2): maliyet 0 ve %0,5 (küçük hesapta 100 $'lık alımın gerçek maliyeti daha yüksek olabilir).

## Sınamalar (kos'tan önce; `test` komutu; hepsi geçmeden kos çalışmaz)
T1 elle hesap: 3 - 4 yapay işlemle (ör. +%10, -%20, +%150) nakit / H / D / N adım adım elle yazılan beklentiyle aynı (V0, V1, V2).
T2 korunum: her gün sonu nakit + D + pozisyon maliyetleri = 1.000 + gerçekleşen net kâr / zarar toplamı (kuruş hatası < 1e-6).
T3 kesme: r ve x sütunları giriş günündeki seçimden SONRA karıştırılınca (aynı tohum) seçilen işlem kümesi değişmiyor.
T4 sıfır getiri: bütün r = 0, maliyet 0 -> toplam hep 1.000; maliyet %0,2 -> toplam = 1.000 - 0,2 x işlem sayısı.
T5 eşleme: makine puanı eşleşen sınama işlemi payı; < %99 ise dur ve raporla.
T6 tutarlılık (bilgi, kapı değil): V0-R 2021-26 yıllık ortalama kâr / 1.000, Ç389 taban portföyünün (yılda yaklaşık %4 - 5; bileşik ve yuva tanımı farklı) birkaç puan yakınında mı; değilse nedeni raporda.

## Teslim
- Kod (tek dosya): arastirma_cikti/iz_ara/iz_ara7_para.py ; komutlar `test`, `kos` ; python -I ile koşar; tam hata yakalama + loglama; ortam: SCR, IA_SCR.
- Sonuç: arastirma_cikti/iz_ara/iz_ara7_para_sonuc.json (bütün tablolar) ve arastirma_cikti/iz_ara/IZ_ARA7_PARA_RAPOR.md (kısa: tablolar + SINIRLAR + KONTROL LİSTESİ + HATA başlıkları).
- Satır düzeyi (repoya GİRMEZ): $SCR/iz_ara/t7p/ altında tohum x yıl x kol tablosu (parquet) ve V1-R tohum 0'ın işlem günlüğü (2024 yılı ve B2): gün, işlem, tahsilat, nakit, H, D, N.
- Raporda düz dil; 'kesin', 'garanti', öneri dili yok. Karar etiketi yazılmaz (BİLGİ).

## Sınırlar (raporda yazılır)
Yalnız ABD; yalnız bugün yaşayan hisseler (batanlar yok: gerçek zarar daha büyük olabilir); kesirli pay alınabildiği ve emrin açılış fiyatından dolduğu varsayılır;
maliyet tur başına %0,2 (100 $'lık alımda en az komisyon varsa gerçek maliyet daha yüksek); vergi yok; 2014-19 makinenin eğitim dönemidir (makine kolu orada yazılmaz).

## Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/skills/ ve arastirma_cikti/oneri/kucuk_mum_ornekler.json dosyalarına DOKUNMA (yalnız ana model yazar).
- Mevcut hiçbir dosyayı değiştirme; yalnız yukarıdaki üç yeni dosyayı yaz. Commit / push YAPMA. Veri indirme YOK (ağ kullanılmaz). /root/.kasa açılmaz, KASA.py çağrılmaz.
- Ham veri, model dosyası, parquet repoya girmez. Anahtar / e-posta hiçbir dosyaya yazılmaz.
- Bulduğun her hata (bu iş tanımındaki kusur dahil) raporda 'HATA' başlığıyla ayrı listelenir; tanımı sessizce değiştirme: sapma varsa 'SAPMA' diye yaz.

## Ön uçuş kontrolü (rapora 'KONTROL LİSTESİ' tablosu olarak EVET / UYGULANMAZ + kanıtla doldur)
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
