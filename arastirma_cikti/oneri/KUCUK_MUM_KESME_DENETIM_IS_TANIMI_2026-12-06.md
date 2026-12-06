# İŞ TANIMI: "KOD İLERİYİ GÖRDÜ MÜ?" BAĞIMSIZ KESME DENETİMİ - 6 Aralık 2026 gece

Cemal (6 Aralık 2026 gece, çalışma örneği PDF'inden sonra): "Bu çok iyi, birkaç hata o da olur; ama asıl merak ettiğim acaba kod ileriyi görüp mü işaretledi; bu olmamalı."

Soru: kucuk_mum_yuruyen.py (dedektör YK4) çalışma örneğindeki kutuları işaretlerken o haftadan SONRAKİ veriyi herhangi bir yoldan kullandı mı?
Sen BAĞIMSIZ DENETÇİSİN: kodu sen yazmadın. Modülü, csv'yi, mevcut PDF / md dosyalarını DEĞİŞTİRMEZSİN. Sonuç ne çıkarsa onu yazarsın; "sızıntı yok" demek için değil, sızıntı ARAMAK için çalışırsın.

Başlamadan önce: `python IZ_KARNE.py kontrol istanimi` çıktısını (K1-K14) oku; raporda KONTROL LİSTESİ ve HATA başlıkları zorunlu.

## Veri ve girdiler (yalnız OKU)
- KM_SCR = /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri ; fiyat: KM_SCR/yuruyen/fiyat_uzun.pkl (dict: 'veri' {sembol: günlük OHLCV + Adj Close}, 'pazar'). İndirme YOK, ağ gerekmez.
- Kutular: arastirma_cikti/oneri/kucuk_mum_yuruyen_kutular_2026-12-06.csv içinde TEHOL, KOCMT, GSDDE, OZYSR, ESAB, RKLB satırları, esik 0,75 ve 1,00 (52 satır; sütunlar: T_ilk = kodun kutuyu ilk gördüğü hafta, T_son = son aktif hafta, kutu_bas, L ...).
- Kuralın yazılı hali: arastirma_cikti/oneri/KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md + _EK_ + _EK2_ .. _EK6_ (YK4 = EK6 sonrası). Çalışma örneği: KUCUK_MUM_ORNEK_2026-12-06.md / .pdf.

## SIRA (değişmez)
B'yi A ve C'den ÖNCE yaz: B yazılırken kucuk_mum_yuruyen.py OKUNMAZ ve içe aktarılmaz (yalnız iş tanımı dosyalarındaki yazılı kural). B ile modül ayrışırsa ancak o zaman kodu oku ve farkın nedenini iki tarafı da yazarak raporla.

### B. Bağımsız yeniden yazım + fiziksel kesme (tek dosya: arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py; `python -I` ile koşar; modülü içe aktarmaz)
- YK4'ü yazılı kuraldan kendin yaz (geçerli bar, haftalık toplama, S, küçük hafta, G1, G2', G3, G4 gövde, G5, en uzun pencere).
- KESME: T haftası için karar verilirken ham GÜNLÜK veriden tarihi o haftanın son gününden büyük olan bütün satırlar hesaplamadan ÖNCE silinir (bellekte de kalmaz); karar yalnız kalan veriden çıkar.
- 6 sembolün karar verilebilen BÜTÜN haftaları için (iki eşik: 0,75 ve 1,00): kesilmiş veriden 'bu hafta kutu var mı, varsa pencere başı ve L' üret. Hız gerekiyorsa önce tam seri üzerinde hesapla, sonra AYNI kararı kesilmiş veriden yeniden hesaplayıp karşılaştır; ama kesilmiş hesap gerçekten kesilmiş veriden yapılmalı (kısa yol yok).
- Karşılaştır: (i) 52 csv satırının her birinde T_ilk haftasında kesilmiş veride kutu VAR mı; T_ilk'ten bir önceki haftada (o dönem için) YOK mu; (ii) T_son haftasında kesilmiş veride pencere başı = kutu_bas ve L = csv L mi; (iii) 6 sembolün bütün haftalarında aktif hafta kümesi csv dönemleriyle (T_ilk .. T_son) birebir mi (eşik başına: ortak / yalnız sende / yalnız csv'de hafta sayısı).

### A. Modülün kendi boru hattıyla fiziksel kesme
- kucuk_mum_yuruyen modülünü içe aktar (KM_SCR ortam değişkeniyle); ham günlük veriyi T'de kes; modülün kendi işlevleriyle (günlük -> haftalık -> yürüyüş / karar) son haftanın kararını üret; tam seri koşusunun aynı haftadaki kararıyla karşılaştır. 6 sembol, bütün haftalar, iki eşik: farklı hafta sayısı (beklenen 0). Fark varsa hafta, sembol ve nedeni.

