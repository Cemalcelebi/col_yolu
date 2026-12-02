# BT SONRASI — DEDEKTÖRÜN BULDUĞU BÖLGELERİN 15 MUMLUK SONRASI (2 Aralık 2026)

OKUMA SINIRI: Cemal'in görsel onayı (BT_ONAY) gelmedi. Bu sonuç CEMAL'İN KALIBI için hüküm DEĞİLDİR; yalnız DEDEKTÖRÜN BULDUĞU BÖLGELER için okunur.

Ön kayıt: BT_SONRASI_ON_KAYIT.md (sha aa0792a0227a; kontrol kapısı açık). Kod sha f20e2eef602a; dedektör sha 8aed166c912a (ayar ac2d5d6be82f); olay dosyası sha 91fb05338d58; satır 3b252bc4dd53; kontrol 27a06fcefffb; git 7572d49ea5c8; koşu 2026-12-02 07:24:01.
V1 dedektörden yeniden üretildi, bt_olay.pkl ile birebir: True. Hisse hatası: günlük mum 0, haftalık mum 0.

## 1. Olay ve kontrol sayıları

| zaman dilimi | V1 | V2 (önce) | V2 (V1 ile kesişen atıldı) | kontrol barı | kontrol hissesi | eş hücre (ay x kova) | hücre başına ortanca kontrol | olay başına eş hücre n ortancası V1 / V2 |
|---|---|---|---|---|---|---|---|---|
| günlük mum | 1844 | 820 | 724 | 250541 | 3854 | 336 (< 10: 0) | 286 | 344 / 279 |
| haftalık mum | 325 | 232 | 218 | 39011 | 3167 | 260 (< 10: 17) | 58 | 57 / 55 |

Düşüş kovası dağılımı (0: dd <= −0,70; 1: (−0,70, −0,50]; 2: (−0,50, −0,30]; 3: > −0,30): V1|gunluk {'0': 429, '1': 774, '2': 582, '3': 59}; V1|haftalik {'0': 76, '1': 89, '2': 103, '3': 57}; V2|gunluk {'0': 252, '1': 371, '2': 93, '3': 8}; V2|haftalik {'0': 79, '1': 100, '2': 30, '3': 9}; kontrol günlük mum {'0': 8253, '1': 15587, '2': 40300, '3': 186401}; haftalık mum {'0': 1692, '1': 2639, '2': 6587, '3': 28093}

## 2. Hücre tablosu (±%5, 15 mum; eşli kontrol = aynı ay x düşüş kovası)

| grup | zaman dilimi | dönem | n | eşsiz | KP | KPk | Fark_K [%95 GA] | ZP | ZPk | Fark_Z [%95 GA] | güç | TUTAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | günlük mum | 2016-2019 | 568 | 0 | %47,7 | %47,3 | %0,4 [%-3,9; %4,0] | %49,3 | %46,1 | %3,2 [%-0,9; %7,9] | %68,4 | HAYIR |
| V1 | günlük mum | 2020-2022 | 1276 | 0 | %48,0 | %47,0 | %1,0 [%-2,6; %4,2] | %47,6 | %48,7 | %-1,0 [%-4,1; %2,6] | %82,0 | HAYIR |
| V1 | haftalık mum | 2016-2019 | 119 | 3 | %52,1 | %49,1 | %3,0 [%-3,8; %10,5] | %47,1 | %48,8 | %-1,8 [%-9,3; %5,3] | %28,9 | HAYIR |
| V1 | haftalık mum | 2020-2022 | 203 | 0 | %41,9 | %45,1 | %-3,2 [%-8,4; %3,2] | %52,2 | %50,8 | %1,4 [%-5,2; %7,3] | %39,0 | HAYIR |
| V2 | günlük mum | 2016-2019 | 224 | 0 | %44,2 | %46,4 | %-2,2 [%-7,5; %3,4] | %51,3 | %47,7 | %3,6 [%-2,4; %9,4] | %42,0 | HAYIR |
| V2 | günlük mum | 2020-2022 | 500 | 0 | %41,8 | %45,8 | %-4,0 [%-8,3; %0,9] | %52,2 | %49,5 | %2,7 [%-2,0; %7,4] | %55,7 | HAYIR |
| V2 | haftalık mum | 2016-2019 | 53 | 5 | %45,3 | %49,4 | %-4,1 [%-21,1; %13,3] | %52,8 | %48,8 | %4,0 [%-13,4; %21,8] | %8,4 | HAYIR |
| V2 | haftalık mum | 2020-2022 | 160 | 0 | %41,9 | %45,4 | %-3,5 [%-11,9; %2,9] | %50,0 | %49,0 | %1,0 [%-5,6; %10,8] | %26,4 | HAYIR |

## 3. Karar (ön kayıttaki kural; V1)

- **günlük mum**: TUTMADI (dedektör bölgeleri)
- **haftalık mum**: ÖLÇÜLEMEDİ

## 4. Plasebo (her olay yerine kendi eş hücresinden rastgele kontrol barı; 200 sahte set)

| grup | zaman dilimi | dönem | gerçek Fark_K | plasebo ortalaması | plasebo sd | plasebo %5 / %95 | gerçeğin sırası |
|---|---|---|---|---|---|---|---|
| V1 | günlük mum | 2016-2019 | %0,4 | %0,0 | %2,0 | %-3,3 / %3,2 | %57,0 |
| V1 | günlük mum | 2020-2022 | %1,0 | %-0,0 | %1,4 | %-2,1 / %2,3 | %75,0 |
| V1 | haftalık mum | 2016-2019 | %3,0 | %-0,6 | %4,5 | %-7,1 / %6,4 | %82,0 |
| V1 | haftalık mum | 2020-2022 | %-3,2 | %-0,3 | %3,5 | %-5,7 / %5,6 | %21,8 |
| V2 | günlük mum | 2016-2019 | %-2,2 | %-0,1 | %3,1 | %-4,9 / %5,8 | %23,0 |
| V2 | günlük mum | 2020-2022 | %-4,0 | %0,1 | %2,3 | %-3,6 / %4,1 | %4,5 |
| V2 | haftalık mum | 2016-2019 | %-4,1 | %-0,2 | %6,8 | %-11,7 / %11,0 | %28,7 |
| V2 | haftalık mum | 2020-2022 | %-3,5 | %-0,4 | %3,8 | %-6,7 / %5,3 | %23,8 |

## 5. Dip şartı ayırıyor mu (V1 − V2; ay kümeli bootstrap, aynı aylar birlikte)

| zaman dilimi | dönem | n V1 / V2 | KP farkı [%95 GA] | Fark_K farkı [%95 GA] |
|---|---|---|---|---|
| günlük mum | 2016-2019 | 568 / 224 | %3,5 [%-3,0; %9,4] | %2,6 [%-3,1; %8,0] |
| günlük mum | 2020-2022 | 1276 / 500 | %6,2 [%-0,8; %11,9] | %5,0 [%-0,8; %9,9] |
| haftalık mum | 2016-2019 | 119 / 53 | %6,8 [%-8,2; %19,8] | %7,1 [%-8,6; %21,5] |
| haftalık mum | 2020-2022 | 203 / 160 | %-0,0 [%-9,0; %9,8] | %0,3 [%-6,8; %8,8] |

- günlük mum: KP farkı ayırmıyor / ölçülemedi; Fark_K farkı ayırmıyor / ölçülemedi
- haftalık mum: KP farkı ayırmıyor / ölçülemedi; Fark_K farkı ayırmıyor / ölçülemedi

## 6. Bilgi satırları (karar değil)

### 6a. ±%10 sınıfları ve R15

| grup | zaman dilimi | dönem | KP10 | KP10k | ZP10 | ZP10k | R15 ort / ortanca | eş R15 ort | R15 eşli farkı ort / ortanca |
|---|---|---|---|---|---|---|---|---|---|
| V1 | günlük mum | 2016-2019 | %43,3 | %40,4 | %37,0 | %33,8 | %1,1 / %-0,1 | %1,1 | %0,0 / %-1,1 |
| V1 | günlük mum | 2020-2022 | %51,9 | %46,8 | %41,4 | %41,9 | %5,3 / %1,0 | %2,7 | %2,6 / %-0,6 |
| V1 | haftalık mum | 2016-2019 | %53,8 | %50,0 | %45,4 | %45,6 | %1,4 / %-5,2 | %-2,2 | %3,6 / %-3,0 |
| V1 | haftalık mum | 2020-2022 | %46,8 | %46,5 | %51,7 | %50,5 | %4,4 / %-3,2 | %3,8 | %0,6 / %-3,6 |
| V2 | günlük mum | 2016-2019 | %46,9 | %43,7 | %39,7 | %36,7 | %-1,8 / %-1,3 | %0,7 | %-2,5 / %-2,8 |
| V2 | günlük mum | 2020-2022 | %39,8 | %43,0 | %50,2 | %47,6 | %-1,0 / %-4,8 | %-0,6 | %-0,4 / %-2,3 |
| V2 | haftalık mum | 2016-2019 | %43,4 | %50,7 | %56,6 | %47,6 | %-4,7 / %-6,8 | %-0,6 | %-4,2 / %-7,6 |
| V2 | haftalık mum | 2020-2022 | %44,4 | %47,7 | %53,8 | %50,7 | %2,2 / %-11,1 | %2,9 | %-0,7 / %-10,4 |

