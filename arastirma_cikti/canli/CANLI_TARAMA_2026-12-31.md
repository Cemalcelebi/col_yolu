# CANLI TARAMA — 2026-12-31

**DÜRÜSTLÜK: bu liste 'izleme / ileri test' listesidir, ÖNERİ DEĞİLDİR. CLAUDE.md öneri modülünün üç kapısından (tarama + dosya + risk) burada yalnız tarama kapısı var ve seçici ÖLÇÜLEMEDİ düzeyindedir (dipte + gövdeli kırılım KATKI+ ama hücre başına +3..+9 puan). Alım-satım kararı Cemal'indir; Claude yatırım danışmanı değildir.**

Taban oran hatırlatması: 3 yılda 10x ABD mikro-cap ~%1, BIST USD ~%1,85. Evren bugün işlem gören hisseler (hayatta kalma yanlılığı: sonuçlar yukarı yanlı okunur).

- Üretim (UTC): 2026-12-31T22:51:49Z · CANLI_TARAMA v1.0 (2026-11-20): S6 son 5 gün + havuz Ş1 VE Ş7 (kademeli) + puan7 sırası; ileri test olc (YAPI_HEDEF cetveli)
- Kurallar CT_ESIK_SHA `bb85545e07832f3c…` (ön kayıt arastirma_cikti/canli/CANLI_ON_KAYIT.md; kapı geçti)

## 1. Veri

| Pazar | hisse | son tarih | son 5 işlem günü | kaynak |
|---|---|---|---|---|
| ABD | 1411 | 2026-12-31 | 2026-12-24 .. 2026-12-31 | /tmp/veri_canli |
| AVR | 580 | 2026-12-31 | 2026-12-24 .. 2026-12-31 | /tmp/veri_canli |
| BIST | 581 | 2026-12-31 | 2026-12-25 .. 2026-12-31 | /tmp/veri_canli |

İndirme özeti (yfinance, auto_adjust):

| Pazar | istenen | başarılı | başarısız | yeni bar | ortak günde fark > %1 olan sembol | kipi ölçeklenen | şüpheli | son tarih (en çok / en sık) |
|---|---|---|---|---|---|---|---|---|
| ABD | 1411 | 1411 | 0 | 5546 | 11 | 11 | 18 | 2026-12-31 / 2026-12-31 |
| AVR | 581 | 580 | 1 | 1741 | 1 | 1 | 15 | 2026-12-31 / 2026-12-31 |
| BIST | 581 | 581 | 0 | 1743 | 0 | 0 | 22 | 2026-12-31 / 2026-12-30 |
- **EKSİK VERİ UYARISI**: AVR: sembollerin yalnız %72'inde son gün (2026-12-31) var, çoğunun son barı 2026-12-31 (Yahoo son barı eksik verdi ya da o pazarın bir kısmı tatilde); bu pazarın son 5 günü eksik okunur
- **EKSİK VERİ UYARISI**: BIST: sembollerin yalnız %0'inde son gün (2026-12-31) var, çoğunun son barı 2026-12-30 (Yahoo son barı eksik verdi ya da o pazarın bir kısmı tatilde); bu pazarın son 5 günü eksik okunur
- AVR başarısız (1; eski seri kaldı, son 5 günde sinyal veremez): MT.PA

## 2. Sinyal ve havuz

| Pazar | son 5 günde S6 AL | havuz dışı (t) | likidite alt %20 | bölünme şüphesi | 60 gün tekil düşen | şüpheli dışlanan | sinyal | özellik hatası |
|---|---|---|---|---|---|---|---|---|
| ABD | 51 | 2 | 2 | 0 | 20 | 0 | 29 | 0 |
| AVR | 22 | 2 | 2 | 0 | 11 | 0 | 9 | 0 |
| BIST | 29 | 2 | 2 | 0 | 6 | 1 | 21 | 0 |

