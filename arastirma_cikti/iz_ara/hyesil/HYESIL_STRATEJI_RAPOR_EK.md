## (8) YORUM (ön kayıtta açık olmayan ayrıntılar; en sade yorum)

- G2 penceresi G1 gününü de kapsar (G1 açılışından sonraki gün içi en düşük). G1 açılışı <= M ise %100 açılışta alınır; bu G2 sayılmaz ve hedef aynı gün sayılabilir. G1 açılışı >= T ise alım ve satım aynı açılışta olur (getiri 0).
- Aynı gün G2 + hedef: G2 dolar, hedef ertesi günden (EK1). TEK (S0) kolunda G2 olmadığı için hedef G1 gününden bakılır.
- KOL B: stop yalnız tamamlanmış takvim haftasının son işlem günü kapanışında bakılır (G1 haftası dahil); 31.08.2026'nın bulunduğu yarım hafta haftalık kapanış sayılmaz. Aynı gün hem hedef (gün içi en yüksek) hem stop (kapanış) varsa hedef önce sayılır. G2 aynı gün dolup aynı gün stop gelirse ikisi de olur.
- 52 hafta = sinyal haftasından sonraki 52 takvim haftası; değerleme 52. haftanın (ya da öncesinin) son işlem günü kapanışı. BEKLE13 / BEKLE26 aynı biçimde 13. / 26. hafta.
- Kesik: 52 haftalık pencerenin son cuması 31.08.2026'dan sonra ve o güne kadar hedef / stop olmadıysa son kapanışla değerlenir, 'kesik' yazılır. Kesikten önce hedef / stop geldiyse hedef / stop sayılır. Getiri istatistikleri kesikleri son kapanışla içerir; 'kesik hariç ortalama' ayrı satırdır. h haftada varan payın paydası: h haftalık penceresi kesiği aşmayanlar + h hafta içinde hedefe varmış olanlar.
- Maliyet (%0,2) toplam sermaye tabanında yatırılan pay ile çarpılır (0,25 ya da 1,0); yatırılan tabanda doğrudan düşülür. Birincil fark ve etiket maliyetsiz toplam sermaye getirisiyle; maliyetli fark bilgi satırı.
- K2P havuzu: aynı hafta, aynı S beşte biri, uygun evrende sinyalsiz bütün satırlar (K1 satırları dahil; hyesil.py hy_k2 ile aynı). Olay başına 200 çekiliş; eşli fark = SİNYAL − olay başına 200 çekilişin ortalaması; ay kümeli bootstrap 2.000. K2P dağılım ölçüleri (pay, ortanca, en kötü %5 / %1) 200 x n havuzlanmış çekilişten. Ortanca farkı = SİNYAL ortancası − K2P havuz ortancası.
- K1: uygun evrende öncesi sakin olmayan büyük yeşil haftalar (hyesil.py K1 bayrağı), aynı kural, doğrudan.
- Etiket: önce TUTMADI (SİNYAL ortalaması <= 0 ya da fark üst ucu < 0); sonra ÜSTÜN (alt uç > 0, ortanca farkı >= 0, iki alt dönem işareti aynı); sonra SİNYAL KATMIYOR (aralık 0'ı içeriyor); üçü de tutmazsa 'üç etiketin hiçbiri' yazılır ve koşullar verilir.
- En derin kâğıt zararı: G1 gününden çıkış günü dahil, günlük en düşükle; G2 günü pozisyon G2 dolumu sonrası haliyle değerlenir.
- EK3 limit kolları (S20, S40, S40F, S50F): limit G1 günü dahil, sinyal haftasından sonraki 8 takvim haftası içinde; dolum min(seviye, açılış); dolum günü hedef ertesi günden (EK1'in aynı gün temkinli sırası), stop dolum gününden itibaren; 52 hafta penceresi sinyal haftasından sayılır. Dolmayan işlem toplam sermayede 0 getiri (nakit). 8 hafta kuralı S50F'ye de uygulandı. S0 = EK1 TEK; KADEMELİ = EK1 + EK2 kuralı. 'aday kol' notu mekaniktir: tümü aralığının alt ucu > 0 ve iki alt dönem farkı artı.
- Rastgele yürüyüş testinde yalnız 52 haftalık penceresi serinin içinde kalan olaylar kullanıldı (sentetik seri sonu kesik sayılmasın); olaylar hyesil.py panelinden.

## (9) HATA

- Test yolunda sinyal haftasının son günü kapanışı o günün en yükseğinin üstündeydi (geçersiz mum); ilk test koşusundan sonra düzeltildi (H0 − 1). Sonuçlara etkisi yok (yalnız elle kurulmuş yol).
- Kesme testinin ilk yazımı veriyi yalnız kademeli kuralın en geç çıkışında kesiyordu; EK3 limit kolları eklenince bu kolların daha geç çıkışları kesilip 96 fark çıktı (test tasarımı hatası, kod hatası değil). Limit kollarının kendi çıkış günleri (dolmayanlarda 8 haftalık limit penceresinin sonu) da kesime katıldı; fark 0.
- 'kos' ilk kez EK3'ün S40F eki gelmeden koşuldu (S40F yoktu); çıktılar S40F eklendikten sonraki koşuyla üzerine yazıldı. İlk koşunun sonuç sayıları okunmadı.
- Kesme testi panel uygunluğunu (S, likidite) yeniden sınamaz; o kısım hyesil.py kesme testindedir (200 karar, fark 0). Olay listesi önceki ölçümle birebir aynı (bkz. (1)).

## (10) KONTROL LİSTESİ

| madde | durum | kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | K2P aynı hafta, aynı S beşte biri, sinyalsiz; K1 öncesi sakin olmayan büyük yeşil |
| K2 geleceğe bakma | EVET | sinyal ve S hyesil.py'den (kesme testi 200 karar fark 0); kural kesme testi 100 olay fark 0 |
| K3 geçerli bar | EVET | hacim > 0 günler, haftada >= 3 gün (hyesil.py süzgeci; hs_gunluk aynı süzgeç, uzunluk denetimi) |
| K4 tekilleştirme | EVET | ön kayıttaki gibi; olay listesi önceki ölçümle aynı (ABD 7.196, BIST 1.389) |
| K5 giriş fiyatı | EVET | G1 t+1 açılış; seviye dolumu min(seviye, açılış); hedef max(T, açılış) |
| K6 veri birimi | EVET | yerel para, bölünme düzeltmeli |
| K7 hayatta kalma | EVET (sınır) | yalnız yaşayan hisseler; 'varmadı' ve stop zararı eksik ölçülür |
| K8 örneklem / dönem | EVET | 2014-19, 2020-26, tümü |
| K9 ön kayıt | EVET | üç ön kayıt + EK3, değiştirilmedi |
| K10 ayrıştırma | UYGULANMAZ | |
| K11 yeniden üretim | EVET | işlem CSV'sinden H / KOL A ortalamaları fark CSV'siyle aynı |
| K12 ifade | EVET | yalnız sayılar; etiket mekanik |
| K13 süreç | EVET | defter dosyalarına, ön kayıtlara ve hyesil.py'ye dokunulmadı; commit yok |
| K14 boyut | UYGULANMAZ | portföy / para simülasyonu yok |
