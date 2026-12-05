# COL_QWEN R6 KEŞİF-6 RAPORU — Qwen 6. tur sayılarının yeniden üretimi (yalnız eğitim paketi)

Ön kayıt: COL_QWEN_R6_KESIF_ON_KAYIT.md sha256 `51fb8f606c29286679c7def04ba141918698c1e178be21f559697a8df742e67d` (yazım 2026-12-05T14:00:00Z); koşu 2026-12-05T14:03:34.494300+00:00; kod sha256 `eb178be21c45929cdbb0dca0d2fce5214aa8d923ac54335cccbf6502c997f565`.
Okuma: hüküm yok; yalnız 'sayı TUTTU / TUTMADI' (tolerans: sayım ± 1, ortanca ± 0,05, oran / AUC ± 0,01). Etiket ANA okuma (O1) ile; O2 bilgi.

Özet: 29 TUTTU / 9 TUTMADI (38 satır); §4 seçici tablosu TANIM BELİRSİZ.

| no | kalem | iddia (Qwen) | bizim (O1) | etiket | bizim O2 | O2 etiket | not |
|---|---|---|---|---|---|---|---|
| 1a | bar sayısı | 104165 | 104165 | TUTTU | - | - |  |
| 1b | pencere | 444 | 444 | TUTTU | - | - |  |
| 1c | kitaplık | 44 | 44 | TUTTU | - | - |  |
| 1d | arka plan | 400 | 400 | TUTTU | - | - |  |
| 1e | LIB_YES | 37 | 37 | TUTTU | - | - |  |
| 1f | LIB_NO | 7 | 7 | TUTTU | - | - |  |
| 1g | LIB_YES ölçülen (>= 6 geçerli bar) | 36 | 36 | TUTTU | - | - | dışarıda kalan: W0009 |
| 1h | LIB_YES ölçülen 36'da farklı hisse grubu | 25 | 31 | TUTMADI | - | - |  |
| 2a | LIB_YES overlap ortanca | 6.73 | 6.729716 | TUTTU | 6.729716 | TUTTU | O2 = c_prev yalnız bölge içinden (Y1) |
| 2b | LIB_YES overlap n | 36 | 36 | TUTTU | - | - |  |
| 2c | LIB_YES overlap >= 6 | 26 | 26 | TUTTU | - | - |  |
| 2d | önceki bağlam overlap ortanca | 5.24 | 4.965812 | TUTMADI | 5.220096 | TUTTU | Y6 O1 [rs-60, re-60]; O2 [rs-60-L, rs-61] |
| 2e | önceki bağlam n | 34 | 35 | TUTTU | 34 | TUTTU |  |
| 2f | önceki bağlam >= 6 | 11 | 10 | TUTTU | 10 | TUTTU |  |
| 2g | arka plan overlap ortanca | 5.27 | 5.239223 | TUTTU | 5.368183 | TUTMADI | Y5 O1 sözde-bölge (R1-R5 kuralı); O2 sırayla |
| 2h | arka plan n | 389 | 389 | TUTTU | 389 | TUTTU |  |
| 2i | arka plan >= 6 | 145 | 145 | TUTTU | 150 | TUTMADI |  |
| 2j | arka plan >= 6 payı | 0.373 | 0.372751 | TUTTU | 0.385604 | TUTMADI |  |
| 2k | AUC overlap (LIB_YES vs arka plan) | 0.685 | 0.709155 | TUTMADI | 0.688732 | TUTTU |  |
| 2l | LIB_YES step_eff ortanca | 0.403 | 0.403125 | TUTTU | - | - |  |
| 2m | arka plan step_eff ortanca | 0.448 | 0.447823 | TUTTU | 0.451849 | TUTTU |  |
| 2n | AUC step_eff | 0.36 | 0.377107 | TUTMADI | 0.358326 | TUTTU |  |
| 3a | §2 kapılar LIB_YES geçen | 15 | 15 | TUTTU | - | - |  |
| 3b | §2 kapılar LIB_NO reddedilen | 4 | 4 | TUTTU | - | - |  |
| 3c | §2 kapılar arka plan geçen (/389) | 16 | 22 | TUTMADI | 25 | TUTMADI |  |
| 3d | §2 kapılar arka plan payı | 0.041 | 0.055 | TUTMADI | 0.0625 | TUTMADI |  |
| 3e | §2 kapılar tarayıcı, arka plan ateş (/400) | 123 | 131 | TUTMADI | 136 | TUTMADI | Y7 O1 31 kitaplık uzunluğu; O2 8..128 adım 4 |
| 3f | §2 tarayıcı arka plan payı | 0.308 | 0.3275 | TUTMADI | 0.34 | TUTMADI |  |
| 4a | dedektör LIB_YES ateş (/37) | 8 | 8 | TUTTU | 5 | TUTMADI |  |
| 4b | ateşleyen kimlikler Qwen'in 8'iyle ortak | 8 | 8 | TUTTU | 5 | TUTMADI | bizim O1: W0098, W0181, W0209, W0215, W0318, W0345, W0355, W0394; O2: W0098, W0181, W0209, W0345, W0355 |
| 4c | IoU >= 0,5 (ateşleyenlerde) | 8 | 8 | TUTTU | 4 | TUTMADI |  |
| 4d | ortanca IoU (ateşleyenlerde) | 0.69 | 0.688993 | TUTTU | 0.659091 | TUTTU |  |
| 4e | dedektör LIB_NO ateş (/7) | 1 | 1 | TUTTU | 1 | TUTTU |  |
| 4f | B-only ateş (/23) | 6 | 6 | TUTTU | 4 | TUTMADI | B-only n = 23 |
| 4g | dedektör arka plan ateş (/400) | 17 | 17 | TUTTU | 19 | TUTMADI |  |
| 4h | dedektör arka plan payı | 0.042 | 0.0425 | TUTTU | 0.0475 | TUTTU |  |
| 6a | overlap >= 9 LIB_YES (/36) | 6 | 6 | TUTTU | - | - |  |
| 6b | overlap >= 9 arka plan payı | 0.113 | 0.077121 | TUTMADI | 0.082262 | TUTMADI |  |

