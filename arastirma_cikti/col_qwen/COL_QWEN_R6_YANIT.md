# Qwen 6. tur yanıtı (Cemal'in yapıştırdığı metin, 5 Aralık 2026 ~16:50 TR)

Kayıt notu (ana model): metin Cemal'in mesajından AYNEN alındı; değiştirilmez. Dosya sağlaması: Qwen'in yazdığı 104.165 bar, 444 pencere (44 kitaplık + 400 arka plan) COL_QWEN_PAKET.json ile aynı (n_bars 104165, n_win 444, n_lib 44, n_bg 400, n_ly 37, n_ln 7). Sayıların yeniden üretimi: COL_QWEN_R6_KESIF_RAPOR.md. Qwen'in kodu kural olarak alınmaz.

---

Sandbox geri geldi. Paketi açtım: `data/bars.csv.xz` → 104.165 bar, 444 pencere (44 library + 400 BACKGROUND). Aşağıdaki her sayı benim ölçümüm.

## 1. Yeni ölçüler — 15 tane denedim, 2'si sinyal verdi

**UNWRITTEN-1 · Örtüşme oranı (overlap)**
```
TR_t = max(h_t, c_prev) - min(l_t, c_prev)     # c_prev = önceki GEÇERLİ kapanış; ilk bar h-l
overlap = sum(TR_t, t in Z) / (max(h,Z) - min(l,Z))
```
| | medyan | n | ≥6 |
|---|---|---|---|
| LIB_YES bölgesi | **6.73** | 36 | 26/36 |
| aynı pencerede bölgeden 60 bar önce, aynı uzunluk | 5.24 | 34 | 11/34 |
| BACKGROUND pseudo-bölge | 5.27 | 389 | 145/389 (37.3%) |

Y vs önceki-bağlam p=0.0012 · Y vs BG p=0.00024 · AUC 0.685.
Gözle: *"mumlar üst üste biniyor — toplam günlük hareket kutu yüksekliğinin 6-7 katı ama fiyat kutudan çıkmıyor."* KNOWN'da, W1-W11'de ve P01-P57'de yok.

**UNWRITTEN-2 · Adım verimi (step_eff)**
```
step_eff = median( |c_t - c_prev| / TR_t , t in Z )
```
Y 0.403 · BG 0.448 · AUC 0.360 · p=0.0056. Gözle: *"mumun aralığı var ama kapanışlar neredeyse kıpırdamıyor."*

**Ölü yeni ölçüler:** floor_occ (p=0.17), top_occ (0.16), range_hhi (0.85), maxbar_share (0.60), net_path (0.19), zpos_drift (0.09), zpos_last (0.06), dn_up_rng (0.07).

## 2. Asıl bulgu: tarama, özgüllüğü 7.5 kat şişiriyor

Sabit bölgede iyi görünen kapılar (h_atr≤6, small_ref60≥0.40, overlap≥6):
- LIB_YES **15/36**, LIB_NO **4/7 reddedildi**, BACKGROUND **16/389 = %4.1**

Aynı kapıları **tarayıcı** olarak çalıştırdım (T = pencere sonu, 31 bölge uzunluğu, herhangi biri geçerse ateşle):
- BACKGROUND **123/400 = %30.8**

Yani %4.1 → %30.8. Uzunluk araması çoklu-test yapıyor. Önceki finder'ımın ve P28/P32'deki D1'in sızıntısı bu — şimdi ölçüldü.

## 3. Tarayıcı-ayarlı dedektör (3 kapı + kararlılık)

```
G1  (max(h,Z) - min(l,Z)) / mean(TR, [s-30, s-1]) <= 4.0
G2  share( h_t - l_t <= 0.7 * median(h-l, [s-60, s-1]) , t in Z ) >= 0.40
G3  overlap(Z) >= 9.0
G4  kararlılık: arka arkaya >= 3 aday uzunluk üç kapıyı da geçmeli
```
Geçerli bar `ok==1`; `[s-30,s-1]` ≥10, `[s-60,s-1]` ≥20 geçerli bar ister, yoksa FAIL. G1/G2 bilinen ailelerden (W9, P13) — unwritten değil, kapı olarak kullanıyorum. G3 yeni.

**Ölçülen:**
| | sonuç |
|---|---|
| LIB_YES ateşleme | **8/37** |
| IoU ≥ 0.5 | **8** (ateşleyenlerin hepsi) |
| medyan IoU | **0.69** |
| LIB_NO | 1/7 ateşledi → **6/7 reddedildi** |
| B-only | 6/23 |
| BACKGROUND | **17/400 = %4.2** |

Ateşleyenler: W0098, W0181, W0209, W0215, W0318, W0345, W0355, W0394.

## 4. Bölge seçici — önceki seçimim yanlıştı

"En uzun geçen n" demiştim. Ölçüm:

| seçici | IoU≥0.5 | medyan IoU | medyan start hatası |
|---|---|---|---|
| en uzun n | 16/37 | 0.58 | **−25 bar** |
| **en kısa n** | **21/37** | **0.74** | **+6 bar** |
| kararlı run≥3, ortadaki n | 17/37 | 0.87 | −3 bar |

En uzun n bölgeyi sola taşıyor. Yukarıdaki dedektör kararlı run içinde **ortadaki** n'i alır.

## 5. Dürüstlük kaydı

- **~80 konfigürasyon denedim:** 15 ölçü, 60 eşik kombinasyonu, 4 seçici, 3 kararlılık varyantı. Elenenler yukarıda.
- **overlap≥9 tek başına anlamlı DEĞİL:** Y 6/36 vs BG %11.3, Fisher p=0.41. Değeri sadece konjonksiyon içinde. Tek ölçü olarak sunmuyorum.
- **Recall düşük:** 8/37 (%22). Tarayıcı özgüllüğünü %4'e çekmek recall'un çoğunu götürdü. %4.2 BG ile %22 recall — bu, hedefin (%70 yes) çok altında. Geçtiğini iddia etmiyorum.
- LOOS (aynı hisse birlikte, eşikler diğer gruplarda yeniden kuruldu) gevşek sette **10/29 = %34.5**.
- 37 yerine **36** LIB_YES ölçüldü: bir bölgede <6 geçerli bar var (W0009, len 5). 25 hisse grubu.
- LIB_NO n=7 → 6/7 reddetme tek bölgeye hassas; P04/P05'in "negatifler ayrılmıyor" sonucunu bu ölçüm de destekliyor.
