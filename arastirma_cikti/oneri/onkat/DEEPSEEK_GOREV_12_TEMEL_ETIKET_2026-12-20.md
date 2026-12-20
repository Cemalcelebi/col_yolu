# DeepSeek görev 12: pay düzeltmesi + güncel temel etiketi + A yolu / dönüş tabloları (20 Aralık 2026)

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. SORU SORMA (DEEPSEEK_CALISMA_KURALI_SORU_SORMA_2026-12-19.md geçerli). Önceki dosyalara dokunma; yeni dosyalar g12 klasörüne.
Üç AŞAMA sırayla; her aşama bitince dosyalarını yaz, "AŞAMA n TAMAM" satırını g12_durum.txt'ye EKLE ve beklemeden sonrakine geç. Bir aşama EKSİK kalsa da sonraki aşama elindeki veriyle koşar (eksik sütun 'bilinmiyor').

Ekler (C:\Users\onurc\deepseek\g12): ayolu_tara.py (A yolu sınıflamasının ÇALIŞMIŞ kodu; yöntem buradan birebir alınır), abd_puan.csv.gz (makine çöl puanı; 16 Aralık'a kadar), kucuk_mum_devralma.csv (çıkarılacak adlar). Görev 10 dosyaları g10 klasöründe (g10_ceyrek_v2.csv, g10_bildirim_ozet_v1.csv, ham JSON'lar g10\ham).

