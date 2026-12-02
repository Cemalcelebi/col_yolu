# DİP KURULUMU + SAĞLAM TEMEL, YÖNTEM 2 — RAPOR (açık veri <= 2022-12-31; gelir dahil; giriş 2016-2022)

DIP_TEMEL v2.0 (2026-12-02): yöntem 2 — gelir dahil (SEC XBRL companyfacts), giriş 2016-2022, kasa <= 2022-12-31. Ön kayıt 8ca8530ef25ff66a092a762a2f2b6597d6d2fb6c 2026-12-02T16:02:18+00:00. Eşik mührü afebc12525f26e245272d20123648b42b8dbafb5ca46687d9d68ecac39f6f83b.

Kaçıncı yöntem: bu formasyon + temel sorusunda **2. yöntem** (1. yöntem Ç304: yalnız 2022, gelirsiz). Değişiklik gerekçesi veri eksikliği (gelir yok, tek yıl), sonuç değil.

## KARAR: ÖLÇÜLEMEDİ

## ANA: SAĞLAM dip − SAĞLAM eşler (puan, %)

| hücre | n | hisse | r60 ort | r60 ortanca | eş ort | fark | ortanca fark | %95 GA | sıra |
|---|---|---|---|---|---|---|---|---|---|
| 2016-2019 | 11 | 6 | -13,9 | -25,8 | +1,0 | -14,9 | -6,4 | [-33,8, +4,0] | 0.394 |
| 2020-2022 | 52 | 38 | +24,8 | -3,1 | +15,0 | +9,8 | -8,9 | [-10,8, +36,3] | 0.473 |
| BİRLEŞİK | 63 | 43 | +18,0 | -4,9 | +12,5 | +5,5 | -7,6 | [-13,1, +27,9] | 0.459 |

- eş türü: {'saglam': 63} (saglam = >= 5 SAĞLAM eş; butun = bütün hücre eşleri)
- anlamlı ters hücre (n >= 30, üst uç < 0): yok; hücre farkı z = 1.6; dönemsel: False

## İKİNCİ: SAĞLAM dip − ZAYIF dip (standart eşli fark farkı, puan)

| hücre | n SAĞLAM / ZAYIF | fark | %95 GA |
|---|---|---|---|
| 2016-2019 | 11 / 104 | -12,8 | [-43,0, +23,9] |
| 2020-2022 | 52 / 157 | -4,3 | [-27,4, +19,7] |
| birlesik | 63 / 261 | -4,5 | [-24,0, +17,8] |

## BİLGİ (standart eşli fark, bütün eşler)

| sınıf | dönem | n | ort fark | ortanca fark | r60 ort | r60 ortanca | eşten iyi | r60>=+%50 | r60<=-%30 |
|---|---|---|---|---|---|---|---|---|---|
| SAGLAM | toplam | 63 | -4,0 | -12,3 | +18,0 | -4,9 | +37 | +21 | +17 |
| SAGLAM | 2016-2019 | 11 | -16,1 | -9,5 | -13,9 | -25,8 | +36 | +0 | +45 |
| SAGLAM | 2020-2022 | 52 | -1,5 | -13,2 | +24,8 | -3,1 | +37 | +25 | +12 |
| ZAYIF | toplam | 261 | +0,4 | -2,0 | +17,5 | +7,0 | +46 | +21 | +23 |
| ZAYIF | 2016-2019 | 104 | -3,2 | -1,6 | +13,3 | +3,6 | +47 | +17 | +22 |
| ZAYIF | 2020-2022 | 157 | +2,8 | -3,4 | +20,2 | +8,5 | +46 | +23 | +23 |
| EKSIK | toplam | 68 | -10,7 | -12,5 | -2,2 | -7,4 | +38 | +10 | +22 |
| EKSIK | 2016-2019 | 13 | -6,9 | -15,1 | -3,9 | -18,8 | +23 | +15 | +23 |
| EKSIK | 2020-2022 | 55 | -11,7 | -7,2 | -1,8 | -1,2 | +42 | +9 | +22 |
| VERI_YOK | toplam | 45 | -14,4 | -16,5 | +4,2 | -4,0 | +40 | +16 | +24 |
| VERI_YOK | 2016-2019 | 17 | -10,7 | -17,5 | -7,1 | -7,0 | +29 | +6 | +24 |
| VERI_YOK | 2020-2022 | 28 | -16,6 | -7,1 | +11,1 | -3,5 | +46 | +21 | +25 |

