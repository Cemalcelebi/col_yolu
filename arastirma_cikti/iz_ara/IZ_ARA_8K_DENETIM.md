# İZ ARAMA DEVRİ 2 / K3 — 8-K MADDELERİ: BAĞIMSIZ DENETİM (8 Aralık 2026)

Ön kayıt: `IZ_ARA_EK8_8K_MADDE_ON_KAYIT_2026-12-08.md` + `IZ_ARA_IS_TANIMI_2026-12-07.md`. Ölçüm ajanının raporu, kodu, kontrol dosyası ve satır dosyaları OKUNMADI; ortak cetvel modülü ve `iz_ara_t2.py` çağrılmadı. Tanımlar ön kayıttan yeniden yazıldı: `iz_ara_8k_denetim.py` (komutlar `hazirla`, `olay`, `elle`, `kesme`, `olc`, `karsilastir`). Ara dosyalar `IA_SCR/k8_denetim/`. Ölçümün json'ları (`iz_ara_8k_kesif.json`, `iz_ara_8k_sonuc.json`) EN SON açıldı. Sayılar puan (60 günlük getiri farkı x 100).

## 1. OLAY SAYILARI VE KİMLİK KARŞILAŞTIRMASI (tekilleştirme sonrası, evren öncesi)

| tanım | denetçi | ölçüm kimliği | ortak | yalnız denetçide | yalnız ölçümde | farkın U1'deki kısmı |
|---|---|---|---|---|---|---|
| N1 (3.02) | 9.778 | 9.779 | 9.778 | 0 | 1 | 0 |
| A3 (2.02 + TG >= %10) | 11.167 | 11.166 | 11.143 | 24 | 23 | 4 / 0 |
| A5 | 15.216 | 15.133 | 15.121 | 95 | 12 | 8 / 1 |

Farkın nedeni: N1'deki tek olay GSAT 2013-01-02 (takvimin ilk günü; denetçi T-1 olmadığı için atıyor; evren dışı, ölçüme girmiyor). A3 / A5 farkları neredeyse tamamen geçersiz barlı (H = L, hacim 0) çok az işlem gören hisselerde: denetçi T-1 kapanışını son GEÇERLİ bardan alıyor, ölçüm önceki takvim günü kapanışından (ör. ACFN 2018-11-15: denetçi TG %1,8, ölçüm > %10). A5'te ek fark HK paydasından (geçersiz bar hacmi). U1'e düşen fark 13 olay; ölçülen n'leri en çok 20 olay oynatıyor (aşağıda). İkisi de ön kayda uygun okuma; sonuç değişmiyor.

## 2. 25 OLAY ELLE (ham SEC JSON + ham fiyat; N1 9, A3 8, A5 8; U1 içinden tohumlu)

25 / 25 TUTTU: accession ham `sec_ham` dosyasında bulundu, form 8-K, maddeler ham kayıtla aynı; acceptanceDateTime (UTC) -> New York; 16:00 kuralıyla T aynı (ör. CTMX 30.06.2023 19:07 -> T 03.07.2023; LVO Cuma 16:33 -> Pazartesi; COHR 16:05 -> ertesi gün); TG ham fiyattan (AC(T) / önceki geçerli bar - 1) - U1 ortancası; U1 ortancası 3 günde (2016-07-27, 2022-05-06, 2023-11-02) ham dosyadan ayrıca hesaplandı, aynı (-0,00076; -0,01415; +0,02417); A5'te HK ham hacimden 2,33 - 5,90, ÜY doğru; giriş T'den sonraki işlem günü açılışı (düzeltilmiş), hissenin o gün işlemi var.

## 3. FARK (denetçi / ölçüm)

Eş: aynı gün, U1 (U2 kolunda U1 içinde DV20 < 5 M$), aynı OYN 5 x MOM 3 x LİK 2 kovası (kovalar U1 kesitinde), son 60 günde aynı tanımda olayı olmayan; < 15 ise LİK, sonra MOM düşer. Ay kümeli bootstrap 2.000.

| hipotez / dönem | denetçi n; FARK [%95]; medyan | ölçüm n; FARK [%95]; medyan |
|---|---|---|
| N1_U1 keşif | 1.267; -1,79 [-3,42; -0,10]; -2,78 | 1.261; -1,81 [-3,45; -0,25]; -2,82 |
| N1_U1 doğrulama | 3.219; -6,59 [-8,72; -3,95]; -10,01 | 3.238; -6,83 [-8,87; -4,35]; -10,15 |
| N1_U2 keşif | 610; -3,36 [-5,91; -0,68]; -5,12 | 604; -3,18 [-5,78; -0,52]; -4,72 |
| N1_U2 doğrulama | 1.574; -9,96 [-13,64; -5,42]; -17,27 | 1.594; -9,89 [-13,06; -6,22]; -16,67 |
| A3_U1 keşif | 2.898; +1,36 [+0,37; +2,44]; -0,07 | 2.897; +1,40 [+0,35; +2,42]; -0,04 |
| A3_U1 doğrulama | 6.451; +1,25 [+0,10; +2,41]; -2,34 | 6.451; +1,21 [+0,01; +2,42]; -2,34 |
| A5_U1 keşif | 5.267; +1,17 [+0,55; +1,86]; +0,31 | 5.263; +1,19 [+0,54; +1,86]; +0,31 |
| A5_U1 doğrulama | 8.100; +0,54 [-0,36; +1,51]; -1,74 | 8.095; +0,54 [-0,46; +1,50]; -1,77 |

