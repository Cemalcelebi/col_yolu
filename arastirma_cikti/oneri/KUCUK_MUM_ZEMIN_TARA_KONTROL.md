# KÜÇÜK MUM · ZEMİN CANLI TARAMA (kod + göz) · ÖN KAYIT (KONTROL LİSTESİ) · 7 Aralık 2026

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_IS_TANIMI_2026-12-07.md (09a2be6; BÖLÜM A). Kod: arastirma_cikti/oneri/kucuk_mum_zemin_tara.py
(komutlar test / indir / aday / pdf). Karar günü 2026-12-04. Tanım ZEMİN v3 AYNEN (kucuk_mum_zemin3.py ve kucuk_mum_zemin_kor.py değişmez;
yalnız içe aktarılır); yeni desen kapısı / eşik yok. V1 - V3 veri kapılarıdır (iş tanımı §3.2). `aday` komutu koşmadan önce
IZ_KARNE.ik_kontrol_kapisi(bu dosya) çağrılır. Bu dosya `aday`dan önce yazıldı; sonradan değiştirilmez. Getiri / isabet / sonrası ölçülmez.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | göz denetimi için RASTGELE pencere: adayı olmayan hisselerden, rastgele bir adayla aynı periyot ve uzunlukta, karar gününde biten, hiçbir Z3 geçerli bölgesiyle kesişmeyen, V1 - V3'ten geçen 6 - 12 pencere; aynı çizimle levhalara karışık (zt_rastgele); getiri ölçülmediği için eş kontrol uygulanmaz |
| K2 | geleceğe bakma | EVET | ham günlük karar gününde (2026-12-04) kesilir, düzeltme (z3_hazirla) kesikten SONRA; çizim karar gününde biter; test (vi): karar gününden sonraki barlar değişince sonuç aynı; Adj Close karar sonrası temettüyü taşıyabilir (sınır olarak yazılır) |
| K3 | geçerli bar | EVET | Z3 / ZM zm_seriler: hacim > 0 ve H > L; V2: son 20 işlem gününün en az 15'inde geçerli bar yoksa İŞLEM AZ (aday olmaz); test (v) |
| K4 | tekilleştirme | EVET | hisse x periyot başına tek aday (Z3'ün son bölgesi); rastgele pencere geçerli bölgelerle ve birbiriyle kesişmez; test (vii) |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri ölçülmez (iş tanımı §2) |
| K6 | veri birimi | EVET | z3_hazirla(d, False) = zm_duzelt_yeni (mutlak ln > 0,25 kapanış günleri düzeltme / veri boşluğu); V3: çerçevede mutlak ln(açılış / önceki kapanış) > 0,25 olan aday BOŞLUK işareti alır, levhaya / tam sayfaya girmez; test (iv) |
| K7 | hayatta kalma | EVET | evren bugünün sektor_BIST.csv listesi (583); canlı tarama olduğu için uygun; rapora sınır olarak yazılır |
| K8 | örneklem ve dönem | EVET | bütün evren, tek karar günü; aday listesidir, 'bulgu' denmez; canlı onay ölçütü (§3.5) Cemal işaretlemeden önce iş tanımında yazılı |
| K9 | ön kayıt | EVET | iş tanımı 09a2be6 ve bu dosya aday koşusundan önce; tohum 20261209 sabit; Z3 eşikleri aynen (Z3_E); kod sha test dosyasında, aday test sonrası kod değiştiyse durur |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok (Yahoo fiyat, sektor_BIST.csv sembol sütunu) |
| K11 | yeniden üretim | EVET | karıştırma aynı tohumla iki koşuda aynı (test ix); PDF sayfası anahtardaki ilk / son tarihle seriyi yeniden kurup karşılaştırır |
| K12 | ifade | EVET | levhada ad / tarih yok (zk_duzen_denetimi; test viii); PDF kapağında 'aday listesi, ölçülmüş sinyal değil, sonrası ölçülmedi'; raporda A no - kol eşlemesi ve ad listesi yok |
| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar git status ile denetlenir; e-posta / anahtar yok; commit / push / gönderim yok (ana model yapar); ham fiyat yalnız KM_SCR altında |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil; aday listesi |
