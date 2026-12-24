# GÖREV 22 — Çok yüksek hacimli günün mum şekli: sonrası (ABD, günlük)
Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. Önce DEEPSEEK_CALISMA_KURALI_SORU_SORMA dosyasını uygula. Çıktı klasörü: default-workspace\g22 (yalnız buraya yaz). Görev 21 bittikten sonra başla; Görev 21'in veri hazırlığını (panel, bölünme süzgeci, LİKİT, OYNAKLIK, OYN5) AYNEN kullan (kodu içe aktar ya da kopyala; tanımı değiştirme).
KARAR UFKU: 15 mum. 60 gün yalnız bilgi sütunu.

## Tanımlar (hepsi t gününe kadar; geleceğe bakma yok)
- HACIM_KAT = hacim[t] / t-1'e kadar son 60 günün hacim ortancası.
- OLAY: LİKİT ve HACIM_KAT >= 3. Hacim bandı: H1 [3;5), H2 [5;10), H3 [10;+).
- DEGISIM = kapanış[t] / kapanış[t-1] - 1. GUN = YUKARI (DEGISIM > 0) / ASAGI (DEGISIM < 0); 0 ise olay dışı.
- ARALIK = yüksek - düşük (0 ise olay dışı). KAPANIS_YERI = (kapanış - düşük) / ARALIK. KY sınıfı: ALT [0; 1/3), ORTA [1/3; 2/3), UST [2/3; 1].
- GOVDE_PAY = |kapanış - açılış| / ARALIK. UST_FITIL = (yüksek - max(açılış, kapanış)) / ARALIK. ALT_FITIL = (min(açılış, kapanış) - düşük) / ARALIK. BOSLUK = açılış / kapanış[t-1] - 1. GUNICI = kapanış / açılış - 1.
- DEGISIM bandı (mutlak): D1 [0; %5), D2 [%5; %15), D3 [%15; +).
- Tekilleştirme: aynı sembolde bir olaydan sonraki 15 işlem günü içindeki yeni olay sayılmaz. Olay yılı 2015 .. 2026; son olay günü veri sonundan 60 işlem günü önce.
- KONTROL: aynı t günü, LİKİT, aynı OYN5, o gün HACIM_KAT < 2 ve son 15 günde olayı yok; tohum 20261224 ile rastgele 5 sembol.

## Aşama 1 (getiri hesaplamadan)
g22_sayim_v1.csv: GUN x KY sınıfı x hacim bandı x DEGISIM bandı x dönem (2015-19; 2020-22; 2023-26) olay sayısı; elenenler. g22_olay_v1.csv: sembol, t ve yukarıdaki bütün sütunlar + OYNAKLIK, OYN5, TEPEDEN (kapanış[t-1] / 250 gün en yüksek kapanış - 1).

## Aşama 2 (sonrası; Görev 21 ile aynı işlevler)
Giriş G = t+1 açılış. R5, R15, R60; Z15; ONCE5, ONCE10; olaylar için SIRA15 (kendi kontrolleri içindeki sıra - 0,50).
g22_ozet_v1.csv: GUN x KY sınıfı x hacim bandı (her bant; H2+H3; hepsi) x DEGISIM bandı (her bant; hepsi) x dönem (her dönem; hepsi) için olay ve kontrol ayrı: n, R15 ortalama ve ortanca, ONCE5 / ONCE10 payları, SIRA15 ortalaması ve ay kümeli bootstrap (2.000 tekrar) %95 uçları.
g22_fark_v1.csv: aynı GUN, aynı hacim bandı, aynı DEGISIM bandı içinde "KY UST eksi KY ALT" SIRA15 farkı ve ay kümeli bootstrap %95 uçları (her dönem; hepsi). Ayrıca UST_FITIL üçte birleri (o hücredeki olaylar içinde) için aynı fark: "en kısa üst fitil eksi en uzun üst fitil"; ALT_FITIL için de.

## Aşama 3
- g22_plasebo_v1.csv: YUKARI ve ASAGI, H2+H3 olaylarının yerine aynı gün aynı OYN5 olaysız rastgele sembol; 200 tekrar; SIRA15 ortalaması.
- g22_kesme.txt: rastgele 200 olayda veriyi t gününde kesip aşama 1 sütunlarını yeniden hesapla; fark sayısı.
- g22_ornek_DGXX.txt: DGXX 2026-12-18 satırının bütün sütunları (panelde varsa; yoksa "yok" yaz).
- g22_kod.py, g22_rapor.txt (yalnız sayılar; EKSİK ve HATA), g22_tamam.txt (en son).
