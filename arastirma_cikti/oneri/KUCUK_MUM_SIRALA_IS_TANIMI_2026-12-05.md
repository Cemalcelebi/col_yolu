# İŞ TANIMI — "BUNLARDAN DAHA KÜÇÜK MUMLU HİSSE VAR MI": DOJİ (GÖVDE) ÖLÇÜSÜYLE SIRALAMA, 5 Aralık 2026

Yazan: ana model. Yapan: alt ajanlar (A1 kod + koşu; A2 web teyidi; A3 PDF + rapor; A4 bağımsız denetim). Bu dosya koşudan ÖNCE yazıldı.

Cemal (5 Ara 2026 gece): "Bunlardan daha küçük mumlu hisselerin olup olmadığını nasıl buluruz, bul; ne yapılması gerekiyorsa yap; ajanları görevlendir (Fable limitim çok azaldı); plan yap, hedefi net belirt; soruların varsa baştan sor."
Cemal'in ölçü tarifi (soruya yazılı yanıtı, aynen): "Aslında benim gözüm bir küçüklük ölçüsü şu şekilde: göz alışık olduğu doji ve diniye çok benzerlik küçüklük; kod da buna benzer bir açılış kapanış neredeyse yüzde 1; hisseye özgül yükselmeye yüzde 1; doji yakın 0,5 ve küçük de doji kabul edebilir; bilmiyorum yani; gördüğünüz hisse özgün en küçük mumları esas alarak da."
Cemal (ek, koşu başlamadan önce): "Bence küçük mum doji, sonra dojiden biraz büyük şeklinde gözüm görüyor; ama tam doji şart değil; neredeyse açılış kapanış farkı birkaç yüzde 0,5 olan gibi." Okuma: sınıflar aynen kalır (DOJİ <= 0,50; KÜÇÜK = dojiden biraz büyük, <= 1,00); tam doji şart DEĞİL: aday olmak için DOJİ sınıfı aranmaz, sıralama ve §5 tanımı değişmez.
Evren ve pazar sorularını Cemal boş bıraktı: pazar BIST + ABD (eldeki veri); evren iki ayrı tabloda (taranan havuz = ana; tarama dışı kalanlar = ayrı).

## 0. HEDEF (tek cümle)
BIST ve ABD'de, karar günü 4 Aralık 2026 itibarıyla, bugünkü 20 hisselik v3 listesinden DAHA KÜÇÜK mumlu hisse var mı; varsa hangileri ve neden listede değiller. TARAMA / betimleme: getiri, yön, sonrası ÖLÇÜLMEZ; eşik aranmaz; 'al / öneri / kesin' dili yok.

## 1. NEYİ NEDEN YANLIŞ BULDUK (yöntem kusuru; değişiklikten önce yazıldı)
1. v3 eşikli bir kapıdır (0,75) ve yalnız haftalık bölgeden geçenlere bakar: 'en küçük hangisi' sorusunu yanıtlamaz (sıralama yok; bölge olmayan ama mumu çok küçük hisse görünmez).
2. v3'ün ölçüsü mumun BOYU'dur (en yüksek - en düşük). Cemal'in gözü dojiye, yani GÖVDE'ye (açılış - kapanış) bakıyor. Bu yeni söz, eski 'küçük mum gövde değil boydur' maddesiyle çelişen kısımda geçerlidir (CLAUDE.md 'Kural önceliği': son yazılan). Bu işte sıralama ölçüsü GÖVDE'dir; BOY bilgi sütunu olarak yanında kalır. v3 listesi ve kodu DEĞİŞMEZ.