p değerleri (bilgi; iddia yanında): Y_vs_baglam_MW_iddia_0.0012 = 0.000944; Y_vs_baglam_wilcoxon_esli = 0.000225; Y_vs_bg_MW_iddia_0.00024 = 3.3e-05; step_MW_iddia_0.0056 = 0.014682; ovl9_fisher_iddia_0.41 = 0.106644

## §4 seçici tablosu: TANIM BELİRSİZ (bilgi olarak iki okuma; Y7-O1 uzunlukları; IoU >= 0,5 sayısı / 37)

| okuma | seçici | seçim yapılan | IoU >= 0,5 | ortanca IoU | ortanca başlangıç hatası (bar) | Qwen (IoU>=0,5 / ortanca / hata) |
|---|---|---|---|---|---|---|
| S1_par2_kapilari | en_uzun | 23 | 16 | 0.578125 | -25.0 | [16, 0.58, -25] |
| S1_par2_kapilari | en_kisa | 23 | 21 | 0.73913 | 6.0 | [21, 0.74, 6] |
| S1_par2_kapilari | orta | 18 | 17 | 0.874064 | -3.0 | [17, 0.87, -3] |
| S2_G1_G3 | en_uzun | 10 | 8 | 0.653927 | -17.5 | [16, 0.58, -25] |
| S2_G1_G3 | en_kisa | 10 | 10 | 0.803838 | -6.5 | [21, 0.74, 6] |
| S2_G1_G3 | orta | 8 | 8 | 0.688993 | -13.5 | [17, 0.87, -3] |

## EK BETİMLEME (hüküm yok)

### E1 kaynak ayrımı (kitaplık 12 = Cemal'in kendi çizdiği; göz 25 = 18 Eylül göz setinden onayladıkları; örneklem küçük)

| grup | n | ölçülen | overlap ortanca | overlap >= 6 | step_eff ortanca | overlap AUC (bg) | step AUC (bg) | dedektör O1 | dedektör O2 | §2 kapılar | G1 | G2 | G3 | G1-G3 sabit bölge | farklı hisse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kitaplik_12 | 12 | 11 | 6.372675 | 8 | 0.397543 | 0.655761 | 0.30451 | 2 | 1 | 6 | 5 | 8 | 2 | 0 | 11 |
| goz_25 | 25 | 25 | 7.018015 | 18 | 0.413195 | 0.732648 | 0.409049 | 6 | 4 | 9 | 14 | 11 | 4 | 3 | 23 |

### E2 hisse grubu düzeltmesi (LIB_YES grup başına ortanca)

