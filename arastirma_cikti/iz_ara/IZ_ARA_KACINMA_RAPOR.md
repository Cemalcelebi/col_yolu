# IZ_ARA Devir 1b: KAÇINMA durum testi, rapor (2026-12-08)

Kod: arastirma_cikti/iz_ara/iz_ara_kacinma.py (komutlar isaret / test / plasebo / kos / ileri / adlar).
Ön kayıt: IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md. Kontrol listesi: IZ_ARA_KACINMA_KONTROL.md (ik_kontrol_kapisi geçti).
Sonuç: iz_ara_kacinma_sonuc.json. Ham satırlar yalnız IA_SCR/kacinma altında.
Sıra: kontrol kapısı, işaret ve yaygınlık, sentetik test, plasebo ve kalibrasyon, gerçek ölçüm (bir kez), olasılık, sonuç json, ileri test (bir kez), adlar.

## 0. ÖZET

- Üç işaretin hepsinde fark büyük ve aynı yönde. İşaretli hisse-ay, eşlerinden 60 günde daha kötü gidiyor:
  - D1 (ters bölünme): -8,2 puan.
  - D2 (geç bildirim): -4,0 puan.
  - D3 (ikisinden biri): -4,6 puan.
  - Dört güven aralığının dördü de sıfırın altında. Ters hücre yok. Medyanlar sıfırın altında. B kolu sıfırın altında.
- PL-ŞİRKET plasebosu ön kayıttaki sınırı geçti, bu yüzden ön kayıt kuralına göre KARAR: üçü de ÖLÇÜLEMEDİ (PLASEBO KİRLİ):
  - Yanlılık +0,48 ile +0,55 puan, sınır 0,5 puan.
  - Yanlılık KAÇINMA YÖNÜNÜN TERSİNE.
  - Kural değiştirilmedi.
- İleri test (Haziran - Eylül 2026, yeni veri): üç durumda da yön tuttu, fark -16 ile -19 puan. E2'de de yön tuttu (-23 puan). S2'de yön tuttu ama aralık sıfırı kesiyor (n 19).

## 1. BULGU TABLOSU (ana ölçüm, karar günleri 2015-01 .. 2026-05, 137 ay)

Tanımlar:
- FARK1: r60 eksi Kontrol 1 ortalaması (aynı gün, aynı kova, KS = 0).
- FARK2: r60 eksi Kontrol 2 ortalaması (20 en yakın KS = 0 komşu).
- Aralıklar: %95, 2.000 bootstrap.

| | D1 TB (ters bölünme, 500 gün) | D2 GB (NT 10-K / 10-Q, 250 gün) | D3 KS (TB ya da GB) |
|---|---|---|---|
| satır / şirket | 9.195 / 598 | 13.790 / 967 | 20.919 / 1.221 |
| FARK1 ortalama | -8,24 puan | -3,98 | -4,64 |
| FARK1 ay kümeli | [-10,41; -5,78] | [-5,49; -2,26] | [-6,05; -3,14] |
| FARK1 şirket kümeli | [-10,72; -5,48] | [-5,62; -2,08] | [-6,01; -3,14] |
| FARK1 medyan | -14,5 | -7,1 | -8,4 |
| FARK2 ortalama | -7,78 | -4,14 | -4,59 |
| FARK2 ay kümeli | [-9,92; -5,46] | [-5,57; -2,58] | [-5,98; -3,22] |
| FARK2 şirket kümeli | [-10,28; -5,00] | [-5,82; -2,27] | [-5,96; -3,10] |
| FARK2 medyan | -13,5 | -7,0 | -8,0 |
| en kötü 10 satır hariç FARK1 / FARK2 | -8,09 / -7,57 | -3,88 / -4,00 | -4,57 / -4,49 |

Hücreler, FARK1 ortalaması ve ay kümeli aralığı (ters hücre: hiçbiri):

| | 2015-17 | 2018-22 | 2023-26 |
|---|---|---|---|
| D1 | -5,4 [-8,1; -2,7] (n 1.063) | -0,9 [-3,9; +2,5] (n 3.510) | -14,5 [-16,8; -11,9] (n 4.622) |
| D2 | -1,6 [-2,8; -0,4] (n 1.983) | -1,7 [-3,8; +0,8] (n 5.716) | -6,9 [-9,3; -3,9] (n 6.091) |
| D3 | -2,4 [-3,8; -1,0] (n 2.899) | -1,7 [-3,4; +0,3] (n 8.641) | -8,1 [-10,2; -5,7] (n 9.379) |

