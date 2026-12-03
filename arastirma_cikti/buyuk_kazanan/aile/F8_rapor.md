# F8 — TAKVİM, BİLDİRİM, İÇERİDEN ALIM (keşif tablosu; 3 Aralık 2026)

Kod: aile/F8_bildirim.py (onliste / denetim / degerlendir). Ön liste: onliste/F8_onliste.json (25 özellik, sha e7a02a7a9246, 09:13:40 UTC; değerlendirme 09:15 UTC).
Test sayısı 36 (11 özellik 'iki' yön). Gelecek testi: 25 / 25 geçti (kesikler 2018-12-31, 2021-06-30, 2023-12-29). Özellik sütunları /root/.kasa/ham/bk/ozellik/F8.pkl.
Veri: sec_bildirim (form, items, yayin), k30_alim (Form 4 açık piyasa alımı, >= 10.000 USD), k28_bilanco (yalnız 'surpriz'); bilanço tepkisi fiyat matrisinden.
Bilanço olayı = 8-K madde 2.02 ∪ 10-Q / 10-K günleri, küme başından > 50 gün = yeni olay. Bu tablo keşif tablosudur, sonuç değildir.

## Tablo (rüzgâr olayları, birleşik; NET puan; K1 / K2 = KAT / NET; kontrol = kontrol örnekleminde KAT / NET; S = ön kapılar S1_on S2 S3 S4)

| özellik | yön | dolu % | UÇ n | P(BK) UÇ/dışı % | KAT | p_KAT | P(BKy) UÇ/dışı % | NET | p_NET | OYN-KAT | K1 | K2 | ort fark UÇ/dışı % | ortanca r60 UÇ/dışı % | kontrol | S |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| m302_90 | yuksek | 98,5 | 574 | 9,9/3,8 | 2,62 | 0,000 | 8,9/4,9 | 2,1 | 0,145 | 1,67 | 1,80/-1,8 | 3,57/8,8 | 4,2/0,4 | 2,7/1,5 | 2,72/2,1 | 14 |
| nt_365 | dusuk | 97,0 | 10870 | 4,0/8,3 | 0,48 | 1,000 | 4,8/10,7 | 1,7 | 0,280 | 0,82 | 0,71/7,6 | 0,40/-5,9 | 0,4/7,1 | 1,6/0,0 | 0,38/1,5 | - |
| n8k_90 | yuksek | 98,5 | 2232 | 5,1/3,9 | 1,32 | 0,006 | 5,0/5,1 | 1,3 | 0,030 | 1,21 | 1,29/1,0 | 1,37/1,9 | 1,8/0,3 | 1,5/1,5 | 1,16/0,6 | 1234 |
| m7801_90 | dusuk | 98,5 | 1852 | 4,1/4,1 | 1,00 | 0,500 | 4,2/5,2 | 1,0 | 0,233 | 0,99 | 1,46/3,1 | 0,40/-4,3 | -0,6/0,8 | 2,2/1,5 | 1,07/1,1 | - |
| m7801_90 | yuksek | 98,5 | 2120 | 4,9/3,9 | 1,24 | 0,011 | 5,2/5,1 | 0,8 | 0,147 | 1,13 | 1,17/0,6 | 1,37/1,2 | 1,2/0,4 | 1,4/1,6 | 1,07/0,8 | 134 |
| bilanco_sonrasi_20g | yuksek | 90,3 | 3413 | 4,0/4,2 | 0,96 | 0,577 | 4,5/5,4 | 0,7 | 0,266 | 0,99 | 1,44/2,5 | 0,51/-2,9 | 1,0/0,5 | 3,0/1,0 | 1,09/0,8 | - |
| arz_90 | dusuk | 98,5 | 9447 | 4,0/4,6 | 0,87 | 0,884 | 4,9/6,1 | 0,6 | 0,195 | 1,06 | 0,96/1,2 | 0,78/-0,5 | 0,8/-0,4 | 1,6/1,1 | 0,84/-0,0 | 4 |
| m502_90 | yuksek | 98,5 | 4462 | 4,1/4,1 | 1,02 | 0,427 | 4,8/5,3 | 0,6 | 0,163 | 0,99 | 1,14/1,3 | 0,91/-0,8 | 0,9/0,3 | 1,6/1,5 | 0,99/-0,4 | 1 |
| sikinti_90 | dusuk | 98,5 | 11242 | 4,0/13,9 | 0,29 | 1,000 | 5,0/15,3 | 0,5 | 0,456 | 0,47 | 0,56/7,7 | 0,20/-9,9 | 0,3/20,2 | 1,6/-3,8 | 0,24/-8,1 | - |
| m101_90 | yuksek | 98,5 | 3036 | 5,0/3,8 | 1,31 | 0,010 | 5,6/4,9 | 0,5 | 0,266 | 1,12 | 1,31/0,3 | 1,39/0,8 | 1,5/0,2 | 2,0/1,4 | 1,19/0,7 | 134 |
| gun_son_rapor | dusuk | 90,2 | 2066 | 4,4/4,1 | 1,07 | 0,293 | 5,0/5,2 | 0,5 | 0,284 | 1,00 | 1,00/0,3 | 1,16/0,8 | 0,7/0,7 | 1,7/1,7 | 1,44/1,6 | 1 |
| siklik_oran | dusuk | 96,4 | 2228 | 4,5/4,0 | 1,14 | 0,142 | 5,2/4,9 | 0,3 | 0,359 | 1,09 | 0,85/-0,8 | 1,55/2,4 | 1,3/0,5 | 1,8/1,6 | 1,20/-0,8 | 14 |
| bilanco_bosluk_yukari | yuksek | 87,8 | 4611 | 3,9/4,2 | 0,92 | 0,794 | 4,6/5,2 | 0,2 | 0,339 | 0,96 | 1,17/1,1 | 0,66/-1,5 | 0,5/0,8 | 2,1/1,6 | 0,94/0,7 | - |
| siklik_oran | yuksek | 96,4 | 2231 | 4,5/4,0 | 1,13 | 0,144 | 5,2/4,9 | 0,2 | 0,402 | 1,05 | 1,25/0,6 | 0,99/-0,6 | 1,4/0,4 | 1,8/1,6 | 1,06/0,1 | 14 |
| gun_sonraki_bilanco | yuksek | 90,3 | 2119 | 5,5/3,8 | 1,44 | 0,010 | 6,6/4,8 | -0,1 | 0,536 | 1,21 | 1,52/-1,0 | 1,34/1,7 | 1,3/0,5 | 1,5/1,8 | 1,64/0,2 | 14 |
| gun_sonraki_bilanco | dusuk | 90,3 | 2070 | 3,7/4,2 | 0,88 | 0,857 | 4,9/5,2 | -0,3 | 0,626 | 0,99 | 0,85/-1,0 | 0,92/1,2 | -0,1/0,9 | 1,3/1,8 | 0,92/0,4 | - |
| iceriden_tutar_180 (yalnız K2) | yuksek | 41,2 | 898 | 6,5/4,2 | 1,53 | 0,015 | 8,4/5,8 | -0,3 | 0,569 | 1,22 | 2,01/-2,5 | 1,50/0,3 | 2,5/1,8 | -1,5/-0,1 | 1,23/0,5 | 14 |
| bilanco_tepki | dusuk | 87,8 | 2023 | 5,6/3,7 | 1,52 | 0,000 | 6,9/4,5 | -0,5 | 0,700 | 1,06 | 1,58/0,1 | 1,45/-1,5 | 1,3/0,5 | 1,7/1,9 | 1,60/0,2 | 14 |
| sikinti_90 | yuksek | 98,5 | 137 | 13,9/4,0 | 3,48 | 0,000 | 15,3/5,0 | -0,5 | 0,544 | 2,13 | 1,77/-7,7 | 5,03/9,9 | 20,2/0,3 | -3,8/1,6 | 4,25/8,1 | 14 |
| gun_son_rapor | yuksek | 90,2 | 2084 | 3,5/4,3 | 0,80 | 0,891 | 4,8/5,2 | -0,5 | 0,700 | 0,93 | 0,77/-1,5 | 0,85/1,5 | 0,3/0,8 | 1,9/1,6 | 0,79/-0,5 | - |
| k28_surpriz (yalnız K2) | yuksek | 25,1 | 585 | 5,1/5,0 | 1,03 | 0,440 | 5,3/4,6 | -0,5 | 0,653 | 0,75 | -/- | 1,03/-0,5 | 1,2/2,0 | 1,8/1,4 | 1,23/-1,1 | 1 |
| m502_90 | dusuk | 98,5 | 6917 | 4,1/4,1 | 0,98 | 0,573 | 5,3/4,8 | -0,6 | 0,837 | 1,01 | 0,88/-1,3 | 1,10/0,8 | 0,3/0,9 | 1,5/1,6 | 1,01/0,4 | 4 |
| arz_90 | yuksek | 98,5 | 1932 | 4,6/4,0 | 1,15 | 0,116 | 6,1/4,9 | -0,6 | 0,805 | 0,94 | 1,05/-1,2 | 1,28/0,5 | -0,4/0,8 | 1,1/1,6 | 1,19/0,0 | 1 |
| bilanco_sonrasi_20g | dusuk | 90,3 | 7009 | 4,2/4,0 | 1,04 | 0,423 | 5,4/4,5 | -0,7 | 0,734 | 1,01 | 0,69/-2,5 | 1,97/2,9 | 0,5/1,0 | 1,0/3,0 | 0,92/-0,8 | 14 |
| n8k_30 | yuksek | 98,7 | 1996 | 4,1/4,1 | 0,99 | 0,533 | 5,7/5,0 | -0,8 | 0,762 | 0,94 | 1,26/1,3 | 0,67/-5,2 | -0,3/0,7 | 0,6/1,7 | 0,92/0,0 | - |
| bilanco_bosluk_hacim | yuksek | 87,7 | 2601 | 3,7/4,2 | 0,86 | 0,869 | 5,2/4,9 | -0,9 | 0,907 | 0,86 | 1,11/-0,4 | 0,57/-1,7 | 0,6/0,7 | 2,1/1,8 | 0,95/-0,1 | - |
| iceriden_180 (yalnız K2) | yuksek | 41,2 | 1126 | 6,0/4,2 | 1,40 | 0,032 | 8,3/5,7 | -0,9 | 0,712 | 1,10 | 1,92/-2,8 | 1,43/-0,0 | 2,9/1,7 | -1,1/-0,1 | 1,14/0,0 | 14 |
| ortak_13g_180 | yuksek | 98,3 | 3861 | 4,9/3,7 | 1,34 | 0,009 | 6,5/4,3 | -0,9 | 0,856 | 0,93 | 1,47/0,2 | 1,20/-3,3 | 0,3/0,7 | 0,4/2,1 | 1,13/-1,2 | 1 |
| iceriden_90 (yalnız K2) | yuksek | 44,0 | 735 | 5,3/4,2 | 1,26 | 0,163 | 8,0/6,0 | -1,0 | 0,700 | 0,98 | 1,21/0,7 | 1,32/-1,3 | 2,3/1,6 | -1,9/-0,8 | 1,01/-0,7 | 1 |
| iceriden_alici_180 (yalnız K2) | yuksek | 41,2 | 907 | 6,4/4,2 | 1,51 | 0,020 | 8,9/5,7 | -1,1 | 0,716 | 1,18 | 1,82/-6,0 | 1,47/-0,2 | 2,4/1,8 | -1,1/-0,1 | 1,22/0,4 | 14 |
| bilanco_60g | yuksek | 90,3 | 6510 | 3,9/4,6 | 0,85 | 0,755 | 5,4/4,7 | -1,4 | 0,882 | 0,87 | 0,73/-1,5 | 1,03/-1,2 | 0,3/1,3 | 0,7/3,4 | 0,94/0,1 | - |
| arz_365_gun | yuksek | 97,0 | 2169 | 4,7/4,0 | 1,17 | 0,066 | 6,7/4,5 | -1,6 | 0,968 | 0,98 | 1,22/-1,1 | 1,13/-2,5 | -0,0/0,8 | 1,5/1,7 | 1,35/-0,7 | 1 |
| nt_365 | yuksek | 97,0 | 327 | 8,3/4,0 | 2,07 | 0,000 | 10,7/4,8 | -1,7 | 0,720 | 1,22 | 1,42/-7,6 | 2,49/5,9 | 7,1/0,4 | 0,0/1,6 | 2,60/-1,5 | 14 |
| ortak_13d_180 | yuksek | 98,3 | 496 | 7,3/4,0 | 1,83 | 0,000 | 9,9/4,8 | -1,7 | 0,834 | 1,22 | 1,53/-2,9 | 2,37/0,8 | -0,1/0,6 | -1,5/1,7 | 1,38/-4,1 | 14 |
| bilanco_tepki | yuksek | 87,8 | 2023 | 4,9/3,9 | 1,26 | 0,015 | 7,2/4,4 | -1,8 | 0,978 | 0,84 | 1,30/-2,0 | 1,21/-1,5 | 0,9/0,6 | 1,3/1,9 | 1,45/-0,8 | 1 |
| m302_90 | dusuk | 98,5 | 10805 | 3,8/9,9 | 0,38 | 1,000 | 4,9/8,9 | -2,1 | 0,855 | 0,60 | 0,56/1,8 | 0,28/-8,8 | 0,4/4,2 | 1,5/2,7 | 0,37/-2,1 | - |

