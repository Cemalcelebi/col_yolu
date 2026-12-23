# GÖREV 21 — Ortalamayı atlayan açılış ve ortalamayı kıran sert mum: sonrası (ABD, günlük, iki yön)
Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. Önce DEEPSEEK_CALISMA_KURALI_SORU_SORMA dosyasını uygula: soru sorma, varsayılanla ilerle, arka plan / yükseltilmiş izin yok.
Çıktı klasörü: default-workspace\g21 (yalnız buraya yaz). Üç aşama; her aşama bitince "AŞAMA n TAMAM" yaz ve devam et. Çalışan başka programlara (g19, canli) dokunma.
KARAR UFKU: 15 mum (17 Kasım kuralı). 60 gün yalnız bilgi sütunu.

## Veri
- Görev 14'te kullandığın ABD günlük fiyat paneli (2014-01-01'den; açılış, yüksek, düşük, kapanış, hacim; düzeltilmiş). Yoksa g10_semboller_v1.csv sembolleri için yfinance ile 2014-01-01 .. 2026-12-18 indir (auto_adjust=True). Hangisini kullandığını rapora yaz (sembol sayısı, ilk ve son tarih).
- Bölünme günü hatası: kapanıştan kapanışa |ln| > 0,7 olan günü içeren sembolü o günün ±250 günü için olay ve kontrol dışı bırak; sayısını yaz.

## Tanımlar (her şey yalnız t gününe kadarki veriyle; ortalamalar t-1 günüyle biter)
- M20, M50, M200 = kapanışın 20 / 50 / 200 günlük basit ortalaması, t-1 günü dahil, t günü hariç.
- LİKİT: t-1'de 20 günlük (kapanış x hacim) ortancası >= 1.000.000 ve kapanış >= 2.
- OYNAKLIK = t-1'e kadar son 60 günün günlük ln getiri std'si. OYN5 = o gün LİKİT semboller içinde OYNAKLIK beşte biri (1..5).
- BOSLUK = açılış[t] / kapanış[t-1] - 1.
- ATLAMA (ortalama M için): YUKARI = kapanış[t-1] < M ve açılış[t] > M. ASAGI = kapanış[t-1] > M ve açılış[t] < M.
- ATLAMA OLAYI: LİKİT ve en az bir ortalamada ATLAMA. YON = YUKARI / ASAGI (aynı gün iki yön birden olamaz). ATLANAN = o yönde atlanan ortalama sayısı (1, 2, 3); A20, A50, A200 = 0 / 1 sütunları.
- BOSLUK BANDI (mutlak değerle): B1 [0; %1), B2 [%1; %3), B3 [%3; +). Eşik seçme yok; üç bant ayrı raporlanır.
- MUM OLAYI (boşluksuz sert mum): LİKİT; o gün ATLAMA yok; YUKARI = açılış[t] < M ve kapanış[t] > M; ASAGI = açılış[t] > M ve kapanış[t] < M (M yine t-1'de biten ortalama). GOVDE_KAT = |kapanış - açılış| / açılış, bölü t-1'e kadar son 60 günün aynı oranının ortancası. Bantlar K1 [0;1), K2 [1;2), K3 [2;3), K4 [3;+). ATLANAN aynı biçimde (gövdenin içinden geçtiği ortalama sayısı).
- Tekilleştirme: aynı sembol, aynı tür (ATLAMA / MUM), aynı yön için bir olaydan sonraki 15 işlem günü içindeki yeni olay sayılmaz. Olay yılı 2015 .. 2026; son olay günü veri sonundan 60 işlem günü önce.
- KONTROL (her olay için, aynı t günü): LİKİT; aynı OYN5; olayın atladığı EN UZUN ortalamaya göre t-1'de AYNI tarafta (yukarı olayda kapanış[t-1] < M, aşağı olayda > M); o gün ATLAMA ya da MUM olayı yok ve son 15 günde olayı yok. Tohum 20261223 ile rastgele 5 sembol (azsa kaç tane varsa; 0 ise olay "kontrolsüz" diye sayılır ve özet dışında kalır).

## Aşama 1 (getiri hesaplamadan)
g21_sayim_v1.csv: tür x yön x ATLANAN x bant x dönem (2015-19; 2020-22; 2023-26) olay sayısı; kontrolsüz olay sayısı; elenen (bölünme, veri eksik) sayıları. g21_olay_v1.csv: sembol, t, tür, yön, ATLANAN, A20, A50, A200, bant, BOSLUK, GOVDE_KAT, HACIM_KAT (hacim[t] / t-1'e kadar 60 gün ortancası), OYNAKLIK, OYN5, TEPEDEN (kapanış[t-1] / son 250 gün en yüksek kapanış - 1), M200_EGIM (M200[t-1] / M200[t-21] - 1).

## Aşama 2 (sonrası; olay ve kontrol aynı işlevle)
Giriş G = t+1 açılış. Her olay ve her kontrol için:
- R5, R15, R60 = kapanış[t+n] / G - 1 (t+n: t'den sonraki n'inci işlem günü).
- Z15 = ln(kapanış[t+15] / G) / (OYNAKLIK x karekök(15)).
- ONCE5 = t+1 .. t+15 içinde önce +%5 mi (yüksek ile), önce -%5 mi (düşük ile), hiçbiri mi; aynı gün ikisi de varsa eksi say. ONCE10 aynı, %10 ile.
- GUNICI = kapanış[t] / açılış[t] - 1 (bilgi: boşluk gün içinde geri alındı mı).
- Yalnız olaylar için SIRA15 = olayın Z15'inin kendi kontrolleri içindeki yeri: (kontrollerden küçük olanların sayısı + 0,5 x eşit olanların sayısı) / kontrol sayısı - 0,50.
Dosyalar: g21_olay_v1.csv (aşama 1 + bu sütunlar), g21_kontrol_v1.csv (olay_kimliği ile bağlı).
g21_ozet_v1.csv: tür x yön x ATLANAN (1; 2; 3; 2+) x bant (her bant; hepsi) x dönem (her dönem; hepsi) için olay ve kontrol AYRI: n, R15 ortalama ve ortanca, R60 ortalama ve ortanca, ONCE5 ve ONCE10 payları (artı / eksi / hiçbiri), GUNICI ortancası; olaylar için SIRA15 ortalaması ve AY KÜMELİ bootstrap (2.000 tekrar; kümeler olay ayı) %95 alt ve üst ucu.

## Aşama 3 (plasebo ve kesme)
- g21_plasebo_v1.csv: ATLAMA, ATLANAN 2+ olaylarının her yönü için ayrı: her olayın yerine aynı gün, aynı OYN5, aynı tarafta, olaysız rastgele bir sembol koy; onun kontrollerini aynı kuralla seç; SIRA15 ortalamasını hesapla. 200 tekrar (tohum 1 .. 200). Sütunlar: yön, tekrar, n, SIRA15 ortalaması.
- g21_kesme.txt: rastgele 200 olayda veriyi t gününde (t dahil) kesip aşama 1 sütunlarını yeniden hesapla; fark sayısı (0 olmalı).
- g21_kod.py, g21_rapor.txt (yalnız sayılar; kullanılan veri; her aşamanın satır sayıları; EKSİK ve HATA başlıkları; "iyi / kötü" cümlesi yok), g21_tamam.txt (en son yazılır; içinde dosya adları ve satır sayıları).