Not: etki ağırlıkla 2023-26'da. 2018-22 hücresi üç işarette de sıfırı kesiyor (anlamlı ters değil).

Mutlak sayılar (ortalama r60):

| | işaretli | Kontrol 1 | Kontrol 2 | işaretli medyan | işaretli artı pay |
|---|---|---|---|---|---|
| D1 | -3,3% | +5,0% | +4,5% | -12,4% | %35,8 |
| D2 | -1,0% | +3,0% | +3,2% | -5,3% | %42,1 |
| D3 | -1,0% | +3,6% | +3,6% | -6,5% | %40,8 |

B kolu (DV20 en az 5 M$), FARK1 / FARK2:
- D1: n 1.966; -4,1 / -4,2. Ay aralık üst ucu F1 +0,27, yani sıfırı az kesiyor. Ortalama ≤ 0, şart (e) sağlanıyor.
- D2: n 4.998; -2,7 / -2,7, aralık [-4,0; -1,3].
- D3: n 6.707; -2,3 / -2,3, aralık [-3,9; -0,4].

Sıçrama kolu (x3 yukarı günlü satırlar dahil; duyarlılık, karar değil):
- D1: -7,1 / -6,7, aralık sıfırın altında.
- D2: +1,6 / +1,3, F1 aralığı [-3,1; +8,2] SIFIRI KESİYOR.
- D3: -0,8 / -0,8, aralık [-4,3; +4,1] SIFIRI KESİYOR.
- Medyanlar her kolda -7 ile -15 puan arasında.
- Okuma: geç bildirimli hisselerde az sayıda x3 sıçrama ortalamayı tersine çevirebiliyor. Kaçınma ortanca hissede güçlü, ortalamada kuyruk hassas.

Doz (D1):
- TB2 (iki ya da daha fazla ters bölünme): n 965, şirket 133. F1 -29,3 puan, medyan -35,2, aralık [-34,1; -24,1].
- Tek TB: n 8.230. F1 -5,8 puan, aralık [-7,8; -3,5].
- Bölünmeden geçen süreye göre F1:
  - 0-125 gün: -15,2 (n 2.938).
  - 126-250 gün: -6,2 (n 2.347).
  - 251-499 gün: -4,2 (n 3.910).
- Doz var: sayı arttıkça ve tarih yaklaştıkça fark büyüyor.