| ölçü | LIB_YES grup n | grup ortancası | bg 389 ortanca | AUC (grup vs bg 389) | p | bg grup n | bg grup ortanca | AUC (grup vs bg grup) | p | ham AUC |
|---|---|---|---|---|---|---|---|---|---|---|
| ovl | 31 | 6.634143 | 5.239223 | 0.707273 | 0.000122 | 340 | 5.315291 | 0.702846 | 0.000184 | 0.709155 |
| step | 31 | 0.406251 | 0.447823 | 0.395638 | 0.053103 | 340 | 0.446016 | 0.386053 | 0.035711 | 0.377107 |

### E3 uzunluk etkisi (arka plan sözde-bölge uzunluğu üçte birlik sınırları [27.0, 35.0])

Spearman (arka plan): overlap-uzunluk 0.485734, step-uzunluk -0.006947; (LIB_YES): overlap-uzunluk 0.450512, step-uzunluk 0.166141.

| dilim | aralık | bg n | LIB_YES n | bg overlap | LIB_YES overlap | overlap AUC | bg step | LIB_YES step | step AUC |
|---|---|---|---|---|---|---|---|---|---|
| kisa | [0, 27.0] | 135 | 12 | 4.495442 | 6.221498 | 0.80679 | 0.450001 | 0.385114 | 0.309259 |
| orta | [27.0, 35.0] | 125 | 11 | 5.203392 | 6.634143 | 0.739636 | 0.438827 | 0.3875 | 0.352 |
| uzun | [35.0, None] | 129 | 13 | 6.679795 | 7.564517 | 0.668456 | 0.450001 | 0.447727 | 0.458557 |

Uzunluk eşli fark (LIB_YES - aynı uzunluktaki arka plan ortancası): overlap {'n': 36, 'fark_ortanca': 1.712771, 'pozitif_pay': 0.833333}; step_eff {'n': 36, 'fark_ortanca': -0.03306, 'pozitif_pay': 0.305556}.

### E4 Cemal'in tarihli iki bölgesi (V_BIST günlük; seri bölge sonunda kesik)

| bölge | görünüm | bar | önce | overlap | overlap yüzdelik (bg) | step_eff | step yüzdelik (bg) | h_atr | small_ref60 | G1 | G2 | G3 | §2 kapılar | dedektör O1 (koşu, IoU) | dedektör O2 (koşu, IoU) | doğrulama oranları |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B01_1D BINBN 2024-12-17..2025-01-22 | 1D | 26 | 46 | 8.422365 | 91.002571 | 0.17029 | 0.0 | 1.136203 | 0.846154 | True | True | False | True | False (1, None) | False (0, None) | [[1.206723, 1.206723, 1.206723, 1.206723], [1.206723, 1.206723, 1.206723, 1.206723]] |
| B02_1D TEHOL 2024-10-07..2024-12-13 | 1D | 49 | 250 | 7.7561 | 87.660668 | 0.235294 | 0.257069 | 1.24461 | 0.959184 | True | True | False | True | False (2, None) | False (1, None) | - |
| B02_1W TEHOL 2024-10-11..2024-12-13 | 1W | 10 | 250 | 3.95122 | 19.794344 | 0.442435 | 48.586118 | 0.803403 | 0.8 | True | True | False | False | False (0, None) | False (0, None) | [[0.51641, 0.51641, 0.51641, 0.51641]] |

## Öz denetim

- {'ly_ovl_ortanca_saf': 6.729716, 'ly_ovl_ortanca': 6.729716, 'bg_ge6_pay_saf': 0.372751, 'bg_ge6_pay': 0.372751, 'esit': True, 'elle_uc_pencere': {'W0003': {'ovl': 5.904039, 'saf': 5.904039}, 'W0009': {'ovl': None, 'saf': None}, 'W0020': {'ovl': 6.368229, 'saf': 6.368229}}, 'sozde_O1_esit_kesif2': True, 'sozde_O1_bos': 0, 'sozde_O1_L5': 11}
- korunan dosya değişikliği (git status): yok

## Okuma notları (koşudan sonra elle; sayılar yukarıdaki tablodan)

