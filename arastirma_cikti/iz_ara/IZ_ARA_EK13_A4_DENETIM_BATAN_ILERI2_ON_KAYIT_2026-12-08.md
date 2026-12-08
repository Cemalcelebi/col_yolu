# İZ ARAMA DEVRİ 5 — EK ÖN KAYIT 13 (8 Aralık 2026): 'TEPEDEN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ GÜÇLÜ TEPKİ' — BAĞIMSIZ DENETİM + BATAN ŞİRKET KOLU + İLERİ TEST 2 LİSTESİ

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları ve EK12'nin tanımları AYNEN. Bu ek üç koldur; koşulardan ÖNCE commit edilir.

## Neden (EK12 / Devir 4 sonucu; ana model satır dosyalarından yeniden hesapladı)
- E1 (A4_U1; n 2.998): kova eşine göre +2,43 [+0,90; +4,12]; düşmüş eşe göre +3,28 [+1,65; +5,02]; düşmüş eşler içindeki sıra +0,041 [+0,031; +0,051]; habersiz yükseliş ikizine göre +6,48; aynı şirketin olaysız düşmüş günlerine göre +2,89 [+0,59; +5,20]; ters hücre yok (2013-17 +2,2; 2018-22 +0,7; 2023-26 +4,1). Kalan şartlar: (e)'nin medyan alt şartı (medyan FARK -2,51, plasebo medyanı -1,40) ve (f) portföy. E2 (A4T_U1; n 2.097): +2,17 / +2,99 / +0,046; portföy şartı geçti; kalan yalnız (e)'nin medyan alt şartı (-1,65 / -1,45). ETİKET (ön kayıt tablosu): ETKİ VAR, ŞARTLI.
- İleri test 1 (tepki günü Haziran - 8 Eylül 2026): A4_U1 n 103 +2,4 / düşmüş eşe +8,0; A4T_U1 n 56 +8,8 / +15,6; A3_U2 n 133 +7,2 / +12,6: YÖN TUTTU (düşen piyasa; mutlak ortanca eksi).
- İddia taşıyan sonuç (emare düzeyi): CLAUDE.md gereği yazan ile sınayan ayrı olmalı (KOL F1). EK12'de ön kayıtlı batan şirket kolu tetiklendi ((a), (b), (g) EVET) (KOL F2). İkinci ileri test için olay listesi getirisi dolmadan dondurulur (KOL F3).

