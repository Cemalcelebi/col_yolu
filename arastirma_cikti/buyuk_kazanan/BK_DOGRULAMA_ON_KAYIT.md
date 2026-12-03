# BK DOĞRULAMA ÖN KAYDI (ana model; 3 Aralık 2026; mühür açılmadan ÖNCE)

Bu dosya commit edilmeden mühür verisi açılamaz (bk_ortak.bk_muhur_ac). BK_ON_KAYIT.md §8'in uygulanış ayrıntısıdır; §8 gevşetilmez.
Ana model bu dosyayı yazarken yalnız keşif tablolarını (BK_KESIF_TABLO.md, BK_ADAY_KURALLAR.md) gördü; doğrulama dönemine ait hiçbir kural / özellik sonucu görmedi. (Önceden görülenler BK_ON_KAYIT §2: 2025-26 rüzgâr hücresinin toplam eşli farkı ve 15 büyük kazanan adı.)

## D1. Dondurulan kurallar
- Kural dosyası: arastirma_cikti/buyuk_kazanan/bk_kurallar.py, sha256 35bcd5e9834ddf7fdad2db23969ad68e270527062632324aeccc4554e9d282ad. DEĞİŞTİRİLMEZ; sha uymazsa ölçüm durur.
- bk_ortak.py sha256 2e6e84ce87d79c693893d4d55e38302b8cf7da979fc384050c9c48223ed89a60. Aile özellik dosyaları (aile/F4_hacim.py, F6_sektorici.py, F8_bildirim.py) commit 0123e78'deki halleriyle.
- Kurallar (bayrak = bk_kurallar.kural_bayraklari(veri); eşikler mutlak ya da o günkü evren içi yüzdelik; keşif verisine bağlı hiçbir sayı yok):
  - R1 (taban: tüm rüzgâr olayları): son 90 günde en az 5 adet 8-K.
  - R2 (taban: oynak, sg60 >= 0,030): alt sektöründe son 120 gün getirisinde ilk 3.
  - R3 (oynak): son 20 gün fiyat yukarı VE son 20 gün ortalama hacmi önceki 60 günün ortalamasından yüksek.
  - R4 (oynak): 20 günlük işlem değeri o gün evrenin en düşük ~%24'ünde (es_islem_20 <= 0,23644).
  - R5 (oynak): 60 gün getirisinin alt sektör içi sırası >= 0,89231.
  - R6 (tüm): 60 günde yükselen gün hacmi / düşen gün hacmi, ln >= 0,48704.
  - R7 (oynak; birleşik): R1 şartı VE R3 şartı.
- Doğrulamaya giden kural sayısı m = 7 (Holm).

## D2. Veri ve dönem
- Veri: bk_muhur_ac() (BK_DOGRULAMA=1). Olaylar: rüzgâr olayları, giriş >= 2025-04-01 (DOĞRULAMA; beklenen sayı 2.858; sayı tutmazsa ölçüm durur ve ana modele yazılır). Fon krizi kesiği 2026-08-31 (60 günlük pencere kesiği aşan olay havuzda yok).
- AMBARGO (2025-01-01..03-31; 531 olay) yalnız bilgi satırıdır; karara girmez.
- Etiketler (BK_ON_KAYIT §4): BK r60 >= +0,50; ÇBK >= +1,00; BKy <= -1/3; ÇBKy <= -0,50. Giriş t+1 açılış; r60 = 60. işlem günü kapanışı / giriş - 1.
- Özellikler tam veri matrisinde hesaplanır, ama her olay için yalnız t ve öncesi okunur (kural dosyası gelecek testinden geçti; doğrulama ajanı mühür verisinde 2 kesikle (2025-09-30, 2026-01-30) yeniden sınar: kesik veride hesaplanan bayrak = tam veride hesaplanan bayrak, kesikten önceki olaylarda birebir).
- YAN VERİ SONU: SEC 8-K kaydının (sec_bildirim) son yayın günü Y ise, R1 ve R7 için t > Y - 5 işlem günü olan olaylar o kuralın hem R içi hem R dışı tarafından çıkarılır (veri olmayan dönemde 'bildirim yok' sayılmaz); çıkarılan olay sayısı yazılır. Kalan olay 1.000'in altına düşerse R1 ve R7 ÖLÇÜLEMEDİ.

