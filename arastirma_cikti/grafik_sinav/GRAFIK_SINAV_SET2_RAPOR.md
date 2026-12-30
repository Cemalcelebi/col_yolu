# GRAFİK SINAVI SET 2 RAPORU (30 Aralık 2026; EK 4)

Hangi sayfanın hangi sınıf olduğu bu raporda YOKTUR. Anahtar scratchpad'dedir (set2_anahtar.csv); yalnız kodla toplu denetlendi, satırları görüntülenmedi.

## BİLANÇO ŞARTI
| adım | hisse-ay |
|---|---|
| set 1'in aday tablosu (bütün öteki şartlar geçilmiş) | 1.550 |
| bilançosuna 10 işlem günü ya da az kaldığı için elenen | 411 (bunun 41 tanesinde bilanço karar gününde dosyalanmış) |
| sonraki bilanço günü bulunamadığı için elenen | 2 |
| kalan | 1.137 (256 şirket) |
| set 1'deki 40 şirkete ait, çıkarılan | 247 |
| seçim havuzu | 890 (217 şirket) |

Bilanço günü = SEC'te 8-K madde 2.02, 10-Q ya da 10-K dosyalama günü (hangisi erkense).

## NÜFUS PAYLARI (bilanço şartından sonra kalan 1.137 satır; 60 işlem günü, kapanışla)
Önce +%20 %33,8, önce -%20 %23,0, hiçbiri %43,2. Elenen bilançoya yakın satırlarda %34,5 / %22,4 / %43,1: 60 günlük paylar hemen hemen aynı.
Ortanca getiri: 15 gün %0,2, 60 gün %1,1, 120 gün %2,3.

| yıl | bilançoya yakın elenen | kalan | önce +%20 | önce -%20 | hiçbiri |
|---|---|---|---|---|---|
| 2020 | 45 | 141 | %51,1 | %18,4 | %30,5 |
| 2021 | 59 | 198 | %28,3 | %12,6 | %59,1 |
| 2022 | 57 | 158 | %32,3 | %27,9 | %39,9 |
| 2023 | 81 | 223 | %32,3 | %20,6 | %47,1 |
| 2024 | 60 | 165 | %29,1 | %26,1 | %44,9 |
| 2025 | 99 | 203 | %30,0 | %32,0 | %37,9 |
| 2026 | 10 | 49 | %49,0 | %26,5 | %24,5 |

## SEÇİM
Tohum 20261231; 274 yükselen ve 195 düşen uygun satırdan 20 + 20; 40 ayrı şirket, set 1 ile ortak şirket yok; yıl başına her sınıftan en çok 3 (2020 - 2026). Eş ortalamaları bilanço şartından sonra kalan hisselerden yeniden hesaplandı.

## DENETİM
- Kesme testi: 20 satır (10'u set 2 havuzundan, 10'u şartları geçmeyenlerden); satır farkı 0; aynı günlerin 26.453 satırında fark 0; grafik serisi farkı 0. Bilanço şartı bu testin dışındadır: tanımı gereği karar gününden sonraki dosyalama tarihine bakar (EK 4: takvim önceden bilinir).
- Seçilen 40 satırda bilanço şartı ham SEC kaydından ayrı kodla sınandı: pencerede bilanço 0 / 40.
- Bağımsız kaynak (Nasdaq bilanço takvimi, Aralık 2022'den sonrası): seçilenlerin bu döneme düşen 23'ünde ve seçim havuzunun 515 satırında pencerede bilanço 0. Takvimde adı hiç bulunmayan hisse ayrıca sayılmadı; daha eski satırlar bu kaynakla sınanamadı.
- Sınıf, r15 ve r60 ham fiyattan ayrı kodla: 40 / 40 tuttu.
- PDF metninde hisse kodu ve yıl arandı: 0.
- Set 1 korunuyor: PDF yeni kodla geçici yola yeniden üretildi, sha256 aynı; seçim yeniden koşuldu, anahtar birebir aynı.

## SAPMA
1. Karar gününün kendisinde dosyalanan bilanço da elendi (41 satır). EK 4 'karar gününden sonraki' diyor; eldeki kayıtta yalnız gün var, saat yok: kapanıştan sonra dosyalanan bilanço ertesi gün boşluk yapar.
2. 'Kabul günü' yerine SEC dosyalama günü kullanıldı (kabul saati veride yok).
3. Geçmişte gerçekleşen dosyalama günü kullanıldı; o gün şirketin ilan ettiği takvim değil. Bilançoyu 2.02 maddesi olmadan duyuran şirkette gün, 10-Q / 10-K gününe kayar.
4. Set 1'in bütün sapmaları aynen geçerli (GRAFIK_SINAV_SET1_RAPOR.md); en önemlisi: 'temel iyi' gelir ve faaliyet kârıyla değil işletme nakit akışıyla ölçüldü, haber metni okunmadı.

## HATA
Bu sette yeni hata bulunmadı.

## KÖRLÜK NOTU
İşaretler commit edilmeden set2_anahtar.csv, aday.pkl ve `kur --set 2` çıktısı açılmamalı.
