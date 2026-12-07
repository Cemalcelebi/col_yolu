# KÜÇÜK MUM · ZEMİN KÖR SETİ · ÖN KAYIT (KONTROL LİSTESİ) · 7 Aralık 2026

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_IS_TANIMI_2026-12-07.md (9287d9f). Kod: arastirma_cikti/oneri/kucuk_mum_zemin_kor.py
(komutlar test / indir / aday / sec). Tanım ZEMİN v3 AYNEN (kucuk_mum_zemin3.py değişmez); yeni kapı / eşik yok. `aday` komutu koşmadan
önce IZ_KARNE.ik_kontrol_kapisi(bu dosya) çağrılır. Bu dosya `aday`dan önce yazıldı; sonradan değiştirilmez.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | RASTGELE kolu: aynı hisselerden, kod adayıyla aynı periyot ve uzunlukta, hiçbir geçerli bölgeyle kesişmeyen 8 pencere, kod sayfalarıyla aynı çizim (zk_rastgele_pencere) |
| K2 | geleceğe bakma | EVET | veri 2026-08-31'de ham halde kesilir (düzeltmeden önce); her aday için fiziksel kesme denetimi (bölgenin son mumunda kesik seride aynı ilk / n / k), sızıntılı kopya (M250 +5 mum) fark vermeli, yoksa EXIT 4 |
| K3 | geçerli bar | EVET | Z3 / ZM zm_seriler: hacim > 0 ve H > L; hacmi 0 önceki satır = veri boşluğu (zm_duzelt_yeni) |
| K4 | tekilleştirme | EVET | hisse x periyot başına en çok 2 bölge; Z3 bölgeleri ayrık; rastgele pencere bölgelerle kesişmez |
| K5 | giriş fiyatı | UYGULANMAZ | getiri / giriş ölçülmez (iş tanımı §2, §5) |
| K6 | veri birimi | EVET | z3_hazirla (BIST düzeltilmemiş sermaye işlemi: mutlak ln > 0,25 günleri düzeltme / veri boşluğu); fiyat sayfada bölgenin kapanış ortancası = 100 |
| K7 | hayatta kalma | EVET | evren bugünün sektor_BIST.csv listesi (batanlar yok); rapora sınır olarak yazılır, sonuç genellenmez |
| K8 | örneklem ve dönem | EVET | 40 hisse (yetmezse +20, en çok 80), 72 kod + 8 rastgele sayfa; ölçüt §5 Cemal işaretlemeden önce yazıldı; 'bulgu' denmez |
| K9 | ön kayıt | EVET | iş tanımı 9287d9f ve bu dosya aday koşusundan önce; tohumlar 20261207 / 20261208 sabit; eşik yok |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok (Yahoo fiyat; dışlama listesi csv / json sütunlarından mekanik) |
| K11 | yeniden üretim | EVET | seçim aynı tohumla iki koşuda aynı (test); kesme denetimi her adayda Z3'ü kesik seride yeniden koşar |
| K12 | ifade | EVET | levha / PDF'te ad, tarih, gerçek fiyat, kol, küçük mum sayısı, ▲ yok (düzen denetimi metin taraması); raporda A no - kol eşlemesi yok |
| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar git status ile denetlenir; e-posta / kullanıcı bilgisi istek ve dosyalarda yok; mevcut anahtarlar açılmaz |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil |
