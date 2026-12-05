# EK İŞ TANIMI — SIRALAMA v2 (göz kapısında görülen ölçü kusurları), 5 Aralık 2026

Yazan: ana model. Bu dosya v2 koşusundan ÖNCE yazıldı. Ana iş tanımı: KUCUK_MUM_SIRALA_IS_TANIMI_2026-12-05.md (hedef, veri, evren, ayıklama, teyit kuralı, YASAKLAR aynen geçerli); bu EK ile çelişen yerde EK geçerlidir. v1 çıktıları (kucuk_mum_sirala_2026-12-05.csv, KUCUK_MUM_SIRALA_2026-12-05.md, KUCUK_MUM_SIRALA_GRAFIK_2026-12-05.pdf) kayıt olarak kalır, DEĞİŞTİRİLMEZ ve Cemal'e gönderilmez.

## 1. NEYİ NEDEN YANLIŞ BULDUK (ana model v1 levhalarına baktı: levha_SIRALA_01..03; PDF gönderilmeden önce)
1. ORTANCA BÜYÜK GÜNÜ GÖRMÜYOR: BIST #2 INVES'te son gün yaklaşık +%10'luk yeşil mum var, GOVDE5 %0,38 'DOJİ' çıktı; ARSAN, SAYAS, RSG, OTIS'te beş günün bir-ikisi belirgin gövdeli. v3'te bunun karşılığı 'en büyük' şartıydı (G5_MAX); gövde ölçüsüne konmamıştı.
2. UZUN FİTİL: gövde küçük ama fitil çok uzunsa (KUTPO) göz küçük mum görmez. Cemal'in ilk tarifi boydur (fitiller dahil), son tarifi dojidir; ikisi çelişmez: gözün gördüğü küçük mumda gövde de boy da küçüktür. v1 adayı boy şartı aramıyordu.
3. FİYAT ADIMI (A3 HATA 1): düşük fiyatlı hissede bir fiyat adımı doji eşiğinden büyük (GSRAY 0,66 TL: 1 adım = %1,5), gövde 0 ya da 1 adım çıkıyor. AYIKLAMA YAPILMAZ: Cemal'in kendi örneği TEHOL (Aralık 2024, yaklaşık 1,6 TL; 1 adım = %0,6) aynı durumdadır ve Cemal'in gözünde küçük mumdur. Yalnız bilgi notu olur.
4. SON GÜNLERDE SABİT FİYAT: ZRGYO'da son 5 gün neredeyse aynı fiyat; 20 günlük SABIT_SUPHE bunu görmüyor.
5. 'Üç ölçüde de liste ortancasından küçük' tanımı (v1 §5) BIST'te anlamsızlaştı: BIST listesinin gövde ortancası %1,46 (listenin kendisi doji ölçüsünde küçük değil), eşik gevşek kaldı.

