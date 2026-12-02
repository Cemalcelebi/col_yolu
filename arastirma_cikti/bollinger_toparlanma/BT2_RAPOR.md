# BT-2 / BT-2D — SONUÇ (2 Aralık 2026): büyük düşüş kapısı + S'de art arda N kapanış (+ daralma oranı)

Ön kayıt: BT2_ON_KAYIT.md (commit 0bb29ab; DEĞİŞİKLİK 1 commit 43c1d98; ikisi de ölçümden önce). Kod git sha 21ffe994c1f7; ölçüm kodu sha 3e7f721850aa; dedektör sha 45bbfbb94ca5; olay dosyası sha edc895ba64e1; koşu 2026-12-02 09:27:23.
BT-2D = BT-2 + DO <= 0,50 (DO = ortanca(gen[e+1 .. t]) / en büyük(gen[s−60 .. s−1])); ANA KARAR BT-2D V1 günlük N = 3. DO şartsız BT-2 hücreleri ve N = 1 satırları BİLGİDİR.
Okuma sınırı: sonuç 'dedektörün bulduğu bölgeler' içindir. Cemal'in görsel onayı eski S ile alındı (kapılı sayfalarda %92 ✓); S-N için ayrı onay yok. Yalnız ABD; yaşayan evren (batanlar yok); 2023+ bakılmadı.

## 1. Kararlar (ön kayıttaki kural; eşik değişmedi)

- ANA (BT-2D, V1, günlük, N = 3): **ÖLÇÜLEMEDİ**
- BT-2D|gunluk|N=1: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2D|haftalik|N=1: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2D|gunluk|N=3: ÖLÇÜLEMEDİ
- BT-2D|haftalik|N=3: ÖLÇÜLEMEDİ
- BT-2D|gunluk|N=5: ÖLÇÜLEMEDİ
- BT-2D|haftalik|N=5: ÖLÇÜLEMEDİ
- BT-2|gunluk|N=1: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2|haftalik|N=1: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2|gunluk|N=3: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2|haftalik|N=3: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2|gunluk|N=5: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- BT-2|haftalik|N=5: ÖLÇÜLEMEDİ (BİLGİ, karar değil)
- EMARE kuralı (BT-2D; yalnız N = 5 tutarsa): {'gunluk': False, 'haftalik': False}

## 2. Hücre tablosu (±%5, 15 mum; eşli kontrol = aynı zaman dilimi x N x takvim ayı x düşüş kovası; kontrol de kapılı; BT-2D'de kontrol DOk <= 0,50)