Sınıf payları (±%5): V1 günlük mum 2016-2019: KAR_ONCE %47,7, ZARAR_ONCE %49,3, AYNI_MUM %2,1, HICBIRI %0,9; V1 günlük mum 2020-2022: KAR_ONCE %48,0, ZARAR_ONCE %47,6, AYNI_MUM %3,9, HICBIRI %0,4; V1 haftalık mum 2016-2019: KAR_ONCE %52,1, ZARAR_ONCE %47,1, AYNI_MUM %0,8, HICBIRI %0,0; V1 haftalık mum 2020-2022: KAR_ONCE %41,9, ZARAR_ONCE %52,2, AYNI_MUM %5,9, HICBIRI %0,0; V2 günlük mum 2016-2019: KAR_ONCE %44,2, ZARAR_ONCE %51,3, AYNI_MUM %3,6, HICBIRI %0,9; V2 günlük mum 2020-2022: KAR_ONCE %41,8, ZARAR_ONCE %52,2, AYNI_MUM %5,8, HICBIRI %0,2; V2 haftalık mum 2016-2019: KAR_ONCE %45,3, ZARAR_ONCE %52,8, AYNI_MUM %1,9, HICBIRI %0,0; V2 haftalık mum 2020-2022: KAR_ONCE %41,9, ZARAR_ONCE %50,0, AYNI_MUM %8,1, HICBIRI %0,0

### 6b. Yıl yıl KP / KPk (eşi olan olaylar)

| grup | zaman dilimi | yıl | n | KP | KPk | ZP | ZPk |
|---|---|---|---|---|---|---|---|
| V1 | günlük mum | 2016 | 131 | %48,9 | %51,9 | %48,9 | %42,6 |
| V1 | günlük mum | 2017 | 105 | %47,6 | %41,2 | %48,6 | %50,0 |
| V1 | günlük mum | 2018 | 90 | %34,4 | %41,0 | %58,9 | %51,6 |
| V1 | günlük mum | 2019 | 242 | %52,1 | %49,9 | %46,3 | %44,2 |
| V1 | günlük mum | 2020 | 584 | %49,5 | %50,9 | %45,5 | %44,7 |
| V1 | günlük mum | 2021 | 272 | %45,2 | %42,2 | %50,4 | %52,3 |
| V1 | günlük mum | 2022 | 420 | %47,9 | %44,8 | %48,8 | %51,7 |
| V1 | haftalık mum | 2017 | 12 | %66,7 | %56,6 | %33,3 | %40,4 |
| V1 | haftalık mum | 2018 | 38 | %44,7 | %45,9 | %55,3 | %51,7 |
| V1 | haftalık mum | 2019 | 69 | %53,6 | %49,6 | %44,9 | %48,7 |
| V1 | haftalık mum | 2020 | 61 | %44,3 | %45,9 | %45,9 | %48,5 |
| V1 | haftalık mum | 2021 | 107 | %38,3 | %45,1 | %57,0 | %51,0 |
| V1 | haftalık mum | 2022 | 35 | %48,6 | %43,7 | %48,6 | %54,3 |
| V2 | günlük mum | 2016 | 52 | %48,1 | %51,4 | %50,0 | %44,0 |
| V2 | günlük mum | 2017 | 39 | %43,6 | %40,7 | %48,7 | %51,3 |
| V2 | günlük mum | 2018 | 46 | %34,8 | %40,1 | %63,0 | %52,2 |
| V2 | günlük mum | 2019 | 87 | %47,1 | %49,3 | %47,1 | %45,9 |
| V2 | günlük mum | 2020 | 108 | %36,1 | %45,1 | %57,4 | %48,0 |
| V2 | günlük mum | 2021 | 149 | %45,6 | %43,8 | %45,6 | %51,2 |
| V2 | günlük mum | 2022 | 243 | %42,0 | %47,2 | %53,9 | %49,1 |
| V2 | haftalık mum | 2017 | 5 | %80,0 | %60,5 | %20,0 | %38,7 |
| V2 | haftalık mum | 2018 | 13 | %30,8 | %49,6 | %69,2 | %47,3 |
| V2 | haftalık mum | 2019 | 35 | %45,7 | %47,7 | %51,4 | %50,8 |
| V2 | haftalık mum | 2020 | 89 | %42,7 | %46,3 | %47,2 | %47,5 |
| V2 | haftalık mum | 2021 | 23 | %43,5 | %44,0 | %47,8 | %49,6 |
| V2 | haftalık mum | 2022 | 48 | %39,6 | %44,3 | %56,2 | %51,6 |

### 6c. Sağlamlık: eş hücre = ay x düşüş kovası x aynı ay içi 20 bar ortalama (High−Low)/Close üçlüsü

| grup | zaman dilimi | dönem | n | eşsiz | KP | KPk | Fark_K [%95 GA] |
|---|---|---|---|---|---|---|---|
| V1 | günlük mum | 2016-2019 | 558 | 10 | %47,7 | %47,6 | %0,0 [%-4,3; %3,8] |
| V1 | günlük mum | 2020-2022 | 1266 | 10 | %48,2 | %47,4 | %0,8 [%-2,7; %3,9] |
| V1 | haftalık mum | 2016-2019 | 118 | 4 | %52,5 | %48,5 | %4,1 [%-2,8; %11,7] |
| V1 | haftalık mum | 2020-2022 | 195 | 8 | %41,5 | %45,3 | %-3,8 [%-9,3; %2,9] |
| V2 | günlük mum | 2016-2019 | 218 | 6 | %44,0 | %46,3 | %-2,3 [%-7,5; %3,3] |
| V2 | günlük mum | 2020-2022 | 492 | 8 | %41,3 | %45,8 | %-4,6 [%-8,7; %0,1] |
| V2 | haftalık mum | 2016-2019 | 50 | 8 | %46,0 | %48,9 | %-2,9 [%-20,0; %15,0] |
| V2 | haftalık mum | 2020-2022 | 144 | 16 | %40,3 | %45,6 | %-5,3 [%-14,3; %2,0] |

### 6d. V1: soba dibi sobadan önceki 60 barın dibinin 1,3 katından yüksek mi (yalnız sayı ve KP)

| zaman dilimi | soba dibi yüksek | n | KP | KPk | Fark_K |
|---|---|---|---|---|---|
| günlük mum | hayır | 1627 | %47,9 | %47,2 | %0,7 |
| günlük mum | evet | 217 | %48,4 | %46,4 | %2,0 |
| haftalık mum | hayır | 224 | %47,8 | %47,4 | %0,4 |
| haftalık mum | evet | 98 | %40,8 | %44,8 | %-4,0 |

## 7. Öz denetim

(a) 5 rastgele olayın sınıfı ham günlük seriden ayrı kodla (tarih dilimi, bar bar döngü) yeniden hesaplandı:

| grup | zaman dilimi | sembol | t | E elle / satır | sınıf elle | sınıf satır | R15 elle / satır | yol bar | eşit |
|---|---|---|---|---|---|---|---|---|---|
| V1 | günlük mum | AGIO | 2016-05-16 | 50.2100 / 50.2100 | KAR_ONCE | KAR_ONCE | %22,7 / %22,7 | 15 | True |
| V2 | haftalık mum | BRSL | 2019-09-13 | 9.0453 / 9.0453 | ZARAR_ONCE | ZARAR_ONCE | %4,2 / %4,2 | 73 | True |
| V1 | günlük mum | ALLY | 2020-05-15 | 13.0485 / 13.0485 | KAR_ONCE | KAR_ONCE | %47,3 / %47,3 | 15 | True |
| V1 | günlük mum | CAR | 2020-08-05 | 26.7835 / 26.7835 | KAR_ONCE | KAR_ONCE | %18,1 / %18,1 | 15 | True |
| V1 | günlük mum | STAA | 2019-08-01 | 34.3700 / 34.3700 | ZARAR_ONCE | ZARAR_ONCE | %-8,9 / %-8,9 | 15 | True |

(b) Geleceğe bakma: 10 olay + 10 kontrol barında dd, orta bant, 20 bar likidite ve 20 bar aralık, seri t / u'da kesilerek yeniden hesaplandı; hepsi eşit: True (20 / 20).

(c) Kontrol barı sayıları bölüm 1'de (hücre başına ortanca ve 10'un altındaki hücre sayısı).

## 8. Sınırlar

- Yalnız ABD; evren bugün işlem gören hisseler (batanlar yok; olay ve kontrol aynı evrenden; mutlak paylar yukarı yanlı okunur).
- 2023 ve sonrası bakılmadı (açık veri <= 2022-12-31).
- Cemal'in görsel onayı yok: sonuç yalnız dedektörün bulduğu bölgeler için.
- Dedektör rastgele yürüyüşte de aynı sıklıkta olay buluyor (BT_RAPOR §3).

## 9. KONTROL LİSTESİ

Ön kayıttaki tablo (BT_SONRASI_ON_KAYIT.md) aynen geçerli; kapı kos başında IZ_KARNE.ik_kontrol_kapisi ile açıldı. Koşu sonrası:

- K1 EVET: eş = aynı zaman dilimi x takvim ayı x düşüş kovası, aynı tür bar (orta bant üstüne dönüş), aynı likidite / fiyat şartı, aynı giriş ve cetvel; plasebo ortalaması bütün hücrelerde mutlak değerce en çok %0,6 (cetvel yansız).
- K2 EVET: öz denetim (b) 20 / 20 eşit; dd / bant / likidite / aralık rolling + shift; sonuç yolu yalnız t+1'den.
- K3 EVET: bt_veri süzgeci (atılan geçersiz bar 0; kaynak zaten süzülmüş).
- K4 EVET: V1 / V2 hisse içi çakışmasız; V2'den V1 ile kesişen 96 günlük / 14 haftalık olay atıldı; kontrol barları ham olay aralıklarının dışında; R15 ortancası yazıldı.
- K5 EVET: E = t+1 açılışı (öz denetim (a) 5 / 5 eşit).
- K6 EVET: ABD, USD, tek kip.
- K7 EVET: yaşayan evren; sınır bölüm 8'de.
- K8 EVET: iki dönem ayrı; n >= 100 ve güç şartı; haftalık hücrelerde güç %29-39: ÖLÇÜLEMEDİ.
- K9 EVET: ön kayıt commit 7572d49 (07:18:41 UTC) < koşu (07:24:01); eşik değişmedi; bu rapordaki notlar yalnız gösterim.
- K10 UYGULANMAZ: metin ayrıştırma yok.
- K11 EVET: V1 dedektörden yeniden üretildi = bt_olay.pkl; 4 hücre (V1 günlük iki dönem, V1 haftalık 2020-2022, V2 günlük 2020-2022) satır + kontrol dosyasından ayrı kısa kodla yeniden üretildi, KP / KPk / Fark_K / Fark_Z eşit.
- K12 EVET: sonuç 'dedektör bölgeleri' için; Cemal'in kalıbı için hüküm yok.
- K13 EVET: kapı kos başında; yasak dosyalara dokunulmadı; BOLLINGER_TOPARLANMA.py değişti (dip_kip yolu) -> Colab'da çalışma zamanını yeniden başlat.
- K14 UYGULANMAZ: gerçek para kararı değil.

## 10. HATA
- H1 (ön kayıt kurgusu): haftalık cetvelde yol 15 haftalık mumun günlük barlarıdır (~73 bar); ±%5 hemen her olayda vurulur (HİÇBİRİ %0). Haftalık KP, 3 aylık pencerede 'önce hangi yön' sorusudur, günlükle aynı ufuk değildir.
- H2 (ön kayıt kurgusu): günlükte de KP + ZP ~%95: ±%5 / 15 bar cetveli neredeyse yazı-tura yönüdür; KPk ~%47 taban buna göre okunur.
- H3 (ön kayıt kurgusu): K1 maddesi momentum x likidite eşini ister; ön kayıt düşüş kovası x ay kullandı (likidite yalnız eşik olarak eşit). Sağlamlık satırı (aralık üçlüsü) sonucu değiştirmedi.
- H4 (ön kayıt kurgusu): karar kuralı 'en az bir dönemde tutmuyor ve o dönemde güç >= 0,80' -> günlük TUTMADI yalnız 2020-2022 hücresinin gücüne (%82) dayanıyor; 2016-2019 gücü %68 (tek başına ÖLÇÜLEMEDİ olurdu).
- H5 (uygulama yorumu): 'u >= 270. bar' sıfırdan sayılan indeks >= 270 olarak uygulandı (bir bar daha sıkı); 'önceki 250 bar' = u−250 .. u−1.
- H6 (kendi): koşu anında bt_sonrasi.py ve dedektör değişikliği henüz commit edilmemişti; json'daki git sha ön kayıt commit'idir, dedektör sha'sı json'dakiyle aynı; bt_sonrasi.py'de koşudan sonra yalnız rapor not metni (BTS_RAPOR_NOT; gösterim) değişti, bu yüzden dosya sha'sı json'daki koşu sha'sından farklıdır.
- H7 (kendi / yan etki): BOLLINGER_TOPARLANMA.py'ye dip_kip eklenince dedektör kod sha'sı değişti (BT_RAPOR'daki 8a9da08e eski); varsayılan davranış aynı (V1 birebir yeniden üretildi, testler geçti); bt_olay.pkl yeniden yazılmadı.

