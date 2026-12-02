# BT BÜYÜK DÜŞÜŞ KAPISI — SONUÇ (2 Aralık 2026)

Ön kayıt: BT_KAPI_ON_KAYIT.md (commit cc5ac83; ölçümden önce). Okuma sınırı: Cemal'in görsel onayı yok; sonuç 'dedektör + büyük düşüş kapısı bölgeleri' için.

Kapı (soba başında): 2 yıllık zirvenin en çok yarısı + zirve en az 6 ay önce + bir yıl öncesinin en çok 0,70 katı. Kontrol barları da aynı kapıdan geçer.

| grup | zaman dilimi | dönem | kapıdan geçen | eşsiz | n | önce kâr | eş kontrol | fark [%95 GA] | önce zarar | eş kontrol | güç | TUTAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | gunluk | 2016-19 | 447 | 19 | 428 | %47.9 | %47.7 | +0.2 [-4.7; +4.7] | %48.4 | %47.7 | 0.54 | HAYIR |
| V1 | gunluk | 2020-22 | 817 | 23 | 794 | %49.4 | %48.3 | +1.1 [-2.6; +5.3] | %46.5 | %48.0 | 0.71 | HAYIR |
| V1 | haftalik | 2016-19 | 72 | 38 | 34 | %55.9 | %43.5 | +12.4 [-6.9; +32.1] | %44.1 | %53.1 | 0.07 | HAYIR |
| V1 | haftalik | 2020-22 | 115 | 77 | 38 | %42.1 | %44.1 | -2.0 [-14.3; +11.7] | %50.0 | %49.8 | 0.11 | HAYIR |
| V2 | gunluk | 2016-19 | 184 | 1 | 183 | %43.7 | %45.3 | -1.6 [-8.8; +6.1] | %52.5 | %49.2 | 0.27 | HAYIR |
| V2 | gunluk | 2020-22 | 310 | 6 | 304 | %42.8 | %46.7 | -4.0 [-9.8; +1.8] | %51.6 | %48.9 | 0.39 | HAYIR |
| V2 | haftalik | 2016-19 | 41 | 17 | 24 | %54.2 | %45.0 | +9.2 [-15.6; +32.1] | %41.7 | %53.1 | 0.06 | HAYIR |
| V2 | haftalik | 2020-22 | 86 | 19 | 67 | %46.3 | %46.4 | -0.2 [-10.5; +10.2] | %43.3 | %46.7 | 0.16 | HAYIR |

Karar (ön kayıttaki kural): günlük ÖLÇÜLEMEDİ; haftalık ÖLÇÜLEMEDİ.

Plasebo (V1): V1|gunluk|2016-19 ortalama -0.1, gerçeğin sırası %52; V1|gunluk|2020-22 ortalama -0.2, gerçeğin sırası %78; V1|haftalik|2016-19 ortalama -0.6, gerçeğin sırası %96; V1|haftalik|2020-22 ortalama -0.0, gerçeğin sırası %36

Kapıdan geçmeyen V1 olaylar (eski eşli kontrolle; bilgi): V1|gunluk|2016-19 n 121, önce kâr %49.6, fark +2.4; V1|gunluk|2020-22 n 459, önce kâr %46.0, fark +0.3; V1|haftalik|2016-19 n 50, önce kâr %40.0, fark -10.5; V1|haftalik|2020-22 n 88, önce kâr %37.5, fark -6.6

Not: ölçüm betiğinin ilk koşusu sınıf kodu eşlemesi yüzünden (sinif5 sayı kodlu: 0 önce kâr, 1 önce zarar) sonuç okunmadan assert ile durdu; eşleme düzeltildi ve Ç293 paylarıyla (V1 günlük 2016-19: %47,7 / %49,3) doğrulanarak koşuldu. Eşik ve kapı değişmedi.