Yalnız K2 özellikleri (§13 S3: K2 yarıları, giriş yılı; KAT / NET puan): iceriden_tutar_180 2023 1,58/+0,3, 2024 1,43/+0,4; iceriden_alici_180 1,59/-0,1, 1,32/-0,4;
iceriden_180 1,45/-0,3, 1,40/+0,3; iceriden_90 1,39/-1,9, 1,24/-0,7; k28_surpriz 1,32/+0,4, 0,75/-1,2. (Birleşik satırlar 2022 ikinci yarısı K1 olaylarını da içerir.)

## Üç liste
- NET'e göre en güçlü 5: m302_90 yuksek (+2,1; p 0,145; K1 NET -1,8), nt_365 dusuk (+1,7; UÇ = NT'siz %97), n8k_90 yuksek (+1,3; p 0,030; dört ön kapı), m7801_90 dusuk (+1,0), m7801_90 yuksek (+0,8; p 0,147).
- İki kuyruğu birden büyütenler (KAT > 1, NET <= 0): sikinti_90 (KAT 3,48), nt_365 (2,07), ortak_13d_180 (1,83), iceriden_tutar_180 (1,53), bilanco_tepki dusuk (1,52) ve yuksek (1,26), iceriden_alici_180 (1,51), gun_sonraki_bilanco yuksek (1,44), iceriden_180 (1,40), ortak_13g_180 (1,34), iceriden_90 (1,26), arz_365_gun (1,17), arz_90 yuksek (1,15), bilanco_sonrasi_20g dusuk (1,04), k28_surpriz (1,03).
- Hiçbir şey göstermeyenler (KAT p > 0,10 ya da <= 1 VE NET p > 0,10 ya da <= 0): gun_son_rapor (iki yön), gun_sonraki_bilanco dusuk, bilanco_60g, bilanco_sonrasi_20g (iki yön), n8k_30, m502_90 (iki yön), m7801_90 dusuk, sikinti_90 dusuk, arz_90 (iki yön), nt_365 dusuk, siklik_oran (iki yön), iceriden_90, bilanco_bosluk_yukari, bilanco_bosluk_hacim, k28_surpriz, m302_90 dusuk.
- Betimleme: bilanço tepkisinin iki ucu da (en düşük ve en yüksek %20) P(BK)'yi ve P(BKy)'yi birlikte artırıyor; boşluk / boşluk + hacim ikilileri P(BK)'yi artırmıyor (KAT 0,92 / 0,86).