## 2. ÖLÇÜLER (sonuç görülmeden sabit; tek pencere uzunluğu)
Geçerli gün: hacim > 0 ve en yüksek > en düşük. GÖVDE = |kapanış - açılış| / açılış (yüzde). BOY = (en yüksek - en düşük) / kapanış (yüzde). Ham fiyat (düzeltilmemiş) kullanılır; karar gününden sonraki bar atılır.
GÜNLÜK (son 5 geçerli gün, karar gününe kadar):
- D1 GOVDE5 = son 5 günün gövde ortancası (%). Sınıf (Cemal'in sayıları): DOJİ <= 0,50; KÜÇÜK <= 1,00; DEĞİL > 1,00. Yanında DOJI_SAY (5 günde gövdesi <= 0,50 olan gün) ve KUCUK_SAY (<= 1,00 olan gün).
- D3 GOVDE5_ORAN (hisseye özgü) = GOVDE5 / o 5 günden önceki 120 geçerli günün gövde ortancası (en az 100 gün; yoksa NA).
- D4 GOVDE5_YUZDE (kendi en küçük mumlarına göre) = son 5 günün gövde ortancasının, o 5 günden önceki 250 geçerli gündeki bütün kayan 5 günlük pencerelerin gövde ortancaları içindeki yüzdelik sırası (0 = hissenin kendi son bir yılının en küçüğü; en az 150 önceki geçerli gün; yoksa NA).
- Bilgi: BOY5 (%), BOY5_ORAN (= v3 G5_MED), BOY5_YUZDE (D4'ün boyla aynısı).
HAFTALIK (son 4 geçerli hafta; W-FRI; haftalık açılış = ilk geçerli günün açılışı, kapanış = son geçerli günün kapanışı):
- H1 HGOVDE4 = son 4 haftanın haftalık gövde ortancası (%); H3 HGOVDE4_ORAN = / o dört haftadan önceki 26 haftanın gövde ortancası. Bilgi sütunları; v2 K4_SAY / K4_MED / K4_MAX / KUTU4 ve haftalık BÖLGE (evet / hayır) yanında yazılır.

## 3. EVREN (iki tablo; karıştırılmaz)
- HAVUZ (ana): arastirma_cikti/oneri/kucuk_mum_bolge_gunluk_son_2026-12-05.csv satırları (v2 ön şartlarını geçenler; BIST 429, ABD 2.270).
- TARAMA DIŞI (ayrı tablo): fiyat verisi olup havuzda olmayan hisseler; her birinin yanında hangi ön şarttan kaldığı (kucuk_mum_bolge_2026-12-05.csv'deki şart sütunları / kod).
Veri: KM_SCR = /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri (bist/fiyat.pkl: dict, ['veri'] -> {sembol: DataFrame}; abd/fiyat/fiyat.pkl: 'veri' anahtarı olmayabilir; kucuk/tehol_gunluk.pkl MultiIndex sütun olabilir). Yalnız okunur; ağdan yeni fiyat indirilmez.

## 4. AYIKLAMA (sessiz atma yok; hepsi 'ayıklananlar' tablosunda nedeniyle kalır)
- Teyitli devralmalar: arastirma_cikti/oneri/kucuk_mum_devralma.csv (ilan_tarihi <= karar).
- Fiyat tabanlı sabit fiyat şüphesi (devralma / SPAC / tek fiyat): kucuk_mum_haftalik.py'deki mevcut devralma süzgeci aynen + ek işaret SABIT_SUPHE = son 20 geçerli günde kapanışların (en yüksek - en düşük) / ortanca < %1,5. İşaretliler A2'de webden teyit edilir; teyit edilemeyen işaretli ad listede kalır ama 'sabit fiyat şüphesi, teyit edilemedi' notu taşır.
- Bozuk / yetersiz veri: D3 ya da D4 NA; son geçerli gün karar günü değil.
- A2 web teyidi (aday adlar için): ABD: bekleyen devralma / birleşme / ihale teklifi, SPAC (kasa değerine yapışık), listeden çıkış; BIST: pay alım teklifi (çağrı), VBTS tedbiri (tek fiyat, brüt takas), işlem sırası kapalı. Teyitli sahte küçük mum AYIKLANIR ve kucuk_mum_devralma.csv'ye satır olur (kaynak adresiyle). Kaynak: birincil (SEC, şirket duyurusu, KAP, Borsa İstanbul); her adres WebFetch ile açılıp doğrulanır; açılamayan kaynak 'teyit edilemedi' sayılır; ağ engeli dolanılmaz.

## 5. "DAHA KÜÇÜK" TANIMI (sonuç görülmeden sabit)
REFERANS = v3 listesi (csv'de v3_liste; BIST 8, ABD 12). Her pazar için REF_MED = o pazarın liste hisselerinin D1, D3, D4 ortancaları.
DAHA KÜÇÜK ADAY = v3 listesinde olmayan, ayıklanmamış, kendi pazarının REF_MED değerinden D1, D3 ve D4'ün ÜÇÜNDE de küçük olan hisse. Sıra: D4 (küçükten büyüğe), eşitlikte D1. Havuz içi ve tarama dışı adaylar ayrı listelenir.
Her adayın yanında NEDEN LİSTEDE DEĞİL: haftalık bölge şartlarından hangisi (K4_SAY < 3, K4_MAX > 1,50, KUTU4 > 1,50), günlük boy şartı (G5_MED > 0,75 ya da G5_MAX > 1,50), ya da tarama dışı (hangi ön şart).
Ayrıca üç ayrı sıralamanın (D1, D3, D4) her pazarda ilk 15'i bilgi olarak verilir; 20'lik listenin her hissesinin üç ölçüdeki değeri ve evrendeki sırası yazılır.

## 6. BİLİNEN ÖRNEKLER (betimleme; kapı değil; kodun `test`inde yeniden üretilir)
D1, D3, D4, BOY5_ORAN: TEHOL 2024-12-06 ve 2024-12-13; RKLB 2026-03-13 ve 2026-03-20; OZYSR 2026-12-04. Cemal'in olumlu örneği (TEHOL) bu ölçülerde küçük ÇIKMIYORSA raporun başında açıkça yazılır (ölçü Cemal'in örneğini tutmuyor demektir).

## 7. ÇIKTI
- Kod: arastirma_cikti/oneri/kucuk_mum_sirala.py (tek dosya; hata yakalama; log; çakışma kapısı; komutlar `test`, `kos`, `pdf`; seçenekler `--karar` (varsayılan 2026-12-04), `--etiket` (varsayılan 2026-12-05), `--cikti`; KM_SCR ortam değişkeni; kucuk_mum_haftalik.py'den veri yükleme / haftalık mum / sayfa çizimi yardımcıları import edilebilir ama o dosya DEĞİŞTİRİLMEZ; `kos` ölçüye başlamadan IZ_KARNE.ik_kontrol_kapisi ile KUCUK_MUM_HAFTA_KONTROL.md'yi okur; sentetik birim testleri: gövde / boy, geçersiz gün atlama, D3 / D4 NA koşulları, yüzdelik sırası, karar sonrası bar kesilir).
- csv: arastirma_cikti/oneri/kucuk_mum_sirala_2026-12-05.csv (fiyat verisi olan BÜTÜN hisseler: sembol, pazar, havuz, v3_liste, bolge, ölçüler, üç sıra, sınıf, aday, ayıklama nedeni, neden listede değil, teyit durumu).
- Rapor: arastirma_cikti/oneri/KUCUK_MUM_SIRALA_2026-12-05.md: (1) düz dille 5-8 satır yanıt: daha küçük mumlu hisse var mı, kaç tane, hangileri, neden listede değillerdi; (2) 20'lik listenin tablosu (üç ölçü + sıralar + sınıf); (3) DAHA KÜÇÜK ADAYLAR, havuz içi; (4) tarama dışı adaylar; (5) ayıklananlar ve teyit kaynakları; (6) üç sıralamanın ilk 15'i; (7) dağılım: her pazarda GOVDE5 <= 0,50 ve <= 1,00 olan hisse sayısı ve payı; (8) bilinen örnekler; (9) KONTROL LİSTESİ; (10) HATA.
- PDF (Cemal işaretleyecek): arastirma_cikti/oneri/KUCUK_MUM_SIRALA_GRAFIK_2026-12-05.pdf: v3 PDF'inin sayfa düzeni (dikey 6 x 9 inç; DejaVu Sans gömülü; en küçük yazı 9 punto; üstte haftalık 52 hafta, altta günlük 126 gün + hacim, son 5 gün koyu gri; altta '☐ ✓ gerçekten küçük  ☐ ✗ değil'). KAPAK: başlık 'Daha küçük mumlu hisseler (doji ölçüsü) — 4 Ara 2026'; 'Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin.'; ölçü üç satırla düz dille; sayılar; içindekiler. HER ADAY BİR SAYFA: havuz içi adaylar, pazar başına EN ÇOK 15 (sıra §5); fazlası csv'de kalır ve kapakta 'gösterilmeyen N aday' diye sayıyla yazılır. Sayfa başlığında: gövde ortancası (%), sınıf (DOJİ / KÜÇÜK), kendi normaline oranı, kendi geçmişindeki yüzdeliği ve 'neden listede değildi' (kısa). SON SAYFA: tarama dışı adaylar tablosu + 20'lik listenin üç ölçüdeki sırası.
- Levhalar (ana modelin gözü için): KM_SCR/kucuk/levha/levha_SIRALA_NN.png (2 x 3; günlük son 60 gün; son 5 gün koyu gri; hücre başlığında pazar, hisse, GOVDE5, sınıf) ve kapak PNG'si KM_SCR/kucuk/onay_sirala_kapak.png.
- Ara dosyalar (scratch): KM_SCR/kucuk/sirala/adaylar_teyit_oncesi.json (A1), teyit.json (A2), BITTI_SIRALA.md (A3: düz yanıt, sayılar, dosya yolları, levha yolları, HATA, defter kayıt metni önerisi, `git status --short`), DENETIM_SIRALA.md (A4).

## 8. YASAKLAR (bütün aşamalar)
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, .claude/ altı, arastirma_cikti/col_qwen/ altı, bütün iş tanımları, kucuk_mum_haftalik.py, tarama_v2_*.py, 2026-12-05 etiketli mevcut rapor / csv / PDF / GOZ md. (kucuk_mum_devralma.csv'ye yalnız A3 teyitli satır EKLER.)
- git commit / push yok; kullanıcıya dosya gönderme / yayın yok. E-posta, anahtar, kullanıcı / proje sahibi adı hiçbir dosyaya, komuta ya da ağ isteğine yazılmaz. Ham fiyat repoya yazılmaz. Getiri / sonrası hesabı yok. Eşikler (0,50; 1,00; pencere 5 / 120 / 250; 15 sayfa sınırı) değişmez.
- Kontrol listesi K1-K14 (scratchpad oneri/kontrol.txt) kod yazmadan önce okunur; raporda KONTROL LİSTESİ ve HATA başlıkları zorunlu (bulunan her hata, kendi hatası dahil).