## AŞAMA 1: pay sayısı (görev 10 K2, ikinci düzeltme) ve fiyat
Kusur: v2'de 208 sembolde pay_end 2026-06-01'den eski (WRBY 2021-11-09, ECHO 2020-09-30, ACN 2010-03-19). dei etiketi eski kalınca us-gaap'e geçilmemiş.
1. Kaynak g10\ham JSON'ları (yeniden indirme yok). Adaylar: dei:EntityCommonStockSharesOutstanding, us-gaap:CommonStockSharesOutstanding, us-gaap:CommonStockSharesIssued, us-gaap:WeightedAverageNumberOfSharesOutstandingBasic (son çare; 'pay_yaklasik' = 1).
2. Her aday için filed <= 2026-12-19 kayıtlarının EN GEÇ 'end' tarihi bulunur. 'pay' = dört aday içinde end tarihi EN GEÇ olanın değeri (eşitlikte yukarıdaki sıra). Aynı etiket + aynı end'de birden çok satır (hisse sınıfı; farklı 'frame' / farklı değer) varsa TOPLA, sinif_sayisi yaz. Ağırlıklı ortalama etiketi için yalnız 80 - 100 günlük dönem.
3. pay_1yil_once = AYNI etiketin, pay_end'den 330 - 400 gün önceki en yakın end değeri; yoksa 'bilinmiyor'.
4. Fiyat: g10_semboller_v1.csv'deki 1.412 sembol için Yahoo günlük açılış / yüksek / düşük / kapanış / hacim, 2025-06-01 .. son işlem günü; auto_adjust=False; actions=True (bolunme, temettu sütunları). Kademeli (sembol bitince diske; kesilirse kaldığı yerden).
Teslim: g12_pay_v3.csv (sembol, pay, pay_end, pay_filed, pay_etiket, sinif_sayisi, pay_yaklasik, pay_1yil_once, pay_1yil_once_end); g12_fiyat_abd_v2.csv.gz (sembol, tarih, acilis, yuksek, dusuk, kapanis, hacim, bolunme, temettu); g12_asama1_sayim.csv (pay_end 2026-06-01'den eski sembol sayısı v2 / v3; etiket bazında kaç sembol; fiyatı gelen / gelmeyen sembol sayısı).

## AŞAMA 2: temel etiketi tablosu (her sembol tek satır)
Karar günü K = fiyat dosyasındaki son işlem günü. Yalnız filed <= K olan satırlar kullanılır (assert ile sına).
Sütunlar (hepsi g10_ceyrek_v2.csv, g12_pay_v3.csv, g10_bildirim_ozet_v1.csv ve fiyattan):
- son_ceyrek_end, son_ceyrek_filed, tazelik_gun (K - son_10q_10k_filed); ESKI_VERI = tazelik_gun > 100.
- gelir_q, gelir_q_yil_once (end'i 350 - 380 gün önce olan çeyrek), SATIS_ORAN = gelir_q / gelir_q_yil_once; onceki çeyreğin aynı oranı (SATIS_ORAN_onceki).
- faal_q, net_q, ocf_q; ocf_ttm (son 4 çeyrek toplamı; 4 çeyrek yoksa 'bilinmiyor'); net_ttm; gelir_ttm.
- pay, pay_1yil_once, PAY_ARTIS = pay / pay_1yil_once - 1.
- kapanis_K, PD_M = pay x kapanis_K / 1e6 (pay_end son bölünme gününden ÖNCEYSE pay'ı bölünme oranıyla düzelt ve pd_duzeltildi = 1 yaz).
- K1_TERS_BOLUNME = K'den geriye 500 takvim günü içinde Yahoo bolunme oranı < 1 olan gün var mı (tarih ve oran); K2_GEC_BILDIRIM = nt_adet > 0 (g10_bildirim_v1.csv'den son 250 gündeki NT formlarının tarihi); K3_PD50 = PD_M < 50; bilgi: m302_adet, m401_adet.
- TEMEL (sonuç görülmeden yazılmış sabit kural; DEĞİŞTİRME): 'SAGLAM' = ocf_q > 0 VE ocf_ttm > 0 VE SATIS_ORAN >= 1,00 VE (PAY_ARTIS <= 0,05 ya da bilinmiyor) VE ESKI_VERI değil. 'SATIS_DUSUYOR' = ocf_q > 0 VE SATIS_ORAN < 1,00. 'NAKIT_YAKIYOR' = ocf_q <= 0. 'SEYRELME' = PAY_ARTIS > 0,05 (öteki şartlar sağlansa da). Girdi eksikse 'BILINMIYOR' ve eksik sütun adı. Ayrıca KAR_ARTI = faal_q > 0 VE net_q > 0 (ayrı sütun; TEMEL'e girmez).
Teslim: g12_temel_v1.csv; g12_asama2_sayim.csv (TEMEL sınıfı başına sembol sayısı; K1 / K2 / K3 sayıları; ESKI_VERI sayısı; her eksik sütun için sembol sayısı). Sağlama satırları ayrıca g12_saglama.csv: LINC, MRCY, RSI, ALHC, SMPL, AAON, DGXX, QMLS, COLL, ECHO, EMPD ve AAL, ARHS, AUB, CFG, FIVE, GTES, HNST, NVST, WRBY, SVV.

## AŞAMA 3: A yolu ve 'çöl + dönüş' tabloları (mekanik)
ayolu_tara.py'deki tanımlar BİREBİR (evren: >= 250 mum, son 20 gün işlem değeri ortancası >= 1 M$, devralma listesi dışı; piyasa düşüş günü = evren ortancası <= -%0,75; PAY_PIYASA, EN_KOTU_OZEL, BETA_ARTIK, aralik_sira; sınıf A / ARA / B; DONUS = kapanış > 50 günlük ortalama VE son 10 günün >= 3'ünde üstünde; COL = abd_puan.csv.gz'de herhangi bir satırda puan >= 0,93598). Değişen yalnız üç şey: (1) fiyat = g12_fiyat_abd_v2 ve karar günü K; (2) temel = AŞAMA 2'nin TEMEL sütunu ve PD_M; kaçınma K1 / K2 / K3'ten biri varsa 'KAPIDAN_KALDI' = 1 (satır silinmez); (3) düşüş eşiği üç değerle ayrı ayrı: tepeden %25, %15, %10 (sütun dusus_esigi).
Tablolar (hiçbir ölçüyle sıralama yok; sembol alfabetik):
- g12_dusmus_hepsi.csv : tepeden en az %10 düşmüş bütün hisseler, bütün sütunlar (sınıf, TEMEL, KAR_ARTI, SATIS_ORAN, COL, DONUS, sma200 konumu, son 20 gün getirisi, PD_M, kapı sütunları, tazelik).
- g12_ayolu.csv : sınıf A VE TEMEL = SAGLAM VE KAPIDAN_KALDI = 0 VE (COL ya da DONUS); dusus_esigi başına.
- g12_col_donus.csv : COL VE DONUS VE TEMEL = SAGLAM VE KAPIDAN_KALDI = 0 VE tepeden en az %30 düşmüş (sınıf sütunu bilgi).
- g12_asama3_sayim.csv : her eşik için evren, düşmüş, A / ARA / B, SAGLAM, COL, DONUS, kapıdan kalan, liste sayıları. Sağlama: LINC, MRCY, RSI, ALHC, SMPL satırları ayrı dosyada (g12_saglama3.csv).
- Kesme denetimi: fiyat <= K, temel filed <= K assert; rastgele iki adın PAY_PIYASA / EN_KOTU_OZEL / BETA_ARTIK sayıları ayrı kısa kodla yeniden hesaplanıp g12_denet.json'a yazılır.

## Bitiş
g12_rapor_v1.txt (yalnız sayılar; VARSAYIMLAR, EKSİK, HATA), g12_kod.py (tek dosya; aşama parametresiyle). Bitince tek satır: "GÖREV 12 TAMAM" ve dosya adları.