| Havuz kademesi | toplam | ABD | AVR | BIST |
|---|---|---|---|---|
| Ş1 VE Ş7 (asıl) | 10 | 0 | 1 | 9 |
| (i) Ş1 VE F22 > 0 | 13 | 0 | 1 | 12 |
| (ii) Ş1 | 20 | 1 | 2 | 17 |

**Kullanılan kademe: Ş1 VE Ş7 (asıl)**

## 3. En iyi 10 (puan7 sırası; pazar başına en çok 5)

| # | pazar | sembol | sinyal | kapanış | hat | F21 | stop0 (uzaklık) | +%5 / +%10 | puan7 | Ş9 | Ş10 | parmak | F15 | F17 | F18 | 12 kural | mahkeme | likidite 20g |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BIST | YYLGD | 2026-12-28 | 6,25 | 5,52 | 6,10 | 5,41 (%-13,4) | 6,56 / 6,88 | 0,630 | - | - | ✓ | 0,12 | %-42 | %+13,2 | 7/12 | ÖNCEKİ BÖLGE DAHA UYGUN | 19,6 M TL |
| 2 | BIST | SKBNK | 2026-12-29 | 3,38 | 2,85 | 3,13 | 2,79 (%-17,4) | 3,55 / 3,72 | 0,602 | - | ✓ | ✓ | 0,03 | %-52 | %+18,6 | 9/12 | tutarlı | 182,0 M TL |
| 3 | BIST | KAREL | 2026-12-30 | 4,38 | 3,65 | 4,14 | 3,58 (%-18,3) | 4,60 / 4,82 | 0,592 | ✓ | ✓ | - | 0,11 | %-39 | %+20,0 | 11/12 | tutarlı | 19,1 M TL |
| 4 | BIST | GENIL | 2026-12-25 | 4,77 | 3,95 | 4,54 | 3,87 (%-18,8) | 5,01 / 5,25 | 0,565 | - | ✓ | - | 0,16 | %-52 | %+20,8 | 7/12 | tutarlı | 283,2 M TL |
| 5 | BIST | EKGYO | 2026-12-29 | 15,74 | 14,33 | 15,60 | 14,04 (%-10,8) | 16,53 / 17,31 | 0,559 | - | - | ✓ | 0,17 | %-28 | %+9,8 | 7/12 | ÖNCEKİ BÖLGE DAHA UYGUN | 1.267,2 M TL |
| 6 | AVR | VOE.VI | 2026-12-29 | 35,22 | 31,50 | 35,10 | 30,87 (%-12,4) | 36,98 / 38,74 | 0,405 | - | - | - | 0,22 | %-31 | %+11,8 | 8/12 | ÖNCEKİ BÖLGE DAHA UYGUN | 10,9 M EUR |

Okuma: stop0 = hat x 0,98; hedefler kapanışa göre (gerçek giriş ertesi açılış). puan7 = 7. tur M2 modelinin P(15 barda +%5 stop'tan önce) tahmini (eğitim 2016 - 31.08.2026 Y1 olayları; modelin taban P'si 0,377). Ş9 = U dip çanağı; Ş10 = MACD pozitif uyumsuzluk; parmak = F19 P1.1 (4 mum dip öbeği). Mahkeme bilgi satırıdır (eleme değil).

## 4. Şüpheli veri (listeden dışlandı)

