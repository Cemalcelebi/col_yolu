# GÖREV 14 — SMA200'ü sert kıran mum: sonrası (ABD, günlük)
Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. Önce DEEPSEEK_CALISMA_KURALI_SORU_SORMA dosyasını uygula: soru sorma, varsayılanla ilerle, arka plan / yükseltilmiş izin yok.
Çıktı klasörü: default-workspace\g14 (yalnız buraya yaz). İki aşama; her aşama bitince "AŞAMA n TAMAM" yaz ve devam et.

## Veri
- Elindeki en uzun ABD günlük fiyat dosyası (önceki görevlerin paneli). 2015'ten kısa ise g10_semboller_v1.csv semboller için yfinance ile 2014-01-01 .. 2026-12-18 indir (auto_adjust=True; açılış, yüksek, düşük, kapanış, hacim). Hangi dosyayı / indirmeyi kullandığını rapora yaz (sembol sayısı, ilk ve son tarih).
- Bölünme günü hatası: kapanıştan kapanışa |ln| > 0,7 olan günü içeren sembolü o günün ±250 günü için olay ve kontrol dışı bırak; sayısını yaz.

## Tanımlar (hepsi yalnız t gününe kadarki veriyle; geleceğe bakma yok)
- SMA200[t], SMA50[t]: kapanışın basit ortalaması. HSMA30: haftalık (cuma) kapanışın 30 haftalık ortalaması.
- DÜŞMÜŞ: t-1 gününde (a) son 60 günün en az 40'ında kapanış < SMA200, (b) kapanış son 250 günün en yüksek kapanışının en az %30 altında.
- LİKİT: t-1'de 20 günlük (kapanış x hacim) ortancası >= 1.000.000 ve kapanış >= 2.
- KIRILIM GÜNÜ t: DÜŞMÜŞ ve LİKİT; kapanış[t-1] < SMA200[t-1]; kapanış[t] > SMA200[t]; kapanış[t] > açılış[t].
- GOVDE_KAT = (kapanış - açılış) / açılış, bölü son 60 günün |kapanış - açılış| / açılış ortancası. Bantlar: K1 [0;1), K2 [1;2), K3 [2;3), K4 [3; +). (Eşik seçme yok; dört bant ayrı raporlanır.)
- Tekilleştirme: aynı sembolde bir kırılımdan sonraki 60 işlem günü içindeki yeni kırılım sayılmaz. Olay yılı 2015 .. 2026; son olay günü, veri sonundan 60 işlem günü önce.
- KONTROL: her olay için aynı t gününde DÜŞMÜŞ ve LİKİT olup o gün KIRILIM olmayan ve son 60 günde olayı olmayan sembollerden tohum 20261220 ile rastgele 5 sembol (yoksa kaç tane varsa).

## Aşama 1 (getiri hesaplamadan)
g14_sayim.csv: yıl x bant olay sayısı; kontrol sayısı; elenen (bölünme, veri eksik) sayıları. g14_olay_v1.csv: sembol, t, bant ve aşağıdaki özellikler.
Özellikler (t günü): GOVDE_KAT; HACIM_KAT (hacim / son 60 gün ortancası); BOSLUK (açılış / önceki kapanış - 1); USTTE (kapanış / SMA200 - 1); KAPANIS_YERI ((kapanış - düşük) / (yüksek - düşük)); SMA200_EGIM (SMA200[t] / SMA200[t-20] - 1); SMA50_USTTE (kapanış[t-1] > SMA50[t-1], 0 / 1); TEPEDEN (kapanış / 250 gün en yüksek - 1); ALTTA_GUN (son 250 günde SMA200 altında kapanış sayısı); OYNAKLIK (son 60 gün günlük getiri std); PIYASA_GUN (o gün LİKİT sembollerin getiri ortancası); ILK_MI (son 250 günde SMA200 üstü kapanış sayısı 0 ise 1).

## Aşama 2 (sonrası)
Giriş fiyatı G1 = t+1 açılış. Her olay ve her kontrol için:
- YOL sınıfı (t+1 .. t+20): BOZULDU = herhangi bir kapanış < SMA200 x 0,97; TEST_TUTTU = BOZULDU değil ve herhangi bir düşük <= SMA200 x 1,01; DIREKT = ikisi de değil. (Kontrolde YOL boş.)
- R5, R10, R20, R60 = kapanış[t+n] / G1 - 1. EN_YUKSEK60, EN_DUSUK60 = t+1 .. t+60 içinde en yüksek / en düşük, G1'e oran. ONCE = t+1 .. t+60 içinde önce +%20 mi (yüksek ile), önce -%10 mu (düşük ile), hiçbiri mi; aynı gün ikisi de varsa -%10 say.
- BEKLEME GİRİŞLERİ (yalnız olaylar): G2 = t'nin haftası cuma kapanışı SMA200 üstündeyse izleyen ilk işlem günü açılışı (değilse giriş yok); G3 = t'nin haftası dahil art arda üç cuma kapanışı SMA200 üstündeyse üçüncü cumadan sonraki ilk açılış (değilse giriş yok). Her biri için: giriş var mı, giriş fiyatı / G1 - 1 (bekleme bedeli), kapanış[t+60] / giriş - 1 (hepsi AYNI bitiş günü: t+60), girişten t+60'a en düşük / giriş.
Dosyalar:
- g14_olay_v1.csv (aşama 1 sütunları + yukarıdakiler), g14_kontrol_v1.csv.
- g14_ozet_v1.csv: bant x (hepsi; 2015-19; 2020-22; 2023-26) için olay ve kontrol ayrı: n, R20 / R60 ortalama ve ortanca, R60 > 0 payı, ONCE payları (+%20 / -%10 / hiçbiri), YOL payları; G1 / G2 / G3 için: giriş olan pay, bekleme bedeli ortancası, t+60'a getiri ortalama ve ortanca, -%10 görme payı.
- g14_ozellik_v1.csv: her özellik için DIREKT / TEST_TUTTU / BOZULDU sınıflarında ortanca ve çeyrekler; ayrıca R60 > 0 olan / olmayan olaylarda ortanca. Yalnız sayı.
- g14_kesme.txt: rastgele 200 olayda veriyi t gününde kesip özellikleri yeniden hesapla; fark sayısı (0 olmalı).
- g14_kod.py, g14_rapor.txt (yalnız sayılar; EKSİK ve HATA başlıkları; "iyi / kötü" cümlesi yok).
