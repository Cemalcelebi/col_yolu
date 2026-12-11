# İZ ARAMA DEVRİ 7 — BAĞIMSIZ DENETİM İŞ TANIMI: "adım verimi yüksek hissede Bollinger işlemi" (10 Aralık 2026)

Yazan: ana model. Bu dosya denetim koşmadan ÖNCE commit edilir. Denetçi ölçümün raporunu, sonuç dosyasını ve satır dosyasını GÖRMEZ / AÇMAZ.

## 0. Okunacaklar ve yasaklar
- Önce `python IZ_KARNE.py kontrol istanimi` çıktısını oku (K1 - K14); raporunda 'KONTROL LİSTESİ' ve 'HATA' başlıkları zorunlu.
- AÇILMAYACAK dosyalar: arastirma_cikti/iz_ara/IZ_ARA7_UYUM_RAPOR.md, iz_ara7_uyum_sonuc.json, iz_ara7_uyum_rapor_bilgi.json, iz_ara7_uyum_muhur.json, iz_ara7_uyum.py, iz_ara7_uyum_rapor.py ve <IA_SCR>/t7u/ altındaki her şey. Kendi kodunu sıfırdan yazarsın.
- AÇILABİLİR: arastirma_cikti/iz_ara/iz_ara_cetvel.py (ortak cetvel: `ia_panel_yukle`, `ia_panel_kur`, `ia_kova`; DEĞİŞTİRME), /tmp/veri/V_AVR.pkl, <IA_SCR>/t7u_denetim/kimlik.parquet (83.020 işlem; sütunlar: pazar, sembol, giris_gunu, cikis_gunu, acik; başka sütun yok).
- IA_SCR=/tmp/claude-0/s/332912054668/scratchpad/iz_ara ; kendi dosyaların <IA_SCR>/t7u_denetim/ altına. Bellek tavanı 6 GB (panelleri sırayla yükle). Python her zaman `-I` ile.
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md dosyalarına DOKUNMA. Commit / push YAPMA. Gizli anahtar / e-posta yazma. İnternet yok.
- Teslim: arastirma_cikti/iz_ara/IZ_ARA7_UYUM_DENETIM_RAPOR.md + arastirma_cikti/iz_ara/iz_ara7_uyum_denetim.py + iz_ara7_uyum_denetim_sonuc.json.

## 1. Denetlenen iddia (yalnız tanım; sayı verilmez)
Bollinger kuralının işlemleri (alt banda temas + yeşil dönüş mumu -> ertesi açılış al; üst banda temas -> ertesi açılış sat; BB 20, 2; işlem listesi kimlik dosyasında hazır) içinde, karar gününde ADIM VERİMİ en yüksek beşte birde olan hisselerin işlemleri (UÇ), öteki işlemlerden (ÖTEKİLER) benzer hisseye göre daha iyi bitiyor mu.

## 2. Sabit tanımlar (ön kayıt 05b2d8c'den; değiştirme)
- Paneller: ABD `ia_panel_yukle()`; AVRUPA `ia_panel_kur(veri, ad=..., kesik=IA_KESIK)` (V_AVR.pkl; Adj Close yok, temettü düzeltmesi yok). Fiyatlar 2026-08-31'de kesik.
- L evreni ve kova: `ia_kova(P, 500000)` (cetvelin verdiği likit evren; kova = 60 günlük momentum beşte biri x likidite üçte biri).
- ADIM VERİMİ (M9): gün D'de, düzeltilmiş kapanışla, verim = |ln(C_D / C_{D-250})| / (son 250 günün günlük |ln getiri| toplamı). Hissenin kendi geçerli günleri sayılır; 250 günlük geçmişi olmayan hisse eksik.
- KARAR GÜNÜ: işlemin sinyal günü = giris_gunu'nden önceki işlem günü; işleme, sinyal gününün ayından ÖNCEKİ ayın son işlem gününün (ay sonu) verim değeri bağlanır (aynı ayın sonu sızmaz).
- BEŞTE BİR: o ay sonunda L evrenindeki hisselerin verim dağılımının beşte birleri; UÇ = en yüksek beşte bir; verimi eksik ya da o ay sonu L evreninde olmayan hissenin işlemi ne UÇ ne ÖTEKİLER'dir (ayrı sayılır; D'ye girmez; ayrıca 'ÖTEKİLER'e katılırsa' duyarlılık satırı).
- İŞLEM GETİRİSİ r: giriş = giris_gunu düzeltilmiş açılışı (Açılış x Düz.Kapanış / Kapanış); çıkış = cikis_gunu düzeltilmiş açılışı; acik = True ise son gün (2026-08-31) düzeltilmiş kapanışı. r = çıkış / giriş - 1.
- SINAMA: kimlik dosyasındaki bütün işlemler (ABD giriş 2021-01-04 .. 2026-05-29; AVRUPA giriş 2017-01-02 .. 2026-05-29).
- ARALIK: pazar x giriş ayı kümeli özyükleme, B = 10.000, %95; tek yanlı p.