## KOL F1 — BAĞIMSIZ DENETİM (ayrı model; ölçüm raporunu, kodunu, satır dosyalarını ve sonuç json'unu OKUMAZ)
Girdi: ön kayıtlar (EK8, EK11, EK12), ham veri (sec_bildirim.parquet, eylem.parquet, fiyat paneli, ileri fiyatlar) ve yalnız kimlik kopyası (IA_SCR/a4/olay_kimlik.csv: tanım, sembol, T).
1. Olay listesi kendi koduyla kurulur (A4_U1, A4T_U1); kimlik kopyasıyla karşılaştırılır (ortak / yalnız denetçi / yalnız ölçüm; farkın nedeni).
2. FARK (kova eşi), FARK_D2, SIRA_D2, FARK_B, PL2 farkı; hücreler; ay kümeli aralık. İleri test 1 (A4_U1, A4T_U1, A3_U2) aynı tanımla.
3. Geleceğe bakma: 25 olayda elle (ham SEC kabul zamanı -> T; T-1 kapanışı; 250 günlük tepe; giriş T+1 açılışı); 300 olayda kesme (T'den sonrası silinince DÜŞMÜŞ, TG, U1, OYN, TEMİZ aynı).
4. ÇÜRÜTME KOLLARI (hepsi raporlanır; karar etiketi EK12 tablosundan değişmez, yalnız 'kırılgan' notu düşülür):
   - uçların %1'i kırpılmış ve sınırlanmış ortalama; en büyük 10 olay hariç; en kalabalık ay hariç; şirket kümeli aralık;
   - yıl yıl FARK_D2 (n >= 30 yıllar; kaçında artı); 2023-26 hariç birleşik;
   - işlem değeri: < 1 M$, 1 - 5 M$, >= 5 M$; giriş fiyatı: < 1 $, 1 - 5 $, >= 5 $;
   - giriş gecikmesi: giriş T+2 açılışı; T+1 açılışı T kapanışının %10'dan fazla üstündeyse olay hariç;
   - işlem maliyeti duyarlılığı: gidiş-dönüş %1 ve %2 düşülünce FARK_D2'nin işareti (eşe maliyet yazılmaz);
   - bilanço dışı madde karışımı: 8-K'da 2.02 ile birlikte 1.01 / 3.02 / 5.02 olanlar ayrı satır;
   - EŞ D2 havuzunda da 'son 60 günde 2.02'li 8-K yok' şartı (bilanço mevsimi etkisini ayırmak için);
   - ters yön aynası: 2.02 VE TG <= -%10 VE DÜŞMÜŞ (aynı cetvelle FARK_D2 ve SIRA_D2): 'yön mü, büyük hareket mi' sorusu.
5. PL1 (50 tekrar) kova eşi ve EŞ D2 ile.
Çıktılar: iz_ara_a4_denetim.py, IZ_ARA_A4_DENETIM.md, iz_ara_a4_denetim.json; satırlar IA_SCR/a4_denetim/.

## KOL F2 — BATAN ŞİRKET KOLU (yaşayan evren yanlılığının büyüklüğü)
Soru: bugün işlem görmeyen (kottan çıkmış / batmış / devralınmış) ABD şirketlerindeki A4 olayları eklenince E1'in düşmüş eşe göre üstünlüğü kalıyor mu?
Veri (yalnız eldeki ve bedava): /tmp/veri2 K34 fiyatları ve SEC özeti (yalnız okunur); 8-K madde ve kabul zamanı eksikse yalnız data.sec.gov/submissions (genel istemci adı col-yolu-arastirma/1.0; en çok 8 istek / sn; engel dolanılmaz); fiyatı eksik batan şirket için Tiingo yalnız yedek ve EN ÇOK 400 sembol (aşılmaz; ücretli katman açılmaz). Ham veri IA_SCR/batan/ altında kalır, repoya girmez.
Tanım: 'batan küme' = yaşayan 3.749 hisselik panelde OLMAYAN ve fiyat serisi 2026-05-29'dan önce biten şirketler. Olay tanımı (A4; U1 eşiği DV20 >= 200 bin $) AYNEN; TG'nin piyasa ortancası yaşayan panelden.
Ölçü: r60 iki biçimde: (i) seri 60 günden önce biterse son fiyatla çıkış; (ii) seri 60 günden önce biterse -%100 (alt sınır; devralmalar için aşırı kötümser, bu yüzden son 8-K'sı / son fiyat davranışı devralma gösterenler ayrı sayılır). FARK_D2 = r60 - yaşayan panelin EŞ D2 ortalaması (eş havuzuna batan kümenin DÜŞMÜŞ hisse-günleri de eklenmiş biçimi ayrıca).
Rapor: batan kümede şirket sayısı, veri kapsaması (kaçının fiyatı / 8-K'sı bulundu; kapsanamayan pay açıkça), A4 olay sayısı (yaşayan 2.998'e oranı), batan olayların r60 ortalaması / ortancası, 60 gün içinde serisi biten pay; BİRLEŞİK (yaşayan + batan) FARK_D2 (i) ve (ii) ile, ay kümeli aralık.
Ön kayıtlı okuma: birleşik FARK_D2 (i) > 0 ve alt ucu > 0 -> 'yaşayan evren yanlılığı sonucu değiştirmiyor (kapsanan kümede)'; (i) alt ucu <= 0 -> 'sonuç yaşayan evrene bağlı: KIRILGAN'; kapsama < %50 ise okuma 'ÖLÇÜLEMEDİ (kapsama)'. (ii) yalnız alt sınır bilgisidir.
Çıktılar: iz_ara_a4_batan.py, IZ_ARA_A4_BATAN_KONTROL.md, IZ_ARA_A4_BATAN_RAPOR.md, iz_ara_a4_batan_sonuc.json.

## KOL F3 — İLERİ TEST 2 LİSTESİ (getiri dolmadan dondurulur)
- Olaylar: tepki günü T 2026-09-09 .. 2026-12-03; tanımlar ve kod (iz_ara_a4.py) değişmeden: A4_U1, A4T_U1 (birincil), A4_U2, A3_U2, A5_U2 (bilgi). Liste GETİRİ HESAPLANMADAN yazılır: tanım, sembol, T, giriş günü, TG, düşüş oranı, DV20, TEMİZ, TB / GB / PS.
- Liste repoya girer (arastirma_cikti/iz_ara/iz_ara_a4_ileri2_liste.csv): ileri testin örneklemidir; ÖNERİ DEĞİLDİR, 'izleme' bile değildir (dosya ve risk kapısından geçmedi).
- Okuma: 60 işlem günlük pencereler dolunca (son giriş 4 Aralık 2026 -> Mart 2027 başı), BİR KEZ, aynı kodla: 'YÖN TUTTU' = ortalama FARK > 0 VE ortalama FARK_D2 > 0 VE SIRA_D2 ortalaması > 0 (EK12 ile aynı). İleri test 3: 2027 ilk çeyrek bilançoları (tepki günü Ocak - Mart 2027; okuma Haziran 2027).
- İZ için: üç ileri testte aynı yön + kasa kuralı; Avrupa karşılığı olmadığı için en fazla ABD-ADAY / ABD izi diye yazılır.

## Sınırlar
EK12'deki sınırlar aynen; F2 yalnız eldeki bedava veriyle kapsanabilen batan şirketleri görür (kapsama sayıyla yazılır); F3 listesi geçici veriyle (4 Aralık 2026'ya kadar fiyat) kurulur, okuma gününde aynı kodla yeniden üretilir ve iki liste karşılaştırılır.
