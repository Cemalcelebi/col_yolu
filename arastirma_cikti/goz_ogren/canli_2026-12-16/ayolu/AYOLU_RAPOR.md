# A YOLU taraması — karar günü 2026-12-16 (VERİ / TARAMA; öneri değil)

Kod: ayolu_tara.py (`python -I arastirma_cikti/goz_ogren/canli_2026-12-16/ayolu/ayolu_tara.py`, ~11 sn). Bağımsız denetim: ayolu_denet.py.
Çıktılar: ayolu_hepsi.csv (636 düşmüş hisse, bütün sütunlar), ayolu_liste.csv (A listesi; BOŞ), ayolu_duyarlilik.csv, ayolu_saglama.csv, ayolu_sayim.json, ayolu_pd_yok.txt, ayolu_tara.log, ayolu_denet.json.

## 1. Adım adım sayılar
| adım | sayı |
|---|---:|
| fiyat dosyasında sembol (karar gününe kadar, geçerli bar) | 1410 |
| 2026-12-16'da mumu olan | 1392 |
| >= 250 geçerli mum | 1392 |
| son 20 gün işlem değeri ortancası >= 1 M$ | 1387 |
| devralma listesinden çıkan | 20 |
| evren dışı (fon) listesinden çıkan | 0 (evren_disi_ABD.csv repoda YOK) |
| 'pd yok' (k31'de pay yok) çıkan | 155 |
| piyasa değeri < 50 M$ çıkan | 29 |
| **EVREN** | **1183** |
| **düşmüş** (son 250 günün en yüksek kapanışının >= %25 altında) | **636** |
| sınıf A / ARA / B | 15 / 164 / 457 |
| temel SAĞLAM (düşmüşler içinde) | 319 |
| COL (son bir ayda puan >= 0,93598) | 73 (1D 70, 1W 1, ikisi 2; puan dosyasında olmayan düşmüş ad 53) |
| DONUS | 69 |
| A ve SAĞLAM | 9 |
| **A LİSTESİ** (A + SAĞLAM + (COL ya da DONUS)) | **0** |
| A + COL + DONUS / A + yalnız DONUS / A + yalnız COL | 0 / 0 / 0 |

Evren ortancası: 637 gün; piyasa düşüş günü (ortanca <= -%0,75) 130 gün (yıl başına %19 - %20; günlük ortanca oynaklığı ~%1).

Temel x sınıf:
| temel                 |   A |   ARA |   B |
|:----------------------|----:|------:|----:|
| SAĞLAM                |   9 |   112 | 198 |
| SAĞLAM değil          |   6 |    49 | 252 |
| pay artışı bilinmiyor |   0 |     3 |   7 |

Sınıf x çöl / dönüş:
| sinif   |   ('-', '-') |   ('-', 'DONUS') |   ('COL', '-') |   ('COL', 'DONUS') |
|:--------|-------------:|-----------------:|---------------:|-------------------:|
| A       |           15 |                0 |              0 |                  0 |
| ARA     |          140 |               12 |              6 |                  6 |
| B       |          369 |               27 |             37 |                 24 |

## 2. Eşik duyarlılığı (sınıf tanımı değişmedi; yalnız sayım; EN_KOTU_OZEL > -%12 ve B dışı sabit)
|   PAY_PIYASA |   BETA_ARTIK |   A |   A_listesi |
|-------------:|-------------:|----:|------------:|
|          0.4 |        -0.1  |   6 |           0 |
|          0.4 |        -0.15 |  30 |           2 |
|          0.4 |        -0.2  |  58 |           2 |
|          0.5 |        -0.1  |   3 |           0 |
|          0.5 |        -0.15 |  15 |           0 |
|          0.5 |        -0.2  |  33 |           0 |
|          0.6 |        -0.1  |   1 |           0 |
|          0.6 |        -0.15 |   4 |           0 |
|          0.6 |        -0.2  |  12 |           0 |

## 3. Sağlama (LINC, MRCY, RSI, ALHC, SMPL; beklenen hepsi B)
| sembol   | tepe_gunu   |   toplam_ln |   tepeden_dusus |   PAY_PIYASA |   EN_KOTU_OZEL | EN_KOTU_OZEL_TARIH   |   evren_aralik_getiri |   hisse_aralik_getiri |   aralik_sira |   beta |   BETA_ARTIK | sinif   | evrende   | dusmus   |
|:---------|:------------|------------:|----------------:|-------------:|---------------:|:---------------------|----------------------:|----------------------:|--------------:|-------:|-------------:|:--------|:----------|:---------|
| LINC     | 2026-07-07  |      -0.784 |          -0.543 |        0.326 |         -0.249 | 2026-08-10           |                -0.113 |                -0.543 |         0.076 |  0.642 |       -0.471 | B       | True      | True     |
| MRCY     | 2026-07-02  |      -0.394 |          -0.325 |        0.42  |         -0.107 | 2026-11-04           |                -0.114 |                -0.325 |         0.224 |  1.866 |       -0.113 | ARA     | True      | True     |
| RSI      | 2026-07-20  |      -0.99  |          -0.628 |        0.273 |         -0.13  | 2026-07-30           |                -0.103 |                -0.628 |         0.03  |  0.91  |       -0.534 | B       | True      | True     |
| ALHC     | 2026-07-06  |      -1.323 |          -0.734 |        0.364 |         -0.202 | 2026-07-31           |                -0.115 |                -0.734 |         0.016 |  0.788 |       -0.643 | B       | True      | True     |
| SMPL     | 2026-01-09  |      -0.591 |          -0.446 |        0.294 |         -0.181 | 2026-04-09           |                -0.077 |                -0.446 |         0.145 |  0.515 |       -0.407 | B       | True      | True     |

Sonuç olduğu gibi: LINC, RSI, ALHC, SMPL = B; MRCY = ARA (EN_KOTU_OZEL -%10,7 > -%12; BETA_ARTIK -%11,3 > -%30). Tanım değiştirilmedi.

## 4. A LİSTESİ
BOŞ (0 ad). Levha üretilmedi (liste boş).

Bilgi için sınıf A'nın 15 adı (A listesi DEĞİL; hiçbirinde COL ya da DONUS yok):
| sembol   | tepe_gunu   |   tepeden_dusus |   PAY_PIYASA |   EN_KOTU_OZEL | EN_KOTU_OZEL_TARIH   |   BETA_ARTIK |   aralik_sira | temel        | filed      |   temel_gun |   satis_oran | satis_yon     | COL   | DONUS   |   son10_ustte_50 |   sma200_konum |    g20 |
|:---------|:------------|----------------:|-------------:|---------------:|:---------------------|-------------:|--------------:|:-------------|:-----------|------------:|-------------:|:--------------|:------|:--------|-----------------:|---------------:|-------:|
| AAL      | 2026-07-01  |          -0.338 |        0.504 |         -0.083 | 2026-07-23           |       -0.128 |         0.212 | SAĞLAM       | 2026-07-23 |         146 |      nan     | veri yok      | False | False   |                2 |         -0.099 | -0.07  |
| ABCL     | 2026-09-29  |          -0.261 |        0.528 |         -0.094 | 2026-11-02           |       -0.122 |         0.198 | SAĞLAM değil | 2026-08-05 |         133 |        1.188 | satış artıyor | False | False   |                1 |          0.352 | -0.008 |
| ARHS     | 2026-11-09  |          -0.297 |        0.642 |         -0.075 | 2026-12-02           |       -0.126 |         0.079 | SAĞLAM       | 2026-08-06 |         132 |        1.068 | satış artıyor | False | False   |                1 |          0.208 | -0.196 |
| AUB      | 2026-08-04  |          -0.255 |        0.512 |         -0.027 | 2026-12-14           |       -0.092 |         0.299 | SAĞLAM       | 2026-08-06 |         132 |      nan     | veri yok      | False | False   |                0 |         -0.166 | -0.171 |
| BFLY     | 2026-09-22  |          -0.409 |        0.555 |         -0.088 | 2026-11-13           |       -0.125 |         0.113 | SAĞLAM değil | 2026-07-30 |         139 |        1.517 | satış artıyor | False | False   |                0 |         -0.085 |  0.021 |
| CFG      | 2026-08-14  |          -0.28  |        0.52  |         -0.048 | 2026-09-16           |       -0.116 |         0.251 | SAĞLAM       | 2026-08-03 |         135 |      nan     | veri yok      | False | False   |                0 |         -0.171 | -0.153 |
| DASH     | 2026-08-26  |          -0.299 |        0.562 |         -0.077 | 2026-09-28           |       -0.133 |         0.218 | SAĞLAM değil | 2026-08-05 |         133 |      nan     | veri yok      | False | False   |                1 |         -0.078 |  0.007 |
| FIVE     | 2026-08-24  |          -0.266 |        0.552 |         -0.054 | 2026-09-15           |       -0.118 |         0.244 | SAĞLAM       | 2026-09-03 |         104 |      nan     | veri yok      | False | False   |                0 |         -0.126 | -0.169 |
| GTES     | 2026-08-04  |          -0.256 |        0.562 |         -0.06  | 2026-10-22           |       -0.055 |         0.299 | SAĞLAM       | 2026-07-31 |         138 |      nan     | veri yok      | False | False   |                0 |         -0.13  | -0.093 |
| HNST     | 2026-09-04  |          -0.25  |        0.671 |         -0.04  | 2026-10-21           |       -0.077 |         0.268 | SAĞLAM       | 2026-08-05 |         133 |        0.914 | satış düşüyor | False | False   |                0 |          0.078 | -0.046 |
| NVST     | 2026-02-11  |          -0.25  |        0.572 |         -0.103 | 2026-05-07           |       -0.132 |         0.258 | SAĞLAM       | 2026-08-05 |         133 |        1.032 | satış artıyor | False | False   |                2 |         -0.104 | -0.043 |
| NWL      | 2026-12-02  |          -0.251 |        0.685 |         -0.077 | 2026-12-14           |       -0.141 |         0.034 | SAĞLAM değil | 2026-07-31 |         138 |        1.037 | satış artıyor | False | False   |                5 |          0.046 | -0.086 |
| PRME     | 2026-10-28  |          -0.276 |        0.653 |         -0.093 | 2026-11-10           |       -0.115 |         0.146 | SAĞLAM değil | 2026-08-06 |         132 |        3.439 | satış artıyor | False | False   |                7 |          0.09  |  0.01  |
| SFNC     | 2026-08-04  |          -0.261 |        0.516 |         -0.031 | 2026-12-11           |       -0.122 |         0.279 | SAĞLAM değil | 2026-08-05 |         133 |      nan     | veri yok      | False | False   |                0 |         -0.185 | -0.232 |
| WRBY     | 2026-06-30  |          -0.355 |        0.51  |         -0.08  | 2026-11-03           |       -0.113 |         0.21  | SAĞLAM       | 2026-08-06 |         132 |        1.104 | satış artıyor | False | False   |                0 |         -0.219 | -0.245 |

## 5. Tanım uygulama notları (koddan)
- Günlük getiri = hissenin kendi geçerli barları arasında kapanıştan kapanışa (basit); evren ortancası o gün getirisi olan evren hisselerinin ortancası (50'den az hisseli gün NaN).
- Aralık = tepe gününden SONRAKİ günler, 2026-12-16 dahil. PAY_PIYASA ln getirilerle; EN_KOTU_OZEL basit günlük getiri. Evren aralık getirisi = günlük ortancaların bileşiği; hisse aralık getirisi basit (kapanış / tepe kapanışı - 1); BETA_ARTIK bu ikisiyle.
- Beta: tepe günü dahil son 250 günlük getiri gözlemi (en az 60; düşmüşlerde en az 236), EKK eğimi.
- Aralık sırası: aynı tarih aralığında evren hisselerinin getirisi içinde yüzdelik (0 = en kötü).
- Temel: k31_fin.pkl'de filed <= karar günü son satır. Satış oranı: deepseek_g2_kapilar_v2.csv (DeepSeek G2 v2, SEC companyfacts; ana model denetimi 13 Aralık: kabul, 115 satırda SEC ile bağımsız karşılaştırma; son bildirim 2025-11-05 .. 2026-12-11 <= karar günü, assert) gelir_q / gelir_q_gecen_yil, ikisi de > 0 ise. Bu dosya iş tanımında sayılan klasörlerin DIŞINDA (repoda); /tmp/veri2, /tmp/veri, /tmp/iv (secfs yalnız nakit / pay / OCF etiketleri taşıyor), /mnt/user-data/uploads/deepseek'te çeyreklik gelir tablosu YOK.
- DONUS: kapanış > SMA50 ve son 10 günün (karar günü dahil) en az 3'ünde kapanış > SMA50.

## 6. Kesme denetimi
- assert: fiyat tarihi <= 2026-12-16 (dosyada 2026-12-17 var, 760 satır atıldı); k31 filed <= karar günü (en geç 2026-09-30); gelir bildirim tarihi <= karar günü; puan 'son' <= karar günü. Hepsi geçti.
- Bağımsız yeniden hesap (ayolu_denet.py; ayrı kod, ham veriden evren ve ortanca yeniden kuruldu; evren 1.183 = 1.183): rastgele iki ad (tohum 7) NEXT ve VSAT: tepe günü, toplam ln, PAY_PIYASA, EN_KOTU_OZEL (+ tarih), evren aralık getirisi, sıra, beta, BETA_ARTIK hepsi eşit (fark <= 4e-16).
  - NEXT: tepe 2026-05-15, PAY_PIYASA 0,225, EN_KOTU_OZEL -%12,00 (2026-07-24), BETA_ARTIK -%38,6, beta 0,05.
  - VSAT: tepe 2026-06-30, PAY_PIYASA 0,390, EN_KOTU_OZEL -%11,2 (2026-11-04), BETA_ARTIK -%0,8, beta 2,65.

## 7. EKSİK (bakılamayanlar)
- Temel veri ESKİ: k31_fin.pkl en geç bildirim 2026-09-30; düşmüşlerin 616 / 636'sında temel satırı karar gününe > 100 gün (ESKİ VERİ). Üçüncü çeyrek (Ekim - Kasım 2026) bilançoları OCF / pay tarafında YOK; SAĞLAM etiketi ikinci çeyrek ya da daha eski veriye dayanıyor.
- Satış oranı 318 / 636 düşmüş adda 'veri yok' (G2 tablosunda satır yok ya da gelir <= 0). Sınıf A'nın 15 adından 7'sinde yok (bankalar dahil: AUB, CFG, SFNC).
- Ters bölünme, geç bildirim (NT 10-K / 10-Q), kayıtsız pay satışı, raf satışı, denetçi değişikliği: bakılmadı (kaçınma kapısı K1 / K2 uygulanmadı; yalnız K3 = PD >= 50 M$).
- Fon / ETF listesi (evren_disi_ABD.csv) repoda yok; fiyat dosyasında SPY / QQQ / IWM / USO / GLD / TLT / XLE / DIA yok.
- 'pd yok' 155 ad listeden çıktı (ayolu_pd_yok.txt).
- Piyasa değeri = k31 pay x 2026-12-16 kapanışı; fiyat Yahoo düzeltilmiş olabilir ve pay tarihinden sonraki bölünmeler hesaba girmez.
- Makine çöl puanı 53 düşmüş adda yok (puan dosyası 1.301 sembol).
- Fiyat verisi 2024-06-03'te başlıyor: haftalık 2 yıl ve beta penceresi bu sınır içinde.
- Hayatta kalma: evren bugün işlem gören hisselerdir.

## 8. KONTROL LİSTESİ
| madde | durum | kanıt |
|---|---|---|
| K1 kontrol grubu | UYGULANMAZ | getiri / üstünlük ölçümü yok; yalnız tanım taraması |
| K2 geleceğe bakma | EVET | fiyat, temel, gelir, puan dört kaynakta karar günü assert'i kodda; tepe / beta / SMA yalnız karar gününe kadarki veriden |
| K3 geçerli bar | EVET | H>=L, fiyat > 0, hacim > 0 olmayan 276 bar atıldı; hacim 0 bar sayılmadı |
| K4 tekilleştirme | UYGULANMAZ | hisse başına tek satır; olay sayımı yok |
| K5 giriş fiyatı | UYGULANMAZ | işlem / giriş yok |
| K6 veri birimi | EVET | tek kaynak (Yahoo, dolar, aynı kip); en büyük düşüşler (SION -%91, CAPR -%75) B sınıfında; bölünme denetimi yapılmadı (EKSİK) |
| K7 hayatta kalma | EVET | bugünkü liste; raporda yazılı |
| K8 örneklem ve dönem | UYGULANMAZ | bulgu iddiası yok; A sınıfı 15 ad tek tek listeli |
| K9 ön kayıt | EVET | tanım ve eşikler iş tanımından birebir; duyarlılık yalnız sayım, sınıf değişmedi |
| K10 ayrıştırma | EVET | kaynak sütunlar okundu; G2 gelir tablosu ana model denetiminden geçmiş (13 Ara) |
| K11 yeniden üretim | EVET | iki ad, dokuz sayı bağımsız kodla birebir (ayolu_denet.json) |
| K12 ifade | EVET | yorum yok; 'öneri değil' |
| K13 süreç | EVET | defter dosyalarına, skill'lere dokunulmadı; commit / internet yok; anahtar / e-posta yazılmadı |
| K14 boyut | UYGULANMAZ | öneri yok |

## 9. HATA
- Hata bulunmadı. Not: iş tanımı 'evren_disi_ABD.csv varsa' diyor; dosya repoda (ve origin/main'de) yok, fon dışlaması uygulanamadı.
- Not: iş tanımındaki sağlama beklentisi (5 adın hepsi B) MRCY'de tutmadı (ARA); tanım değiştirilmedi.