## Kapsama (dolu pay; rüzgâr K1 / K2, kontrol K1 / K2)
- SEC başvuru özellikleri: %95-99 (siklik_oran 95,3 / 98,6; 98,7 / 98,7). Periyodik / bilanço takvimi: 90,0 / 90,7; 91,8 / 91,2 (yabancı ihraççı 20-F / 40-F NaN).
- Bilanço tepkisi / boşluk: 87,6 / 88,0; 89,6 / 87,8. İçeriden alım: K1 11,7-15,9 (yalnız 2022 ikinci yarısı), K2 100 (iki grupta). k28_surpriz: K1 0, K2 75,1 / 75,6.
- Ek ayrıntı (yüzdelikler, elle hesap, K10): aile/F8_denetim.json.

## Kapsanamayan web hipotezleri
- H13 açığa satış yoğunluğu: veri yok. H20 kurumsal sahip sayısı (13F): veri yok (ortak_13g_180 yalnız vekil). H14 fırsatçı / rutin içeriden alım ayrımı: 3 yıllık geçmiş gerekir, k30 2022'de başlar; yalnız toplam alım ölçüldü.

## KONTROL LİSTESİ
- K1 EVET: eşli fark ve kontrol örneklemi bk_ortak'tan; özellik kontrol olaylarında da hesaplandı (kapsama yukarıda). K2 EVET: gelecek testi 25/25; yan tablolarda searchsorted(t, 'right') ile yalnız yayin <= t; matriste yalnız e+1 <= t_i satırları; geçerlilik sabit başlangıç tarihleriyle (k30 2022-01-01, k28 2022-12-01) ve sembolün <= t ilk başvurusuyla.
- K3 EVET: matris geçersiz barları NaN; C[e+1] geçersizse tepki NaN. K4 EVET: olaylar bk_ortak (60 gün tekil); 8-K sayıları başvuru başına, arz ayrı gün. K5 UYGULANMAZ (giriş bk_ortak). K6 EVET: tek fiyat kipi; k30 'deger' USD.
- K7 EVET: borsadan silinen yok (§9); BKy eksik, NET yukarı yanlı okunur. K8 EVET: UÇ n en küçük 137 (sikinti_90); yalnız K2 özellikleri işaretli. K9 EVET: ön liste değerlendirmeden 2 dk önce, bir kez.
- K10 EVET: 5 rastgele 8-K satırı (AMRN 2018-01-04 '2.02,9.01'; PCAR 2020-10-20 '2.02,9.01'; FHN 2015-04-17 '2.02,7.01,8.01,9.01'; CNC 2017-12-14 '1.01,2.03,5.02,7.01,9.01'; COHN 2021-06-25 '8.01') ayrıştırma doğru; regex ile virgül bölme ayrıştırması 2015+ bütün 8-K'larda 0 fark (1.01, 2.02, 3.02, 5.02).
- K11 EVET: 5 olayda 6 özellik ve 3 olayda bilanço özellikleri ayrı pandas koduyla aynı; n8k_90, m302_90, iceriden_tutar_180 KAT / NET (birleşik, K1, K2) bağımsız kodla birebir. K12 EVET: yalnız betimleme. K13 EVET: yasak dosyalara dokunulmadı, commit yok, e-posta / yol taraması temiz. K14 UYGULANMAZ.

## HATA
1. Kendi tanımım (sonuçtan önce görüldü, değiştirilmedi): gun_sonraki_bilanco, son 365 günde ilk bilanço olayı bulunan (kısa geçmişli, yeni halka arz) hissede tahmini bir sonraki bilanço yerine 'ilk raporun yıldönümünü' verir (örnek RYAN 2022-04-06: 148 gün). Etkilenen 904 / 23.108 olay; bilanco_60g de etkilenir.
2. Kendi kodum: bilanco_tepki için olay satırı e >= 21 şartı formülde yazılı değil (hacim penceresi dizin koruması); yalnız 2015 Haziran-Temmuz olaylarını etkiler, keşif olaylarında etkisi yok.
3. Veri: k28_bilanco 'giris' sütununda kesikten (2025-03-31) sonraki gün var (2025-04-01); bu ailede kullanılmadı, geleceğe ait bilgi değil (takvim günü) ama paket kesiği dışı değer.
4. Veri: k30_alim >= 10.000 USD alımlarla sınırlı (en küçük 10.000); A1 sütunu her satırda True. A1-A5 anlamı envanterde yok, kullanılmadı.
5. bk_ortak'ta hata bulunmadı.