## 2. v2 TANIMI (sonuç görülmeden sabit; eşik aranmaz)
Ek ölçüler: GOVDE5_MAX = son 5 geçerli günün en büyük gövdesi (%). ADIM_ORAN = tahmini fiyat adımı (son 20 geçerli günün açılış / en yüksek / en düşük / kapanış değerleri arasındaki sıfırdan büyük en küçük fark) / karar günü kapanışı (%); ADIM_KABA = ADIM_ORAN > %0,25 (bilgi). SABIT5 = son 5 geçerli günde kapanışların (en yüksek - en düşük) / ortanca < %0,5 (bilgi; teyide gider).
KÜÇÜK MUM v2 (bir hisse için, dört şartın hepsi):
 (a) GOVDE5 <= %1,00 (Cemal: küçük = doji ya da dojiden biraz büyük; tam doji şart değil);
 (b) GOVDE5_MAX <= %2,00 (beş günde büyük gövde yok; v3'teki oranla aynı: en büyük = ortanca eşiğinin 2 katı);
 (c) günlük boy şartı, v3 ile aynı ve değişmez: BOY5_ORAN (= G5_MED) <= 0,75 ve G5_MAX <= 1,50;
 (d) ayıklanmamış (ana iş tanımı §4) ve D3 / boy ölçüleri hesaplanabilir.
ADAY v2 = KÜÇÜK MUM v2 olup v3 listesinde OLMAYAN hisse. Sıra: BOY5_ORAN (küçükten büyüğe; ölçekli grafikte gözün gördüğü), eşitlikte GOVDE5. Havuz içi ve tarama dışı ayrı.
LİSTEDEN KÜÇÜK işareti (bilgi sütunu): adayın GOVDE5'i ve BOY5_ORAN'ı, kendi pazarındaki v3 liste hisselerinin ortancalarının ikisinden de küçük.
20'LİK LİSTENİN KENDİSİ: her liste hissesi için (a), (b) ayrı ayrı geçti / kaldı; 'listede olup doji ölçüsünü de geçenler' ayrı tablo.
Her adayın yanında NEDEN LİSTEDE DEĞİL (haftalık şartlardan hangisi; K4_SAY değeri açıkça; 'bir hafta eksik' = K4_SAY 2 ve öteki haftalık şartlar tamam) ve ADIM_KABA / SABIT5 notları.

## 3. BİLİNEN ÖRNEKLER (kodun testinde; kapı sınaması)
TEHOL 2024-12-06 ve 2024-12-13, RKLB 2026-03-13 ve 2026-03-20, OZYSR 2026-12-04 için (a)-(c) ayrı ayrı. Cemal'in olumlu örneği TEHOL 13 Aralık 2024 v2'den KALIRSA: eşik OYNATILMAZ; raporun ve BITTI dosyasının ilk satırına 'KAPI CEMAL'İN ÖRNEĞİNİ ELİYOR: hangi şart, hangi değer' yazılır ve iş yine tamamlanır.

## 4. TEYİT
PDF'e yalnız web teyidinden geçmiş ad girer. v1'de teyit edilmiş adlar (scratch kucuk/sirala/teyit.json) yeniden teyit edilmez. Teyide gidecek YENİ adlar: her pazar için v2 havuz içi adayların ilk 20'si + tarama dışı adayların ilk 8'i içinden daha önce teyit edilmemiş olanlar + bunlar arasında SABIT5 işaretliler. Yeni teyit sonuçları scratch kucuk/sirala/teyit2_BIST.json ve teyit2_ABD.json dosyalarına yazılır.

## 5. ÇIKTI (v2; yeni adlar)
- Kod: kucuk_mum_sirala.py güncellenir (`--surum v2` varsayılan; `--surum v1` eski sonucu yeniden üretir; test v1 + v2; yeni sentetik testler: beş günün biri büyük gövdeli -> (b)'den kalır; uzun fitilli doji -> (c)'den kalır; fiyat adımı kaba -> yalnız not; SABIT5).
- arastirma_cikti/oneri/kucuk_mum_sirala_v2_2026-12-05.csv, KUCUK_MUM_SIRALA_V2_2026-12-05.md, KUCUK_MUM_SIRALA_V2_GRAFIK_2026-12-05.pdf (düzen ana iş tanımı §7; kapak başlığı 'Daha küçük mumlu hisseler — 4 Ara 2026'; kapakta dört şart düz dille; sayfa başlığında gövde ortancası ve en büyüğü (%), boy oranı, K4_SAY, 'neden listede değil', varsa 'fiyat adımı kaba' / 'son 5 gün sabit fiyat' notu; pazar başına en çok 15 sayfa; gösterilmeyen sayısı kapakta; son sayfa: tarama dışı adaylar + 20'lik listenin (a) / (b) tablosu).
- Rapor başı düz dille 6-8 satır: kaç hisse v2 küçük mum (pazar pazar; havuz / dışı); 20'lik listeden kaçı doji ölçüsünü de geçiyor (adlarıyla); listede olmayan adaylar neden listede değil (kaçı 'bir hafta eksik'); kusur ve sınırlar.
- Levhalar: KM_SCR/kucuk/levha/levha_SIRALA2_NN.png (yalnız PDF adayları; 2 x 3; günlük son 60 gün; son 5 gün koyu gri; başlıkta pazar, sıra, hisse, gövde ortanca / en büyük, boy oranı); kapak KM_SCR/kucuk/onay_sirala2_kapak.png.
- Scratch: kucuk/sirala/BITTI_SIRALA2.md (düz yanıt, sayılar, PDF adları sırayla, 20'lik listenin (a) / (b) tablosu, bilinen örnekler, dosya ve levha yolları, KONTROL LİSTESİ, HATA, git status); kucuk/sirala/DENETIM_SIRALA2.md (bağımsız denetim).
