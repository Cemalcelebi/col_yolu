# COL_QWEN R4 — keşif ölçümü (Qwen'in V3.1 dedektör kodu aynen; eğitim paketi; saklı sınav açılmadı)

Paket sha e76e13d419ef · kod sha b9965c8289fc · Qwen bloğu sha d3f690012571 · ön kayıt commit 4354f7c0fb (2026-12-04T07:51:54+00:00) · koşu 2026-12-04T07:52:21.026584+00:00

Yalnız sayı; karar etiketi yok. Bu, Qwen kodunun eğitim paketindeki sayımıdır. Örneklem küçük: 'değil' 7, R 4, X 3, S 7. KISA (len <= 250; işlev hiçbir T'yi değerlendirmez) ayrı.

Tanım sağlaması: LIBRARY 1175 T, arka plan 221 son T, birleştirme 444 pencere: hepsi uyuştu. Ortak kapı sayıları KEŞİF-3 ile aynı.

## A1) LIBRARY: değerlendirilebilen pencerelerde (T = bölge sonu)

| grup | n | KISA | değerlendirilen | T'de ateş (V3.1) | T'de ateş (V2) | IoU>=0,5 (T) | örtüşen tespit (bütün pencere) | en iyi IoU>=0,5 | en az bir bölge |
|---|---|---|---|---|---|---|---|---|---|
| col_37 | 37 | 14 | 23 | 0 | 2 | 0 | 1 | 1 | 1 |
| B_dipte_serit | 23 | 11 | 12 | 0 | 2 | 0 | 1 | 1 | 1 |
| S_raf_tepe | 7 | 1 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| R | 4 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| X | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| degil_7 | 7 | 1 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |

## A2) Arka plan (payda: değerlendirilebilen pencere; 'hepsi' payı ayrıca)

| grup | n | KISA | değ. | T=son ateş | pay (değ.) | pay (hepsi) | en az bir bölge | pay (değ.) | V2 T=son | V2 en az bir | 1.000 T başına |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hepsi | 400 | 179 | 221 | 0 | 0.0 | 0.0 | 0 | 0.0 | 2 | 7 | 0.0 |
| BG_TR_AYNI | 200 | 92 | 108 | 0 | 0.0 | 0.0 | 0 | 0.0 | 1 | 3 | 0.0 |
| BG_ESKI_ABD | 140 | 56 | 84 | 0 | 0.0 | 0.0 | 0 | 0.0 | 1 | 4 | 0.0 |
| BG_ESKI_TR | 60 | 31 | 29 | 0 | 0.0 | 0.0 | 0 | 0.0 | 0 | 0 | 0.0 |

## A3) Yapay rastgele yürüyüş (200 seri x 600 bar, %3; KEŞİF-3 üreticisi)

- V3.1: son barda ateş 0 / 200; seri boyunca en az bir bölge 0 / 200; geçen T 0 / 70000; K8 NaN ile geçen T 0
- V2 (aynı seriler): son barda ateş 1; en az bir bölge 39

## A4) Sağlamlık

- tarih_indeksi: KeyError: 0
- uyarilar_pozitif: {}
- uzunluk_250: len 250: []; len 251: 0 bölge
- paket koşusunda işlevin uyarıları: yok
- paket: K8'e ulaşan T 24, K8'i NaN karşılaştırmasıyla geçen T 0

## B) Kapılar Cemal'in kendi bölgesinde / arka plan sözde-bölgelerinde (geçen; TANIMSIZ varsa ' / t')

| grup | n | m_ok | on_ok | K1 | K2 | K3 | K45 | K6 | K7a | K7b | K7 | K8 | K9 | K10 | hepsi_eski | hepsi_birden |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| col_37 | 37 | 36 | 37 | 12 | 36 | 28 | 33 | 36 | 4 | 1 | 5 | 7 | 20 | 27 | 6 | 0 |
| B_dipte_serit | 23 | 23 | 23 | 9 | 22 | 16 | 23 | 23 | 1 | 1 | 2 | 6 | 12 | 16 | 5 | 0 |
| S_raf_tepe | 7 | 7 | 7 | 2 | 7 | 6 | 6 | 7 | 2 | 0 | 2 | 0 | 4 | 7 | 1 | 0 |
| degil_7 | 7 | 7 | 7 | 2 | 7 | 4 | 6 | 6 | 1 | 0 | 1 | 0 | 3 | 4 | 0 | 0 |
| rastgele_400 | 400 | 389 | 400 | 51 | 285 | 189 | 222 | 362 | 40 | 0 | 40 | 20 | 184 | 197 | 10 | 0 |
| R | 4 | 4 | 4 | 0 | 4 | 4 | 2 | 4 | 0 | 0 | 0 | 0 | 3 | 4 | 0 | 0 |
| X | 3 | 2 | 3 | 1 | 3 | 2 | 2 | 2 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |

Fisher iki yanlı (çöl 37 x rastgele), Bonferroni x 11:

| kapı | çöl | rastgele | p | p x Bonf. |
|---|---|---|---|---|
| K1 | 12/37 | 51/400 | 0.00288 | 0.0316 |
| K2 | 36/37 | 285/400 | 0.000144 | 0.00158 |
| K3 | 28/37 | 189/400 | 0.000967 | 0.0106 |
| K45 | 33/37 | 222/400 | 3.59e-05 | 0.000395 |
| K6 | 36/37 | 362/400 | 0.232 | 1 |
| K7a | 4/37 | 40/400 | 0.779 | 1 |
| K7b | 1/37 | 0/400 | 0.0847 | 0.931 |
| K7 | 5/37 | 40/400 | 0.568 | 1 |
| K8 | 7/37 | 20/400 | 0.00446 | 0.049 |
| K9 | 20/37 | 184/400 | 0.391 | 1 |
| K10 | 27/37 | 197/400 | 0.00592 | 0.0651 |
| hepsi_eski | 6/37 | 10/400 | 0.00105 | - |
| hepsi_birden | 0/37 | 0/400 | 1 | - |

Yeni dört kapının sürekli ölçüleri (q25 / medyan / q75; eşik oynatılmadı):

| grup | alt fitil 2. yarı / 1. yarı | gövde oranı | Bollinger son10 / önceki30 | a | uç eğim | a > 0 | uç eğim > 0 | son 5'te EMA üstü | K8 NaN ile geçen |
|---|---|---|---|---|---|---|---|---|---|
| col_37 | 0.760215/0.960121/1.190918 | 0.383177/0.428303/0.46397 | 0.473327/0.655638/0.735135 | -0.905552/0.043467/0.721983 | -0.425717/0.53503/1.099377 | 19 | 24 | 2.0/4.0/5.0 | 0 |
| B_dipte_serit | 0.811986/0.941711/1.25265 | 0.388261/0.429932/0.486506 | 0.382443/0.655638/0.809914 | -1.028741/0.139541/1.077582 | -0.543364/0.474273/1.190177 | 12 | 15 | 2.0/4.0/5.0 | 0 |
| S_raf_tepe | 0.761778/0.980972/1.187584 | 0.3908/0.39556/0.445877 | 0.544515/0.675352/0.69708 | -0.678643/0.053155/0.533766 | -0.057455/0.567365/1.021414 | 4 | 5 | 3.5/4.0/4.5 | 0 |
| degil_7 | 1.126915/1.237845/1.483125 | 0.406207/0.427066/0.45807 | 0.676164/0.727338/0.861206 | -1.090326/0.161622/1.102921 | -1.172455/-0.01456/1.144848 | 4 | 3 | 0.5/4.0/4.0 | 0 |
| rastgele_400 | 0.808188/1.004411/1.235251 | 0.416108/0.452508/0.496465 | 0.669621/0.94719/1.366365 | -0.967786/-0.018574/1.026465 | -1.165427/0.132276/1.459927 | 193 | 210 | 0.0/2.0/5.0 | 0 |

## C) Neden ateşlemiyor: değerlendirilebilen pencerelerde T = bölge sonunda işlevin kendi akışında ilk takılınan şart

- col_37: CAPA_BASTA 2, M_DISI 6, K1 13, K7 2
- B_dipte_serit: CAPA_BASTA 1, M_DISI 1, K1 8, K7 2
- S_raf_tepe: CAPA_BASTA 1, M_DISI 3, K1 2
- R: K1 3
- X: M_DISI 2
- degil_7: M_DISI 4, K1 2

## D) V2 ile ilişki (T düzeyi, bütün paket pencereleri)

- değerlendirilen T 8881; V2 geçen T 165; V3.1 geçen T 6; V3.1 geçip V2 geçmeyen T 0

## Ek sayılar (SATIR.csv'den)

- V3.1'in pakette geçtiği 6 T'nin hepsi tek pencerede (W0355, LIB_YES, sınıf B): bütün pencerede 1 bölge, Cemal'in bölgesiyle en iyi IoU 0,559; T = bölge sonunda durum K1.
- V2'nin T = pencere sonunda ateşlediği 4 pencere (W0145 ve W0345 LIB_YES B; W0057 ve W0357 arka plan) V3.1'de K7'de kalıyor.
- B'de K8 ve K9 için 'uygulanmadı' (len(Z) < 10; W9 gereği geçti sayılır): çöl 1 / 37, rastgele 11 / 400. K10 her bölgede uygulandı. Uygulanan bölgelerde K8 geçen: çöl 6 / 36, rastgele 9 / 389.
- Çapa adımları (W, çapa, m, ön, K1-K6) V2 ile birebir aynı olduğundan KEŞİF-3'ün çapa tanısı (E) bu sürüm için de aynen geçerli: değerlendirilebilen 23 çölün 19'unda çapa bölgeden önce.

## Öz denetim (koşudan sonra; bağımsız betik: scratchpad colqwen/oz_denetim4.py; kesif modülleri içe aktarılmadan, EMA / Bollinger / fitil oranı düz döngüyle; sözde-bölgeler R1 SATIR.csv'den)

| hücre | bağımsız | SONUC.json |
|---|---|---|
| B K7a, çöl 37 | 4 | 4 |
| B K7a, rastgele 400 | 40 | 40 |
| B K8, çöl 37 | 7 | 7 |
| B K8, rastgele 400 | 20 | 20 |

İlk bağımsız sayımda K8 6 / 9 çıktı: bağımsız betik W9 uzunluk kuralını (len(Z) < 10 ise K8 uygulanmaz, geçer) uygulamamıştı; kural eklenince eşit (fark tam olarak 'uygulanmadı' bölgeleri: 1 ve 11).

SATIR.csv'den 3 satır ham barlardan (alt fitil oranı, Bollinger oranı, EMA üstü, K7a, K8; V3.1 işlevi yanıttan ayrıca çıkarılıp T = son bar ateşi):
- W0145 LIB_YES: 1,025813 / 1,025813; 0,633034 / 0,633034; 5 / 5; K7a yanlış / yanlış; K8 yanlış / yanlış; ateş yok / yok.
- W0009 LIB_YES: 0,477221 / 0,477221; 0,460461 / 0,460461; 1 / 1; K7a doğru / doğru; K8 doğru (uygulanmadı, m 5) / doğru; ateş yok / yok.
- W0010 arka plan: 0,587881 / 0,587881; 0,798897 / 0,798897; 4 / 4; doğru / doğru; yanlış / yanlış; ateş yok / yok.
Hepsi uyuştu.

## KONTROL LİSTESİ

Ön kayıttaki K1-K14 uygulandı (EVET 11, UYGULANMAZ: K5, K7, K14). K2: tanım sağlaması df[0..T] ile 1.175 T; K3: Qwen geçerliliği; K10: GOZ = reader2_view, sözde-bölgeler R1 SATIR ile eşit, 3 satır ham barlardan; K11: dört tanım sağlaması + ortak kapılar KEŞİF-3 ile aynı + öz denetim 4 hücre; K12: karar dili yok; K13: saklı sınav kapalı, ağ yok, commit yok.

## HATA

1. Öz denetim betiğinin ilk sürümü (ölçüm kodu değil) K8'de W9 uzunluk kuralını atlamıştı; sayılar 6 / 9 çıktı, kural eklenince 7 / 20 ile eşit. Ölçüm koduna dokunulmadı.
2. Raporun B tablosundaki K8 / K9 sayıları 'uygulanmadı' bölgeleri de 'geçen' sayar (ön kayıt W9); uygulananlar yukarıda ayrıca yazıldı.