| tanım | N | grup | zaman dilimi | dönem | n | eşsiz | KP | KPk | Fark_K [%95 GA] | ZP | ZPk | Fark_Z [%95 GA] | güç | TUTAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BT-2D | 1 | V1 | gunluk | 2016-2019 | 298 | 20 | %45,6 | %46,5 | -0,8 [-5,4; +3,4] | %50,3 | %49,2 | +1,1 [-3,3; +5,9] | 0,60 | HAYIR |
| BT-2D | 1 | V1 | gunluk | 2020-2022 | 592 | 23 | %49,5 | %48,1 | +1,4 [-3,2; +5,5] | %47,1 | %48,7 | -1,6 [-5,7; +3,5] | 0,62 | HAYIR |
| BT-2D | 1 | V1 | haftalik | 2016-2019 | 0 | 45 | - | - | - | - | - | - | - | HAYIR |
| BT-2D | 1 | V1 | haftalik | 2020-2022 | 20 | 57 | %40,0 | %45,7 | -5,7 [-20,0; +7,8] | %45,0 | %51,0 | -6,0 [-20,5; +13,0] | 0,10 | HAYIR |
| BT-2D | 3 | V1 | gunluk | 2016-2019 | 194 | 61 | %52,1 | %51,6 | +0,4 [-8,4; +8,2] | %44,3 | %44,2 | +0,2 [-7,7; +8,5] | 0,22 | HAYIR |
| BT-2D | 3 | V1 | gunluk | 2020-2022 | 487 | 21 | %51,3 | %49,9 | +1,5 [-9,3; +9,7] | %44,6 | %46,3 | -1,7 [-9,0; +8,4] | 0,16 | HAYIR |
| BT-2D | 3 | V1 | haftalik | 2016-2019 | 0 | 39 | - | - | - | - | - | - | - | HAYIR |
| BT-2D | 3 | V1 | haftalik | 2020-2022 | 12 | 55 | %33,3 | %55,3 | -22,0 [-45,1; +2,3] | %66,7 | %40,7 | +25,9 [-0,3; +48,4] | 0,06 | HAYIR |
| BT-2D | 3 | V2 | gunluk | 2016-2019 | 80 | 36 | %53,8 | %54,2 | -0,5 [-8,9; +8,4] | %41,2 | %43,1 | -1,8 [-11,5; +7,1] | 0,20 | HAYIR |
| BT-2D | 3 | V2 | gunluk | 2020-2022 | 152 | 12 | %42,8 | %46,3 | -3,5 [-12,9; +7,0] | %53,9 | %50,0 | +4,0 [-6,2; +13,5] | 0,16 | HAYIR |
| BT-2D | 3 | V2 | haftalik | 2016-2019 | 0 | 16 | - | - | - | - | - | - | - | HAYIR |
| BT-2D | 3 | V2 | haftalik | 2020-2022 | 6 | 25 | %16,7 | %50,1 | -33,4 [-58,3; -16,1] | %83,3 | %47,9 | +35,4 [+18,0; +58,3] | 0,06 | HAYIR |
| BT-2D | 5 | V1 | gunluk | 2016-2019 | 120 | 82 | %56,7 | %54,3 | +2,3 [-7,9; +12,5] | %41,7 | %42,6 | -0,9 [-10,8; +10,2] | 0,16 | HAYIR |
| BT-2D | 5 | V1 | gunluk | 2020-2022 | 370 | 38 | %50,3 | %47,8 | +2,4 [-4,9; +7,5] | %43,2 | %48,5 | -5,2 [-10,9; +1,6] | 0,37 | HAYIR |
| BT-2D | 5 | V1 | haftalik | 2016-2019 | 0 | 33 | - | - | - | - | - | - | - | HAYIR |
| BT-2D | 5 | V1 | haftalik | 2020-2022 | 6 | 54 | %66,7 | %38,2 | +28,5 [+28,5; +28,5] | %33,3 | %56,4 | -23,1 [-23,1; -23,1] | - | HAYIR |
| BT-2 | 1 | V1 | gunluk | 2016-2019 | 430 | 19 | %48,1 | %47,6 | +0,5 [-4,4; +5,0] | %48,1 | %47,9 | +0,3 [-4,6; +5,7] | 0,54 | HAYIR |
| BT-2 | 1 | V1 | gunluk | 2020-2022 | 797 | 23 | %49,6 | %47,4 | +2,2 [-1,3; +5,8] | %46,3 | %48,9 | -2,6 [-6,7; +1,2] | 0,77 | HAYIR |
| BT-2 | 1 | V1 | haftalik | 2016-2019 | 34 | 38 | %55,9 | %43,5 | +12,4 [-7,1; +32,8] | %44,1 | %53,1 | -9,0 [-29,6; +11,4] | 0,07 | HAYIR |
| BT-2 | 1 | V1 | haftalik | 2020-2022 | 38 | 77 | %42,1 | %44,2 | -2,1 [-14,5; +12,5] | %50,0 | %49,6 | +0,4 [-12,4; +16,8] | 0,11 | HAYIR |
| BT-2 | 3 | V1 | gunluk | 2016-2019 | 315 | 31 | %51,4 | %51,6 | -0,2 [-7,6; +5,4] | %45,7 | %44,6 | +1,1 [-4,3; +8,6] | 0,32 | HAYIR |
| BT-2 | 3 | V1 | gunluk | 2020-2022 | 603 | 29 | %51,4 | %49,5 | +1,9 [-8,0; +8,7] | %44,3 | %46,4 | -2,1 [-8,0; +6,8] | 0,19 | HAYIR |
| BT-2 | 3 | V1 | haftalik | 2016-2019 | 9 | 49 | %33,3 | %40,2 | -6,8 [-50,3; +9,9] | %66,7 | %54,6 | +12,1 [-5,4; +50,3] | 0,05 | HAYIR |
| BT-2 | 3 | V1 | haftalik | 2020-2022 | 22 | 70 | %31,8 | %51,2 | -19,3 [-42,4; +6,4] | %59,1 | %45,6 | +13,5 [-10,6; +37,9] | 0,06 | HAYIR |
| BT-2 | 3 | V2 | gunluk | 2016-2019 | 144 | 12 | %45,1 | %49,3 | -4,2 [-11,6; +3,6] | %48,6 | %45,7 | +2,9 [-5,5; +10,9] | 0,26 | HAYIR |
| BT-2 | 3 | V2 | gunluk | 2020-2022 | 238 | 9 | %44,5 | %45,8 | -1,3 [-8,4; +6,1] | %52,1 | %50,0 | +2,1 [-5,6; +9,7] | 0,27 | HAYIR |
| BT-2 | 3 | V2 | haftalik | 2016-2019 | 10 | 21 | %30,0 | %41,4 | -11,4 [-26,1; +11,6] | %70,0 | %57,9 | +12,1 [-11,6; +26,1] | 0,07 | HAYIR |
| BT-2 | 3 | V2 | haftalik | 2020-2022 | 52 | 21 | %55,8 | %45,0 | +10,8 [-10,2; +20,7] | %44,2 | %50,4 | -6,2 [-17,1; +13,4] | 0,09 | HAYIR |
| BT-2 | 5 | V1 | gunluk | 2016-2019 | 228 | 44 | %55,3 | %50,2 | +5,0 [-3,6; +12,6] | %41,2 | %46,4 | -5,2 [-13,1; +4,3] | 0,23 | HAYIR |
| BT-2 | 5 | V1 | gunluk | 2020-2022 | 470 | 33 | %49,8 | %49,1 | +0,7 [-6,3; +6,0] | %44,3 | %47,0 | -2,7 [-8,1; +3,5] | 0,37 | HAYIR |
| BT-2 | 5 | V1 | haftalik | 2016-2019 | 4 | 44 | %25,0 | %30,0 | -5,0 [-60,0; +13,3] | %75,0 | %70,0 | +5,0 [-13,3; +60,0] | 0,04 | HAYIR |
| BT-2 | 5 | V1 | haftalik | 2020-2022 | 12 | 72 | %50,0 | %42,0 | +8,0 [-31,8; +29,0] | %50,0 | %54,5 | -4,5 [-24,9; +32,4] | 0,05 | HAYIR |

## 3. Plasebo (her olay yerine eş hücresinden rastgele kontrol barı; 200 set)