## D3. Ölçü ve karar (kural başına; BK_ON_KAYIT §8)
- Taban içinde: KAT_R = P(BK | R) / P(BK | taban içi, R dışı). NET_R = [P(BK) - P(BKy)]_R - [P(BK) - P(BKy)]_(R dışı), puan.
- Aralık: ay (giriş ayı) kümeli bootstrap, 5.000 çekim, tohum 20261203; yüzdelik aralığı. Paydası sıfır olan çekim sayılmaz; böyle çekim %5'i geçerse kural ÖLÇÜLEMEDİ.
- p_KAT = (1 + #{KAT* <= 1}) / (B + 1), tek yanlı. Holm (aşağı adımlı, m = 7, alfa 0,05).
- TUTTU (ADAY) = R içinde olay >= 100 VE R içinde BK >= 10 VE Holm'dan geçen p_KAT VE NET_R'nin iki yanlı %95 aralığının alt ucu > 0.
- TUTMADI = TUTTU değil VE KAT_R'nin iki yanlı %95 aralığının üst ucu < 1,5.
- Aksi halde ÖLÇÜLEMEDİ.
- Sonuç 'ADAY'dır, iz değildir (CLAUDE.md 2 Aralık kuralı: iz için ileri test + kasa kuralı). 'TUTTU' çıkan kural için yanında yazılır (karar değiştirmez, okuma notudur): en çok BK çıkaran 3 sektör-ay kümesi çıkarılınca ve Biotechnology çıkarılınca KAT > 1 ve NET > 0 kalıyor mu ('kümeye bağlı' / 'küme sağlam').

## D4. Kalibrasyon (gerçek kural sonucu okunmadan ÖNCE; ayrı komut, çıktısı dosyaya yazılmadan sonuç komutu çalışmaz)
- Aynı doğrulama olayları ve gerçek r60 etiketleriyle; kalibrasyonda bootstrap 1.000 çekim.
- (a) YANLIŞ ALARM: 7 gerçek kuralın bayrakları ay x taban içinde karıştırılır (2.000 kez); her seferinde D3 karar kuralı (Holm m = 7 dahil) uygulanır. Ölçü: 'en az bir kural TUTTU' oranı. > %10 ise karar kuralı kusurludur: SONUÇ OKUNMAZ (hepsi ÖLÇÜLEMEDİ, kusur yazılır).
- (b) YAKALAMA: gömülü sahte kural, iki tabanda ayrı (tüm; oynak), taban içi kapsama %20; ay payları R3'ün o aydaki gerçek kapsamasıyla orantılı (yalnız ay payları kullanılır, getiri ilişkisi değil). Bayrak BK olaylarına p1 = KAT x c / (1 - c + KAT x c) olasılığıyla, öteki olaylara kapsamayı %20'de tutan olasılıkla atanır (BKy'den bağımsız). KAT = 1,5 ve 2,0; 1.000'er kez. Karar eşiği: p_KAT <= 0,05 / 7 (Holm'un en sıkı basamağı) + NET alt uç > 0 + olay / BK şartı. Bir tabanda KAT 2,0 yakalama < %50 ise o tabandaki bütün kural kararları ÖLÇÜLEMEDİ okunur.
- (c) OYNAKLIK SAHTE KURALI: bayrak olasılığı yalnız sg60'ın ay içi sırasıyla artar (kapsama %20; getiriden koşullu bağımsız), iki tabanda ayrı; 1.000'er kez. TUTTU oranı > %10 ise karar kuralı oynaklığı ödüllendiriyor demektir: o tabanda SONUÇ OKUNMAZ.

## D5. Bilgi satırları (karar değil)
- Kural başına: 2025 ve 2026 girişleri ayrı (KAT, NET, n, BK); P(ÇBK) R / dışı; ortalama eşli fark R / dışı; ortanca r60 R / dışı; mutlak paylar (R içindeki olayların yüzde kaçı 60. günde +%50 ve üstünde, yüzde kaçı -%33 ve altında); kontrol örnekleminde (rüzgârsız eşler) aynı kuralın KAT / NET'i; ambargo dönemi; R kapsaması keşif / doğrulama.
- ANATOMİ YİNELEMESİ (betimleme; keşifte görülenin mühürlü dönemde sayımı): A1 BK'lerin oynak dilimden gelen payı (keşif %86,9; >= %75 ise 'yinelendi'); A2 oynak dilimde P(BK) ve P(BKy): rüzgâr - kontrol farkı, ay kümeli %95 aralık (keşif 8,72 / 9,35: aralık sıfırı kapsıyorsa 'rüzgâr aynı oynaklıkta büyük kazanan payını artırmıyor' yinelendi; alt uç > 0 ise çürüdü); A3 Biotechnology'nin BK ve olay payı (keşif %28,3 / %10,5); A4 sakin dilimde P(BK) (keşif %0,9).
- AYIRMAYAN HİPOTEZLERİN İLERİ SAYIMI (§5 ölçüsüyle, ay içi UÇ beşlik; karar değil): F7.siki_dosya yüksek, F10.daralma_kirilim yüksek, F4.patl60 yüksek, F2.sg60 yüksek, F8.iceriden_180 yüksek: KAT, NET, aralıklar.

## D6. Bağımsız denetim
- Ayrı alt ajan (opus), doğrulama ajanının raporunu ve kodunu GÖRMEZ: bu ön kayıt + mühür verisi + bk_kurallar.py ile kendi koduyla (bk_ortak'ın istatistik fonksiyonlarını kullanmadan) kural tablosunu üretir; ayrıca R3 bayrağını ve oynak tabanı ham matristen, r60'ı 50 rastgele olayda O / C matrisinden bağımsız hesaplar.
- Karşılaştırma (ana model): nokta değerler (n, BK, BKy, KAT, NET) birebir; aralık uçları KAT'ta +-0,05, NET'te +-0,3 puan içinde. İki koşuda kararı farklı çıkan kural 'SINIRDA' diye yazılır ve zayıf olan karar geçerli sayılır.

## D7. KONTROL LİSTESİ (`python IZ_KARNE.py kontrol`)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | KAT / NET aynı tabandaki (aynı oynaklık kapısı) R dışı rüzgâr olaylarına göre; rüzgârsız eş kontrol örnekleminde aynı kural ayrı bilgi satırı (D5); A2 rüzgâr - kontrol aynı oynaklık diliminde |
| K2 | geleceğe bakma | EVET | bk_kurallar gelecek testinden geçti (keşif 3 kesik); mühür verisinde 2 kesikle yeniden (D2); fiyat düzeyi / piyasa değeri kuralı yok (BK_ON_KAYIT §14 DEĞİŞİKLİK 2); sınır: R4 C x V düzeyi t sonrası temettü düzeltmesini küçük ölçüde taşır (yazıldı) |
| K3 | geçerli bar | EVET | matrisler temiz bar (H>L, V>0); sg60 ve pencereler yalnız geçerli barlardan (bk_sg60, likidite_evren_sira) |
| K4 | tekilleştirme | EVET | rb_satir olayları (aynı hissede 60 gün tek olay); aralık ay kümeli; ortanca r60 bilgi satırı |
| K5 | giriş fiyatı | EVET | giriş t+1 açılış; r60 60. işlem günü kapanışı; denetçi 50 olayda matristen yeniden hesaplar (D6) |
| K6 | veri birimi | EVET | V_ABD düzeltilmiş USD; keşif kontrol örnekleminde 3 şüpheli satır (r60 > 20) bulundu: doğrulamada r60 > 20 olan her satır listelenir, sayımlarda kalır, ortalamalar onlarsız da yazılır |
| K7 | hayatta kalma | EVET | evrende borsadan silinen yok: P(BKy) eksik sayılır, NET yukarı yanlıdır; bu sınır her sonuç satırının yanında yazılır; karar göreli (R içi / R dışı aynı evren) |
| K8 | örneklem ve dönem | EVET | doğrulama 2.858 olay, yaklaşık 15 ay kümesi; olay >= 100 ve BK >= 10 şartı; güç D4 (b) ile sayıyla ölçülür, yetersizse ÖLÇÜLEMEDİ; tek dönem hücresi: sonuç en fazla ADAY |
| K9 | ön kayıt | EVET | bu dosya mühür açılmadan önce commit edilir (bk_muhur_ac kapısı git'e bakar); kurallar ve eşikler sha ile sabit; tohum sabit; kalibrasyon sonuçtan önce |
| K10 | ayrıştırma | UYGULANMAZ | yeni ayrıştırma yok; SEC 8-K sayımı F8'in denetlenmiş kodu; yan veri sonu kuralı D2 |
| K11 | yeniden üretim | EVET | bağımsız denetçi bütün kural tablosunu kendi koduyla üretir (D6); ana model en az 2 hücreyi satır verisinden yeniden hesaplar |
| K12 | ifade | EVET | karar etiketleri yalnız D3: TUTTU (ADAY) / TUTMADI / ÖLÇÜLEMEDİ; 'iz' denmez; mutlak paylar da yazılır |
| K13 | süreç | EVET | alt ajanlar defter dosyalarına dokunmaz, commit / push yapmaz; mühür satır verisi repo dışında (/root/.kasa/ham/bk/muhur); ağ isteği yok; e-posta / anahtar yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil |
