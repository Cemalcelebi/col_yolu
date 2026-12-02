DURUM: KOŞULMADI (ana model kararı, 2 Aralık 2026): Ç185'te ölçülmüş; ikinci sütun koşusu yasak.

# SR_AVR — ALT ÖN KAYIT (kasa açılışı, 2 Aralık 2026)

SR_AVR v1.0 (2026-12-02): kasa açılışı, sektör rüzgârı (D9_YENIDEN c kolu) Avrupa'da; ORTAK CETVEL v1.0

- SR_ESIK_SHA: `6c0778cd50776806c9176dfc64eb2ab97a1d45e4cb4ea47e631a124a6486012e`
- SR_KOD_SHA: `b39439f193d8c5daa520544621f61372c724d20aaf0f5fcf87ccfcf464e4b20c`
- D9_KOD_SHA: `a759d916915f2fc97f8258933fc5ce7d1b2cb8f6036691e1531e5d140c6bb80c`
- D9A_KOD_SHA: `c7d10777805cd9969ffe02ad56b74d2ea49faa84a5db48dd7ad45fe3e7fbc3b0`
- V_AVR_SHA: `0b53f4aa20beca3f05f8c904919a2e104f76a18d41dce40342f6dd2bd30e98f2`
- HAM_SEKTOR_SHA: `3e3751cf443d3bef5eff3aa037a529e1e36b0b94d83ea1a353835bb55dfb4d6a`
- ANA_ONKAYIT_SHA: `65772dc69ec76ec0a48e4325c5b51e66bd16f6b45a495024a4ae7183ec9e6105`
- ZAMAN (UTC): `2026-12-02 20:24:50 UTC`

Cetvel mühür satırları (ORTAK_CETVEL; aynen):

CETVEL_SHA: `4763c4586262b7a60c55fbe43d9b21855b0a2afd9e579331984d3fba8b48491e`
CETVEL_KOD_SHA: `7bd6f6db4bbc10b83ba926ddbbfb74556909400f73f10168e8a5124ccc6e28eb`
GUC_SHA: `7921963e925e86a1913abf8ac4131932003f1b82cebf29a8d28310e08a49a3bd`

Bu dosya Avrupa getirisi OKUNMADAN yazıldı: yalnız olay / hisse / ay sayımı ve ABD'nin zaten bilinen sonucunun sağlaması. `kos` bu dosya git'e işlenmemişse, sha'lardan biri tutmazsa ya da kontrol tablosu eksikse durur. Kod yolu, sonuç sütunları karıştırılmış sahte panelle bir kez baştan sona koşuldu (sayı okunmadı; `kos --sahte`).

## 1. Ana ön kayıttaki madde (AYNEN)

```
KASA_HIPOTEZ: SR_AVR
Sektör rüzgârı Avrupa'da da var mı. Tanım D9_YENIDEN 'yalnız sektör rüzgârı' kolu AYNEN (sepet − piyasa >= eşik, sepet > 0, uzun seri çölü değil; D9_PARAM); sektör = islenmis-veri avr/evren_avr_ham.csv 'sektor' sütunu (bugünkü liste; ABD'deki sınırın aynısı). Ölçü FI_OLCUT r60 eşli fark. Hücreler: AVR 2016-22 (bilgi), AVR 2023, AVR 2024-26. KARAR: 2023 + 2024-26 birleşik fark > 0, %95 alt uç > 0 ve anlamlı ters hücre yok -> 'DOĞRULANDI (ABD + Avrupa)'; birleşik üst uç < +1,9 puan (ABD 2023-26 sonucunun alt ucu) -> 'DOĞRULANMADI'; öteki -> 'ÖLÇÜLEMEDİ'. Bilgi: 2016-22 hücresi, üç hücre birleşik, dönem farkı z.
```

## 1b. İŞ TANIMI ÇELİŞKİSİ (ölçümden önce yazıldı; ana model karar verir)

- KÖR DEĞİL: Avrupa (c) kolu 2023 ve 2024-26 hücreleri 15 Kasım 2026'da Ç185'te (D9_AVR.py, sektor_AVR.csv 'ust' = 21 ICB süpersektör sınıfı, aynı cetvel) ölçülüp görüldü: AVR 2023 n 125 -%1,7 [alt -5,9], AVR 2024-26 n 447 +%0,9 [alt -0,9] (IZ_DEFTERI Ç185 / Ç181c). Ana ön kayıt bu soruyu kasa açılışına 2023 sonrası okunmamış veri gibi koyuyor; Avrupa için 2023-26 verisi bu soruda temiz değildir.
- İKİNCİ SÜTUN: Ç185 ön kaydı (D9A_KARAR 'sabit') 'ikinci sütunla (ham sektor) ikinci koşu YOK' diye bağlanmıştı. Ana ön kayıt tam olarak ham 'sektor' sütununu istiyor; bu, sonucu görülmüş bir ölçünün ikinci sütunla yeniden koşusudur (çatallanan yol). Ana ön kayıt bu ilişkiyi yazmıyor.
- Bu sürücü ana ön kayıttaki tanımı (ham 'sektor') AYNEN uygular; 'ust' ile yeni koşu yapılmaz. Ç185'in 'ust' sonucu raporda yan satırda (yeni kuralla birleşik puan, d9_avr_sonuc.json'dan) bilgi olarak verilir.

## 2. Uygulama notları

- Tanım: D9_YENIDEN satır (c) 'RÜZGÂR VE D9 DEĞİL' (d9_satir 'c'); durum günleri D9_AVR.d9a_durum (D9_YENIDEN.d9_durum birebir + 250 bardan kısa hissede eksik bant sütunu NaN düzeltmesi; sinyal aynı); rüzgâr D9_YENIDEN.d9_ruzgar_panel; parametreler D9_PARAM {"UZUN_W": 250, "UZUN_BANT": 1.5, "UZUN_MUM": 0.04, "UZUN_KONUM": 0.5, "RUZ_GERI": 60, "RUZ_ESIK": 0.1, "RUZ_MIN_UYE": 4, "RUZ_MUTLAK": 0.0, "RUZ_BAYAT": 5} (COL_v1 ile aynı, d9_param_denetle).
- Sektör: islenmis-veri avr/evren_avr_ham.csv 'sektor' sütunu; D9_YENIDEN'in kendi okuma yolu (d9_sektor) ESIK'in derin kopyasıyla (E['sektor']['AVR'] = [türev csv, 'sektor']; türev csv yalnız 'kod' sütununu 'sembol' adlandırır). Sektörde hisse hariç en az RUZ_MIN_UYE = 4 üye şartı aynen.
- SINIR (tek düzey): ABD 'endustri' (alt sektör) kullandı; Avrupa'da tek düzey 'sektor' var. Bu sütun iki adlandırmayı karıştırır: STOXX600 satırları ICB süpersektör (ör. 'Industrial Goods and Services'), FTSE250 satırları ICB sektör / alt sektör adları (etiket sayısı {'FTSE250': 62, 'STOXX600': 20}; iki kaynağın ortak etiketi 14). Uyumlaştırma YAPILMADI (ana ön kayıt 'sektor' der). Sonuç: aynı işin şirketleri iki ayrı sepete düşebilir; rüzgâr sepetleri küçülür.
- Ölçü: ORTAK_CETVEL.oc_olc (FI_OLCUT r60 eşli fark; eş = aynı giriş günü, aynı 60 gün momentum beşliği x 20 gün likidite üçlüsü; AVR likiditesi EUR); hücre GA ay kümeli bootstrap (2000, tohum 27).
- KARAR (ana ön kayıt): 2023 + 2024-26 olayları tek havuz: olay ağırlıklı ortalama eşli fark; %95 GA = ay kümeli bootstrap (OC.oc_hucre ile aynı algoritma: 2000 tekrar, tohum 27, giriş ayı kümesi). anlamlı ters hücre = n >= 30 VE hücre ay kümeli %95 üst ucu < 0; KARAR için AVR 2023 ve AVR 2024-26 (ana ön kayıt: 2016-22 bilgi). birleşik fark > 0 VE birleşik alt uç > 0 VE anlamlı ters hücre yok -> 'DOĞRULANDI (ABD + Avrupa)'; değilse ve birleşik üst uç < +0,019 (ABD 2023-26 sonucunun alt ucu +1,9 puan) -> 'DOĞRULANMADI'; öteki durumlar -> 'ÖLÇÜLEMEDİ'; birleşik n < 30 -> 'ÖLÇÜLEMEDİ'.
- Yön şartı yazımı: CLAUDE.md (2 Ara) genel yazımıyla üç hücre (2016-22 dahil) ayrıca denetlenir ve yazılır; iki yazım farklı sonuç verirse ikisi de yazılır, karar ana ön kayıttaki yazımla verilir, fark ana modele bildirilir.
- Bilgi: 2016-22 hücresi; üç hücre birleşik; dönem farkı z: n >= 30 hücrelerden en yüksek ve en düşük ortalama fark; z = (f_a - f_b) / sqrt(se_a^2 + se_b^2), se = (üst - alt) / 3,92 (hücre bootstrap GA'sından; yeniden_puan.py ile aynı); birleşik farkın analitik ay kümeli se'si (yeniden_puan.kume_se ile aynı formül) bilgi olarak; r60 >= +%50 ve r60 <= -%30 olay payı; eş payı = her olayın eşlerinde aynı pay, olay ortalaması; ORTAK CETVEL hücre durumu (TUTAR / TUTMADI / ÖLÇÜLEMEDİ) yalnız bilgi.
- Geleceğe bakma: kos içinde D9_AVR.d9a_gelecek_denetimi 30 rastgele (c) durum gününde (tohum 314) seri t'de kesilip COL_v1 kopyasıyla aynı D9 / ruz değeri denetlenir; tutmazsa durur.
- Öz denetim (kos): 5 rastgele olayın r60'ı ham V_AVR.pkl'den ayrı kodla (tohum 2027); 2023 ve 2024-26 hücreleri satır dosyasından ayrı kodla (n, ortalama fark, analitik küme GA).
- Fon krizi: fiyatlar 2026-08-31'de kesilir (OC_ESIK kriz); r60 penceresi bu günü aşan olay ölçülmez.
- Geçen sonuç ADAY'dır, İZ değil (CLAUDE.md: ileri test + kasa kuralı).

## 3. SAYIM (getiri yok; yalnız sayı)

| Hücre | (c) durum günü (t'ye göre) | olay (cetvel sonrası, girişe göre) | hisse | ay |
|---|---|---|---|---|
| AVR 2016-22 | 24570 | 1262 | 361 | 76 |
| AVR 2023 | 3674 | 155 | 109 | 12 |
| AVR 2024-26 | 15311 | 568 | 225 | 32 |

Cetvel düşme sayımı (AVR, (c) girdi 45015): `{"girdi": 45015, "sembol_yok": 0, "sinyal_bar_gecersiz": 0, "giris_yok": 14, "giris_gec": 1, "likidite_alt20": 4607, "bolunme_gecmis": 99, "evren_once": 0, "gecmis_eksik": 103, "havuz_az": 2, "havuz_disi": 4811, "tekil": 38118}`

Sektör: V_AVR 580 hisse; etiketli 578, etiketsiz 2; 68 etiket, bunların 26'inde >= 5 hisse (508 hisse). 2016-01-01 .. 2026-08-31 arasında rüzgâr değeri (ruz) hesaplanabilen: 508 hisse, 26 sektör; en az bir rüzgâr VAR günü olan hisse 433. Kaynak: hisse {'STOXX600': 353, 'FTSE250': 227}, etiket {'FTSE250': 62, 'STOXX600': 20}.

Etiketler (V_AVR'deki hisse sayısı): Aerospace & Defence 3; Alternative Energy 1; Automobiles and Parts 11; Banking 1; Banks 26; Basic Resources 11; Beverages 1; Chemicals 18; Collective Investments 3; Construction 1; Construction & Materials 6; Construction and Materials 16; Consumer Digital Services 1; Consumer Products and Services 21; Consumer Staples 1; Electricity 1; Electronic & Electrical Equipment 3; Energy 10; Engineering and Construction 1; Equity Investments 3; Financial Services 34; Food & Drug Retailers 2; Food Producers 4; Food, Beverage and Tobacco 15; Gas, Water & Multiutilities 1; General Financial 3; General Industrials 2; Health Care 29; Health Care Equipment & Services 1; Hedge Funds 1; Home Construction 2; Household goods & home construction 1; Industrial Engineering 3; Industrial Goods and Services 70; Industrial Metals and Mining 2; Industrial Support Services 1; Industrial Transportation 2; Industrials 1; Insurance 19; Investment Banking and Brokerage Services 1; Investment Trusts 70; Leisure Goods 1; Life Insurance 1; Media 14; Nonlife Insurance 1; Oil & Gas Producers 3; Oil, Gas and Coal 1; Personal Care, Drug and Grocery Stores 5; Personal Goods 1; Personal Products 1; Pharmaceuticals & Biotechnology 2; Pharmaceuticals and Biotechnology 1; Precious Metals and Mining 1; Real Estate 17; Real Estate Investment & Services 2; Real Estate Investment Trusts 8; Retail 15; Retailers 11; Software & Computer Services 2; Software and Computer Services 3; Support Services 9; Technology 16; Telecomms 2; Telecommunications 14; Travel & Leisure 5; Travel and Leisure 17; Travel and leisure 1; Utilities 21

## 4. ABD SAĞLAMASI (aynı sürücü, ABD 'endustri'; bilinen sonuç d9_yeniden_sonuc.json 'ana.c')

| Hücre | n şimdi / kayıt | ort fark şimdi / kayıt | alt95 şimdi / kayıt | üst95 şimdi / kayıt | birebir |
|---|---|---|---|---|---|
| ABD 2016-22 | 7933 / 7933 | -0,39 / -0,39 | -1,80 / -1,80 | +0,81 / +0,81 | EVET |
| ABD 2023 | 2001 / 2001 | +2,84 / +2,84 | -0,29 / -0,29 | +5,72 / +5,72 | EVET |
| ABD 2024-26 | 5873 / 5873 | +3,58 / +3,58 | +1,90 / +1,90 | +5,45 / +5,45 | EVET |

Üç hücre birebir: **EVET**; düşme sayımı birebir: **EVET**. ABD 2023 + 2024-26 birleşik (bu sürücünün birleşik hesabı, ay kümeli bootstrap): n 7874, +3,4 [+1,9; +4,9] puan (analitik küme se ile [+1,9; +4,9]); ana ön kayıttaki eşik +1,9 = yeniden_puan.py özet yaklaşımının alt ucu (+3,4 [+1,9; +4,9]). Eşik ana ön kayıtta yazılı haliyle (+0,019) kullanılır.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler YALNIZ ORTAK_CETVEL.oc_olc (FI_OLCUT): aynı giriş günü, aynı pazar (AVR), 60 gün momentum beşliği x 20 gün likidite (EUR, Kur) üçlüsü, aynı giriş (açılış) / çıkış (60. gün); 200 plasebo portföy bilgi. Mekanik üstünlük: rüzgâr sektör momentumudur; hisse momentumu eşlenir, sektör momentumu eşlenmez (ABD ile aynı sınır; bilinen etki Moskowitz-Grinblatt 1999) |
| K2 | geleceğe bakma | EVET | rüzgâr t kapanışına kadarki kapanışlarla (d9_ruzgar_panel, t0 taze hisselerin geçmiş tarihleri); kos D9_AVR.d9a_gelecek_denetimi 30 rastgele olayda seriyi t'de kesip COL_v1 kopyasıyla (d9_ruzgar_ref / d9_uzun_ref) aynı değeri mekanik denetler. SINIR: sektör listesi bugünkü (Ekim 2026 Wikipedia), karar günündeki hali değil; evren bugün işlem görenler |
| K3 | geçerli bar | EVET | OC.oc_veri temiz bar (H>L, V>0, O/H/L/C>0); geçersiz bar sinyal günü olamaz (oc_olay_hazirla 'sinyal barı geçersiz' sayımı) |
| K4 | tekilleştirme | EVET | durum günleri cetvele verilir; oc_olay_hazirla aynı hissede 60 birleşik takvim gününde tek olay; n = bağımsız olay; medyan da yazılır |
| K5 | giriş fiyatı | EVET | giriş = t'den sonraki ilk geçerli bar AÇILIŞI (oc_olay_hazirla); öz denetimde 5 olay ham seriden ayrı kodla |
| K6 | veri birimi | EVET | V_AVR tek kip (fi_k1_veri düzeltilmiş, yerel para); r60 oranı birimden bağımsız; likidite C*V*Kur (EUR); rüzgâr getirileri yerel para (piyasa medyanı karışık para birimi: SINIR); bölünme şüphesi geçmiş penceresinde havuz dışı (cetvel); peni / sterlin 100 oranı cetvelin bölünme listesinde |
| K7 | hayatta kalma | EVET | evren bugün işlem gören STOXX600 + FTSE250 (V_AVR 581; oc_veri >= 80 temiz bar: 580); batanlar yok; getiriler yukarı yanlı; ABD tarafında k34 nakdi biten eklidir (fark yazılı) |
| K8 | örneklem ve dönem | EVET | AVR x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek hipotez (SR_AVR), alt grup yok; sayım ön kayıtta getiri okunmadan |
| K9 | ön kayıt | EVET | SR_ESIK sha + sr_avr.py sha + D9_YENIDEN / D9_AVR sha + cetvel üç sha + V_AVR / ham sektör / ana ön kayıt sha bu dosyada; kos ik_kontrol_kapisi + oc_kapi + sha karşılaştırması + git işlenmiş denetimi geçmezse durur; ABD sağlaması ölçümden önce |
| K10 | ayrıştırma | UYGULANMAZ | metin / KAP ayrıştırma yok; yalnız OHLCV + sektör csv'si (kod, sektor); sektör etiketi elle denetimi: sayım tablosunda etiket listesi |
| K11 | yeniden üretim | EVET | satır verisi /root/.kasa/ham/kasa_acilis/sr_avr_satir.pkl; kos öz denetimi: 5 rastgele olayın r60'ı ham V_AVR'den ayrı kodla, 2 hücre (2023, 2024-26) satır dosyasından ayrı kodla yeniden üretilir |
| K12 | ifade | EVET | etiket yalnız ana ön kayıt kuralıyla (DOĞRULANDI / DOĞRULANMADI / ÖLÇÜLEMEDİ); geçen sonuç da İZ değil (kasa kuralı); fiyat değişimi ile işlem kârı ayrı (komisyon yok); sayı ve yorum ayrı cümle |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_sr; yasak dosyalar (defterler, IZ_KARNE, CLAUDE.md, arastirma_cikti/kasa, D9_YENIDEN, D9_AVR, ORTAK_CETVEL) yalnız okunur (git diff); e-posta taraması ön kayıt ve raporda; yeni veri indirme yok; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; açılış ölçümü |
