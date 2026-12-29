# CANLI TARAMA — 2026-12-28

**DÜRÜSTLÜK: bu liste 'izleme / ileri test' listesidir, ÖNERİ DEĞİLDİR. CLAUDE.md öneri modülünün üç kapısından (tarama + dosya + risk) burada yalnız tarama kapısı var ve seçici ÖLÇÜLEMEDİ düzeyindedir (dipte + gövdeli kırılım KATKI+ ama hücre başına +3..+9 puan). Alım-satım kararı Cemal'indir; Claude yatırım danışmanı değildir.**

Taban oran hatırlatması: 3 yılda 10x ABD mikro-cap ~%1, BIST USD ~%1,85. Evren bugün işlem gören hisseler (hayatta kalma yanlılığı: sonuçlar yukarı yanlı okunur).

- Üretim (UTC): 2026-12-29T01:18:39Z · CANLI_TARAMA v1.0 (2026-11-20): S6 son 5 gün + havuz Ş1 VE Ş7 (kademeli) + puan7 sırası; ileri test olc (YAPI_HEDEF cetveli)
- Kurallar CT_ESIK_SHA `bb85545e07832f3c…` (ön kayıt arastirma_cikti/canli/CANLI_ON_KAYIT.md; kapı geçti)

## 1. Veri

| Pazar | hisse | son tarih | son 5 işlem günü | kaynak |
|---|---|---|---|---|
| ABD | 1411 | 2026-12-28 | 2026-12-21 .. 2026-12-28 | /tmp/veri_canli |
| AVR | 580 | 2026-12-28 | 2026-12-21 .. 2026-12-28 | /tmp/veri_canli |
| BIST | 581 | 2026-12-28 | 2026-12-22 .. 2026-12-28 | /tmp/veri_canli |

İndirme özeti (yfinance, auto_adjust):

| Pazar | istenen | başarılı | başarısız | yeni bar | ortak günde fark > %1 olan sembol | kipi ölçeklenen | şüpheli | son tarih (en çok / en sık) |
|---|---|---|---|---|---|---|---|---|
| ABD | 1411 | 1411 | 0 | 5 | 2 | 1 | 18 | 2026-12-28 / 2026-12-24 |
| AVR | 581 | 580 | 1 | 86 | 86 | 0 | 15 | 2026-12-28 / 2026-12-24 |
| BIST | 581 | 581 | 0 | 1162 | 3 | 3 | 22 | 2026-12-28 / 2026-12-25 |
- **EKSİK VERİ UYARISI**: ABD: sembollerin yalnız %0'inde son gün (2026-12-28) var, çoğunun son barı 2026-12-24 (Yahoo son barı eksik verdi ya da o pazarın bir kısmı tatilde); bu pazarın son 5 günü eksik okunur
- **EKSİK VERİ UYARISI**: AVR: sembollerin yalnız %15'inde son gün (2026-12-28) var, çoğunun son barı 2026-12-24 (Yahoo son barı eksik verdi ya da o pazarın bir kısmı tatilde); bu pazarın son 5 günü eksik okunur
- **EKSİK VERİ UYARISI**: BIST: sembollerin yalnız %0'inde son gün (2026-12-28) var, çoğunun son barı 2026-12-25 (Yahoo son barı eksik verdi ya da o pazarın bir kısmı tatilde); bu pazarın son 5 günü eksik okunur
- AVR başarısız (1; eski seri kaldı, son 5 günde sinyal veremez): MT.PA

## 2. Sinyal ve havuz

| Pazar | son 5 günde S6 AL | havuz dışı (t) | likidite alt %20 | bölünme şüphesi | 60 gün tekil düşen | şüpheli dışlanan | sinyal | özellik hatası |
|---|---|---|---|---|---|---|---|---|
| ABD | 43 | 5 | 4 | 1 | 14 | 0 | 24 | 0 |
| AVR | 48 | 2 | 2 | 0 | 34 | 0 | 12 | 0 |
| BIST | 14 | 2 | 2 | 0 | 1 | 0 | 11 | 0 |

| Havuz kademesi | toplam | ABD | AVR | BIST |
|---|---|---|---|---|
| Ş1 VE Ş7 (asıl) | 6 | 1 | 1 | 4 |
| (i) Ş1 VE F22 > 0 | 7 | 1 | 1 | 5 |
| (ii) Ş1 | 12 | 2 | 1 | 9 |

**Kullanılan kademe: Ş1 VE Ş7 (asıl)**