### C. Kod okuması: sızıntı noktaları (dosya:satır ile; her biri için VAR / YOK + tek cümle)
- ortalanmış ya da ileri bakan pencere (center=True, shift(-n), [t+1:], ileri doldurma); S'nin ya da herhangi bir ölçünün BÜTÜN seriden hesaplanması; sıralama / yüzdelik gibi bütün seriye bakan işlemler;
- haftalık toplamanın etiketi (hafta, kendi son gününden sonraki günü içeriyor mu; eksik son hafta nasıl ele alınıyor);
- 'çıkış' (kutudan sonraki hafta), T_son, kutu_bas, L, birleşim gibi SONRADAN bilinen alanların KARARA girip girmediği (yalnız rapor / çizimde mi);
- düzeltilmiş fiyat (Adj Close): bölünme düzeltmesi oranları değiştirir mi; temettü düzeltme katsayısının hafta içinde değiştiği hafta sayısı (6 sembol) ve bunlardan kaçının bir kutunun içinde olduğu (yalnız sayı; düzeltme yapma);
- eşiklerin (0,75; 9 hafta; 2,50; 1,00) veriden öğrenilip öğrenilmediği (kod içinde sabit mi).

### N. Denetimin kendisinin sınanması (negatif kontrol; ZORUNLU)
- B'deki kendi dedektörünün bilerek SIZINTILI bir kopyasını kur (ör. S = bütün serinin ortancası; ya da pencereyi bir hafta ileri taşı) ve aynı kesme karşılaştırmasını koş: en az bir hafta / kutuda FARK çıkmalı. Çıkmıyorsa kesme testi sızıntıyı yakalayamıyor demektir: bunu ilk satırda yaz ve sonuçları 'DENETİM GÜÇSÜZ' diye işaretle.

### D. 'Kod kutuyu ne kadar geç görüyor' tablosu (çalışma örneğinde çizilen 41 kutu: 2019-2026, SIKI 7 + GEVŞEK 34)
- Her kutu: ▲ anındaki pencere (başı, L), ▲'den T_son'a kaç hafta daha aktif kaldı. Özet: SIKI / GEVŞEK ayrı; ▲ = T_son olan kutu sayısı; ▲'den sonra aktif hafta ortancası.

### F. KANIT PDF'i (Cemal mobilde bakacak): arastirma_cikti/oneri/KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf
- Kapak (düz dil, en çok 12 satır): soru; nasıl sınandı (veri her ▲ haftasında kesildi; kod yalnız kesilmiş veriyle yeniden koşuldu; ayrıca kural sıfırdan ikinci kez yazıldı); sonuç sayıları (senin ölçtüğün); grafikte 'sonradan bilinen' üç şey: kutunun ▲'den sonraki kısmı ve sağ ucu, çıkış oku, Cemal'in kırmızı kutuları.
- 9 sayfa: 7 SIKI kutu (TEHOL K1, K2; GSDDE K1 - K4; RKLB K1) + KOCMT g4 + GSDDE g12. Her sayfa iki panel, haftalık mum, log eksen:
  - ÜST 'KODUN GÖRDÜĞÜ GRAFİK (▲ haftası: tarih)': veri ▲ haftasında fiziksel kesik (senin B kodunla); son 104 hafta; kutu = ▲ anındaki pencere (başı .. ▲); sağ taraf BOŞ (eksen ALT panelle aynı genişlikte, boş kısım 'o gün yoktu' notuyla).
  - ALT 'SONRASI (kod görmedi)': aynı pencere + ▲'den sonraki en çok 26 hafta (karar günü 2026-12-04'ü aşmaz); ▲'den sonrası açık gri zemin; kutunun son hali (kutu_bas .. T_son) kesikli.
  - Altında kısa tablo: ▲ tarihi; o andaki pencere uçları, hafta sayısı, küçük mum x / L, gövde yüksekliği / S, kayma / S; kutunun bittiği hafta; ▲'den sona hafta.
- Getiri, isabet, 'tuttu' gibi söz ve sayı YOK. E-posta, kullanıcı adı, dosya yolu yok. Yazılar en az 7 punto.
- Levhalar: KM_SCR/yuruyen/kesik_levha_NN.png (levha başına en çok 2 sayfa yan yana, uzun kenar ~2400 px). PDF'i bitirince her sayfaya kendin bak; bozuksa düzelt.

## Çıktılar
- arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py (komutlar: `kos` = A + B + N + D sayıları; `pdf` = F), arastirma_cikti/oneri/KUCUK_MUM_KESME_DENETIM_2026-12-06.md (rapor: ilk satırda tek cümle hüküm; A, B, C, N, D tabloları; KONTROL LİSTESİ; HATA), KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf, KM_SCR/yuruyen/BITTI_KESME.md (en çok 40 satır; EN SON yazılır).

## Yasaklar
kucuk_mum_yuruyen.py, csv'ler, mevcut PDF / md / json dosyaları, defter dosyaları (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md), `.claude/`, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json DEĞİŞMEZ. Commit / push / dosya gönderme yok. Eşik ve kural değişmez. Getiri / isabet ölçülmez. E-posta hiçbir yere yazılmaz. KM_SCR/yuruyen/anahtar.json AÇILMAZ.