- Dedektör (§3, G1-G4) Y7-O1 uzunluklarıyla (44 kitaplık bölgesinin 31 farklı uzunluğu) BİREBİR üretildi: LIB_YES 8 / 37, ateşleyen 8 kimliğin 8'i aynı, IoU >= 0,5 8, ortanca IoU 0,689, LIB_NO 1 / 7, B-only 6 / 23, arka plan 17 / 400. O2 (8..128 adım 4) ile tutmuyor: Qwen'in '31 bölge uzunluğu' = kitaplık bölge uzunlukları.
- §1 LIB_YES tarafı birebir (6,73; 26 / 36; step_eff 0,403). Arka plan ortancası ve >= 6 sayısı Y5-O1 sözde-bölgeyle birebir (145 / 389), ama aynı kümeyle AUC 0,709 (Qwen 0,685) ve step AUC 0,377 (Qwen 0,360) TUTMADI; O2 ile AUC'ler tutuyor, ortanca / sayım tutmuyor. Qwen'in arka plan sayıları tek bir kümeden gelmiyor gibi; kaynağı ön kayıttaki iki okumayla belirlenemedi (yeni okuma aranmadı).
- Önceki bağlam: Qwen'in 5,24 / 34 / 11'i Y6-O2 ile (bölge başından 60 bar önce biten aynı uzunlukta dilim: 5,22 / 34 / 10) tutuyor; ANA okuma O1 (60 bar geri kaydırma) ortancada tutmadı (4,97).
- §2 sabit bölge: LIB_YES 15 / 36 ve LIB_NO 4 / 7 birebir; arka plan 22 / 389 (Qwen 16) ve tarayıcı 131 / 400 (Qwen 123) TUTMADI (her iki okumada). Qwen'in ana iddiası olan 'sabit bölgeden tarayıcıya geçince arka plan ateşlemesi kat kat artıyor' bizim sayılarla da görülüyor (%5,7 -> %32,8; Qwen %4,1 -> %30,8); oranlar tolerans dışında.
- §4 seçici: TANIM BELİRSİZ (ön kayıt Y11). Bilgi: S1 okumasıyla (§2 kapıları tarayıcı) üç satırın dokuz sayısı da Qwen'inkiyle birebir (16 / 0,58 / -25; 21 / 0,74 / +6; 17 / 0,87 / -3). Yani §4 tablosu §3 dedektörüyle değil, §2 kapılarıyla üretilmiş.
- §5: LIB_YES overlap >= 9 6 / 36 birebir; arka plan payı %7,7 (Qwen %11,3) TUTMADI; Fisher p 0,107 (Qwen 0,41).
- Ek betimleme: (E1) kitaplık 12'de (ölçülen 11) overlap ortanca 6,37, step 0,398, dedektör 2 / 12; göz seti 25'te overlap 7,02, step 0,413, dedektör 6 / 25. (E2) hisse grubu başına (31 grup): overlap AUC 0,707 (ham 0,709), step AUC 0,396 (ham 0,377). (E3) overlap uzunlukla büyüyor (arka planda Spearman 0,49) ama her uzunluk diliminde LIB_YES arka plandan yüksek (dilim AUC 0,81 / 0,74 / 0,67) ve aynı uzunluktaki arka plana göre fark ortancası +1,71 (36'nın %83'ü pozitif): fark uzunluk dağılımından gelmiyor (sözde-bölge uzunlukları zaten LIB_YES'ten çekiliyor). step_eff fark uzun dilimde kayboluyor (AUC 0,46). (E4) B01 BINBN günlük: overlap 8,42 (arka planın %91'inde), step_eff 0,170 (arka planın en altı, %0), G1 ve G2 geçer, G3 (>= 9) kalır, dedektör ateşlemez (en uzun G koşusu 1). B02 TEHOL günlük: overlap 7,76 (%88), step 0,235 (%0,3), G3 kalır, ateş yok; haftalık: overlap 3,95 (%20), step 0,44 (%49), ateş yok. Doğrulama mumları dosya / ekran oranı dört fiyatta sabit (B01 1,2067; B02 haftalık 0,5164): tek çarpan, ayrışma yok.

## ÖN KAYIT DIŞI

- Öz sınamadaki elle seri ön kayıtta 4 bar yazıldı; Y2 (< 6 geçerli bar TANIMSIZ) yüzünden aynı desen 6 barla kuruldu (overlap 12 / 3 = 4,0; step_eff 0,5). Ölçüm tanımı değişmedi.
- '1h' satırında hisse grubu (market, sembol) ile sayıldı; paketin same_stock_group sütunuyla da denetlendi (koşudan sonra, yalnız sayım): 36 bölgede 29 dolu satır 24 grup + 7 boş (tekil hisse) = 31; sembolle birebir tutarlı.

