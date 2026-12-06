# İŞ TANIMI: KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ (yeni hisseler, üç kol) - 6 Aralık 2026 gece

Cemal (6 Aralık 2026 gece, kesme denetiminden sonra): "Şimdi kod gerçekten bu kutuları doğru buluyor mu, nasıl öğreneceğiz; yani şimdiye kadarki kutular iyi, sonrasında keskin fiyat hareketi var."

Yol iki adımdır (CLAUDE.md 'Tespit geçerliliği' SIRA 4 ve 5). Bu iş YALNIZ 1. adımdır:
1. KÖR ONAY: kodun (YK4) bulduğu kutular, kural yazılırken HİÇ BAKILMAMIŞ hisselerde, adsız ve sonrası gösterilmeden Cemal'e sorulur (✓ / ✗). Araya kodun 'kutu yok' dediği rastgele pencereler karışır.
2. SONRASI ÖLÇÜMÜ (bu işte YOK; ancak 1. adım geçerse, ayrı ön kayıtla): kodun kutuyu gördüğü haftadan sonraki hareket, eş kontrollerden büyük mü.

Bu işte getiri, isabet, 'sonrasında ne oldu' ÖLÇÜLMEZ, HESAPLANMAZ, YAZILMAZ; sayfalarda ve raporda gösterilen haftadan sonraki hiçbir bar olmaz.

Başlamadan önce: `python IZ_KARNE.py kontrol istanimi` çıktısını (K1-K14) oku; tabloyu arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_KONTROL.md dosyasına EVET / UYGULANMAZ + kanıtla doldur; `kos` başında `IZ_KARNE.ik_kontrol_kapisi(yol)` çağrılır. Raporda KONTROL LİSTESİ ve HATA başlıkları zorunlu.

## 0. Ortam
- KM_SCR (bu iş için YENİ kök; eskisine yazma): /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_kor ; iş dosyaları KM_SCR/kor/ altında.
- ESKİ kök (yalnız OKU; hiçbir dosyası değişmez): .../scratchpad/oneri/yuruyen/fiyat_uzun.pkl (yalnız sembol ADLARI dışlama listesi için okunur). .../oneri/yuruyen/anahtar.json AÇILMAZ.
- Tek yeni kod dosyası: arastirma_cikti/oneri/kucuk_mum_kor_set.py (komutlar: `indir`, `kos`, `kesme`, `pdf`). Dedektör YENİDEN YAZILMAZ: kucuk_mum_yuruyen modülü içe aktarılır (yr_gunluk, yr_haftalik, yr_yuru, yr_donemler, yr_karar ...). kucuk_mum_yuruyen.py, kucuk_mum_kesme_denetim.py ve mevcut csv / md / pdf / json dosyaları DEĞİŞMEZ; modülün yr_kos / yr_pdf / yr_indir işlevleri ÇAĞRILMAZ (repo dosyalarına yazarlar).
- Ağ: Yahoo (modülün kullandığı yolla; ad çevirisi _yr_yahoo_ad). Engel dolanılmaz; TLS doğrulaması kapatılmaz. Ham fiyat yalnız KM_SCR'de durur, repoya girmez.

