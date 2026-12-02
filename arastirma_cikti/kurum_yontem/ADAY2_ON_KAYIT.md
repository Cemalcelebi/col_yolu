# ADAY 2 (fonların en güvendiği pozisyonlar) — İLK UCUZ SINAMA, ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara): 'bak ona da.' Soru: hedge fonların en güvendiği (en büyük) pozisyonlarını izleyen borsa fonu piyasayı geçmiş mi. İkinci adayın (13F En İyi Fikir) hazır ve bağımsız en yakın uygulaması: GURU (Global X Guru Index ETF; 2012'den beri). Fonun kuralı çıktıda kaynağından okunmaya çalışılır; okunamazsa 'doğrulanmadı' yazılır. Makaledeki ölçü (portföy ağırlığı - piyasa ağırlığı eğimi) ile fonun kuralı birebir aynı değildir: bu bir YAKIN vekildir.
Yazan ve koşan: ana model. Bu dosyadan önce GURU fiyatı indirilmedi.

## Tanımlar (sabit)
- Veri: genel kaynak günlük düzeltilmiş kapanış: GURU, SPY, RSP; 2012-06-01 .. 2022-12-31 (2023+ indirilmez: kasa kapalı).
- Dönem: P0 = 2012-07 .. 2015-12 (yalnız bilgi); P1 = 2016-01 .. 2019-12; P2 = 2020-01 .. 2022-12 (karar dönemleri; projenin öteki ölçümleriyle aynı).
- Ölçüler ve karar: ADAY1_ON_KAYIT.md ile aynen (yıllık getiri, en büyük düşüş, aylık fark, beta düzeltmeli alfa, ay bootstrap 2.000; TUTAR / YÖN VAR / TUTMADI; karar P1 ve P2 üzerinden).
- TUTMADI ise ikinci aday da kapanır (hisse düzeyinde 13F boru hattı kurulmaz). Sınırlar: tek ve yaşayan fon (benzerleri kapandı: sonuç iyimser olabilir); yakın vekil; yönetim ücreti düşülmüş.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | aynı günlerde piyasa fonu (SPY) ve eş ağırlıklı fon (RSP); beta düzeltmesi |
| K2 | geleceğe bakma | EVET | fon gerçek zamanlı işlem görmüş bir üründür; kural 13F gecikmesini kendisi uygular |
| K3 | geçerli bar | UYGULANMAZ | günlük düzeltilmiş kapanış; üç likit borsa fonu |
| K4 | tekilleştirme | UYGULANMAZ | olay yok; aylık getiri serisi |
| K5 | giriş fiyatı | UYGULANMAZ | al-tut; ay sonu kapanıştan ay sonu kapanışa |
| K6 | veri birimi | EVET | düzeltilmiş kapanış (temettü dahil) üç fonda aynı kaynak ve tanım |
| K7 | hayatta kalma | EVET | fon yaşıyor; kapanmış benzer fonlar olabilir (sınır olarak yazılı) |
| K8 | örneklem ve dönem | EVET | karar dönemleri 2016-19 ve 2020-22 (48 + 36 ay); 2012-15 yalnız bilgi; güç düşük |
| K9 | ön kayıt | EVET | bu dosya veri indirilmeden önce commit + push |
| K10 | ayrıştırma | EVET | kaynağın fon adı ve ilk işlem günü çıktıda yazdırılır |
| K11 | yeniden üretim | EVET | tek komut (aday2_guru.py); çıktı json |
| K12 | ifade | EVET | etiketler TUTAR / YÖN VAR / TUTMADI; 'iz' sözü yok |
| K13 | süreç | EVET | tek konu; ana model koştu; kasa (2023+) kapalı |
| K14 | boyut (gerçek para) | UYGULANMAZ | alım-satım önerisi değil |
