# ÇÖL-B — NET ŞARTLI ÇÖL TESPİTİ VE KÖR ONAY SETİ (2 Aralık 2026)

Cemal (2 Ara): "Çöl tespit kodunun hata yaptığına daha çok inandım; soba net ve katı şartlarla tam belirtiliyor, kod onu net buluyor; çölü de net bulsaydı oradaki artı puanın daha fazla olmasını beklerdim." Eski çöl kodu (KURAL-3) yeni sayfalarda %58 ✓ aldı; bölgelerinin yalnız %17'si aşağıdaki taslakla kesişiyor (colb_sayim.py). Cemal'in çöl tanımı (CLAUDE.md): düşüş sonrası dipte aylarca süren sıkışma; dip savunulur, mumlar küçüktür; tepede oluşan sıkışma çöl değildir. Bugün soba için Cemal'in gözüyle doğrulanan iki ölçü kullanılır: büyük düşüş kapısı (kapılı sayfalarda 13'te 12 ✓) ve hissenin kendi düşüş bölgesine göre bant daralması ('yarıya iniş').

BU İŞTE GETİRİ / SONRASI HESABI YOK. Sıra (CLAUDE.md Tespit geçerliliği): tespit kodu -> sentetik artı / eksi -> ana modelin bakışı -> Cemal'in kör görsel onayı; sonrası ölçümü ancak ondan sonra, ayrı ön kayıtla.

