# Ç329 ALIM YOĞUNLUĞU: B3 için bağımsız denetim ve çürütme planı (5 Aralık 2026)

Bu plan, B3 (geri alım adedi / hacim >= %5) ilk ölçümde 'GEÇTİ' çıktıktan SONRA ama aşağıdaki sınamaların hiçbiri koşulmadan ÖNCE yazıldı. Amaç sonucu çürütmeye çalışmak. Eşikler ve karar kuralı burada sabittir; sonuca göre oynanmaz. Yazan: ana model. Koşan: ölçümü yazan alt modelden AYRI bir alt model (raporu görmeden).

## Neden
- Ç329'un eş havuzu 'aynı gün, aynı momentum x likidite hücresi, geri alım bildirimi olmayan hisse'dir. Geri alım yapan şirketler ise ayrı bir türdür (nakdi olan, daha büyük, daha az oynak). Proje hata defterinin en sık tekrarlayan örüntüsü: kontrol grubu sinyalle aynı bağlamdan kurulmamış (K1; Ç315'te sektör rüzgârı adayı böyle düştü).
- Soru: +5,7 puan 'yoğun geri alım OLAYININ' mı, yoksa 'geri alım yapan ŞİRKETİN' mi?
- Ortalama +5,7 iken medyan -2,2: sonuç kuyruğa duyarlı.

## Ortak tanımlar
Eşli fark, giriş, r60, tekilleştirme (aynı hissede 20 işlem günü), kesik (2026-08-31), geçerli bar ve şüpheli gün kuralları ALIM_YOGUNLUK_ON_KAYIT.md ile aynı. Aralıklar: ay kümeli bootstrap, 2000 tekrar, %95. Hücreler D1 (2022-07 .. 2023-12) ve D2 (2024-01 .. kesik).

## Bölüm 1: yeniden üretim
Denetçi kendi koduyla (modül içe aktarılmadan; eşleme dahil) olay listesinden ve ham fiyattan B3 ve A1'i yeniden hesaplar: n, ortalama eşli fark, aralık (D1, D2, birleşik). Tuttu = birleşik ortalama farkı <= 0,5 puan ve karar aynı.

## Bölüm 2: sızıntı ve veri
- Her B3 olayında giriş günü > yayın günü; oran yalnız yayın günü ve öncesindeki işlem günlerinden; işlem tarihi yayından sonra olan satır yok.
- Yayın gecikmesi (yayın günü - son işlem günü) dağılımı.
- Rastgele 10 B3 olayında KAP adedi / Yahoo hacmi birimi elle; 3 olayda KAP sayfası (hız sınırı gelirse atlanır, dolanılmaz).
- B3 olaylarının aylara ve sembollere dağılımı (en büyük ay ve sembol payı).

## Bölüm 3: çürütme sınamaları
- **Ç1a AYNI ŞİRKET, B3'TEN UZAK GÜN:** her B3 olayı yerine aynı sembolün aynı hücredeki (D1 / D2) rastgele bir günü; şart: önceki 60 ve sonraki 20 işlem gününde oranı >= %5 olan bildirim yok, geçerli bar, r60 ölçülebilir. 200 tekrar. Çıktı: plasebo ortalaması, %2,5 - %97,5 dilimleri, plasebo ortalaması >= gerçek ortalama olan tekrar payı.
- **Ç1b AYNI ŞİRKET, GERİ ALIMSIZ GÜN:** aynısı; şart: önceki 60 ve sonraki 20 işlem gününde HİÇ geri alım bildirimi yok.
- **Ç2 PROGRAM İÇİ DÜŞÜK YOĞUNLUK:** olay = oranı < %2 olan işlem satırlı bildirim (aynı hissede 20 günde ilk; önceki 20 işlem gününde oranı >= %5 bildirim yok). Çıktı: bu grubun eşli farkı ve (B3 - düşük yoğunluk) farkının ay kümeli aralığı.
- **Ç3 DOZ:** oranı hesaplanan bütün işlem satırlı bildirimler (20 günde ilk): Spearman rho(oran, eşli fark) ve aralığı; oran dilimleri (< %1, %1-2, %2-5, %5-10, >= %10) için n, ortalama, medyan, sıra.
- **Ç4 OYNAKLIK EŞLEMESİ:** B3 eşli farkı, eşler ayrıca aynı oynaklık üçlüsünden (önceki 60 geçerli barın günlük getiri oynaklığı, o günün evreninde üçe bölünmüş) alınarak yeniden; en az 3 eş.
- **Ç5 KUYRUK:** eşli fark %1 / %99 kırpılarak ortalama ve aralık; her sembolden yalnız ilk B3 olayı; medyan ve (hücre içi sıra - 0,50) için aralık.
- **Ç6 TAKVİM:** yıllara göre n ve ortalama (2022 ikinci yarı, 2023, 2024, 2025, 2026 ilk yarı).

## Karar kuralı (sabit)
- B3 'YOĞUNLUK' iddiası ayakta kalır, ancak ÜÇÜ de tutarsa:
  1. Ç1a: gerçek ortalama, aynı şirket plasebo ortalamalarının %97,5 diliminin üstünde.
  2. Ç2: (B3 - düşük yoğunluk) farkının alt ucu > 0 YA DA Ç3: rho aralığının alt ucu > 0.
  3. Ç4: oynaklık eşlemeli ortalamanın alt ucu > 0.
- (1) tutmazsa: sonuç 'ŞİRKET ETKİSİ' okunur (geri alım yapan şirket eşlerinden iyi; olay ayırmıyor) ve B3 olay sinyali olarak ÖLÇÜLEMEDİ (EŞ BAĞLAMI) yazılır.
- (1) tutar, (2) tutmazsa: 'geri alım dönemi etkisi var, doz yok'; etiket 'yoğunluk eşiği' diye yazılmaz.
- (3) tutmazsa: ÖLÇÜLEMEDİ (CETVEL: oynaklık).
- Yeniden üretim tutmazsa ya da sızıntı bulunursa: sonuç geri çekilir, hata defterine yazılır.
- Ç5 ve Ç6 karar değil, okuma notudur (kuyruk ve dönem yoğunlaşması Cemal'e ayrıca yazılır).
