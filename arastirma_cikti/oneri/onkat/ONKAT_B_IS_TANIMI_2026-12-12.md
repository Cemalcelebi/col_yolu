# ONKAT-B: riskli yol (10 kat hedefli, zarardaki şirketler de evrende) - iş tanımı / ön kayıt

Yazan: ana model, 12 Aralık 2026. Koşu: limit açılınca (Çarşamba 16 Aralık gecesi / Perşembe sabahı). Bu dosya koşudan önce commit edilir ve değiştirilmez; ek gerekirse EK dosyası yazılır.

## 0. Karar ve dayanağı
- Cemal (12 Aralık 2026): "Sen en akılı olanı seç ben bilmiyorum" ve hemen ardından "Risk almadan iş olmaz".
- Ana modelin okuması: B yolu (10 kat hedefi kalır; zarardaki / geliri ileride şirketler de evrene girer). Cemal itiraz ederse değişir.
- Neden B'nin KURALLI hali: ölçülmüş sayılar (T1; yalnız yaşayan hisseler):

| Grup | 3 yılda 10 kat gören | 3 yıl sonunda 10 katta | 3 yılda 2 kat gören | 3 yıl sonunda yarıda |
|---|---|---|---|---|
| Kârlı + büyüyen + küçük (A) | %0,5 | %0,2 | %30 | %14 |
| En oynak beşte bir (B'ye en yakın ölçülmüş grup) | %6,1 | %2,2 | %47 | %38 |

- Tek hissede 10 kat görme şansı 100'de 6; 100'de 38 yarıda bitiyor. Kazananı önceden ayıran ölçülmüş işaret YOK (iz arama devirleri 1 - 7). Ölçülmüş tek koruma kaçınma kapısıdır (kaybedeni ayırıyor, kazananı azaltmıyor). Geçmiş kayıplar (PAPIL, QMLS, TERA) sinyalden değil BOYUTTAN geldi.
- Bu yüzden B'nin çıktısı TEK HİSSE DEĞİL, küçük ve eşit boyutlu SEPETTİR (en çok 5 ad). Kaba hesap (bağımsızlık varsayımıyla; seçimimizin taban orandan iyi olduğu varsayılmadan): 5 adlı sepette en az birinin 3 yılda 10 katı görmesi yaklaşık dörtte bir; adların yaklaşık ikisi 2 katı görür, yaklaşık ikisi yarıda biter. Bu sayı T2 ile (aşağıda) B kapılarının kendi nüfusunda yeniden sayılacak.

## 1. Evren ve veri
- NYSE / Nasdaq; piyasa değeri 50 M$ - 3 B$; 20 günlük ortalama işlem değeri >= 1 M$; SPAC, fon, kabuk şirket ve bekleyen devralma dışarıda.
- Veri: DeepSeek görev 1 tablosu (DEEPSEEK_GOREV_1_2026-12-12.md, ADIM 2) denetimden geçerse o; geçmezse onkat_kapi.py, üç kusuru (net borç: kira / dönüştürülebilir / vadeli kredi; tek seferlik vergi; 4 Aralık sonrası bilanço) düzeltilerek (opus). DeepSeek çıktısı denetimden önce hiçbir kapıya girmez.

## 2. Kapılar (eşikler bu dosyada sabit; liste görülmeden yazıldı)
- B-a KAÇINMA (eleme): son 500 günde ters bölünme; son 250 günde geç bildirim (NT 10-K / NT 10-Q); piyasa değeri 50 M$ altı. Bilgi sütunu (eleme değil): son 250 günde kayıtsız pay satışı (8-K 3.02), denetçi değişikliği, varlık %50+ büyümüş, raf satışı.
- B-b BÜYÜME, iki sınıf:
  - B1 "geliri var, kârı yok / az": 12 ay satış >= 20 M$ VE son çeyrek satışı bir yıl öncesinin >= 1,30 katı VE brüt kâr artı.
  - B2 "geliri ileride": B1 şartını sağlamıyor ama birincil kaynakta (SEC eki) imzalı, tutarı ve takvimi yazılı sözleşme / onay / devreye alma var. Mekanik bulunmaz; W1 - W7 taramalarında adı geçip kâr kapısından kalanlar + bir yeni web taraması. En çok 10 ad dosyaya gider. (DGXX bu sınıftandır.)
- B-c PİST: serbest nakit akışı artı YA DA (nakit + kısa vadeli yatırım) / son 12 ayın nakit yakımı >= 18 ay.
- B-d SEYRELME: son 12 ayda pay artışı <= %20; dönüştürülebilir tahvil + varant, payların %20'sini aşmıyor (dosyada doğrulanır).
- B-e BORÇ: net borç (tahvil dahil, kira hariç) <= 0 YA DA en yakın borç vadesi >= 24 ay.
- Kârlı şirketler evrenden ÇIKARILMAZ: ONKAT'ın 55 adı ve dosyaları aynen geçerlidir; B onlara zarardaki şirketleri ekler.

## 3. Dosya, çürütme, 10 kat matematiği
- Dosyaya gidenler: B1'de son çeyrek büyümesine göre ilk 25 (eşiksiz sıra) + B2'de en çok 10. Dosya biçimi ONKAT_EK2'deki 12 bölüm; ilk beş satır PARAYA DÖNÜŞME TAKVİMİ (gelir bugün var mı; yoksa hangi olaya ve tarihe bağlı; o tarihe kadar gereken nakit ve beklenen seyrelme).
- 10 KAT MATEMATİĞİ (zarardaki şirket yazımı): hedef piyasa değeri = 10 x bugünkü; F/K = sektör (bulunamazsa 18); hedef net marj = yönetimin yazılı hedefi ile kârlı emsallerin ortancasından KÜÇÜK olanı; gereken satış = hedef piyasa değeri / (F/K x hedef marj); gereken yıllık büyüme 5 yıl için. SIĞIYOR = gereken <= 1,25 x son iki yılın gerçek yıllık büyümesi VE aynı yolu yürümüş emsal var. Gerçek büyüme <= 0 ise SIĞMAZ. 12 ay satış 20 M$ altındaysa (B2) büyüme yerine sözleşmeli gelir kullanılır: sözleşmelerin yıllık geliri, gereken satışın en az %20'si değilse SIĞMAZ. Çarpan genişlemesi hükme katılmaz.
- Çürütme (dosyayı görmeden, opus): en yakın 6 ada. Öldürücü bulgu: işletme sürekliliği dili, süren kamu davası, tek müşteri > %50 ve sözleşmesi 12 ay içinde bitiyor, yönetimin son 12 ayda net satışı piyasa değerinin %2'sini aşıyor, beklenti son iki çeyrekte iki kez kesildi.

## 4. Seçim ve çıktı
- SEPETE GİRER: (i) dosya kapıları birincil kaynaktan doğrulandı, (ii) çürütmede öldürücü bulgu yok, (iii) 10 kat 5 yılda sığıyor. En çok 5 ad.
- Hiçbiri sağlamazsa sonuç 'çıkmadı; en yakını şu, eksiği şu' diye yazılır; en yakın ad 'aday' diye adlandırılmaz (11 Aralık kuralı aynen).
- Ölçülmüş sinyal olmadığı için sepetteki ad 'öneri' değil 'İZLEME ADAYI'dır ve bu her mesajda yazılır.

## 5. Taban oran T2 (sepetin beklenen sonucu; opus; onkat_taban.py ile aynı yöntem)
B1 kapıları (B-a, B-b B1, B-c, B-d, büyüklük) karar gününde bilinen veriyle 2013 - 2023 başlangıçlarına uygulanır: 3 ve 5 yılda 10 kat gören / pencere sonunda 10 katta, 2 kat gören, yarıda biten; yanında aynı gün bütün hisseler ve kaçınma işaretliler; şirket başına sayım; kesme testi. 'Yalnız yaşayan hisseler' notu her tabloda.

## 6. Risk kuralı taslağı (Cemal onaylamadan alım kuralı sayılmaz)
- Sepetin toplamı, Cemal'in kaybetmeyi kabul ettiğini yazdığı tutarı aşmaz; her ad eşit pay (en çok beşte bir).
- Zarardaki ada olaysız ekleme yok. 2 katta anapara çekilir (mevcut kural).
- Yazılı çıkış olayları: paraya dönüşme takvimi kayarsa; pist 12 ayın altına inerse; kaçınma işareti çıkarsa; seyrelme %20'yi aşarsa.
- Aynı sektörde ikinci ad yoğunlaşma uyarısıyla.

## 7. Çalışma düzeni
- Kod / ölçüm opus; web / dosya sonnet; mekanik haiku. Alt ajanlar defter dosyalarına dokunmaz. Kontrol listesi (IK_KONTROL) koşudan önce EK dosyasında doldurulur.
- Denetim (ana model): kapı girdileri en az 4 adda ham SEC verisinden; T2'den iki hücre satır dosyasından; en yakın adların 10 kat hesabı elle.
- BIST bu işe girmez. Açık pozisyonlar (DGXX, QMLS, YEOTK) için bu iş öneri ya da çıkış çağrısı değildir.