Sınıf standart hücreleri (%95 GA, ay kümeli): SAGLAM n 63 fark -4,0 [-18,4, +11,7]; ZAYIF n 261 fark +0,4 [-16,0, +13,0]; EKSIK n 68 fark -10,7 [-30,9, +1,9]; VERI_YOK n 45 fark -14,4 [-35,1, -0,2]

### T bileşenleri tek tek (bütün ölçülmüş dip olayları; standart eşli fark)

| bileşen | değer | n | ort fark | %95 GA | ortanca fark |
|---|---|---|---|---|---|
| T1 | sağlıyor | 213 | +0,0 | [-9,8, +10,0] | -5,8 |
| T1 | sağlamıyor | 80 | +10,8 | [-3,7, +24,5] | -0,3 |
| T1 | yok | 144 | -16,6 | — | -13,1 |
| T2 | sağlıyor | 217 | -5,0 | [-18,2, +5,2] | -9,5 |
| T2 | sağlamıyor | 161 | +3,1 | [-19,4, +20,0] | -0,8 |
| T2 | yok | 59 | -16,0 | — | -16,5 |
| T3 | sağlıyor | 194 | -0,3 | [-21,0, +13,8] | -8,0 |
| T3 | sağlamıyor | 134 | -3,5 | [-19,3, +8,7] | -4,4 |
| T3 | yok | 109 | -9,1 | — | -1,6 |

### 'Sağlam temel tek başına' (dip hücrelerinde SAĞLAM eşlerin ortalama r60'ı − bütün eşlerin ortalama r60'ı; SAĞLAM eşi >= 5 olan olaylar)

| hücre | n | fark | %95 GA |
|---|---|---|---|
| 2016-2019 | 145 | -8,7 | [-30,3, +1,3] |
| 2020-2022 | 292 | -9,5 | [-23,3, -1,4] |
| birlesik | 437 | -9,2 | [-19,9, -1,6] |

## ÖZ DENETİM (5 rastgele olay; r60 ham seriden, T1 ham API yanıtından ayrı kısa kodla)

| sembol | kurulum | giriş | sınıf | r60 panel | r60 ham | eşit | T1 / API | gelir son / önceki (API) | T1 eşit |
|---|---|---|---|---|---|---|---|---|---|
| OLMA | 2021-12-14 | 2021-12-15 | ZAYIF | -50,62 | -50,62 | True | nan / nan | None / None | True |
| MARA | 2022-09-30 | 2022-10-03 | ZAYIF | -70,41 | -70,41 | True | 1.0 / 1.0 | 150463770.0 / 4357443.0 | True |
| CLYM | 2022-08-22 | 2022-08-23 | ZAYIF | +2,38 | +2,38 | True | nan / nan | None / None | True |
| BHC | 2016-07-13 | 2016-07-14 | SAGLAM | +8,08 | +8,08 | True | 1.0 / 1.0 | 10446500000.0 / 8206000000.0 | True |
| AAOI | 2022-07-25 | 2022-07-26 | ZAYIF | +80,25 | +80,25 | True | 0.0 / 0.0 | 211565000.0 / 234623000.0 | True |

## KASA DENETİMİ

- okunan en geç fiyat: 2022-12-30; en geç SEC bildirimi (filed): 2022-12-29; en geç ölçüm çıkışı: 2022-12-27 (assert <= 2022-12-30)

## SINIRLAR

- Yaşayan evren (V_ABD, bugün işlem görenler): batan dip hisseleri yok; sınıflar yukarı yanlı, ZAYIF daha çok.
- Yalnız ABD; giriş 2016-2022; 60 gün; 2023+ kapalı. XBRL kapsaması küçük / yabancı şirketlerde eksik (VERİ YOK / EKSİK payı sayımda).
- Geçen sonuç ADAY'dır (iz değil): İZ için ileri test (2023+ kasa) ve kasa kuralı (iki-üç iz birlikte) geçerli.

