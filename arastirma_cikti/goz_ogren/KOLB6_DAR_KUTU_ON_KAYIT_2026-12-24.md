# Kol B6 ön kayıt: DAR kutudan çıkış daha sert mi (BIST günlük; 24 Aralık 2026; koşudan ÖNCE)
Cemal (24 Aralık 2026): "ölçmedik ama gözlemledim: dar olan daha sıkışmış gibi gözüküyor ve sert çıkış; hisse oynaksa bu anlamda hareket daha sert oluyor". Eşik vermedi; sayı ana modelin, sonuç görülmeden.
KARAR UFKU: 15 mum (17 Kasım kuralı). 60 gün yok.

## Ne görüldü, ne görülmedi (dürüstlük)
Görüldü (Kol B5 EK 2): yalnız makinenin çöl bölgelerinde, ham yüzde yüksekliğe göre üçte birler. Görülmedi: bütün BIST hisselerinde kutu kırılımları, oynaklığa oranlı darlık, 250 günlük oynaklıkla ölçü. Bu yüzden sonuç en fazla ADAY; iz için başka pazarda (ABD / Avrupa) aynı tanımla tekrar gerekir.

## Tanımlar (sabit)
- Evren: V_BIST.pkl bütün hisseler; hacim > 0 mumlar; 2016-01-01 .. 2026-08-31 (fon krizi kesiği); hissede en az 300 mum.
- Kutu: olay gününden ÖNCEKİ L = 20 mumun gövdeleri (tavan = en yüksek max(açılış, kapanış), taban = en düşük min). Bilgi kolları L = 40.
- Kırılım (olay): kapanış > tavan (yukarı) ya da < taban (aşağı). Tekilleştirme: aynı hissede önceki olaydan en az 15 mum sonra. Giriş = ertesi mum açılışı; ertesi mum kilitliyse (en yüksek = en düşük) olay ölçülmez.
- Oynaklık: S250 = olay gününden önceki 250 günlük getiri standart sapması (en az 200 gözlem). 60 günlük oynaklık KULLANILMAZ (sıkışmada kendiliğinden küçülür, ölçüyü şişirir).
- DARLIK K = ln(tavan / taban) / (S250 x kök(L)): kutunun yüksekliği, hissenin kendi oynaklığına göre. Küçük K = dar (sıkışmış).
- Darlık beşte birleri: bütün olayların K dağılımından (getiriye bakılmadan). DAR = en küçük beşte bir; GENİŞ kontrol = öteki dört beşte bir.
- Ölçü: Z = ln(15. kapanış / giriş) / (S250 x kök(15)). SERTLİK = |Z|; DEVAM = yön x Z.
- Eş: aynı gün, aynı yönde kırılım yapmış, DAR olmayan olaylar; aynı S250 üçte biri içinde en az 5 eş varsa onlar, yoksa aynı gün aynı yön hepsi; yine 5'ten azsa olay ölçülmez. SIRA = olayın eşleri içindeki yüzdelik sırası - 0,50.
- Güven aralığı: ay kümeli bootstrap %95 (2.000). Sağlama: DAR etiketi aynı gün aynı yön olaylar içinde karıştırılır (200 tekrar); ortalama |yanlılık| > 0,005 ise CETVEL KUSURLU.

## Birinciller (üç; Holm)
- D1 SERTLİK: DAR olayların |Z| sırası > 0.
- D2 YUKARI DEVAM: DAR yukarı kırılımların (yön x Z) sırası > 0.
- D3 AŞAĞI DEVAM: DAR aşağı kırılımların (yön x Z) sırası > 0 (yani düşüş sürüyor).
Etiket: n < 300 ÖLÇÜLEMEDİ; alt uç > 0 ADAY; üst uç < 0,05 TUTMADI; arası ÖLÇÜLEMEDİ. Anlamlı etki 0,10.

## Zorunlu bilgi satırları
- Doz: K beşte birlerinin her birinde SERTLİK ve DEVAM sırası (eş = aynı gün aynı yön, kendi beşte biri dışındakiler); en dar onda bir ayrıca.
- Cemal'in ikinci sözü: S250 üçte birleri x (DAR / GENİŞ) tablosu: 15 mumda mutlak yüzde hareket ortancası, önce +%5 / önce -%5, önce +%10 / önce -%10. (Yüzde olarak oynak hissenin daha çok oynaması tanım gereğidir; soru, DAR farkının oynak hissede daha büyük olup olmadığıdır.)
- Dönemler (2016-22, 2023, 2024-26); fon hisseleri (29) hariç; L = 40; çıkış günü mumu büyüklüğü (|günlük getiri| / S250).
- Makine çölüyle örtüşme: DAR olayların kaçı bir makine bölgesinin (Kol B5 olay günü ± 0..60 mum) çıkışı; o alt kümede D1 - D3 (bilgi).
- Mutlak paylar her satırda eş paylarıyla yan yana.
- Yaşayan hisseler; açık veri: en fazla ADAY.

## Kontrol listesi (K1 - K14 kısa)
K1 kontrol aynı gün, aynı yön, aynı olay türü (kırılım): EVET. K2 geleceğe bakma: kutu ve S250 olay gününden önce; K beşte bir sınırı bütün dönemden (bilgi kolu: yalnız geçmiş olaylardan genişleyen sınır): EVET, kolla. K3 geçerli bar: hacim > 0, kilit hariç: EVET. K4 tekilleştirme 15 mum: EVET. K5 giriş ertesi açılış: EVET. K6 birim: düzeltilmiş fiyat, yalnız oran: EVET. K7 hayatta kalma: yalnız yaşayan, yazılır. K8 n >= 300, üç dönem: EVET. K9 ön kayıt koşudan önce commit: EVET. K10 UYGULANMAZ. K11 iki olay elle yeniden hesap: EVET. K12 en fazla ADAY dili: EVET. K13 defter yalnız ana model: EVET. K14 UYGULANMAZ.