FARK_B (habersiz aynı büyüklükte yükseliş günü ikizi; T +-10, yoksa +-20 gün; aynı OYN beşte biri; TG aynı dilim; +-2 günde 8-K / 8-K/A yok; en az 10 ikiz):

| | denetçi n; FARK_B [%95] | ölçüm n; FARK_B [%95] |
|---|---|---|
| A3_U1 keşif | 2.035; +4,36 [+1,73; +7,13] | 2.035; +4,64 [+1,95; +7,16] |
| A3_U1 doğrulama | 5.747; +2,91 [+1,30; +4,52] | 5.748; +2,77 [+1,12; +4,33] |
| A5_U1 keşif | 4.137; +2,27 [+1,04; +3,56] | 4.129; +2,38 [+1,11; +3,62] |
| A5_U1 doğrulama | 7.391; +1,39 [+0,11; +2,67] | 7.387; +1,33 [-0,02; +2,55] |

Hücreler (denetçi, doğrulama): N1_U1 2020-22 -3,46 [-7,36; +1,85], 2023-26 -8,85 [-10,74; -6,88]; N1_U2 -2,69 [-10,05; +7,10] / -14,62 [-17,57; -11,41]; A3_U1 +0,88 [-0,93; +2,45] / +1,44 [-0,06; +3,09]. Ölçümle aynı yön ve büyüklük.

## 4. GELECEĞE BAKMA TARAMASI

