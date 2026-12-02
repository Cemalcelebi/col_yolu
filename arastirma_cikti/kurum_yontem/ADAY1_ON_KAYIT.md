# ADAY 1 (Goldman hedge fon VIP sepeti) — İLK UCUZ SINAMA, ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara): 'birinci aday borsada mı, bak.' Soru: Goldman'ın 13F kuralını (hedge fonların ilk 10 pozisyonunda en sık geçen 50 hisse; eş ağırlık; çeyreklik) izleyen borsa fonu (GVIP) işlem görüyor mu ve piyasayı geçmiş mi. Bu, kuralın hazır ve bağımsız bir uygulamasıdır: geçmediyse 13F boru hattı kurulmaz.
Yazan ve koşan: ana model. Bu dosyadan önce GVIP fiyatı indirilmedi, sonuç hesaplanmadı.

## Tanımlar (sabit)
- Veri: genel kaynak (Yahoo) günlük düzeltilmiş kapanış (temettü dahil): GVIP, SPY (piyasa), RSP (eş ağırlıklı S&P 500). Aralık 2016-11-01 .. 2022-12-31. KASA: 2023 ve sonrası İNDİRİLMEZ (tek izle kasa açılmaz).
- Dönem: P1 = 2016-12 .. 2019-12; P2 = 2020-01 .. 2022-12 (ay sonu getirileri).
- Ölçüler: (a) yıllık bileşik getiri ve en büyük düşüş (günlük seriden), üç fon; (b) aylık getiri farkı GVIP - SPY ve GVIP - RSP, yıllıklandırılmış ortalama, ay bootstrap (2.000) %95 aralığı; (c) beta düzeltmeli alfa: aylık GVIP = a + b x SPY, a x 12, ay çiftleri bootstrap aralığı.

## Karar (sabit)
- TUTAR = iki dönemde de alfa > 0 ve alt ucu > 0 VE iki dönemde de GVIP - RSP ortalaması > 0. YÖN VAR = iki dönemde de alfa > 0 ama aralık sıfırı kesiyor. TUTMADI = dönemlerden birinde alfa <= 0.
- TUTMADI ise birinci aday kapanır (hisse düzeyinde 13F ölçümü yapılmaz), sıra ikinci adayda. TUTAR / YÖN VAR ise hisse düzeyinde ölçüm ayrı ön kayıtla.
- Sınırlar: tek fon, 37 + 36 ay (güç düşük); fonun yönetim ücreti getiriden düşülmüş; büyük şirket sepeti (Cemal'in küçük hisse hedefiyle aynı tür değil).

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
| K8 | örneklem ve dönem | EVET | iki dönem 37 + 36 ay; güç düşük, karar kuralı buna göre üç basamaklı |
| K9 | ön kayıt | EVET | bu dosya veri indirilmeden önce commit + push |
| K10 | ayrıştırma | EVET | kaynağın fon adı ve ilk işlem günü çıktıda yazdırılır |
| K11 | yeniden üretim | EVET | tek komut (aday1_gvip.py); çıktı json |
| K12 | ifade | EVET | etiketler TUTAR / YÖN VAR / TUTMADI; 'iz' sözü yok |
| K13 | süreç | EVET | tek konu; ana model koştu; kasa (2023+) kapalı |
| K14 | boyut (gerçek para) | UYGULANMAZ | alım-satım önerisi değil |
