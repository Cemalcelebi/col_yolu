# İŞ TANIMI — HAFTALIK DESTEK = YATAY BANT (1. tur: BETİMLEME), 6 Aralık 2026

Yazan: ana model. Koşudan önce commit edildi. Kural YAZILMAZ; ölçülür. Kuralı ana model, bu ölçümden sonra ayrı EK ile yazar.

## Cemal'in sözü (6 Aralık 2026; ESAB 3 aylık günlük grafik, iki daire)
"Bak, iyi anla: iki tane bölge var; kod bu bölgelerden ikinciyi bulmuş. Ama ben 'haftalıkta da desteklensin küçük mum grafiği' diyorum ya: uzunca bir dönem fiyatın yatayda kalması gerekir. Birdeki gibi: mumları aslında büyük ama zikzak, bir yukarı bir aşağı; toplamda fiyat bir bantta kalmış. Bu olunca fiyat haftalık grafikte küçük mum görünür. Ama ikideki gibi azar azar yukarı ya da aşağı yönlü giderse haftalık görünümü küçük mum olmuyor." Ardından: "Yukarıdaki bilgiyi skill yap, örneğiyle."
1. daire = ESAB, Eylül ortası - Ekim sonu (yaklaşık 64-73 bandı; sonunda küçük mumlar; ardından 90'a yükseliş). 2. daire = ESAB, son günler (82-85, azar azar yukarı).

## Neyi neden yanlış bulduk (ölçümden önce)
1. Haftalık bölge kuralı (v2) her haftalık mumun BOYUNU (en yüksek - en düşük) öncesine göre ölçüyor. Cemal'in tarifi fiyatın uzunca süre YATAY BANTTA kalmasıdır: günlük mumlar büyük ve zikzak olabilir. Boy ölçüsü 1. daire türünü kaçırıyor olabilir (zikzaklı hafta büyük boylu çıkar): ÖLÇÜLMEDİ, bu iş ölçer.
2. Pencere 4 hafta; Cemal "uzunca bir dönem" diyor (1. daire yaklaşık 6-7 hafta).
3. 5 Aralık "daha küçük mumlu" yan listesi, haftalık desteği olmayan günlük küçük mumlu hisseleri aday diye gösterdi (ESAB 2. daire). Cemal'in sözüyle bu tür aday DEĞİL.
5 Aralık günlük son bölüm şartı (v3) sürüyor: bu iş onu değiştirmez, örneklerde ölçer.

## Girdi
- Örnekler: arastirma_cikti/oneri/kucuk_mum_ornekler.json (değiştirilmez).
- Fiyat: KM_SCR (bist/fiyat.pkl, abd/fiyat/fiyat.pkl, kucuk/tehol_gunluk.pkl); karar gününden sonraki bar kullanılmaz. Geçerli bar ve hafta tanımı kucuk_mum_haftalik.py ile aynı (o dosyadan içe aktar; DEĞİŞTİRME).
- Taranan havuz: kucuk_mum_sirala_v2_2026-12-05.csv içindeki havuz = True semboller (bugünün havuzu; geçmiş tarihlerde de aynı küme: sınır olarak yaz).

## Ölçüler (her örnek karar günü; pencere N = 4, 6, 8 geçerli hafta; karar gününe kadar)
NH = pencereden önceki 26 geçerli haftanın haftalık boy ((en yüksek - en düşük) / kapanış) ortancası. HGN = aynı 26 haftanın haftalık gövde (|kapanış - açılış| / açılış) ortancası. P = pencerenin haftalık kapanış ortancası.
- KSAY_N, KMED_N, KMAX_N: boyu <= 0,75 x NH olan hafta sayısı; boy / NH ortancası ve en büyüğü.
- BANT_N = (pencerenin en yükseği - en düşüğü) / P / NH (kutu; normal haftalık mum sayısı).
- KBANT_N = (haftalık kapanışların en yükseği - en düşüğü) / P / NH.
- NET_N = (son haftanın kapanışı - ilk haftanın açılışı) / P / NH (işaretli).
- HGORT_N = pencerenin haftalık gövde ortancası / HGN; HGMAX_N = en büyük haftalık gövde / HGN.
- VERIM_N = |pencerenin son günlük kapanışı - ilk günlük kapanışı| / toplam |günlük kapanış değişimi| (adım verimi: zikzak bant 0'a, tek yöne kayma 1'e yakın).
- Mevcut kurallar: v2 (K4_SAY, K4_MAX, KUTU4: geçti / kaldı, hangi şart) ve v3 günlük (G5_MED, G5_MAX: geçti / kaldı); gövde bilgisi (son 5 günün gövde ortancası ve en büyüğü, %).
- Her ölçünün o karar günündeki havuz içi yüzdeliği (aynı pazar; ölçüsü daha küçük olan hisselerin payı). TEHOL 2024 için BIST verisi o tarihi kapsamıyorsa yalnız ham değer.

## Ek çıktılar
1. ESAB zaman profili: 2026-09-11 .. 2026-12-04 arasındaki her Cuma için N = 6 ölçüleri + v2 / v3 sonucu (1. daire boyunca ve 2. dairede ölçü nasıl seyrediyor).
2. Uç denetimi: ESAB günlük açılış / en yüksek / en düşük / kapanış 2026-10-05 .. 2026-11-06 (rapora tablo). Kırılım günü = kapanışı, önceki 15 işlem gününün en yüksek kapanışını aşan ilk gün (2026-10-12 sonrası). Kırılım 2026-10-23 ya da öncesindeyse "UÇ OKUMASI YANLIŞ" yaz ve kırılımdan önceki son Cuma'yı da ölç.
3. Taban dağılımı: karar günü 2026-12-04, pazar pazar havuzda her ölçünün (N = 4, 6, 8) %5, %10, %20, %50 yüzdelik değerleri; v2 geçen sayısı; v3 günlük şartı geçen sayısı; her (ölçü, N) için "ölçü <= ESAB_B1'in 2026-10-23 değeri" olan hisse sayısı ve bunlardan v3 günlük şartını da geçenlerin sayısı.
4. 2026-12-04 havuz ölçü paneli scratch'e (KM_SCR/kucuk/yatay/panel_2026-12-04.pkl) kaydedilir (2. tur için).

## Kod ve dosyalar
- Yeni TEK dosya: arastirma_cikti/oneri/kucuk_mum_yatay.py (komutlar: test, betim; --cikti; çakışma kapısı; loglama; hata yakalama; kontrol kapısı KUCUK_MUM_HAFTA_KONTROL.md). test: sentetik seriler (yatay zikzak bant: BANT küçük, VERIM küçük; azar azar kayan seri: VERIM büyük, NET büyük; karar sonrası bar atılıyor) + örnek dosyasının okunması.
- Rapor: arastirma_cikti/oneri/KUCUK_MUM_YATAY_BETIM_2026-12-06.md (tablolar; yorum yok, kural önerisi yok; en sonda KONTROL LİSTESİ ve HATA).
- Scratch: KM_SCR/kucuk/yatay/ (json, log, BITTI_YATAY.md).

## Yasaklar
IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, .claude/ altı, arastirma_cikti/col_qwen/ altı, bütün iş tanımı dosyaları, kucuk_mum_ornekler.json, kucuk_mum_haftalik.py, kucuk_mum_sirala.py, tarama_v2_*.py ve 2026-12-05 etiketli çıktılara DOKUNMA. Commit / push yok. Kullanıcıya dosya gönderme yok. E-posta, anahtar, hesap bilgisi hiçbir dosyaya, komuta, ağ isteğine yazılmaz. Ham fiyat repoya yazılmaz (rapordaki ESAB uç tablosu hariç: 25 satır). Getiri / sonrası hesabı yok (1. dairenin sonrasındaki yükseliş ölçü değildir). Eşik arama, kural önerme yok. İzin reddi ya da ağ engeli başka yoldan aşılmaz; yazılır.