- Tepki günü: 16:00 NY kuralı 25 / 25 elle tuttu; kesme testinde takvim T'de kesilince 300 / 300 aynı T.
- Kesme testi (300 rastgele olay: N1 75, A3 101, A5 124): veri T'den sonra fiziksel silinip TG, HK, ÜY, DÜŞMÜŞ, U1 üyeliği, OYN / MOM / LİK kovaları ve tanım yeniden hesaplandı: fark 0 / 300 her ölçüde; ayrıca o günlerin BÜTÜN kesitinde kova farkı 0 (eşlerin kovası da aynı).
- MOM / OYN T kapanışına kadar (60 günlük pencere T'de biter); DÜŞMÜŞ T-1'e kadar 250 gün.
- SINIR: kesme testi denetçinin kendi kurulumunu sınar; ölçüm ajanının kodu okunmadığı için onunki ancak sonuç eşitliğiyle (bölüm 3) dolaylı sınandı. Sızıntılı kopya ile güç sınaması yapılmadı.

## 5. ÇÜRÜTME (denetçi)

N1:
| | N1_U1 keşif | N1_U1 doğrulama | N1_U2 keşif | N1_U2 doğrulama |
|---|---|---|---|---|
| en büyük 10 (en negatif) hariç | -1,18 | -6,25 | -2,17 | -9,28 |
| en kalabalık ay hariç | -1,85 [-3,53; -0,28] (2018-08) | -6,41 [-8,57; -3,88] (2025-09) | -3,18 [-5,75; -0,56] | -9,63 [-13,38; -5,18] |
| şirket kümeli aralık | [-3,46; -0,17] (644 şirket) | [-8,85; -4,24] (1.392) | [-6,25; -0,55] | [-13,64; -5,56] |
| aynı şirket, >= 250 gün ÖNCE rastgele gün (bilgi) | -1,34 [-3,11; +0,86] | -3,83 [-5,34; -2,19] | -3,67 [-6,78; -0,73] | -3,45 [-8,14; +2,00] |
| aynı şirket, >= 250 gün SONRA rastgele gün (bilgi) | +0,73 [-1,31; +3,03] | -4,93 [-6,72; -3,20] | +2,85 [-1,62; +7,36] | -3,55 [-7,32; +0,93] |
Okuma: N1 bütün çürütmelerde işaretini ve anlamlılığını koruyor; ama doğrulama döneminde aynı şirketler olaysız günlerde de eşlerinin 3,8 - 4,9 puan gerisinde: U1'de etkinin yaklaşık yarısı ile üçte ikisi şirket türü (Devir 1 S2 / S5 ile aynı örüntü). Etki 2023-26 hücresinde yoğun; 2020-22 hücresi sıfırı kesiyor.

A3_U1:
| | keşif | doğrulama |
|---|---|---|
| en büyük 10 hariç | +0,76 | +0,65 |
| kırpılmış (%1 uçlar) | +0,81 [-0,10; +1,71] | +0,02 [-1,07; +1,15] |
| işlem değeri >= 5 M$ (B) | 1.720; +1,23 [+0,26; +2,30] | 4.087; -1,05 [-2,40; +0,34] |
Okuma: doğrulamada A3'ün +1,25'i uç olaylardan; %1 uçlar kırpılınca sıfır, büyük likit hisselerde işaret eksi, medyan -2,34.

## 6. PL1 (50 tekrar; aynı gün U1'den olaysız rastgele hisse, aynı eş kuralı)

| | yanlış anlamlı payı | yanlılık (puan) | temiz |
|---|---|---|---|
| N1_U1 keşif | %2 | +0,03 | evet |
| N1_U1 doğrulama | %0 | -0,10 | evet |
| A3_U1 keşif | %2 | +0,08 | evet |
| A3_U1 doğrulama | %4 | +0,05 | evet |
Ölçümün PL1'i (200 tekrar) de temiz; uyumlu.

## 7. ETİKET KARŞILAŞTIRMASI (EN SON)

| | ölçüm etiketi | denetçi |
|---|---|---|
| N1_U1 | KEŞİF GEÇTİ -> ABD-ADAY (kaçınma) | yeniden üretildi; şirket türü payı büyük (bölüm 5) |
| N1_U2 | KEŞİF GEÇTİ -> ABD-ADAY (kaçınma) | yeniden üretildi |
| A3_U1 | KEŞİF GEÇTİ -> ETKİ VAR, KULLANILABİLİR DEĞİL (e: medyan, f: portföy) | yeniden üretildi; (a) sınırda (alt uç ölçümde +0,01, denetçide +0,10); kırpılınca etki yok |
| A5_U1 | KEŞİF GEÇTİ -> DOĞRULANMADI | yeniden üretildi; FARK_B alt ucu denetçide +0,11, ölçümde -0,02 ((d) sınırda; (a) zaten HAYIR, etiket değişmez) |

HÜKÜM: YENİDEN ÜRETİLDİ (dört hipotezde n farkı <= 20, FARK farkı <= 0,24 puan, aralıklar ve etiketler aynı).

## SINIRLAR
- Uygulama okumaları (ön kayıtta tek anlamlı değil; denetçinin seçimi): DV20 son 20 takvim satırının ortancası (en az 15 geçerli bar); TG'de T-1 = son geçerli bar; HK paydası önceki 60 günün geçerli bar hacim ortancası; çıkış kapanışı son geçerli kapanış (ileri taşıma); sıçrama kuralı: giriş .. çıkış penceresinde bir günde x3 artış olan olay / eş atılır (cetvel raporundaki yazım); U2 kovaları U1 kesitinde; FARK_B'de '8-K yok' 8-K ve 8-K/A birlikte; A5 ikiz dilimi olayın TG dilimine göre.
- Yalnız yaşayan hisseler (kaçınma etkisi küçük ölçülür).

## KONTROL LİSTESİ
K1 eşler ön kayıt tanımıyla (aynı gün, kova, olaysız); PL1 50. K2 kesme testi 300 / 300; T kabul saatinden. K3 geçerli bar şartı (H > L, V > 0); giriş barı geçersiz olay atıldı. K4 60 gün tekilleştirme, medyan yazıldı. K5 giriş T+1 açılışı (düzeltilmiş). K6 düzeltilmiş tek kip, x3 sıçrama atıldı (N1 doğrulama 22, A3 5). K7 sınır yazıldı. K8 dönemler ve hücreler ayrı. K9 ölçüm json'ları en son açıldı. K10 25 olay ham JSON'dan. K11 dört hipotez x iki dönem bağımsız yeniden üretildi. K12 sayı ve okuma ayrı. K13 yalnız `arastirma_cikti/iz_ara/` altında yeni dosya ve `IA_SCR/k8_denetim/`; defter dosyalarına dokunulmadı; commit yok; ağ yok; e-posta / anahtar yok. K14 UYGULANMAZ.

## HATA
1. (kendi hatam, düzeltildi; koşudan önce) `d8_kol` içinde kullanılmayan `pd.NaT * np.ones` satırı ve `d8_tepki`'de Series / numpy karışımı ilk sürümde vardı; koşudan önce düzeltildi, sonuç etkilenmedi.
2. (kendi hatam, etkisiz) İlk çakışma kapısı yazımı anlamsızdı (builtins kontrolü); `globals()` kontrolüyle değiştirildi.
3. (ölçümle fark, bilgi) A3 / A5 kimlik farkları: T-1 kapanışının geçersiz bardan mı alındığı (ölçüm takvim günü, denetçi son geçerli bar). U1'de 13 olayı etkiler; sonuç değişmez. Ön kayıt bu ayrıntıyı yazmıyor.
4. (ölçümle fark, bilgi) A5 doğrulama FARK_B alt ucu iki kurulumda sıfırın iki yanında (+0,11 / -0,02); A3 doğrulama FARK alt ucu +0,10 / +0,01: ikisi de sınırda, kurulum ayrıntısına duyarlı. Etiketleri değiştirmiyor.
5. (sınır) Kesme testi ölçüm ajanının kodunda koşulmadı (kod okunmadı).