## 3. Ölçülecekler (hepsi birleşik + ABD + AVRUPA ayrı; n, ortalama, ortanca, [%95], p)
D = UÇ ortalaması - ÖTEKİLER ortalaması, üç ayrı getiri ölçüsüyle:
- D_HAM: ham r.
- D_PIYASA: r - aynı tarihlerde (aynı giriş açılışı -> aynı çıkış açılışı) L evrenindeki hisselerin (giriş günü L'de olan, iki fiyatı da geçerli) eşit ağırlıklı ortalama getirisi.
- D_KOVA: r - aynı tarihlerde, sinyal günü AYNI KOVADAKİ öteki hisselerin (kendisi hariç; en az 15 hisse yoksa işlem atılır ve sayısı yazılır) eşit ağırlıklı ortalama getirisi.
Ayrıca: UÇ ve ÖTEKİLER için n, kazanan payı, ortalama r, ortanca r, r <= -%20 payı, r >= +%20 payı; UÇ bayrağı sayıları (UÇ / ÖTEKİLER / eksik).

## 4. Çürütme kolları (eşikler önceden; hepsi D_KOVA ile, yoksa D_PIYASA ile; her biri birleşik + iki pazar)
- Ç1 YÖN: UÇ ikiye bölünür: 250 günlük getirisi artı olanlar (YUKARI) ve eksi olanlar (AŞAĞI); her birinin ÖTEKİLER'e göre D'si ve payı. Soru: etki yalnız yükselen trendde mi.
- Ç2 12 AYLIK MOMENTUM KONTROLÜ: aynı ay sonunda L evreninde 250 günlük getirinin (işaretli) beşte birleri; D, her momentum beşte birinin İÇİNDE (UÇ - ÖTEKİLER) hesaplanır; beş dilimin işlem sayısı ağırlıklı ortalaması ve aralığı (aynı özyükleme). OKUMA EŞİĞİ: dilim içi ortalama D'nin alt ucu <= 0 ise 'etki 12 aylık momentumdan ayrılamıyor'.
- Ç3 RASTGELE GÜN (hisse türü kontrolü): her işlem için aynı hisse, sinyal gününün ayında, kimlik dosyasında o hissenin açık işlemi OLMAYAN rastgele bir gün (tohum 20261210) seçilir; giriş ertesi açılış; çıkış = girişten sonra gün içi en yüksek (düzeltilmiş) >= üst bant (BB 20, 2; düzeltilmiş kapanıştan; nüfus standart sapması ddof = 0) olan ilk günün ERTESİ açılışı; veri sonuna kadar çıkış yoksa son kapanış. Aynı D_KOVA ölçüsü: D_RASTGELE (UÇ hisselerinin rastgele gün işlemleri - ÖTEKİLER'inki). KURALA ÖZGÜ PAY = D_KOVA - D_RASTGELE, aralığıyla (aynı kümelerle birlikte özyükleme). OKUMA EŞİĞİ: kurala özgü payın alt ucu <= 0 ise 'etki hisse türünden ayrılamıyor'.
- Ç4 YIL: yıl yıl D (pazar ayrı); her pazarda en güçlü iki yıl çıkınca D ve aralığı.
- Ç5 ŞİRKET BAŞINA TEK SATIR: her şirketin UÇ işlemlerinin ortalaması ile ÖTEKİLER işlemlerinin ortalaması (iki durumda da işlemi olan şirketler): şirket içi fark ortalaması, ortancası, işaret testi.
- Ç6 EN BÜYÜK 10: mutlak katkısı en büyük 10 işlem çıkınca D; ortanca farkı.
- Ç7 DOZ: beş verim diliminin ayrı ayrı ortalaması (D_KOVA ölçüsüyle): yalnız en üst dilim mi ayrışıyor, sıra tekdüze mi.
- Ç8 GELECEĞE BAKMA: ABD paneli 2024-11-29'da fiziksel kesilince, o tarihten önceki ay sonlarının verim değerleri ve UÇ bayrakları aynı mı (fark sayısı).

## 5. Rapor
BULGU TABLOSU (D_HAM / D_PIYASA / D_KOVA; birleşik + iki pazar), ÇÜRÜTME (Ç1 - Ç8, her birinin okuma cümlesi sayıyla), SAYIMLAR (UÇ / ÖTEKİLER / eksik; atılan işlem), KONTROL LİSTESİ, SAPMA / YORUM (tanımda belirsiz kalan her nokta ve nasıl okuduğun), HATA, DOSYALAR (işlem başına satır dosyası: pazar, sembol, giris_gunu, verim, dilim, UÇ bayrağı, r, piyasa ve kova ölçüleri). Yorum cümlelerinde 'kesin' dili yok; sayı + aralık.
