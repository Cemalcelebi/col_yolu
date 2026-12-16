# HYESIL EK1 — CEMAL'İN KADEMELİ ALIM STRATEJİSİ: ÖN KAYIT (16 Aralık 2026, 14:16)

Yazan: ana model. Sonuç görülmeden yazıldı. HYESIL ön kaydının (b82596f) veri, evren, sinyal tanımı ve kontrol kuralları aynen.
Cemal'in sözü (14:13, 14:14): "o yeşil mumu gördüm, o mum kapandı; ikinci mumda işlem açılır ama tamamı alınmaz, %25 alınır; ilk yeşil mumun gövde ve fitil yarısı seviyesine düşüşte %75 alınır; %10'da çıkılır" ve hedef için: "yeşil mumun kapanışının %10 üstü, aynen". Zarar kesme söylenmedi: iki kol ölçülür.

## Kural (sinyal haftası: O0, H0, L0, C0; sonraki günler günlük yol)
- G1: sinyalden sonraki ilk işlem günü açılışında sermayenin %25'i alınır (fiyat P1).
- G2: M = (H0 + L0) / 2. G1'den sonra günlük en düşük <= M olursa kalan %75 alınır; dolum = min(M, o günün açılışı). G1 günü açılış <= M ise %100 açılışta alınır.
- HEDEF: T = C0 x 1,10. Günlük en yüksek >= T olunca tamamı satılır; dolum = max(T, o günün açılışı) (boşluklu açılışta açılış). Aynı gün hem G2 hem hedef: önce G2 sonra hedef sayılmaz; o gün G2 dolar, hedef ertesi günden bakılır (temkinli).
- KOL A (stopsuz): hedef gelene kadar beklenir; 52 haftada gelmezse 52. hafta kapanışında değerlenir ('varmadı').
- KOL B (stoplu): haftalık kapanış < L0 olursa o kapanışta çıkılır.
- Veri kesiği 31.08.2026; penceresi kesiği aşan işlem son kapanışla değerlenir ve 'kesik' diye işaretlenir (ayrı sayılır).
- Maliyet: alım ve satımda toplam %0,2 (bilgi satırı; ana sayılar maliyetsiz ve maliyetli birlikte).

## Ölçüler (işlem başına)
- hedefe varan payı; varış süresi (hafta) ortancası; 4 / 13 / 26 / 52 haftada varan pay; G2 dolan pay; stoplanan pay (B); varmayan pay (A) ve onların son durumu (ortanca getiri).
- Getiri iki tabanda: (i) TOPLAM SERMAYE (alınmayan %75 nakitte 0 getiri), (ii) YATIRILAN PARA. Ortalama, ortanca, en kötü %5, en kötü %1, -%20 ve altı pay.
- Yolda en derin kâğıt zararı (yatırılan paraya göre) ortancası ve -%30'u görenlerin payı.
- Karşılaştırma kolları (aynı işlemlerde): TEK = %100 G1'de al, aynı çıkış; BEKLE = G1'de %100 al, 13 hafta ve 26 hafta sonra sat.

## Kontroller
- K2P: her olay için aynı hafta, aynı S beşte birinden rastgele sinyalsiz hisse; AYNI kural o hissenin kendi son hafta mumuyla (O0, H0, L0, C0) uygulanır; 200 tekrar. 'Giriş mi, kural mı' sorusunun yanıtı.
- K1: öncesi sakin olmayan büyük yeşil haftalar, aynı kural.

## Karar (ABD; BIST bilgi)
Birincil: toplam sermaye tabanında işlem başına ortalama getiri farkı (sinyal - K2P), ay kümeli bootstrap %95, KOL A ve KOL B ayrı.
- KURAL + SİNYAL ÜSTÜN: alt uç > 0 VE ortanca farkı >= 0 VE iki alt dönemde işaret aynı.
- KURAL İŞLİYOR, SİNYAL KATMIYOR: sinyalde ortalama > 0 ama K2P farkı aralığı 0'ı içeriyor.
- TUTMADI: sinyalde ortalama <= 0 ya da fark üst ucu < 0.
Hedefe varma payı tek başına yazılmaz: yanında K2P payı, varmayanların son durumu, en kötü %5 ve BEKLE kolu durur. Portföy / para simülasyonu YOK (sonra, ayrı ön kayıtla). En fazla ADAY; öneri değil.

## Kontrol listesi
HYESIL ön kaydındaki K1 - K14 aynen; ek: giriş fiyatı t+1 açılış ve seviye dolumu boşluk kuralıyla (EVET); aynı gün G2 + hedef temkinli sıra (EVET); hayatta kalma: yalnız yaşayanlar, 'varmadı' payı eksik ölçülür (yazıldı).