## KONTROL LİSTESİ

Ön kayıttaki tablo (K1-K14) aynen geçerli; denetim: K2 seri .loc[:son] ile kesildi; K3 ok == 1 / H > L ve V > 0; K9 ön kayıt sha `51fb8f60…` kodda sabit ve kos başında denetlendi, IZ_KARNE.ik_kontrol_kapisi geçti, koşu 14:03:34Z > ön kayıt 14:00:00Z; K10 bars şeması, bar ardışıklığı, in_region tutarlılığı, anahtar kaynağı / etiket denetimi koşuda geçti; K11 LIB_YES overlap ortancası ve arka plan >= 6 payı saf döngüyle aynı, üç pencere elle aynı, sözde-bölge yeniden yazımı col_qwen_kesif2.sozde_uzunluk ile eşit (sözde_O1_L5 = 11: 389'un nedeni); K13 BOLME / sınav açılmadı (yol kapısı), korunan dosyalarda git değişikliği yok, commit yok, ağ yok. HAYIR olan madde yok.

## HATA

1. (Qwen) Hisse grubu sayısı: '36 bölge 25 hisse grubu' yanlış; doğrusu 31. same_stock_group sütunu yalnız birden çok pencereli hisselerde dolu (24 grup); boş 7 satır (tekil hisse) tek grup sayılmış (24 + 1 = 25). Aynı hisse kümelenmesi ve LOOS'taki 'aynı hisse birlikte' gruplaması bu yüzden yanlış kurulmuş olabilir (LOOS yeniden üretilmedi).
2. (Qwen) §4 seçici tablosu §2 kapılarıyla (h_atr <= 6, small_ref60 >= 0,40, overlap >= 6) üretilmiş, ama metin 'yukarıdaki dedektör kararlı run içinde ortadaki n'i alır' diyerek 17 / 37 ve ortanca IoU 0,87'yi §3 dedektörüne bağlıyor; §3 dedektörüyle 'ortadaki n' 8 / 37, ortanca IoU 0,69.
3. (Qwen) Arka plan sayıları kendi içinde tutarsız: ortanca 5,27 ve 145 / 389 bir sözde-bölge kümesiyle birebir, aynı kümeyle AUC 0,709 / step AUC 0,377 / >= 9 payı %7,7 / §2 kapıları 22 / 389 çıkıyor (Qwen 0,685 / 0,360 / %11,3 / 16). Qwen'in sözde-bölge tanımı yanıtında yazılı değil.
4. (Qwen) p değerleri tutmuyor: overlap Y vs arka plan 3,3e-5 (Qwen 0,00024), step 0,015 (Qwen 0,0056), overlap >= 9 Fisher 0,107 (Qwen 0,41).
5. (Qwen) 'aynı pencerede bölgeden 60 bar önce, aynı uzunluk' sözü 60 bar kaydırma gibi okunuyor; sayılar ancak 'bölge başından 60 bar önce biten dilim' okumasıyla tutuyor (tanım metinde belirsiz).
6. (bizim, küçük) Ön kayıttaki öz sınama örneği (4 bar) kendi Y2 kuralımızla TANIMSIZ olurdu; test 6 barla kuruldu (ÖN KAYIT DIŞI'nda yazılı).

## Önerilen defter satırı (ana model işler)

Ç—: Qwen R6 yeniden üretimi (KEŞİF-6, ön kayıt 51fb8f60, 5 Ara 2026 14:00Z): 38 sayının 29'u TUTTU, 9'u TUTMADI; §3 dedektörü (8 / 37, aynı 8 kimlik, arka plan 17 / 400) ve LIB_YES tarafı birebir; arka plan sayılarının bir kısmı (AUC 0,685 -> 0,709; §2 16 -> 22 / 389; tarayıcı 123 -> 131 / 400; >= 9 %11,3 -> %7,7) ve hisse grubu (25 -> 31) tutmadı; §4 seçici tablosu §2 kapılarıyla üretilmiş (TANIM BELİRSİZ). Betimleme: overlap farkı uzunluktan gelmiyor (uzunluk eşli +1,71, %83 pozitif); B01 / B02 günlükte overlap yüksek (%91 / %88), step_eff en alt uçta, dedektör ikisinde de ateşlemiyor (G3 >= 9 kalır). Hüküm yok.