## 1. Hisse seçimi (kutulara BAKILMADAN; kural koşudan önce sabit)
- Havuz BIST: sektor_BIST.csv `sembol`. Havuz ABD: sektor_ABD.csv `sembol` (sektörü boş olmayanlar).
- DIŞLANANLAR (Cemal'in gördüğü ya da kural yazılırken bakılan adlar): (a) eski fiyat_uzun.pkl'deki bütün semboller; (b) kucuk_mum_ornekler.json ve arastirma_cikti/col_qwen/CEMAL_BOLGELER.json içinde geçen semboller; (c) arastirma_cikti/oneri/ altındaki kucuk_mum_*.csv dosyalarında geçen bütün semboller; (d) DGXX, QMLS, YEOTK, BINBN, KETLV, PAPIL, TERA, LMB, DCTH, FDS, IMMX, CF, TGSAS.
- Sıra: pazar başına `random.Random(20261206).shuffle(sorted(havuz))`. Sırayla indir (2013-01-01 .. 2026-12-04). UYGUN = indirme başarılı VE 2026-05-29'a kadar en az 261 geçerli haftalık bar. Pazar başına ilk 20 UYGUN hisse alınır.
- İki pazarın toplamında SIKI (0,75) dönem sayısı (▲ = T_ilk, 2016-01-01 .. 2026-05-29 arasında) 24'ten azsa pazar başına 10'ar hisse eklenir (en çok 60); yine azsa dur ve raporla.
- Deneme / başarı / uygun sayıları rapora yazılır. Bir pazarda indirme başarısı < %80 ise dur.

## 2. Kutular ve kesme
- Her hisse: modülün boru hattı (günlük -> haftalık -> yürüyüş -> dönemler), iki eşik (0,75 SIKI; 1,00 GEVŞEK). Dedektör ve eşikler DEĞİŞMEZ.
- Sayfada gösterilen kutu = kodun kutuyu İLK gördüğü haftadaki (▲ = T_ilk) pencere (başı .. ▲). Bu pencere, ham günlük verinin ▲ haftasının son gününden sonraki bütün satırları SİLİNEREK yeniden hesaplanır; tam koşudaki ▲ kararıyla aynı olmalı.
- `kesme` komutu (EXIT 0 olmadan pdf üretilmez): (i) 32 sayfanın hepsi: fiziksel kesik veriden karar = tam koşu kararı; kutu sayfalarında bir önceki hafta 'kutu yok'; kontrol sayfalarında gösterilen haftada ve önceki 13 haftada iki eşikte de 'kutu yok'; (ii) tohumlu rastgele 8 uygun hissede (4 + 4) BÜTÜN haftalar, iki eşik: fark 0; (iii) 32 sayfanın kararları kucuk_mum_kesme_denetim.py içindeki BAĞIMSIZ dedektörle (B; içe aktararak, o dosyayı değiştirmeden) de aynı. Uyuşmazlık varsa set üretilmez; hafta, neden raporlanır (sembol adı yalnız HATA bölümünde, sayfa numarası verilmeden).

## 3. Sayfa seçimi (tohum 20261206; 32 sayfa; kollar önceden sabit)
- KOL S (16 sayfa): SIKI dönemler, ▲ 2016-01-01 .. 2026-05-29; hisse başına en çok 1; 8 BIST + 8 ABD (bir pazar yetmezse öteki tamamlar).
- KOL G (8 sayfa): GEVŞEK dönemler (aynı tarih aralığı), aynı hissenin hiçbir SIKI dönemiyle (kutu_bas .. T_son) ortak haftası olmayan; hisse başına en çok 1; önce S kolunda kullanılmamış hisseler; 4 + 4.
- KOL R (8 sayfa; kontrol): uygun hisselerden rastgele (hisse, T haftası): T aynı tarih aralığında, karar verilebilir hafta, [T-13, T] haftalarında iki eşikte de aktif kutu YOK; çizilecek pencere uzunluğu, seçilen S sayfalarının ▲ anındaki L değerlerinden tohumlu çekilir; pencere = T'de biten L hafta; hisse başına en çok 1; önce kullanılmamış hisseler; 4 + 4.
- 32 sayfa tohumla karıştırılır, 1 - 32 numaralanır.
- ANAHTAR: KM_SCR/kor/anahtar_kor.json (sayfa -> sembol, pazar, kol, T, pencere başı, L, ölçüler). Anahtarın sha256'sı rapora yazılır. Sayfa-kol-sembol eşlemesi rapora, BITTI dosyasına, ana modele dönen son mesaja ve levha dosya adlarına YAZILMAZ (ana model ön etiketini kol bilmeden yazacak); yalnız kol BAŞINA sayılar yazılır.

## 4. PDF: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_2026-12-06.pdf (mobilde okunur)
- Kapak (düz dil, en çok 14 satır): ne olduğu (yeni hisseler; ad yok; sonrası yok; her grafik kodun o hafta gördüğü kadar); soru: "Çerçevedeki bölge senin aradığın kutu mu?"; işaret: sayfa numarasına ✓ / ✗ (istersen tek kelime neden; çerçeve yanlış yerdeyse doğru yeri çiz); "bazı sayfalarda çerçeve bilerek rastgele yere kondu"; "tespit denemesi; getiri / isabet yok; karar senin".
- 32 sayfa, her biri TEK panel: haftalık mum, log eksen, gösterilen haftaya kadar son 104 geçerli hafta (veri o haftada fiziksel kesik), altında ince hacim şeridi. Çerçeve = pencere (başı .. gösterilen hafta), yükseklik gövde uçlarından; ÜÇ KOLDA AYNI renk ve biçim (kol belli olmaz). Sağda yaklaşık %6 boşluk.
- Kimlik gizleme: hisse adı, pazar, takvim tarihi ve gerçek fiyat YOK. x ekseni: hafta sayısı (-100 ... 0; 0 = gösterilen hafta). y ekseni: gösterilen haftanın kapanışı = 100 olacak biçimde ölçeklenmiş fiyat. Hacim ekseni birimsiz.
- Sayfada ölçü tablosu YOK (kolu ele verir). Başlık: "Sayfa N". Altında: "✓ / ✗".
- Yazılar en az 8 punto. E-posta, kullanıcı adı, dosya yolu, sembol yok (pdf metni taranır: havuzdaki hiçbir sembol geçmemeli).
- Levhalar (ana modelin bakması için): KM_SCR/kor/kor_levha_NN.png; levha başına 4 sayfa (2 x 2), uzun kenar yaklaşık 2400 piksel; dosya adında yalnız sıra numarası.

## 5. Karar ölçütü (Cemal işaretlemeden ÖNCE yazıldı; değişmez)
- TESPİT GEÇERLİ (SIKI düzey): S kolunda ✓ >= 13 / 16 (%80; Cemal'in kuralı).
- AYIRT ETME: R kolunda ✓ > 4 / 8 ise onay ayırt etmiyor sayılır (göz rastgele çerçeveye de ✓ diyor): set ÖLÇÜLEMEDİ; S kolu yorumlanmaz.
- G kolu bilgi: ✓ >= 7 / 8 ise GEVŞEK düzey de ayrıca sınanmaya aday.
- Cemal yalnız ✗ sayfalarını yazarsa yazmadıkları ✓ sayılır (kapakta yazılı).

## 6. Çıktılar
- arastirma_cikti/oneri/kucuk_mum_kor_set.py; KUCUK_MUM_KOR_SET_2026-12-06.pdf; KUCUK_MUM_KOR_SET_2026-12-06.md (seçim günlüğü: deneme / uygun hisse sayıları, dönem sayıları, kol başına sayfa sayısı, kesme sonuçları, anahtar sha256; KONTROL LİSTESİ; HATA); KUCUK_MUM_KOR_SET_KONTROL.md; KM_SCR/kor/anahtar_kor.json; KM_SCR/kor/kor_levha_01..08.png; KM_SCR/kor/BITTI_KOR.md (en çok 40 satır; EN SON yazılır).
- PDF'i bitirince her sayfaya kendin bak (bozuk / boş / taşan sayfa düzeltilir); ama hangi sayfanın hangi kol olduğunu raporlama.

## 7. Yasaklar
Defter dosyaları (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md), `.claude/`, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json, kucuk_mum_yuruyen.py, kucuk_mum_kesme_denetim.py ve mevcut çıktı dosyaları DEĞİŞMEZ. Commit / push / dosya gönderme / Artifact yok. Dedektör, eşik ve bu iş tanımındaki seçim kuralı değişmez; sapma gerekirse yapılmaz, raporlanır. Gösterilen haftadan sonraki bar hiçbir sayfada, levhada, raporda kullanılmaz; getiri / isabet ölçülmez. E-posta hiçbir yere yazılmaz. Eski köke yazılmaz.