- ABD ABTC: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %45
- ABD AEHL: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %178
- ABD ANNX: önceki güncellemede şüpheli (2026-12-17): yeni barda günlük getiri %44
- ABD ARI: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 0.364 (bölünme / birim)
- ABD ASPI: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %52
- ABD CADL: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %60
- ABD CAPR: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %75
- ABD EMBC: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %41
- ABD GDYN: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %41
- ABD SGRY: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %48
- ABD SLS: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %156
- ABD SMMT: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %92
- ABD SOC: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %54
- ABD STLN: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %46
- ABD VCYT: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %54
- ABD XIFR: önceki güncellemede şüpheli (2026-12-24): yeni barda günlük getiri %96
- ABD XRX: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %40
- ABD ZURA: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %70
- AVR BCG.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 0.010 (bölünme / birim)
- AVR CLDN.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 99.939 (bölünme / birim)
- AVR HANA.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.750; ayarlama / birim karışık); yeni barda günlük getiri %43
- AVR HGT.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.463; ayarlama / birim karışık)
- AVR HVPE.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.405; ayarlama / birim karışık)
- AVR ICGT.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.455; ayarlama / birim karışık)
- AVR MEGP.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.010 .. 1.000; ayarlama / birim karışık)
- AVR NAS.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.580; ayarlama / birim karışık)
- AVR OCI.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.582; ayarlama / birim karışık)
- AVR PEY.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.777; ayarlama / birim karışık); yeni barda günlük getiri %45
- AVR PPET.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 1.424; ayarlama / birim karışık)
- AVR ROSE.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.010 .. 1.000; ayarlama / birim karışık)
- AVR SEIT.L: önceki güncellemede şüpheli (2026-12-24): ortak günlerde oran tek tip değil (1.000 .. 3.023; ayarlama / birim karışık); yeni barda günlük getiri %66
- AVR SPI.L: önceki güncellemede şüpheli (2026-12-17): ortak günlerde oran tek tip değil (0.010 .. 1.000; ayarlama / birim karışık)
- AVR VTY.L: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %75
- BIST BRMEN: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (1.000 .. 1.888; ayarlama / birim karışık)
- BIST BUCIM: önceki güncellemede şüpheli (2026-12-11): ortak günlerde yeni/eski oranı 0.500 (bölünme / birim)
- BIST CVKMD: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 2.623 (bölünme / birim)
- BIST DITAS: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.983 .. 1.790; ayarlama / birim karışık)
- BIST DUNYH: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 6.923 (bölünme / birim)
- BIST FENER: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.964 .. 2.754; ayarlama / birim karışık)
- BIST FLAP: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 0.232 (bölünme / birim)
- BIST KENT: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (1.000 .. 1.499; ayarlama / birim karışık)
- BIST KONTR: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.986 .. 1.944; ayarlama / birim karışık)
- BIST KRTEK: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 3.529 (bölünme / birim)
- BIST MANAS: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (1.000 .. 1.868; ayarlama / birim karışık)
- BIST MARTI: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.926 .. 1.579; ayarlama / birim karışık)
- BIST MERCN: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 0.330 (bölünme / birim)
- BIST MERKO: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 7.388 (bölünme / birim)
- BIST MRGYO: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.940 .. 1.474; ayarlama / birim karışık)
- BIST ONCSM: önceki güncellemede şüpheli (2026-12-11): ortak günlerde yeni/eski oranı 0.077 (bölünme / birim)
- BIST PKART: önceki güncellemede şüpheli (2026-12-04): yeni barda günlük getiri %93
- BIST PSDTC: önceki güncellemede şüpheli (2026-12-11): ortak günlerde yeni/eski oranı 0.500 (bölünme / birim)
- BIST SEKFK: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 1.809 (bölünme / birim)
- BIST TUCLK: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.990 .. 1.724; ayarlama / birim karışık)
- BIST USAK: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (1.000 .. 1.596; ayarlama / birim karışık)
- BIST YKSLN: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.973 .. 1.693; ayarlama / birim karışık)

## 5. İleri test

- Ölçüm komutu: `python CANLI_TARAMA.py olc --tarih 2026-12-31` (en geç ölçüm tarihi 2027-01-20).
- Cetvel: YAPI_HEDEF yh_olay_olc: giriş t+1 açılış, 15 geçerli bar, +%5 / +%10 kapanışla stop'tan önce (h5 / h10), stop önce (st5), takip stopu; eş = aynı giriş günü aynı OC momentum x likidite kovası (en az 3); liste (10) ve havuzun tamamı ölçülür; sonuç CANLI_SONUC.md'ye eklenir (satır silinmez).
- Sonuçlar arastirma_cikti/canli/CANLI_SONUC.md'ye eklenir.