D3 bilgi işaretleri (D3'e dahil değil; FARK1 ortalama, ay kümeli aralık):
- GZ (8-K 4.02): -2,8 [-4,8; -0,7], n 4.939.
- RS (424B5): -1,2 [-1,6; -0,8], n 62.851.
- KU (8-K 3.01): -3,5 [-5,2; -1,6], n 15.456.

Önerilen karar (kc_oneri, ön kayıt U11):

| | a dört aralık < 0 | b ters hücre yok | c ilk 10 hariç < 0 | d medyan < 0 | e B kolu ≤ 0 | f plasebo temiz | n ≥ 100 | KARAR |
|---|---|---|---|---|---|---|---|---|
| D1 | EVET | EVET | EVET | EVET | EVET | HAYIR (PL-ŞİRKET) | EVET | ÖLÇÜLEMEDİ |
| D2 | EVET | EVET | EVET | EVET | EVET | HAYIR (PL-ŞİRKET) | EVET | ÖLÇÜLEMEDİ |
| D3 | EVET | EVET | EVET | EVET | EVET | HAYIR (PL-ŞİRKET) | EVET | ÖLÇÜLEMEDİ |

Yaygınlık (evren hisse-ay içinde KS payı):
- 2015'te %4,6, 2025'te %10,7.
- Oynaklıkta en üst beşte birde %10,8'den %35,7'ye çıkıyor.

İşaret sayımı (ölçülmeden önce, evren ve geçerli giriş barıyla):
- D1: 9.293 hisse-ay, 599 şirket.
- D2: 13.879 hisse-ay, 969 şirket.
- D3: 21.055 hisse-ay, 1.223 şirket.
- TB2: 990.

## 2. OLASILIK TABLOSU (250 gün, karar günleri 2015-01 .. 2025-08)

Satırlar:
- pencere içinde -%50 = 250 gün içinde en düşük ≤ girişin yarısı.
- son gün = 250. gün kapanışı.

KAT değerleri Kontrol 1'e göre, ay kümeli %95 aralıkla.

| | n | -%50 pencere (işaretli / K1, KAT) | +%100 pencere (KAT) | -%50 son gün (KAT) | +%100 son gün (KAT) | r250 medyan (işaretli / K1) |
|---|---|---|---|---|---|---|
| D1 | 7.359 | %51,5 / %34,2, 1,50 [1,43; 1,60] | %23,9 / %24,6, 0,97 [0,92; 1,03] | %37,6 / %20,1, 1,87 [1,71; 2,05] | %8,7 / %12,3, 0,70 [0,63; 0,77] | -%30,9 / -%5,6 |
| D2 | 12.000 | %39,0 / %28,8, 1,35 [1,31; 1,40] | %18,3 / %18,2, 1,00 [0,96; 1,04] | %26,0 / %16,5, 1,57 [1,50; 1,66] | %7,6 / %9,3, 0,82 [0,75; 0,88] | -%14,1 / -%2,6 |
| D3 | 17.926 | %41,6 / %30,2, 1,38 [1,33; 1,43] | %20,1 / %19,9, 1,01 [0,97; 1,05] | %28,6 / %17,5, 1,63 [1,54; 1,74] | %8,1 / %10,1, 0,81 [0,75; 0,86] | -%17,1 / -%3,3 |

Okuma:
- İşaretli hisse yarıya inme olasılığını 1,4-1,9 kat artırıyor.
- Pencere içinde ikiye katlanma olasılığını değiştirmiyor (KAT yaklaşık 1,0).
- Yıl sonunda ikiye katlanmış kalma olasılığını 0,7-0,8 kata düşürüyor.

Piyango havuzu (oynaklıkta en üst beşte bir):

| | KS = 0 (n 43.144) | KS = 1 (n 10.275) |
|---|---|---|
| -%50 pencere | %37,0 | %57,0 |
| +%100 pencere | %24,6 | %26,0 |
| -%50 son gün | %21,0 | %40,7 |
| +%100 son gün | %12,9 | %9,7 |
| r250 medyan | -%7,9 | -%36,8 |

Okuma: oynak hissede KS işareti piyango biletini büyütmüyor, yalnız zarar kuyruğunu büyütüyor.

## 3. PLASEBO VE KALİBRASYON

Tekrar sayısı: 200.

| | PL1 (aynı gün rastgele KS = 0 hisse): üst<0 payı / yanlılık | PL-ŞİRKET (işaret takvimi hiç KS olmamış rastgele şirkete taşınır): üst<0 payı / yanlılık | kalibrasyon: yanlış ADAY / -3 puan yakalama / -5 puan yakalama |
|---|---|---|---|
| D1 | ≤ %4 / F1 +0,01, F2 +0,04 puan (TEMİZ) | %0 / F1 +0,48, F2 +0,52 puan (KİRLİ) | 0,00 / 0,97 / 1,00 |
| D2 | ≤ %6 / +0,00, +0,01 (TEMİZ) | ≤ %0,5 / +0,52, +0,55 (KİRLİ) | 0,00 / 1,00 / 1,00 |
| D3 | ≤ %2,5 / +0,00, +0,01 (TEMİZ) | %0 / +0,51, +0,54 (KİRLİ) | 0,00 / 1,00 / 1,00 |

PL-ŞİRKET'te taşınan satırların ortalama %80'i ölçülebildi; taşıma havuzu 2.029 şirket.

PL-ŞİRKET neden kirli sayıldı ve ne anlama gelir:
- Ön kayıttaki sınır ortalama yanlılık ≤ 0,5 puan. Ölçülen 0,48-0,55, sınırın hemen üstünde.
- Yanlılık ARTI yönde. Hiç işaret almamış şirketler, kendi Kontrol 1 / 2 eşlerini ortalama yarım puan geçiyor; muhtemelen eş havuzunda işareti henüz gelmemiş şirketler var.
- Bu yanlılık kaçınma bulgusunu büyütmüyor, KÜÇÜLTÜYOR: -4 ile -8 puanlık farkın yanında 0,5 puan.
- Yanlış negatif alarm payı %0.
- Kural gereği karar ÖLÇÜLEMEDİ. Kural değiştirilmedi. Bu ayrım ana modelin kararına bırakıldı.

PL-ZAMAN (bilgi):
- İşaretten önceki 120 gün (önce_120): n 14.124, şirket 475. F1 -7,1 puan [-8,1; -5,8], medyan -10,1. Ters bölünme / geç bildirimden önce de hisse eşlerinden kötü gidiyor; işaret kötü gidişin devamını gösteriyor.
- Pencere bittikten sonra (sonra_500): n 10.778, şirket 294. F1 +1,0 puan, ay aralık [+0,02; +2,09], şirket aralık [-0,24; +2,29], medyan -3,3. Etki işaret penceresi bitince kayboluyor.

Sentetik test (test.json): hepsi geçti.
- İşaret ve fiyat birebir.
- Kesme testi 3 kesimde fark 0.
- Fiyat bozma testi fark 0; 2.591 sonraki kova değişimi, yani test dişli.
- Gömülü -%10 etki -10,7 ile -11,8 puan olarak geri bulundu, aralık sıfırın altında.
- İleri test birleştirme 0 hata, 1 uyumsuz yakalandı.
- Not: etkisiz sentetik setin D1 F1'i -2,1 puan, ay aralık [-3,4; -0,9]. Şirket kümeli aralık sıfırı kesiyor. 40 şirketlik küçük sentetik evrende ay kümeli aralığın dar kalması; gerçek veride PL1 bunu göstermiyor (≤ %4).

K11 (yeniden üretim): iki hücre (D1 2018-22, 2023-26) satır dosyasından yeniden hesaplandı, eşit. 5 rastgele satırın r60'ı ham fiyattan eşit. Geçti.

## 4. İLERİ TEST (veri 2026-06-01 .. 2026-12-04; yfinance, bir kez)

İndirme ve birleştirme:
- İndirilen: 3.747 / 3.749 (AHT, MITI veri yok).
- Uyumsuz: 4 (AHT, MITI, ORIB, TGL).
- Ölçek kayması: 0.
- Eylem örtüşmesi: eski ve yeni bölünmeler 123 / 123, birebir.

Durum (karar günleri 2026-06-01, 07-01, 08-03, 09-01):

| | n / şirket | FARK1 (ay / şirket kümeli) | FARK1 medyan | FARK2 | işaretli r60 / K1 / K2 | YÖN |
|---|---|---|---|---|---|---|
| D1 | 711 / 262 | -18,6 [-22,2; -15,0] / [-23,0; -14,1] | -20,0 | -19,0 [-22,7; -15,0] | -30,1% / -11,5% / -11,1% | TUTTU |
| D2 | 582 / 201 | -17,2 [-18,8; -15,7] / [-21,8; -12,4] | -17,4 | -18,2 [-21,1; -16,7] | -27,6% / -10,4% / -9,4% | TUTTU |
| D3 | 1.079 / 370 | -15,7 [-18,4; -12,9] / [-19,0; -12,3] | -16,1 | -16,3 [-19,1; -13,5] | -26,1% / -10,5% / -9,8% | TUTTU |

Her ayda ayrı ayrı (F1): D3 -14,7 / -11,7 / -17,0 / -19,6. Dört ayın hepsi eksi.

Olaylar (E2 ve S2 eş farkı, kesik 2026-12-04):

| | aday olay | ölçülen | fark ortalama | medyan | aralık | olay r / eş r | YÖN |
|---|---|---|---|---|---|---|---|
| E2 | 96 | 48 | -23,2 | -25,1 | [-29,0; -15,1] | -41,2% / -18,1% | TUTTU |
| S2 | 56 | 19 | -9,6 | -13,0 | [-22,2; +61,6] | -28,9% / -19,3% | TUTTU, aralık sıfırı kesiyor |

Ölçülmeyen olaylar evren dışıydı (E2'de 46, S2'de 37).

Dikkat: ileri test döneminde piyasa genel olarak düşüşte (K1 ortalaması -%10,5). Fark yüksek oynaklık döneminde büyüyor. Bu 4 aylık tek dönem.

## 5. CEMAL'İN ADLARI (karar günü 2026-12-04; TB penceresi 2024-12-06'dan, GB 2025-12-08'den)

| ad | TB | GB | GZ | RS (424B5) | KU | KS |
|---|---|---|---|---|---|---|
| DGXX | yok | yok | yok | VAR (son 2026-05-11) | yok | 0 |
| QMLS | yok | yok | yok | yok | yok | 0 |
| LMB | yok | yok | yok | yok | yok | 0 |
| DCTH | yok | yok | yok | yok | yok | 0 |
| EMPD | VAR (2025-06-12, 1:8) | yok | yok | VAR (2026-03-24) | yok | 1 |
| COLL, ASPN, ALGT, ECHO, PLOW, JANX | yok | yok | yok | yok | yok | 0 |

Yalnız EMPD işaretli (D1 / D3). RS bilgi işaretidir, KS'ye girmez.

## 6. SINIRLAR

- Evren yalnız 2026 sonunda yaşayan ABD hisseleri (3.749): batan şirketler yok. Batanların çoğu ters bölünme ve geç bildirim yaptığı için gerçek fark muhtemelen daha büyük, ama ölçülmedi.
- Kontrol 2'nin gerçek kapanış sırası, sonraki bölünme çarpanıyla geri çevrildi:
  - Ana veride bilinen eylemler kullanıldı.
  - İleri testte 2026-09-15 sonrası (93 bölünme, 2026-12-04'e kadar) panelde düzeltilmiş fiyat olarak kalıyor.
  - Bu yalnız sıra özelliğini etkiler, getiriyi etkilemez.
- 2026-08-31 sonrası ABD verisi ileri testte kullanıldı. Fon krizi kesiği BIST kuralıdır; ön kayıt ABD için kesik koymadı.
- Etki 2023-26'da yoğun. 2018-22 hücreleri sıfırı kesiyor.
- Ortalama fark kuyruğa duyarlı: sıçrama satırları dahil edilince D2 ve D3 ortalamaları sıfırı kesiyor, medyanlar değişmiyor.
- PL-ZAMAN: kötü gidiş işaretten önce başlıyor. İşaret yeni bilgi değil, kötü gidişin süreceğine işaret.
- Bu bir kaçınma (alma) bilgisidir, alım sinyali değildir. Öneri değildir.

## 7. KONTROL LİSTESİ

K1-K14 doldurulmuş tablo IZ_ARA_KACINMA_KONTROL.md'de; ik_kontrol_kapisi geçti.

- K1: iki kontrol grubu, aynı gün, aynı evren, KS = 0.
- K2: işaret karar_gunu ≤ t, kesme testi 0.
- K3: geçerli giriş barı.
- K4: hisse-ay tekil.
- K5: t+1 açılış.
- K6: dolar.
- K7: hayatta kalma sınırı yazıldı.
- K8: üç dönem ve ileri dönem.
- K9: ön kayıt ölçümden önce.
- K10: ham önbellekle 5 / 5.
- K11: yeniden üretim geçti.
- K12: ifade ÖLÇÜLEMEDİ.
- K13: sıra uyuldu, her komut bir kez.
- K14: UYGULANMAZ.

## 8. HATA

1. PL-ŞİRKET plasebosu üç işarette kirli. Yanlılık +0,48 / +0,55 puan, sınır 0,5. Karar bu yüzden ÖLÇÜLEMEDİ. Kaynak muhtemelen eş havuzunda ileride işaret alacak şirketlerin bulunması (eş havuzu yalnız 'şu an KS = 0'). Düzeltme önerisi: ana modelin kararı. Ben kural değiştirmedim.
2. Sentetik etkisiz setin D1 F1 ay kümeli aralığı sıfırın altında (-2,1 puan). Küçük sentetik evrenin şans sonucu olarak okundu; gerçek veride PL1 temiz. Yine de kayıt.
3. Kendi kod hatalarım, ölçümden önce düzeltildi:
   - test (a) beklenen değerler karışıktı.
   - D maske adları tutarsızdı ("gb" / "gb_n").
   - K11 sembol sırası ofseti kullanıyordu; cikis_gunu'na çevrildi.
   - CSV yazımında ölü kod vardı.
   - adlar takvim kodu karışıktı.
   - Bootstrap bellek bölüğü küçültüldü.
4. pyflakes kalıntıları zararsız: kc_isaret içinde kullanılmayan gzip içe aktarması, kc_kos içinde kullanılmayan IS değişkeni.
5. İleri testte ORIB ve TGL ortak gün yetersizliğinden, AHT ve MITI veri yokluğundan birleştirilemedi (4 sembol).
6. İleri testte 2026-09-15 sonrası 93 bölünme düzeltilmiş fiyatta kalıyor. Fiyat sırası özelliğine az sızıntı olabilir (getiri etkilenmez).