## KONTROL LİSTESİ

Ön kayıttaki K1-K14 tablosu (DIP_TEMEL2_ON_KAYIT.md) geçerli; kapı kos2 başında geçti.
## NOTLAR (alt ajan; sayı ile yorum ayrı)

- 2016-2019 SAĞLAM hücresi n 11 < 30: örneklem yetersiz; karar kuralının 'ters hücre' şartına girmez. Birleşik 63 olayın 52'si 2020-2022'den.
- Birleşik ortalama fark +5,5, ortanca fark -7,6, sıra 0,459. En büyük üç fark (KNTK 2020-11-03 +350, CZR 2020-04-06 +198, REZI 2020-04-21 +170
  puan; hepsi 2020 Covid dibi) çıkarılınca birleşik ortalama -6,2 (bilgi; karar ön kayıtlı ortalamayla verildi).
- SAĞLAM − ZAYIF birleşik -4,5 [-24,0; +17,8]: ayrışma yok (ZAYIF yaşayan evren yüzünden yukarı yanlı).
- T1 tek başına: gelir artan dip olayları eşleriyle aynı (+0,0 [-9,8; +10,0]); gelir artmayanlar +10,8 [-3,7; +24,5].
- 'Sağlam temel tek başına' (dip hisselerinin eş hücrelerinde, dip olmayan hisseler): SAĞLAM eşler bütün eşlerden -9,2 [-19,9; -1,6] puan geride
  (2020-2022: -9,5 [-23,3; -1,4]; 2016-2019: -8,7 [-30,3; +1,3]). Bu eş hücreleri dip olayının giriş günündeki momentum x likidite hücreleridir
  (çoğu düşük momentum); temelin genel etkisi değil, o hücrelerdeki etkisidir.

## BAĞIMSIZ YENİDEN ÜRETİM (K11; satır verisinden ayrı kısa kod)

- 2016-2019 SAĞLAM n 11 ort s_fark -14,90 (rapor -14,9); 2020-2022 n 52 +9,83 (rapor +9,8); birleşik 63 +5,51 (rapor +5,5); ZAYIF standart fark
  n 261 +0,42 (rapor +0,4); T1 = 1 n 213 +0,01, T1 = 0 n 80 +10,79 (rapor aynı). En geç çıkış 2022-12-27.
- Öz denetim: 5 olayın r60'ı ham seriyle, T1'i ham API yanıtıyla 5 / 5 eşit.

## HATA

- H-a (bulundu, düzeltildi, ölçümden önce): dei:EntityCommonStockSharesOutstanding T3 girdisine alınınca kapak sayfası pay sayısı (geç ddate) bilanço
  pay sayısını eziyordu; Ç304 ile T3 uyumu %82,4 (< %90). dei T3'ten çıkarıldı (uyum %92,2). Ön kayıt §3, §5.
- H-b (Ç304 verisinde bulundu; bilgi): Ç304'ün SEC özütlerinde bazı şirketlerin önceki pay sayısı 0 ya da yanlış (CCCC pay_yil 73,1; ALOY, IMRX
  -1,0; UPST -0,999): Ç304'te bu olayların T3'ü yanlış sınıflanmıştı (az sayıda; Ç304 kararını değiştirecek büyüklükte değil, ölçülmedi).
- H-c (kapsam; bilgi): yalnız IFRS raporlayan yabancı şirketler (SHOP, RSKD, DFTX, AMPL ...) companyfacts'te us-gaap kalemi taşımaz -> VERİ YOK.
- H-d (iş tanımından sapma; bilgi): WeightedAverageNumberOfSharesOutstandingBasic iş tanımındaki etiket listesinde yoktu; fi_k31 pay önceliğinde
  olduğu için ('T3 Ç304 ile AYNI') eklendi. Rapordaki 'eşten iyi' ve pay sütunları yüzde olarak '+' işaretiyle basılıyor (gösterim).
