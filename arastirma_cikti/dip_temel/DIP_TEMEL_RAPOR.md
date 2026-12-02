# DİP KURULUMU + SAĞLAM TEMEL — RAPOR (açık veri <= 2022-12-31)

DIP_TEMEL v1.0 (2026-12-02): -%80 dip kurulumu x SEC temel sınıfı (SAĞLAM / ZAYIF), ABD, giriş 2021-2022, kasa <= 2022-12-31. Varyant B. Ön kayıt b56d0590439d912097686a289626aaa3b6da1d84 2026-12-02T15:12:29+00:00.
Eşik mührü 2226f55bdb16e7c1a145e1a564a3e173523220bd4ed6c5af6fab450c69ea4ca3.

## KARAR: TUTMADI

## ANA: SAĞLAM dip − SAĞLAM eşler (puan, %)

| hücre | n | hisse | r60 ort | r60 ortanca | eş ort | fark | %95 GA | sıra |
|---|---|---|---|---|---|---|---|---|
| 2021 | 0 | | | | | | | |
| 2022 | 58 | 45 | -4,7 | -12,0 | +1,3 | -6,0 | [-10,7, -0,7] | 0.420 |
| BİRLEŞİK | 58 | 45 | -4,7 | -12,0 | +1,3 | -6,0 | [-10,7, -0,7] | 0.420 |

- eş türü: {'saglam': 58} (saglam = >= 5 SAĞLAM eş; butun = bütün hücre eşleri)
- anlamlı ters hücre: ['2022']; hücre farkı z = None; dönemsel: False

## İKİNCİ: SAĞLAM dip − ZAYIF dip (standart eşli fark farkı)

- fark -7,0 puan, %95 GA [-20,4, +3,4] (n 58 / 82)

## BİLGİ (standart eşli fark, bütün eşler)

| sınıf | dönem | n | ort fark | ortanca fark | r60 ort | r60 ortanca | eşten iyi | r60>=+%50 | r60<=-%30 |
|---|---|---|---|---|---|---|---|---|---|
| SAGLAM | toplam | 58 | -7,2 | -11,6 | -4,7 | -12,0 | +38 | +7 | +19 |
| SAGLAM | 2022 | 58 | -7,2 | -11,6 | -4,7 | -12,0 | +38 | +7 | +19 |
| ZAYIF | toplam | 82 | -0,2 | -4,8 | +1,4 | -5,9 | +43 | +11 | +26 |
| ZAYIF | 2021 | 2 | -18,4 | -18,4 | -40,0 | -40,0 | +0 | +0 | +50 |
| ZAYIF | 2022 | 80 | +0,3 | -4,8 | +2,4 | -5,3 | +44 | +11 | +25 |
| EKSIK | toplam | 44 | -0,1 | -3,6 | -6,2 | -9,9 | +39 | +5 | +30 |
| EKSIK | 2021 | 9 | -25,3 | -26,7 | -32,2 | -41,1 | +11 | +0 | +56 |
| EKSIK | 2022 | 35 | +6,4 | -0,6 | +0,5 | -3,8 | +46 | +6 | +23 |
| VERI_YOK | toplam | 23 | -16,9 | -16,5 | -21,6 | -27,1 | +39 | +0 | +43 |
| VERI_YOK | 2021 | 5 | -30,7 | -36,3 | -38,6 | -51,5 | +20 | +0 | +80 |
| VERI_YOK | 2022 | 18 | -13,1 | -7,1 | -16,9 | -19,3 | +44 | +0 | +33 |

Sınıf standart hücreleri (%95 GA): SAGLAM n 58 fark -7,2 [-11,3, -2,8]; ZAYIF n 82 fark -0,2 [-9,6, +13,3]

T bileşenleri (sağlıyor / sağlamıyor / yok: n, ortalama eşli fark): T1: 1.0 n 0 —, 0.0 n 0 —, yok n 207 -4,0; T2: 1.0 n 121 -5,1, 0.0 n 63 +2,8, yok n 23 -16,9; T3: 1.0 n 92 -4,7, 0.0 n 38 -4,1, yok n 77 -3,1

