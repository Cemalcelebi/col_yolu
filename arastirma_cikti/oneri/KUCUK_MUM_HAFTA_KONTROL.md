# KÜÇÜK MUM HAFTALIK TARAMA — KALICI KONTROL TABLOSU (`hafta` komutunun kontrol kapısı)

Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `hafta` (test -> bolge -> son). İş tanımı: KUCUK_MUM_HAFTA_IS_TANIMI_2026-12-05.md.
Bu dosya her hafta elle yeniden yazılmaz: tanım ve eşikler sabittir (v2 haftalık BÖLGE: KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md;
v3 günlük son 5 gün: KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md; KM_ESIK sözlüğü). `hafta` ölçüye başlamadan
IZ_KARNE.ik_kontrol_kapisi ile bu tabloyu okur; bir satır boş / HAYIR olursa koşmaz. Tanım, eşik ya da evren kuralı değişirse
bu tablo ana modelce yeniden yazılır (alt ajan değiştirmez).

ÖLÇÜLMÜŞ SİNYAL DEĞİL: aday listesi. Getiri, yön, eş kontrol hesaplanmaz.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | tarama; getiri, eş ya da plasebo karşılaştırması yok; liste ve adet betimlemesi |
| K2 | geleceğe bakma | EVET | km_veri_yukle --karar sonrası barı mekanik atar ve kalırsa durur; geçmiş haftalar o cumaya kesilir (km_bolge_hisse, km_g5 son=cuma); evren / bağlam csv'si karar gününden sonra tarihli olamaz (_km_tarama_csv); teyitli devralma yalnız ilan_tarihi <= karar günü ise çıkarılır; sentetik test 'gelecek bar kesilir' |
| K3 | geçerli bar | EVET | geçerli hafta: en az 4 gün, hepsi V>0 ve H>L (km_haftalik); geçerli gün V>0 ve H>L (km_g5); sentetik testler kilitli / hacimsiz gün |
| K4 | tekilleştirme | UYGULANMAZ | olay sayımı yok; her hisse bir satır; geçmiş sıklık haftalık adet (bilgi) |
| K5 | giriş fiyatı | UYGULANMAZ | getiri ölçülmez; stop çizgisi (pencere en düşük x 0,98, ham) yalnız gösterim |
| K6 | veri birimi | EVET | oranlar düzeltilmiş seriden (Adj Close / Close çarpanı; oranı değiştirmez), grafik ham fiyat; indir auto_adjust=False, Adj Close ayrı; BIST TL, ABD USD, karşılaştırma yalnız hisse içi |
| K7 | hayatta kalma | EVET | evren bugünün listesi (BIST: en son tarama csv'si ya da sektor_BIST.csv kuralı; ABD: SEC gelir listesi + sektor_ABD); geçmiş sıklık bugünkü evrenle sayılır ve raporda yazılır |
| K8 | örneklem ve dönem | UYGULANMAZ | bulgu / iddia yok; tarama listesi |
| K9 | ön kayıt | EVET | tanım ve eşikler 5 Ara 2026 iş tanımlarında ve KM_ESIK'te sabit; bu tablo kod değişikliğinden önce yazıldı; haftalık koşu eşik değiştirmez |
| K10 | ayrıştırma | EVET | v2 sıklık sayıları v3'te 26 hafta yeniden üretilir (km_son_sik durur); bilinen cevap sınamaları (RKLB, TEHOL, OZYSR) her `test`te; PDF sayfa sayısı ve boyutu denetlenir |
| K11 | yeniden üretim | EVET | 4 Aralık 2026 regresyonu: `hafta --karar 2026-12-04` csv'leri commit'li csv'lerle satır satır karşılaştırıldı (BITTI_HAFTA.md R1) |
| K12 | ifade | EVET | kapakta 'Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin.' aynen; 'al / öneri / kesin' yok |
| K13 | süreç | EVET | çakışma kapısı + e-posta sızıntı kapısı korunur; commit'li çıktıların üzerine parametreli koşu yazmaz (git ls-files kapısı); Yahoo isteği varsayılan istemciyle, kimlik / e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; boyut yok; stop yalnız gösterim |
