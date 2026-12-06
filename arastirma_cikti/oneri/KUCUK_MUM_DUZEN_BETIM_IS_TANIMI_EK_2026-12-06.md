# KÜÇÜK MUM "DÜZEN" BETİMLEMESİ, İŞ TANIMI EK 1 (6 Aralık 2026 gece)

Asıl iş tanımı: KUCUK_MUM_DUZEN_BETIM_IS_TANIMI_2026-12-06.md (commit 3a811de; değişmez). Bu EK yalnız §4.1 SENTETİK TEST'in beklentilerini ve (iii) kurgusunu düzeltir. Ölçüler (D1..D8), veri, A / A2 / B / C, karar etiketi ve yasaklar AYNEN geçerlidir. Kör set etiketlerine bakılmadan yazıldı (ilk `test` EXIT 1; `kos` koşulmadı).

## Neyi neden yanlış bulduk (ana modelin hatası; ön kayıt beklentisi)
1. §4.1 (i) "D1 dört örneğin en küçüğü" ile (ii) "merdivende D1 küçük" birlikte sağlanamaz: D1 doğruya uyumu ölçer; gürültüsüz merdiven tam bir doğrudur (D1 = 0). Beklenti ölçünün tanımıyla çelişiyordu.
2. §4.1 (iii) "D2 dört örneğin en büyüğü" ve "D3 dört örneğin en küçüğü" de tanımla çelişiyor: merdiven yol aldığı için D2'si en büyük olur; küçük mumlu merdiven ve zikzakta ardışık mumlar hiç örtüşmez (D3 = 0).
3. (iii)'ün kurgusu yazılı değildi ("rastgele ± 2 S sıçrıyor" iki türlü okunabiliyordu).

## Düzeltilmiş §4.1 (n = 12; S = 0,06; tohum 20261211; hepsinde mum boyu <= 0,5 S, gövde <= 0,1 S)
 (i) düz sıra: m_i = merkez + U(-0,1 S; +0,1 S). Beklenti: D2 dört örneğin en küçüğü; D3 dört örneğin en büyüğü; D1 (iii)'ten ve (iv)'ten küçük.
 (ii) merdiven: m_i = merkez + 0,5 S x i (gürültü yok). Beklenti: D1 (iii)'ten ve (iv)'ten küçük; D2 (i)'den büyük; D5 > 0,9.
 (iii) dağınık doji: m_i = merkez + U(-2 S; +2 S), haftalar birbirinden bağımsız. Beklenti: D1 dört örneğin en büyüğü; D2 (i)'den ve (iv)'ten büyük; D3 (i)'den küçük; D4 (i)'den büyük; YK4 küçük mum sayımı 12 / 12.
 (iv) zikzak bant: bir yukarı bir aşağı 1 S. Beklenti: D5 < 0,2; D2 (i)'den büyük, (iii)'ten küçük.
Bilgi satırı (kapı değil): aynı beklentilerin 20261211..20261215 beş tohumun kaçında tuttuğu.
Beklentilerden biri tutmazsa `kos` yine koşmaz (EXIT 1) ve ana modele dönülür.