## ÖZ DENETİM (5 rastgele olay; r60 ham seriden, T2 / T3 k31_fin.pkl'den)

| sembol | giriş | sınıf | r60 panel | r60 ham | eşit | T2 / k31 | T3 / k31 | T eşit |
|---|---|---|---|---|---|---|---|---|
| OLMA | 2022-08-19 | ZAYIF | -11,29 | -11,29 | True | 0.0 / 0.0 | 1.0 / 1.0 | True |
| CLOV | 2022-02-11 | ZAYIF | -10,74 | -10,74 | True | 0.0 / 0.0 | nan / nan | True |
| TSHA | 2022-09-13 | ZAYIF | -38,76 | -38,76 | True | 0.0 / 0.0 | 1.0 / 1.0 | True |
| TXG | 2022-08-22 | SAGLAM | +9,91 | +9,91 | True | 1.0 / 1.0 | 1.0 / 1.0 | True |
| CRVS | 2022-03-02 | EKSIK | -40,83 | -40,83 | True | 1.0 / 1.0 | nan / nan | True |

## KASA DENETİMİ

- okunan en geç fiyat: 2022-12-30; en geç SEC bildirimi: 2022-12-30; en geç ölçüm çıkışı: 2022-12-27 (assert <= 2022-12-30)

## SINIRLAR

- Yaşayan evren (V_ABD, bugün işlem görenler): batan dip hisseleri yok; iki sınıf yukarı yanlı, ZAYIF daha çok.
- T1 (gelir) SEC özütlerinde yok: varyant A'da SAĞLAM sınıfı boş; varyant B gelir şartsızdır.
- Yalnız ABD, giriş 2021-2022, 60 gün; 2023+ kapalı.

## KONTROL LİSTESİ

Ön kayıttaki K1-K14 tablosu (DIP_TEMEL_ON_KAYIT.md) geçerli; kapı kos başında geçti.

## SAPMA VE HATA (alt ajan, elle eklendi)

- **SAPMA (kod)**: commit'li betik (b56d059, sha fb6011fe…) `dt_olc` içinde çöküyordu: `itertuples` alt çizgili sütun adlarını (`_es_idx`, `_es_sinif`) yeniden adlandırdığı için `r._es_idx` yok. Düzeltme yalnız sütun adı (`es_idx`, `es_sinif`; 3 satır, `git diff`); tanım, eşik, DT_ESIK mührü (2226f55b…) değişmedi. Ölçüm düzeltilmiş çalışma kopyasıyla (sha ba7c2718…) koştu; ön kayıttaki kod sha'sı da çalışma kopyasında güncellendi; ikisi commit bekliyor.
- **HATA (süreç)**: işaret dosyası dt_hazir, kod yolu sahte (rastgele r60) veriyle sınanmadan oluşturuldu; ana model o anki sürümü commit etti, hata commit'ten sonra bulundu ve 'beklerken dosyaları değiştirme' şartına aykırı olarak düzeltildi.
- **HATA (kasa içi bakış)**: kod yolu sınamasında öz denetim fonksiyonu 2 olayın GERÇEK ham r60'ını ekrana bastı (OLMA 2022-08-19 -11,3; CLOV 2022-02-11 -10,7; ikisi ZAYIF). Ön kayıt ve varyant seçimi bundan önceydi; karar bu iki sayıdan etkilenmedi; yine de kayda geçer.
- **KURGU (iş tanımı)**: T1 için gelir verisi repoda yok (secfs'te gelir etiketi yok; K57 gelir verisi indirilmiş SEC frames idi) -> ölçülen 'SAĞLAM' gelir şartsız (B: nakit + seyrelme). 2021'de T3 (pay_yil) hiç hesaplanamıyor (özütler 2021'de başlıyor) -> 2021 hücresi boş; 'iki hücre birleşik' fiilen tek hücre (2022). 'ZAYIF = en az biri sağlanmıyor' tanımı eksik veriyi kapsamıyordu; EKSİK sınıfı eklendi (ön kayıtta).
- **Biçim**: bilgi tablosundaki pay sütunları (eşten iyi, +%50, -%30) yüzde paydır, '+' işareti biçim artığıdır.