## Kesin kurallar
- YASAK DOSYALAR: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, kural defteri; mevcut modüller ve çıktılar değişmez (yalnız import / okuma). COMMIT / PUSH YAPMA: commit'leri ana model atar (alt ajan commit'i izin denetiminde reddediliyor). Uzun işi arka plana atma.
- Veri: `import MUM_IZI as MI, GOZ_TESPIT as GT; V = MI.mi_veri('ABD', GT.GT_YOL['acik'])['V']` (<= 2022-12-31; 2023+ yok, aranmaz). Seri süzmesi BOLLINGER_TOPARLANMA ile aynı (H > L, Volume > 0, L > 0). Yalnız ABD, günlük.
- Tespit anı t'den sonraki hiçbir bar tespitte okunmaz, sayfada çizilmez (testle kanıtla: t sonrası barlar değişince tespit ve sayfa değişmez).
- Kod: yeni tek dosya `COL_B.py` (repo kökü; KURAL_MOTORU düzeni, tam hata yakalama, loglama, çakışma kapısı; büyük düşüş kapısı ve çizim yardımcıları BOLLINGER_TOPARLANMA'dan import edilir, kopyalanmaz) + `test_col_b.py`. Komutlar: `tara`, `sentetik`, `set`.

## Tanım ÇÖL-B60 (parametreler tek ayar sözlüğünde, SABİT)
Bollinger 20 bar, 2 sapma (ddof 0). gen = (üst − alt) / orta.
- BAŞLANGIÇ s: gen[s] <= 0,50 x Wref; Wref = en büyük(gen[s−120 .. s−1]) (düşüş bölgesinin en geniş bandı; s'de SABİTLENİR). s'de BÜYÜK DÜŞÜŞ KAPISI (BOLLINGER_TOPARLANMA'daki ile aynı: kapanış <= 0,50 x önceki 500 barın en yüksek High'ı; o zirve en az 120 bar önce; kapanış <= 0,70 x 250 bar önceki kapanış).
- SÜRME: j = s, s+1, ... için gen[j] <= 0,50 x Wref. DİP = ilk 20 barın (s .. s+19) en düşük Low'u; 20. bardan sonra Close < DİP olursa bölge biter (dip kırıldı). gen > 0,50 x Wref olursa bölge biter (bant açıldı).
- ÇÖL-B60: bölge en az 60 bar sürmüş. TESPİT ANI t = s + 59. Bir bölge = bir olay; aynı hissede bölgeler çakışmaz (tarama bölge bitiminden sürer).
- Süzgeç (t'de): t 2016-01-01 .. 2022-12-31; Close >= 1; önceki 20 bar ortalama işlem değeri >= 500 bin dolar; t'den sonra en az 20 bar veri (yalnız indeks sayılır).
- Tutarlılık denetimi: en az 40 bar ve aynı süzgeçle bölge sayısı colb_sayim.py taslağındaki 2.306 ile karşılaştırılır (fark varsa nedeni sayıyla).

## Sentetik sınama (test dosyasında; eşikler önceden)
- ARTI (>= 30 tohum): yaklaşık -%60 düşüş (geniş bant), ardından 70+ bar dar yatay taban, dip korunur: yakalama >= %80.
- EKSİ (her biri >= 30 seri; kabul <= %10): (a) büyük düşüş yok (yatay hissede aynı sıkışma); (b) düşüş var, daralma yok (oynaklık sürüyor); (c) daralma var ama 20-59. barlarda kapanış dibi kırıyor; (d) daralma 60 bardan kısa (30-45. barda bant yeniden açılıyor); (e) rastgele yürüyüş (gerçek düşmüş hisse oynaklığıyla).
- Rastgele - gerçek: kapıyı sağlayan bar başına olay sıklığı ikisinde ayrı; oran raporlanır; rastgelede gerçektekine yakınsa 'dedektör ayırt etmiyor' diye AÇIKÇA yazılır.

## Tarama
- Çıktı /root/.kasa/ham/col_b/colb_olay.pkl (sembol, s, t, tarihleri, Wref, gen[t] / Wref, DİP, bölge içi ortanca mum boyu (H−L)/C, ayrıca SONRADAN bilinen bölge sonu e ve bitiş nedeni AYRI sütunlarda: sette ve tespitte kullanılmaz). Rapor: yıl yıl olay / hisse sayısı; huni (daralma başlangıcı -> kapı -> >= 60 bar -> süzgeç).

## Kör set (tohum 2922)
- `arastirma_cikti/col_b/COLB_ONAY.pdf`: kapak + 24 sayfa: 20 ÇÖL-B60 olayı (rastgele; hisse başına en çok 1; DGXX ve QMLS hariç; adı kapak / sayfa sözcükleriyle aynı olan semboller hariç) + 4 KONTROL (büyük düşüş kapısını ve süzgeci sağlayan hisselerden, ÇÖL-B bölgesi OLMAYAN rastgele bir 60 barlık pencere: pencerede gen <= 0,50 x Wref olan bar payı < %25; aynı çizim). Sıra karışık.
- SAYFA (dikey 597,6 x 1044 pt; telefonda okunur): mum grafiği s−120 .. t (t SON bar; sonrası YOK); Bollinger üst / alt bant (çizgi) ve orta bant (kesik); [s, t] açık renk zemin + 'çöl' yazısı; alt panel hacim; başlık 'Sayfa N — günlük mum'; HİSSE ADI, TARİH, GERÇEK FİYAT YOK (sağ eksen son kapanışa göre yüzde). Altta BT_ONAY ile aynı yerde ve boyda üç kutu: '✓  çöl bu', 'K  kısmen', '×  değil'.
- KAPAK (düz dil): Cemal'in çöl tanımı kendi sözleriyle (düşüş sonrası dipte aylarca süren sıkışma; dip savunulur, mumlar küçük; tepede oluşan sıkışma çöl değil); 'her sayfada kodun çöl dediği bölge boyalı; soru: bu senin çölün mü; arada çöl olmayan birkaç sayfa da var; sonrası gösterilmiyor; her sayfada tek kutu işaretle'. 'kontrol', 'rastgele' sözcükleri ve hiçbir hisse adı geçmez.
- MÜHÜRLÜ ANAHTAR: `arastirma_cikti/col_b/COLB_onay_anahtar.json` (sayfa -> tür, sembol, indeksler, tarihler; pdf sha256).
- ANA MODEL İÇİN LEVHA: /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/colb/LEVHA_1.png ve LEVHA_2.png (12'şer sayfa, 4 sütun; yalnız sayfa numarası; tür yazmaz).
- PDF denetimi (kodla): sayfalarda sembol adı, tarih, 'KONTROL', 'OLAY', 'rastgele' yok; sayfa sayısı 25.

## Teslim
Dosyalar: COL_B.py, test_col_b.py, arastirma_cikti/col_b/ (COLB_ONAY.pdf, COLB_onay_anahtar.json, COLB_RAPOR.md: sayımlar, huni, sentetik sonuçlar, rastgele - gerçek, KONTROL LİSTESİ, HATA). Commit yok.
Ana modele rapor (kısa; anahtar içeriği YAZILMAZ): olay sayıları (yıl yıl; hisse), huni, 40 bar tutarlılık denetimi, sentetik yakalama ve beş eksi türünün kabul payı, rastgele - gerçek sıklık oranı, uygularken verilen kararlar, testlerin sonucu, HATA (kendi hataları + bu iş tanımındaki kurgu hataları).

## DEĞİŞİKLİK 1 (ana modelin göz kapısı, 2 Ara; ilk set GÖNDERİLMEDİ)

Ana model ilk seçimin 24 sayfasına anahtar açılmadan baktı (set1_gonderilmedi/colb_goz_yargi_set1.json): EVET 4, KISMEN 7, HAYIR 12, bozuk ölçek 1. KURAL KUSURU: bant genişliğinin yarıya inmesi sert hareketten sonra kendiliğinden sağlanıyor; bölge yatay ve dipte olmadan da çöl sayılıyor (V dönüşleri, yükseliş trendleri, tepedeki raflar). Cemal'in tanımı: 'düşüş sonrası DİPTE aylarca süren SIKIŞMA; tepede oluşan sıkışma çöl değil'. Sayfalar tek tek atılmaz; kural değişir.

TANIM ÇÖL-B2 = ÇÖL-B60 + üç şart (hepsi <= t verisiyle; görünen pencere = [s−120, t]; Y = pencerenin en yüksek High'ı − en düşük Low'u; Lwin = pencerenin en düşük Low'u):
- İNCE ŞERİT: (en yüksek High[s..t] − en düşük Low[s..t]) / Y <= 0,35.
- DİPTE: (en yüksek Close[s..t] − Lwin) / Y <= 0,45.
- DÜŞÜŞ ÖNCE: pencerenin en yüksek High'ı s'den önceki bir barda.
Sayım (getiri okunmadan; ana model): ÇÖL-B60'ın 1.293 olayından 569'u (478 hisse) geçiyor (2016: 55, 2017: 40, 2018: 36, 2019: 88, 2020: 189, 2021: 54, 2022: 107).

SENTETİK: iki eksi türü eklenir (her biri >= 30 seri; kabul <= %10): (f) çöküş sonrası V dönüşü (bant yarıya iner ama fiyat pencerenin %45'inden yukarı çıkar); (g) yükseliş sonrası tepedeki raf. Artı yakalama eşiği aynı (>= %80).

KÖR SET (tohum 2922; yeniden): 24 sayfa = 20 ÇÖL-B2 olayı + 2 'şartsız kalan' (ÇÖL-B60 olup İNCE ŞERİT ya da DİPTE şartından geçmeyen; rastgele) + 2 rastgele pencere (eski kontrol tanımı). Anahtarda tür üç değerli: OLAY / SARTSIZ / RASTGELE. SAYFA: y ekseni üst sınırı en çok Lwin + 8 x bölge yüksekliği (pencere daha yüksekse üstü kesilir; grafiğin üst kenarına küçük 'üstü kesik' notu). Öteki her şey aynı. İlk set dosyaları set1_gonderilmedi/ altında saklanır (ana model kopyaladı); COLB_ONAY.pdf, anahtar ve levhalar yeni setle yeniden yazılır.
