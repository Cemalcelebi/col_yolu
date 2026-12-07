# KÜÇÜK MUM · ZEMİN CANLI TARAMA, ABD (çalışma; kod + göz) · ÖN KAYIT (KONTROL LİSTESİ) · 7 Aralık 2026

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_IS_TANIMI_2026-12-07.md (cc8b05a). Kod: arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py
(komutlar test / indir / aday / pdf). Karar günü 2026-12-04. Tanım ZEMİN v3 AYNEN; aday tanımı, V1 - V3, çizim ve levha düzeni BIST canlı
taramasıyla aynı (kucuk_mum_zemin_tara.py, kucuk_mum_zemin_kor.py, kucuk_mum_zemin3.py yalnız içe aktarılır, DEĞİŞMEZ). Yeni desen kapısı /
eşik yok. ABD farkları: evren (SEC evren_ham.csv) + fon / ETF dışlama + likidite / fiyat VERİ kapısı (kucuk_mum_haftalik.py ABD süzgeci
aynen: son 20 geçerli günün ortanca işlem değeri >= 5 M$ ve karar günü kapanışı >= 2 $), toplu indirme, teyitli devralma ayıklaması
(kucuk_mum_devralma.csv; ilan_tarihi <= karar günü), levhaya giren aday sayısının SIRALAMA ile sınırlanması (haftalık 18, günlük 36;
eleme değil, eşik değil; kalanlar tabloda 'bakılmadı (sıra dışı)'), kapak metni, küçük resim sayfası düzeni. `aday` komutu koşmadan önce
IZ_KARNE.ik_kontrol_kapisi(bu dosya) çağrılır. Bu dosya `aday`dan önce yazıldı; sonradan değiştirilmez. Getiri / isabet / sonrası ölçülmez.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | göz denetimi için 6 RASTGELE pencere (ZT.zt_rastgele aynen; tohum 20261210): adayı olmayan, evren süzgecinden geçmiş, teyitli devralma olmayan hisselerden; levhaya giren bir adayla aynı periyot ve uzunlukta; karar gününde biter; hiçbir Z3 geçerli bölgesiyle kesişmez; V1 - V3'ten geçer; aynı çizimle levhalara karışık; getiri ölçülmediği için eş kontrol uygulanmaz |
| K2 | geleceğe bakma | EVET | Yahoo günlük karar gününde (2026-12-04) kesilir (index <= karar); likidite / fiyat kapısı ve devralma listesi (ilan_tarihi <= karar) karar gününe göre; düzeltme (z3_hazirla) kesikten SONRA; sıralama ölçüsü (çerçeve oranı) yalnız bölge ve öncesinden; test: karar gününden sonraki barlar değişince aday, kapı ve çerçeve oranı aynı; Adj Close karar sonrası temettüyü taşıyabilir (sınır) |
| K3 | geçerli bar | EVET | Z3 / ZM zm_seriler: hacim > 0 ve H > L; likidite ortancası yalnız geçerli barlardan; V2: son 20 işlem gününün en az 15'inde geçerli bar yoksa İŞLEM AZ |
| K4 | tekilleştirme | EVET | hisse x periyot başına tek aday (Z3'ün son bölgesi); evren sembolü tekil; rastgele pencereler birbiriyle ve geçerli bölgelerle kesişmez |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri ölçülmez (iş tanımı §2) |
| K6 | veri birimi | EVET | ABD fiyatı USD; z3_hazirla(d, False) = zm_duzelt_yeni; V3: çerçevede mutlak ln(açılış / önceki kapanış) > 0,25 olan aday BOŞLUK (ABD'de çoğu gerçek haber; yine aynen uygulanır, sayısı rapora); likidite ham kapanış x hacim (USD) |
| K7 | hayatta kalma | EVET | evren 4 - 5 Aralık SEC evreni (bugün işlem gören, gelir bildiren şirketler); canlı tarama olduğu için uygun; rapora sınır olarak yazılır |
| K8 | örneklem ve dönem | EVET | süzgeçten geçen bütün evren, tek karar günü; çalışma listesi, 'bulgu' denmez; Cemal'in ✓ / ✗'si yalnız sayılır (iş tanımı §3.5) |
| K9 | ön kayıt | EVET | iş tanımı cc8b05a ve bu dosya aday koşusundan önce; tohum 20261210; sıralama kuralı (çerçeve oranı küçükten + uzunluk büyükten sıra toplamı; 18 / 36) iş tanımında sabit; Z3 eşikleri aynen; kod sha test dosyasında, kod testten sonra değiştiyse aday durur |
| K10 | ayrıştırma | EVET | metin ayrıştırma yok; toplu Yahoo indirmesinin çok düzeyli sütunu sembol başına ayrılır (test: iki yönelim, eksik sembol, tek sembol); evren_ham.csv sembol sütunu tekil ve boş değil denetimi |
| K11 | yeniden üretim | EVET | karıştırma aynı tohumla aynı; sıralama elle hesaplanmış beklentiyle sınanır; PDF sayfası anahtardaki ilk / son tarihle seriyi yeniden kurup karşılaştırır |
| K12 | ifade | EVET | levhada ad / tarih yok (zk_duzen_denetimi, ABD evren sembolleriyle); PDF kapağında 'çalışma listesi, aday ya da öneri değil, sonrası ölçülmedi'; raporda A no - kol eşlemesi ve aday adı yok |
| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar git status ile denetlenir; e-posta / anahtar yok (Yahoo varsayılan istemci); commit / push / gönderim yok; ham fiyat yalnız KM_SCR altında; BIST tarama klasörüne yazılmaz |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil; çalışma listesi |
