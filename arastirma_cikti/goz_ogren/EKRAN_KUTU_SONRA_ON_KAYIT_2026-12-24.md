# EKRAN KUTUSU SONRASI: ön kayıt (ABD haftalık; 24 Aralık 2026; koşudan ÖNCE)
Cemal (24 Aralık 2026): "o bölgeden çıkış sert olur (PASEU aşağı, COLL yukarı)"; "aynı şeyleri görünce bu bölgeleri teste sokalım"; "kod da seninle aynı şeyi görürse biz o izi buluruz".
TESPİT: EKRAN KUTUSU v3, çalışma seti 2'de sıralamanın en iyi onda birindeki 18 kutunun 15'ine Cemal ✓ dedi (%83; ölçüt %80; 1 'arası', 1 bozuk veri, 1 ✗); sıralamanın sonu 0 / 4, rastgele 0 / 4. Sınır: tek set, n 18, adsız ama olgun kutu (çalışma etiketi); sonuç bu yüzden en fazla ADAY.
KARAR UFKU: 15 mum = 15 HAFTA (kutu haftalık mumla tanımlı). Açık veri, yalnız yaşayan hisseler, yalnız ABD.

## Tanımlar (sabit; ekran_kutu.py v3 ile aynı)
- Haftalık mum (Cuma), çerçeve son 52 hafta, R = en yüksek - en düşük. n_t = gövdeleri ekranın %12'sine sığan, mum boyu ortancası ekranın en çok %10'u olan, tek yöne kaymayan en uzun sondan dizi (>= 6). Puan_t = gövde bandının ekran payı / n_t.
- OLGUN KUTU (t haftası, yalnız geçmiş veri): n_t >= 6 VE Puan_t <= Q; Q = 0,00742 (v3 setinde 'sıralamanın başı' sınırı: 2021 - Ekim 2026 kutu dönemlerinin en iyi onda biri; SABİT sayı; bütün dönemden hesaplandığı için küçük geleceğe bakma: bilgi kolu Q'yu yalnız 2021 öncesi... yerine iki komşu değer 0,006 ve 0,009 ile duyarlılık).
- Evren: V_ABD.pkl (1.411 hisse), 2017-01 .. veri sonu (Ekim 2026); kapanış >= 2 $; 52 haftanın en az 50'si dolu.
- Oynaklık S_t = t'ye kadarki son 104 haftalık getirinin standart sapması (en az 52 gözlem).
- OLAY A (içeride olmak; yönsüz): bir hissede OLGUN KUTU'nun ilk görüldüğü hafta (önceki 15 haftada olgun kutu yok). Giriş = o haftanın kapanışı. Z = ln(C[t+15] / C[t]) / (S_t x kök 15).
- OLAY B (çıkış mumundan sonra): t haftasında olgun kutu varken t+1 kapanışı o kutunun gövde bandının dışında (yukarı / aşağı); hisse başına 15 haftada bir. Giriş = t+2 açılışı. Zb = ln(C[t+16] / O[t+2]) / (S_t x kök 15). Çıkış mumu büyüklüğü = |ln(C[t+1] / C[t])| / S_t.
- Eş A: aynı hafta, aynı oynaklık üçte biri, son 10 haftada hiç kutusu (n > 0) olmayan hisseler; en az 5.
- Eş B: aynı hafta, aynı yönde, haftalık hareketi (|getiri| / S) olayınkinin 2/3 - 1,5 katı arasında olan kutusuz hisseler; en az 5.
- SIRA = eşler içindeki yüzdelik - 0,50. Ay kümeli bootstrap %95 (2.000). Sağlama (A): her olay yerine aynı hafta aynı üçte birden rastgele kutusuz hisse (200 tekrar); |ortalama| > 0,005 ise CETVEL KUSURLU.

## Birinciller (dört; Holm)
- E1 SERTLİK: olay A'da |Z| sırası > 0 (kutuyu görüp içeride beklenince 15 haftalık hareket eşinden büyük; yönsüz).
- E2 YÖN: olay A'da Z sırası > 0 (bilgi değeri: kutu yukarı mı çıkıyor).
- E3 YUKARI ÇIKIŞTAN SONRA DEVAM: olay B yukarı, Zb sırası > 0.
- E4 AŞAĞI ÇIKIŞTAN SONRA DEVAM: olay B aşağı, (-Zb) sırası > 0.
Etiket: n < 300 ÖLÇÜLEMEDİ; alt uç > 0 ADAY; üst uç < 0,05 TUTMADI; arası ÖLÇÜLEMEDİ. Anlamlı etki 0,10.

## Zorunlu bilgi satırları
- Çıkış mumunun kendisi: kutudan çıkış haftasının hareketi (ortanca %, oynaklık birimi; %10 ve %20 üstü pay), yukarı / aşağı payı; aynı hissenin kutusuz haftalarıyla yan yana. (Çıkış koşulu büyük hareketi seçtiği için karşılaştırma mekaniktir; karar değil.)
- Mutlak (olay A; 15 hafta; haftalık en yüksek / en düşükle): önce +%10 / önce -%10, önce +%20 / önce -%20, getiri ortancası; eş payları yan yana. Olay B için aynı, çıkış yönünde.
- Kutunun yeri: ekranın alt üçte biri (dip) / üst üçte biri (dinlenme) ayrı satır.
- Dönemler (2017-20, 2021-23, 2024-26); Q duyarlılığı (0,006; 0,009); en büyük 10 olay hariç ortalama; medyan.
- Kaçınma işareti verisi bu koşuda yok (not).

## Kontrol listesi
K1 eş aynı hafta, aynı oynaklık / aynı hareket: EVET. K2 her bilgi karar haftasına kadar; Q sabiti için duyarlılık kolu: EVET. K3 haftada işlem var; fiyat >= 2 $: EVET. K4 15 hafta tekilleştirme: EVET. K5 giriş A kapanış (kutu hafta kapanışında bilinir; alım o kapanışta varsayılır; bilgi kolu: ertesi hafta açılışı), B ertesi açılış: EVET. K6 düzeltilmiş fiyat, yalnız oran: EVET. K7 yalnız yaşayan: yazılır. K8 n >= 300, üç dönem: EVET. K9 commit koşudan önce: EVET. K10 UYGULANMAZ. K11 iki olay elle: EVET. K12 en fazla ADAY: EVET. K13 EVET. K14 UYGULANMAZ.

## DÜZELTME (koşudan önce; sonuç görülmedi)
Q yanlış yazıldı: v3 setinde 'sıralamanın başı' sınırı anahtar dosyasında 0,00819. Q = 0,0082 (sabit). Duyarlılık kolları 0,006 ve 0,010. Q bütün 2021 - 2026 dönemlerinden hesaplandığı için küçük geleceğe bakma taşır; bu yüzden duyarlılık kolları zorunlu.