## 3. En iyi 10 (puan7 sırası; pazar başına en çok 5)

| # | pazar | sembol | sinyal | kapanış | hat | F21 | stop0 (uzaklık) | +%5 / +%10 | puan7 | Ş9 | Ş10 | parmak | F15 | F17 | F18 | 12 kural | mahkeme | likidite 20g |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BIST | GENIL | 2026-12-25 | 4,77 | 3,95 | 4,54 | 3,87 (%-18,8) | 5,01 / 5,25 | 0,565 | - | ✓ | - | 0,16 | %-52 | %+20,8 | 7/12 | tutarlı | 283,2 M TL |
| 2 | BIST | GLRMK | 2026-12-24 | 119,00 | 105,60 | 117,90 | 103,49 (%-13,0) | 124,95 / 130,90 | 0,539 | - | - | - | 0,21 | %-36 | %+12,7 | 9/12 | tutarlı | 240,2 M TL |
| 3 | ABD | COUR | 2026-12-21 | 4,11 | 3,58 | 4,06 | 3,51 (%-14,6) | 4,32 / 4,52 | 0,527 | ✓ | - | ✓ | 0,22 | %-29 | %+14,8 | 10/12 | tutarlı | 23,2 M USD |
| 4 | BIST | FORTE | 2026-12-25 | 83,70 | 74,75 | 80,96 | 73,25 (%-12,5) | 87,88 / 92,07 | 0,519 | - | - | ✓ | 0,18 | %-33 | %+12,0 | 9/12 | tutarlı | 34,5 M TL |
| 5 | BIST | EREGL | 2026-12-24 | 31,62 | 29,42 | 31,22 | 28,83 (%-8,8) | 33,20 / 34,78 | 0,468 | - | - | - | 0,19 | %-23 | %+7,5 | 10/12 | tutarlı | 2.913,4 M TL |
| 6 | AVR | MELE.BR | 2026-12-21 | 57,65 | 51,25 | 57,45 | 50,23 (%-12,9) | 60,53 / 63,42 | 0,397 | - | ✓ | - | 0,25 | %-23 | %+12,5 | 8/12 | ÖNCEKİ BÖLGE DAHA UYGUN | 3,6 M EUR |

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
- AVR CLDN.L: ortak günlerde oran tek tip değil (0.644 .. 1.000; ayarlama / birim karışık)
- AVR HANA.L: ortak günlerde oran tek tip değil (0.571 .. 1.000; ayarlama / birim karışık)
- AVR HVPE.L: ortak günlerde oran tek tip değil (0.712 .. 1.000; ayarlama / birim karışık)
- AVR HGT.L: ortak günlerde oran tek tip değil (0.683 .. 1.000; ayarlama / birim karışık)
- AVR ICGT.L: ortak günlerde oran tek tip değil (0.687 .. 1.000; ayarlama / birim karışık)
- AVR NAS.L: ortak günlerde oran tek tip değil (0.633 .. 1.000; ayarlama / birim karışık)
- AVR OCI.L: ortak günlerde oran tek tip değil (0.632 .. 1.000; ayarlama / birim karışık)
- AVR PEY.L: ortak günlerde oran tek tip değil (0.563 .. 1.000; ayarlama / birim karışık)
- AVR PPET.L: ortak günlerde oran tek tip değil (0.702 .. 1.000; ayarlama / birim karışık)
- AVR SEIT.L: ortak günlerde oran tek tip değil (0.331 .. 1.000; ayarlama / birim karışık)
- AVR BCG.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde yeni/eski oranı 0.010 (bölünme / birim)
- AVR MEGP.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.010 .. 1.000; ayarlama / birim karışık)
- AVR ROSE.L: önceki güncellemede şüpheli (2026-12-04): ortak günlerde oran tek tip değil (0.010 .. 1.000; ayarlama / birim karışık)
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

- Ölçüm komutu: `python CANLI_TARAMA.py olc --tarih 2026-12-28` (en geç ölçüm tarihi 2027-01-15).
- Cetvel: YAPI_HEDEF yh_olay_olc: giriş t+1 açılış, 15 geçerli bar, +%5 / +%10 kapanışla stop'tan önce (h5 / h10), stop önce (st5), takip stopu; eş = aynı giriş günü aynı OC momentum x likidite kovası (en az 3); liste (10) ve havuzun tamamı ölçülür; sonuç CANLI_SONUC.md'ye eklenir (satır silinmez).
- Sonuçlar arastirma_cikti/canli/CANLI_SONUC.md'ye eklenir.