| tanım | N | grup | zaman dilimi | dönem | plasebo ort. | sd | %5 / %95 | gerçek Fark_K sırası |
|---|---|---|---|---|---|---|---|---|
| BT-2D | 1 | V1 | gunluk | 2016-2019 | -0,2 | +2,7 | -3,9 / +4,2 | %39,0 |
| BT-2D | 1 | V1 | gunluk | 2020-2022 | +0,1 | +2,1 | -3,0 / +3,4 | %68,8 |
| BT-2D | 1 | V1 | haftalik | 2020-2022 | +0,5 | +10,1 | -15,7 / +19,3 | %20,8 |
| BT-2D | 3 | V1 | gunluk | 2016-2019 | +0,1 | +3,2 | -5,8 / +5,1 | %46,0 |
| BT-2D | 3 | V1 | gunluk | 2020-2022 | +0,2 | +2,2 | -3,5 / +3,5 | %72,0 |
| BT-2D | 3 | V1 | haftalik | 2020-2022 | -0,6 | +14,0 | -22,0 / +19,7 | %9,5 |
| BT-2D | 3 | V2 | gunluk | 2016-2019 | -0,6 | +5,2 | -9,2 / +8,3 | %57,8 |
| BT-2D | 3 | V2 | gunluk | 2020-2022 | +0,3 | +3,8 | -6,1 / +6,4 | %15,0 |
| BT-2D | 3 | V2 | haftalik | 2020-2022 | -0,0 | +19,9 | -33,4 / +33,2 | %7,5 |
| BT-2D | 5 | V1 | gunluk | 2016-2019 | -0,4 | +4,1 | -6,9 / +7,3 | %75,8 |
| BT-2D | 5 | V1 | gunluk | 2020-2022 | -0,2 | +2,5 | -4,1 / +4,3 | %87,0 |
| BT-2D | 5 | V1 | haftalik | 2020-2022 | +0,1 | +20,2 | -38,2 / +28,5 | %85,0 |
| BT-2 | 1 | V1 | gunluk | 2016-2019 | -0,0 | +2,5 | -4,6 / +3,8 | %59,0 |
| BT-2 | 1 | V1 | gunluk | 2020-2022 | +0,1 | +1,8 | -2,6 / +3,2 | %86,5 |
| BT-2 | 1 | V1 | haftalik | 2016-2019 | -0,3 | +7,7 | -14,1 / +12,4 | %94,8 |
| BT-2 | 1 | V1 | haftalik | 2020-2022 | -0,2 | +7,7 | -12,6 / +13,7 | %40,2 |
| BT-2 | 3 | V1 | gunluk | 2016-2019 | +0,0 | +2,6 | -4,3 / +4,3 | %50,2 |
| BT-2 | 3 | V1 | gunluk | 2020-2022 | +0,1 | +2,0 | -2,9 / +3,6 | %85,5 |
| BT-2 | 3 | V1 | haftalik | 2016-2019 | -0,7 | +15,4 | -29,1 / +26,5 | %31,5 |
| BT-2 | 3 | V1 | haftalik | 2020-2022 | -0,3 | +10,2 | -14,8 / +17,0 | %3,0 |
| BT-2 | 3 | V2 | gunluk | 2016-2019 | +0,2 | +3,5 | -5,6 / +6,2 | %11,0 |
| BT-2 | 3 | V2 | gunluk | 2020-2022 | -0,2 | +3,2 | -4,7 / +5,0 | %39,5 |
| BT-2 | 3 | V2 | haftalik | 2016-2019 | +0,3 | +15,1 | -21,4 / +18,6 | %32,0 |
| BT-2 | 3 | V2 | haftalik | 2020-2022 | -1,0 | +6,3 | -10,5 / +8,9 | %98,5 |
| BT-2 | 5 | V1 | gunluk | 2016-2019 | -0,2 | +3,1 | -5,1 / +5,0 | %93,5 |
| BT-2 | 5 | V1 | gunluk | 2020-2022 | +0,0 | +2,1 | -3,4 / +3,9 | %60,2 |
| BT-2 | 5 | V1 | haftalik | 2016-2019 | -0,6 | +21,6 | -30,0 / +45,0 | %54,0 |
| BT-2 | 5 | V1 | haftalik | 2020-2022 | -0,0 | +13,4 | -25,3 / +24,7 | %78,8 |

## 4. Sayılar ve huni

Hisse 4441; hisse hatası 0; kapısız eski V1 yeniden üretimi bt_olay.pkl ile birebir: True; süre 65.4 sn.

