# IZ_ARA7 EK 2 — Trend süzgeçleri ikinci dönemde (2015 - 2020; ABD) — KISA RAPOR

Ön kayıt: `IZ_ARA7_LISTE_BOLL_EK2_2026-12-10.md` (6f23c78; değiştirilmedi). Kod: `para_denetim/liste_boll.py ek2`. Sonuç: `para_denetim/liste_boll_ek2_sonuc.json`. Ara veri: `$SCR/denet_para/liste_boll/ek2/`.

`ek2`, `ek`in dönem parametreli halidir. `ek` yeniden koşuldu; sonuç JSON'u 'bilgi_suzgec' anahtar adları dışında birebir aynı çıktı. Teslim edilen ek JSON'u geri yüklendi (değişmedi). Açık veri; veride batan şirket yok; öneri değildir.

## Mekanik denetimler

- Süzgeçsiz eşlik (ana BLOK2): 1 499 [1 449; 1 567]; beklemek 1 573; havuz 1 376 [911; 1 944]; işlem 571. Fark < 1e-6.
- Kesme denetimi: 420 karar, 250 gün (sinyaller 2014-12 .. 2020-12 + T2 karar günleri); T1 farkı 0, T3 farkı 0.
- T2 listeleri koşudan önce getirisiz yazıldı (`listeler_T2.parquet`).

## Tablo (süren 2015 başı - 2020 sonu; 1 000 $; 200 kura)

| | taban | T1 | T2 | T3 |
|---|---|---|---|---|
| süren ortanca [5; 95] | 1 499 [1 449; 1 567] | 1 491 [1 477; 1 491] | 1 441 [1 372; 1 510] | 1 310 [1 258; 1 344] |
| kendi listesini beklemek | 1 573 | 1 573 | 1 604 | 1 573 |
| en derin düşüş | %37,3 | %21,1 | %34,4 | %35,7 |
| en kötü yıl | 2020: 935 | 2015: 951 | 2015: 947 | 2019: 769 |
| doluluk | %61 | %33 | %65 | %53 |
| tabanı geçme payı | - | %40 | %12,5 | %0 |
| süzgeçli rastgele liste ortanca / puanlının yüzdeliği | (ana 1 574 / %43) | 1 435 / %59,5 | 1 397 / %56 | 1 399 / %35 |
| havuz süzgeçli [5; 95] (süzgeçsiz 1 376) | - | 1 831 [1 408; 2 218] | 1 811 [1 516; 2 023] | 1 208 [848; 1 638] |
| havuzda süzgeçsizi geçme payı | - | %89,5 | %87,5 | %33 |
| işlem / kârlı / ortanca / -%20 altı | 571 / %66,0 / +3,6 / %8,4 | 271 / %68,6 / +3,3 / %4,1 | 588 / %66,0 / +3,7 / %7,1 | 477 / %65,8 / +3,3 / %8,2 |

Yıl yıl kural / kendi listesini beklemek ($):

| yıl | taban | T1 | T2 | T3 |
|---|---|---|---|---|
| 2015 | 1 051 / 767 | 951 / 767 | 947 / 758 | 954 / 767 |
| 2016 | 1 408 / 1 153 | 1 181 / 1 153 | 1 303 / 1 219 | 1 319 / 1 153 |
| 2017 | 1 071 / 1 362 | 1 132 / 1 362 | 1 037 / 1 118 | 1 080 / 1 362 |
| 2018 | 1 068 / 798 | 975 / 798 | 1 107 / 939 | 1 075 / 798 |
| 2019 | 981 / 1 100 | 1 029 / 1 100 | 1 130 / 1 171 | 769 / 1 100 |
| 2020 | 935 / 1 488 | 1 182 / 1 488 | 1 063 / 1 412 | 930 / 1 488 |

## Etiketler (2015 - 2020)

- T1: a HAYIR (%40), b HAYIR (para HAYIR, düşüş EVET), c HAYIR (%89,5) → **DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR**.
- T2: a HAYIR (%12,5), b HAYIR (para HAYIR, düşüş EVET), c HAYIR (%87,5) → **DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR**.
- T3: a HAYIR (%0), b HAYIR (para HAYIR, düşüş EVET), c HAYIR (%33) → **DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR**.

## Havuz boyları

- Uygun havuz: 2015 91, 2016 125, 2017 96, 2018 90, 2019 273, 2020 137.
- P6' havuzu: 2015 31, 2016 30, 2017 57, 2018 51, 2019 45, 2020 52.
- 20'den az yıl yok.
- T2 listesi ana listeyle ortak ad: 15 / 12 / 12 / 12 / 13 / 10.

## OKUMA KURALI sonucu

- 'İki dönemde de düşüşü azaltıyor' hiçbir kol için yazılamaz:
  - T1: düşüş %21 < %37, ama son para 1 491 < taban 1 499 (8 $ düşük).
  - T2: 1 441 < 1 499.
  - T3: 2021-26'da düşüşü tabandan büyüktü; 2015-20'de para 1 310 < 1 499.
- 'İki dönemde de iyileştiriyor' hiçbir kol için yazılamaz (a 2015-20'de üç kolda da HAYIR).
- T1 ve T2'nin iyileşmesi yalnız 2021 - 2026'da.

## SAPMA / HATA

- SAPMA: yok.
- HATA: `ek` iç işleve çevrilirken parametre adı (`ad`) döngü değişkeniyle çakışıyordu (para dizisi dosya adı). Koşudan önce `komut` diye düzeltildi; sonuca etkisi yok.