Huni (V1; b1 dönem içinde; sonra dönem / 15 bar / likidite süzgeci t'ye göre; sonra çakışmasız):

| tanım | zaman dilimi | N | soba | büyük düşüş kapısı | (1) | (2) | dip korundu (kapılı aday) | S-N bulundu | DO <= 0,50 | likidite / dönem | çakışmasız |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BT-2D | gunluk | 1 | 7901 | 5710 | 5602 | 4510 | 2939 | 2307 | 1712 | 954 | 933 |
| BT-2D | gunluk | 3 | 7901 | 5710 | 5602 | 4510 | 2939 | 1677 | 1290 | 778 | 763 |
| BT-2D | gunluk | 5 | 7901 | 5710 | 5602 | 4510 | 2939 | 1277 | 986 | 618 | 610 |
| BT-2D | haftalik | 1 | 1879 | 1146 | 1130 | 803 | 451 | 339 | 239 | 124 | 122 |
| BT-2D | haftalik | 3 | 1879 | 1146 | 1130 | 803 | 451 | 255 | 190 | 108 | 106 |
| BT-2D | haftalik | 5 | 1879 | 1146 | 1130 | 803 | 451 | 208 | 155 | 94 | 93 |
| BT-2 | gunluk | 1 | 7901 | 5710 | 5602 | 4510 | 2939 | 2307 | - | 1318 | 1269 |
| BT-2 | gunluk | 3 | 7901 | 5710 | 5602 | 4510 | 2939 | 1677 | - | 1011 | 978 |
| BT-2 | gunluk | 5 | 7901 | 5710 | 5602 | 4510 | 2939 | 1277 | - | 795 | 775 |
| BT-2 | haftalik | 1 | 1879 | 1146 | 1130 | 803 | 451 | 339 | - | 192 | 187 |
| BT-2 | haftalik | 3 | 1879 | 1146 | 1130 | 803 | 451 | 255 | - | 153 | 150 |
| BT-2 | haftalik | 5 | 1879 | 1146 | 1130 | 803 | 451 | 208 | - | 134 | 132 |

Olay sayısı (çakışmasız; eşsizler dahil): BT-2D|V1|gunluk|N=1|D1 318; BT-2D|V1|gunluk|N=1|D2 615; BT-2D|V1|gunluk|N=3|D1 255; BT-2D|V1|gunluk|N=3|D2 508; BT-2D|V1|gunluk|N=5|D1 202; BT-2D|V1|gunluk|N=5|D2 408; BT-2D|V1|haftalik|N=1|D1 45; BT-2D|V1|haftalik|N=1|D2 77; BT-2D|V1|haftalik|N=3|D1 39; BT-2D|V1|haftalik|N=3|D2 67; BT-2D|V1|haftalik|N=5|D1 33; BT-2D|V1|haftalik|N=5|D2 60; BT-2D|V2|gunluk|N=3|D1 116; BT-2D|V2|gunluk|N=3|D2 164; BT-2D|V2|haftalik|N=3|D1 16; BT-2D|V2|haftalik|N=3|D2 31; BT-2|V1|gunluk|N=1|D1 449; BT-2|V1|gunluk|N=1|D2 820; BT-2|V1|gunluk|N=3|D1 346; BT-2|V1|gunluk|N=3|D2 632; BT-2|V1|gunluk|N=5|D1 272; BT-2|V1|gunluk|N=5|D2 503; BT-2|V1|haftalik|N=1|D1 72; BT-2|V1|haftalik|N=1|D2 115; BT-2|V1|haftalik|N=3|D1 58; BT-2|V1|haftalik|N=3|D2 92; BT-2|V1|haftalik|N=5|D1 48; BT-2|V1|haftalik|N=5|D2 84; BT-2|V2|gunluk|N=3|D1 156; BT-2|V2|gunluk|N=3|D2 247; BT-2|V2|haftalik|N=3|D1 31; BT-2|V2|haftalik|N=3|D2 73

V2 (N = 3): BT-2D|gunluk önce 295 / V1 ile kesişen atıldıktan sonra 280; BT-2|gunluk önce 430 / V1 ile kesişen atıldıktan sonra 403; BT-2D|haftalik önce 48 / V1 ile kesişen atıldıktan sonra 47; BT-2|haftalik önce 106 / V1 ile kesişen atıldıktan sonra 104

Kontrol barları (kapılı, orta üstü koşusunun tam N'inci barı; BT-2D: DOk <= 0,50): BT-2D|gunluk|N=1 bar 10793, eş hücre 252 (ortanca 25; < 10: 32), genel KP %46,7 / ZP %49,5; BT-2D|gunluk|N=3 bar 5992, eş hücre 248 (ortanca 14; < 10: 83), genel KP %47,3 / ZP %48,5; BT-2D|gunluk|N=5 bar 4509, eş hücre 243 (ortanca 10; < 10: 112), genel KP %46,6 / ZP %49,8; BT-2D|haftalik|N=1 bar 837, eş hücre 120 (ortanca 4; < 10: 99), genel KP %46,6 / ZP %50,2; BT-2D|haftalik|N=3 bar 412, eş hücre 93 (ortanca 2; < 10: 82), genel KP %46,4 / ZP %50,0; BT-2D|haftalik|N=5 bar 302, eş hücre 87 (ortanca 2; < 10: 84), genel KP %43,0 / ZP %51,7; BT-2|gunluk|N=1 bar 22069, eş hücre 252 (ortanca 50; < 10: 3), genel KP %46,7 / ZP %49,1; BT-2|gunluk|N=3 bar 12015, eş hücre 251 (ortanca 27; < 10: 28), genel KP %46,8 / ZP %49,1; BT-2|gunluk|N=5 bar 8911, eş hücre 249 (ortanca 20; < 10: 53), genel KP %46,0 / ZP %50,0; BT-2|haftalik|N=1 bar 2480, eş hücre 129 (ortanca 10; < 10: 58), genel KP %42,9 / ZP %52,7; BT-2|haftalik|N=3 bar 1173, eş hücre 117 (ortanca 5; < 10: 81), genel KP %44,7 / ZP %52,2; BT-2|haftalik|N=5 bar 816, eş hücre 114 (ortanca 4; < 10: 92), genel KP %45,2 / ZP %51,5

Kapılı kontrol barlarında DOk <= 0,50 payı: gunluk|N=1 %48,9; haftalik|N=1 %33,8; gunluk|N=3 %49,9; haftalik|N=3 %35,1; gunluk|N=5 %50,6; haftalik|N=5 %37,0

## 5. Denetim (a) ve (b)

(a) Eski V1 olaylarında (2169 satır) dedektörün kapı bayrağı sat_kapi.pkl KAPI sütunuyla: eşleşen 2169, KAPI eşit 2169, dd2 / zirve yaşı / r1y eşit 2169 / 2169 / 2169; birebir: True; kapılı {'gunluk': 1264, 'haftalik': 187}.
(b) gunluk: BT-2 N = 1 + kapı (kapı ham listede, çakışmadan önce) 1269; Ç294 (önce çakışma, sonra kapı) 1264 (yeniden hesap 1264); ortak 1263; yalnız yeni 6; yalnız eski 1.
(b) haftalik: BT-2 N = 1 + kapı (kapı ham listede, çakışmadan önce) 187; Ç294 (önce çakışma, sonra kapı) 187 (yeniden hesap 187); ortak 187; yalnız yeni 0; yalnız eski 0.

## 6. Bilgi satırları (karar değil)

### 6a. DO > 0,50 olaylar (BT-2 listesi; DOk şartsız kontrolle; eşi olan V1)

| N | zaman dilimi | dönem | DO | n | KP | KPk | Fark_K | ZP | ZPk | Fark_Z |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gunluk | 2016-2019 | DO > 0,50 | 134 | %54,5 | %51,7 | +2,8 | %41,8 | %44,6 | -2,8 |
| 1 | gunluk | 2016-2019 | DO <= 0,50 | 296 | %45,3 | %45,7 | -0,5 | %51,0 | %49,3 | +1,7 |
| 1 | gunluk | 2020-2022 | DO > 0,50 | 193 | %49,2 | %47,2 | +2,1 | %44,6 | %49,2 | -4,6 |
| 1 | gunluk | 2020-2022 | DO <= 0,50 | 604 | %49,7 | %47,5 | +2,2 | %46,9 | %48,8 | -1,9 |
| 1 | haftalik | 2016-2019 | DO > 0,50 | 11 | %54,5 | %42,2 | +12,4 | %45,5 | %56,5 | -11,1 |
| 1 | haftalik | 2016-2019 | DO <= 0,50 | 23 | %56,5 | %44,1 | +12,4 | %43,5 | %51,5 | -8,0 |
| 1 | haftalik | 2020-2022 | DO > 0,50 | 11 | %45,5 | %45,0 | +0,4 | %54,5 | %44,6 | +10,0 |
| 1 | haftalik | 2020-2022 | DO <= 0,50 | 27 | %40,7 | %43,9 | -3,2 | %48,1 | %51,6 | -3,5 |
| 3 | gunluk | 2016-2019 | DO > 0,50 | 87 | %57,5 | %55,9 | +1,6 | %39,1 | %41,9 | -2,8 |
| 3 | gunluk | 2016-2019 | DO <= 0,50 | 228 | %49,1 | %50,0 | -0,8 | %48,2 | %45,6 | +2,6 |
| 3 | gunluk | 2020-2022 | DO > 0,50 | 112 | %50,0 | %48,1 | +1,9 | %44,6 | %48,0 | -3,4 |
| 3 | gunluk | 2020-2022 | DO <= 0,50 | 491 | %51,7 | %49,8 | +1,9 | %44,2 | %46,1 | -1,9 |
| 3 | haftalik | 2016-2019 | DO > 0,50 | 4 | %50,0 | %35,6 | +14,4 | %50,0 | %58,5 | -8,5 |
| 3 | haftalik | 2016-2019 | DO <= 0,50 | 5 | %20,0 | %43,8 | -23,8 | %80,0 | %51,5 | +28,5 |
| 3 | haftalik | 2020-2022 | DO > 0,50 | 4 | %25,0 | %52,7 | -27,7 | %50,0 | %43,6 | +6,4 |
| 3 | haftalik | 2020-2022 | DO <= 0,50 | 18 | %33,3 | %50,8 | -17,5 | %61,1 | %46,0 | +15,1 |
| 5 | gunluk | 2016-2019 | DO > 0,50 | 61 | %55,7 | %51,8 | +3,9 | %39,3 | %45,5 | -6,2 |
| 5 | gunluk | 2016-2019 | DO <= 0,50 | 167 | %55,1 | %49,7 | +5,4 | %41,9 | %46,8 | -4,8 |
| 5 | gunluk | 2020-2022 | DO > 0,50 | 85 | %51,8 | %49,4 | +2,4 | %45,9 | %47,0 | -1,1 |
| 5 | gunluk | 2020-2022 | DO <= 0,50 | 385 | %49,4 | %49,1 | +0,3 | %43,9 | %47,0 | -3,1 |
| 5 | haftalik | 2016-2019 | DO > 0,50 | 1 | %0,0 | %20,0 | -20,0 | %100,0 | %80,0 | +20,0 |
| 5 | haftalik | 2016-2019 | DO <= 0,50 | 3 | %33,3 | %33,3 | +0,0 | %66,7 | %66,7 | -0,0 |
| 5 | haftalik | 2020-2022 | DO > 0,50 | 2 | %0,0 | %56,3 | -56,3 | %100,0 | %39,8 | +60,2 |
| 5 | haftalik | 2020-2022 | DO <= 0,50 | 10 | %60,0 | %39,2 | +20,8 | %40,0 | %57,4 | -17,4 |

### 6b. ±%10 ve R15

| tanım | N | grup | zaman dilimi | dönem | KP10 | KP10k | ZP10 | ZP10k | R15 ort. | R15 ortanca | eş R15 ort. | R15 eşli fark ort. / ortanca |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BT-2D | 1 | V1 | gunluk | 2016-2019 | %40,3 | %43,0 | %40,3 | %36,2 | -0,4 | -1,7 | +0,9 | -1,4 / -1,0 |
| BT-2D | 1 | V1 | gunluk | 2020-2022 | %52,7 | %48,9 | %39,9 | %42,4 | +8,1 | +3,5 | +3,8 | +4,3 / +1,4 |
| BT-2D | 1 | V1 | haftalik | 2020-2022 | %55,0 | %59,4 | %45,0 | %39,2 | +8,0 | -0,1 | +30,1 | -22,1 / -14,8 |
| BT-2D | 3 | V1 | gunluk | 2016-2019 | %40,2 | %43,7 | %38,1 | %32,8 | +0,6 | +0,0 | +1,9 | -1,3 / -1,7 |
| BT-2D | 3 | V1 | gunluk | 2020-2022 | %57,1 | %51,8 | %35,7 | %40,2 | +4,1 | +2,3 | +2,6 | +1,5 / -0,4 |
| BT-2D | 3 | V1 | haftalik | 2020-2022 | %33,3 | %56,2 | %66,7 | %43,8 | +23,5 | -3,7 | +62,2 | -38,7 / -34,2 |
| BT-2D | 3 | V2 | gunluk | 2016-2019 | %50,0 | %47,5 | %35,0 | %31,9 | +1,4 | +1,1 | +3,3 | -2,0 / -1,9 |
| BT-2D | 3 | V2 | gunluk | 2020-2022 | %44,1 | %45,3 | %46,7 | %46,2 | +1,6 | -2,3 | +0,4 | +1,2 / -0,1 |
| BT-2D | 3 | V2 | haftalik | 2020-2022 | %66,7 | %71,5 | %33,3 | %28,5 | +53,3 | +54,7 | +48,6 | +4,7 / -4,1 |
| BT-2D | 5 | V1 | gunluk | 2016-2019 | %47,5 | %46,5 | %37,5 | %27,9 | +0,7 | +1,3 | +3,9 | -3,2 / -3,1 |
| BT-2D | 5 | V1 | gunluk | 2020-2022 | %58,1 | %50,7 | %34,6 | %41,2 | +2,6 | +0,9 | +2,2 | +0,4 / -0,3 |
| BT-2D | 5 | V1 | haftalik | 2020-2022 | %50,0 | %59,5 | %50,0 | %40,5 | +21,0 | +17,0 | +63,0 | -42,0 / -51,7 |
| BT-2 | 1 | V1 | gunluk | 2016-2019 | %43,5 | %43,7 | %36,7 | %35,2 | +1,5 | -0,6 | +1,3 | +0,2 / -0,6 |
| BT-2 | 1 | V1 | gunluk | 2020-2022 | %52,2 | %47,8 | %40,8 | %43,7 | +7,1 | +2,5 | +3,3 | +3,8 / +0,6 |
| BT-2 | 1 | V1 | haftalik | 2016-2019 | %55,9 | %48,4 | %44,1 | %49,6 | -3,0 | -8,0 | -1,1 | -1,9 / -11,3 |
| BT-2 | 1 | V1 | haftalik | 2020-2022 | %44,7 | %51,6 | %55,3 | %47,8 | +24,8 | -6,5 | +34,0 | -9,2 / -26,8 |
| BT-2 | 3 | V1 | gunluk | 2016-2019 | %45,7 | %44,0 | %32,4 | %33,1 | +1,8 | +0,4 | +2,0 | -0,2 / -1,4 |
| BT-2 | 3 | V1 | gunluk | 2020-2022 | %55,7 | %51,0 | %37,5 | %41,2 | +3,4 | +1,8 | +2,6 | +0,8 / -1,1 |
| BT-2 | 3 | V1 | haftalik | 2016-2019 | %55,6 | %47,7 | %44,4 | %52,3 | +5,0 | -3,3 | -11,0 | +16,0 / +10,3 |
| BT-2 | 3 | V1 | haftalik | 2020-2022 | %36,4 | %53,3 | %59,1 | %46,7 | +22,2 | -1,5 | +49,0 | -26,8 / -33,0 |
| BT-2 | 3 | V2 | gunluk | 2016-2019 | %43,1 | %45,9 | %44,4 | %34,6 | -1,9 | -1,7 | +1,8 | -3,7 / -2,7 |
| BT-2 | 3 | V2 | gunluk | 2020-2022 | %41,6 | %45,2 | %49,2 | %46,9 | -0,6 | -3,1 | +0,4 | -1,0 / -1,5 |
| BT-2 | 3 | V2 | haftalik | 2016-2019 | %40,0 | %38,9 | %60,0 | %61,1 | -12,0 | -2,7 | -9,5 | -2,5 / +6,7 |
| BT-2 | 3 | V2 | haftalik | 2020-2022 | %59,6 | %54,2 | %40,4 | %45,5 | +10,1 | -3,5 | +15,2 | -5,0 / -12,9 |
| BT-2 | 5 | V1 | gunluk | 2016-2019 | %49,6 | %45,4 | %34,6 | %30,4 | +1,8 | +1,0 | +2,6 | -0,9 / -2,2 |
| BT-2 | 5 | V1 | gunluk | 2020-2022 | %55,7 | %49,8 | %36,4 | %42,3 | +2,4 | +0,8 | +2,0 | +0,4 / -0,2 |
| BT-2 | 5 | V1 | haftalik | 2016-2019 | %25,0 | %47,5 | %75,0 | %52,5 | -28,4 | -29,8 | -18,7 | -9,7 / -13,6 |
| BT-2 | 5 | V1 | haftalik | 2020-2022 | %50,0 | %54,6 | %50,0 | %45,4 | +12,9 | +0,3 | +34,5 | -21,7 / -37,1 |

### 6c. Geç giriş maliyeti (eşi olan V1; E = t+1 açılışı; t1 = ilk orta üstü kapanış)

| tanım | zaman dilimi | N | n | E / Close[t1] − 1 ortanca | E / Close[t] − 1 ortanca | t − t1 ortanca (bar) |
|---|---|---|---|---|---|---|
| BT-2D | gunluk | 1 | 890 | +0,0 | +0,0 | 0 |
| BT-2D | haftalik | 1 | 20 | +0,0 | +0,0 | 0 |
| BT-2D | gunluk | 3 | 681 | +2,8 | +0,0 | 2 |
| BT-2D | haftalik | 3 | 12 | +7,9 | +0,1 | 2 |
| BT-2D | gunluk | 5 | 490 | +6,9 | +0,2 | 4 |
| BT-2D | haftalik | 5 | 6 | +15,8 | +0,6 | 4 |
| BT-2 | gunluk | 1 | 1227 | +0,0 | +0,0 | 0 |
| BT-2 | haftalik | 1 | 72 | +0,3 | +0,3 | 0 |
| BT-2 | gunluk | 3 | 918 | +2,8 | +0,0 | 2 |
| BT-2 | haftalik | 3 | 31 | +8,1 | +0,6 | 2 |
| BT-2 | gunluk | 5 | 698 | +6,2 | +0,1 | 4 |
| BT-2 | haftalik | 5 | 16 | +9,0 | +0,4 | 4 |

### 6d. Daralma sırası (soba sonu genişliğinin önceki 120 günlük / 52 haftalık bardaki sırası; eşi olan V1; iki dönem birlikte)

| tanım | N | zaman dilimi | daralma | n | KP | KPk | Fark_K |
|---|---|---|---|---|---|---|---|
| BT-2D | 1 | gunluk | net (<= 0,25) | 362 | %49,4 | %45,8 | +3,7 |
| BT-2D | 1 | gunluk | değil (> 0,25) | 528 | %47,3 | %48,8 | -1,5 |
| BT-2D | 1 | gunluk | hesaplanamadı | 0 | - | - | - |
| BT-2D | 1 | haftalik | net (<= 0,25) | 13 | %53,8 | %48,6 | +5,3 |
| BT-2D | 1 | haftalik | değil (> 0,25) | 7 | %14,3 | %40,4 | -26,1 |
| BT-2D | 1 | haftalik | hesaplanamadı | 0 | - | - | - |
| BT-2D | 3 | gunluk | net (<= 0,25) | 259 | %44,8 | %48,1 | -3,3 |
| BT-2D | 3 | gunluk | değil (> 0,25) | 422 | %55,7 | %51,8 | +3,9 |
| BT-2D | 3 | gunluk | hesaplanamadı | 0 | - | - | - |
| BT-2D | 3 | haftalik | net (<= 0,25) | 5 | %20,0 | %55,2 | -35,2 |
| BT-2D | 3 | haftalik | değil (> 0,25) | 7 | %42,9 | %55,4 | -12,5 |
| BT-2D | 3 | haftalik | hesaplanamadı | 0 | - | - | - |
| BT-2D | 5 | gunluk | net (<= 0,25) | 175 | %47,4 | %47,0 | +0,4 |
| BT-2D | 5 | gunluk | değil (> 0,25) | 315 | %54,3 | %50,8 | +3,5 |
| BT-2D | 5 | gunluk | hesaplanamadı | 0 | - | - | - |
| BT-2D | 5 | haftalik | net (<= 0,25) | 1 | %100,0 | %38,7 | +61,3 |
| BT-2D | 5 | haftalik | değil (> 0,25) | 5 | %60,0 | %38,1 | +21,9 |
| BT-2D | 5 | haftalik | hesaplanamadı | 0 | - | - | - |
| BT-2 | 1 | gunluk | net (<= 0,25) | 449 | %47,2 | %45,7 | +1,5 |
| BT-2 | 1 | gunluk | değil (> 0,25) | 778 | %50,1 | %48,5 | +1,6 |
| BT-2 | 1 | gunluk | hesaplanamadı | 0 | - | - | - |
| BT-2 | 1 | haftalik | net (<= 0,25) | 37 | %48,6 | %45,5 | +3,2 |
| BT-2 | 1 | haftalik | değil (> 0,25) | 35 | %48,6 | %42,2 | +6,4 |
| BT-2 | 1 | haftalik | hesaplanamadı | 0 | - | - | - |
| BT-2 | 3 | gunluk | net (<= 0,25) | 316 | %44,9 | %47,6 | -2,7 |
| BT-2 | 3 | gunluk | değil (> 0,25) | 602 | %54,8 | %51,6 | +3,2 |
| BT-2 | 3 | gunluk | hesaplanamadı | 0 | - | - | - |
| BT-2 | 3 | haftalik | net (<= 0,25) | 13 | %23,1 | %47,3 | -24,3 |
| BT-2 | 3 | haftalik | değil (> 0,25) | 18 | %38,9 | %48,4 | -9,5 |
| BT-2 | 3 | haftalik | hesaplanamadı | 0 | - | - | - |
| BT-2 | 5 | gunluk | net (<= 0,25) | 232 | %45,7 | %47,2 | -1,6 |
| BT-2 | 5 | gunluk | değil (> 0,25) | 466 | %54,5 | %50,6 | +3,9 |
| BT-2 | 5 | gunluk | hesaplanamadı | 0 | - | - | - |
| BT-2 | 5 | haftalik | net (<= 0,25) | 7 | %57,1 | %43,3 | +13,8 |
| BT-2 | 5 | haftalik | değil (> 0,25) | 9 | %33,3 | %35,6 | -2,3 |
| BT-2 | 5 | haftalik | hesaplanamadı | 0 | - | - | - |

Düşüş kovası dağılımı (t'de; 0: dd <= −0,70; 1: (−0,70, −0,50]; 2: (−0,50, −0,30]; 3: > −0,30): BT-2D|V1|gunluk|N=1 {'0': 257, '1': 400, '2': 260, '3': 16}; BT-2D|V1|gunluk|N=3 {'0': 171, '1': 309, '2': 263, '3': 20}; BT-2D|V1|gunluk|N=5 {'0': 126, '1': 223, '2': 233, '3': 28}; BT-2D|V1|haftalik|N=1 {'0': 43, '1': 35, '2': 31, '3': 13}; BT-2D|V1|haftalik|N=3 {'0': 34, '1': 23, '2': 32, '3': 17}; BT-2D|V1|haftalik|N=5 {'0': 25, '1': 24, '2': 26, '3': 18}; BT-2D|V2|gunluk|N=3 {'0': 95, '1': 131, '2': 50, '3': 4}; BT-2D|V2|haftalik|N=3 {'0': 17, '1': 19, '2': 10, '3': 1}; BT-2|V1|gunluk|N=1 {'0': 332, '1': 527, '2': 369, '3': 41}; BT-2|V1|gunluk|N=3 {'0': 208, '1': 385, '2': 345, '3': 40}; BT-2|V1|gunluk|N=5 {'0': 151, '1': 284, '2': 296, '3': 44}; BT-2|V1|haftalik|N=1 {'0': 58, '1': 50, '2': 55, '3': 24}; BT-2|V1|haftalik|N=3 {'0': 42, '1': 33, '2': 46, '3': 29}; BT-2|V1|haftalik|N=5 {'0': 30, '1': 32, '2': 36, '3': 34}; BT-2|V2|gunluk|N=3 {'0': 145, '1': 180, '2': 73, '3': 5}; BT-2|V2|haftalik|N=3 {'0': 39, '1': 49, '2': 13, '3': 3}

## 7. KONTROL LİSTESİ

Ön kayıttaki tablo (BT2_ON_KAYIT.md) aynen geçerli; kapı kos başında IZ_KARNE.ik_kontrol_kapisi ile açıldı (14 madde; ön kayıt sha 2685f226923e).

Öz denetim (bt2_oz.json): 5 rastgele BT-2D olayının S-N barı, t1, kapı, DO ve sınıfı ayrı kodla: hepsi eşit; geleceğe bakma (10 olay kesik seride aynı olay + DO + daralma sırası; 10 kontrol kesik seride dd / orta / likidite / kapı / DOk): hepsi eşit.

## 8. HATA

(koşu sonrası notlar; alt ajan)

Ek denetimler (koşudan sonra; ayrı kısa kodla):
- K11: üç hücre (BT-2D N = 3 günlük 2016-19; BT-2 N = 1 günlük 2020-22; BT-2D N = 5 günlük 2020-22) bt2_satir.pkl + bt2_kontrol.pkl'den bağımsız kodla yeniden üretildi; n, KP, KPk, Fark_K, Fark_Z birebir; GA ayrı tohumla ±0,3 puan içinde.
- Kontrol barlarının hiçbiri (47.464) bt2_olay.pkl ya da bt_olay.pkl olaylarının [s, t] aralığında değil (0).
- Geniş GA'nın nedeni (hata değil): BT-2D N = 3 günlük 2020-22'de 487 olayın 137'si (%28) 2020-05 ayında; o ayın eşli farkı +17,6 puan, öteki aylar karışık. Ay kümeli bootstrap bu tek ayı çekip çekmemeye göre sallanıyor (GA −9,3 / +9,7; güç 0,16). N = 1'de aynı ayın farkı +1,2 puan.

Kendi hatalarım (koşudan önce bulundu ve düzeltildi; sonuca etkisi yok):
- H1 (test kurgusu): ilk büyük düşüş testi 'kapıdan geçmeyen olay' örneği içermiyordu (rastgele seride zirve hep eski); ani çöküş serisi eklendi.
- H2 (test kurgusu): DOk testi u = 100'de bant henüz tanımsızdı (nan = nan karşılaştırması); başlangıç 110'a alındı.
- H3 (süreç): ön kayıt commit'i bende izin denetiminde reddedildi; commit'leri ana model attı (0bb29ab, 43c1d98, 21ffe99).

Ön kayıt kurgusundaki sorunlar (karar değiştirilmedi):
- K1 (haftalık): BT-2D'de kontroller DOk <= 0,50 şartıyla seyreldi (haftalık eş hücre ortancası 2-4). Haftalık 2016-19 hücrelerinin hepsi eşsiz (n = 0), 2020-22'de n 6-20. Bu yüzden haftalık kararlar baştan ÖLÇÜLEMEDİ'ydi; ay x kova eşlemesi haftalık + DOk için fazla dar.
- K1 (geometri): olay DO penceresi değişken (e+1..t / s−60..s−1), kontrol DOk penceresi sabit (u−24..u / u−84..u−25). Kontrol penceresinde gerçek bir düşüş bacağı olmayabilir. Ön kayıttaki bilinçli yaklaşım; eşleme tam aynı geometride değil.
- K8 (güç): günlük hücrelerde n 120-487 olmasına karşın güç 0,16-0,37. Ana N = 3 hücresinde güç >= 0,80'e ulaşmak bu kümelenmeyle n >= 100 eşiğinin çok üstünde olay gerektirir. 'TUTMADI' etiketi bu kurguyla pratikte erişilemez.
- K8 (çoklu deneme): aynı kalıbın dördüncü ölçümü (Ç293, Ç294, BT-2, BT-2D; BT-2D tanımı sonuç görülmeden değişti).
- Denetim (b): N = 1 + kapı günlük 1.269, Ç294'te 1.264 (ortak 1.263; yalnız yeni 6; yalnız eski 1). Neden U1'deki sıra farkı: kapı çakışma ayıklamasından önce uygulandığı için, kapıdan geçmeyen bir olayın ayıkladığı kapılı olaylar artık kalıyor; tek 'yalnız eski' olayın, öncesinde artık kalan yeni bir kapılı olayla kesişip düştüğü varsayılıyor (tek tek doğrulanmadı). Haftalık 187 = 187.

