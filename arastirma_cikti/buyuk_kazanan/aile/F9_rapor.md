# F9 — PİYASA REJİMİ VE OLAY KÜMESİ (keşif tablosu; sonuç değildir)

Kod: aile/F9_rejim.py (sha256 f1da03b05e4c21af…). Ön liste: onliste/F9_onliste.json (24 özellik; yazım 2026-12-03 09:12:20 UTC, ilk değerlendirme 09:12:46). Gelecek testi: 24 / 24 geçti (3 kesik). Test: 42 (20 sürekli özellik x 2 yön + 2 ikili). yil_ay ve ocak değerlendirilmedi (ay içinde sabit; ÖLÇÜ UYGUN DEĞİL).

**Etkin örneklem:** bütün özellikler zaman düzeyinde (aynı gün bütün olaylarda aynı). Bağımsız birim ay sayısıdır: rüzgâr olaylarında 109 ay (K1 85, K2 24-25); olay sayısı (11.557) değil. Rüzgâr olayları ay başına ortanca 16 farklı günde (en az 1, en çok 23). §5 ay içi sıra burada 'aynı ay içindeki günler arasında' karşılaştırmadır: soru 'ayın hangi günlerinde gelen rüzgâr olayı' biçimine iner. İkili özellikler (panik, faiz_artis60) ay içinde sıralanmaz; UÇ sınıfın kendisi olduğu için aylar ARASI karşılaştırmadır (panik ay içinde yalnız 19 / 104 ayda değişiyor; faiz_artis60 39 / 109).
Ay içi varyans payı (rüzgâr olaylarında, toplam varyansa oranı): gen_zirve250 0,46; gen_dip250 0,36; piy_r20 0,28; piy_oyn_deg 0,22; ruz_pay 0,20; gen_sma50 0,18; … piy_oyn60 0,03; piy_r500 0,02. Payı küçük olanlarda ay içi sıra küçük günlük kıpırtıyı sıralar.

## Tablo (NET'e göre sıralı; P yüzde; fark ve r60 oran)

| özellik | yön | dolu % | UÇ n | P(BK) UÇ / dışı % | KAT | p_KAT | P(BKy) UÇ / dışı % | NET | p_NET | OYN-KAT | K1 KAT / NET | K2 KAT / NET | ort. fark UÇ / dışı | ortanca r60 UÇ / dışı | kontrol KAT / NET |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| faiz_artis60 | dusuk | 100,0 | 5004 | 4,8 / 3,5 | 1,37 | 0,117 | 4,3 / 5,7 | 0,027 | 0,051 | 1,25 | 1,03 / 0,022 | 1,83 / 0,035 | 0,013 / -0,000 | 0,021 / 0,012 | 1,16 / 0,020 |
| gen_sma50 | dusuk | 100,0 | 2282 | 4,7 / 3,9 | 1,20 | 0,155 | 3,7 / 5,4 | 0,025 | 0,009 | 1,40 | 1,18 / 0,021 | 1,24 / 0,033 | 0,024 / 0,001 | 0,035 / 0,010 | 1,25 / 0,023 |
| piy_oyn20 | yuksek | 100,0 | 2320 | 4,8 / 3,9 | 1,22 | 0,131 | 3,8 / 5,4 | 0,025 | 0,016 | 1,27 | 1,42 / 0,022 | 0,97 / 0,030 | 0,019 / 0,002 | 0,026 / 0,012 | 1,15 / 0,016 |
| gen_sma200 | dusuk | 99,8 | 2226 | 4,6 / 4,0 | 1,15 | 0,222 | 3,7 / 5,4 | 0,023 | 0,017 | 1,32 | 1,22 / 0,022 | 1,05 / 0,025 | 0,020 / 0,002 | 0,035 / 0,010 | 1,14 / 0,017 |
| piy_r250 | dusuk | 97,3 | 2258 | 4,3 / 4,0 | 1,07 | 0,319 | 3,8 / 5,6 | 0,020 | 0,007 | 1,25 | 1,18 / 0,015 | 0,93 / 0,031 | 0,010 / 0,003 | 0,025 / 0,009 | 1,35 / 0,030 |
| piy_r60 | dusuk | 100,0 | 2280 | 4,4 / 4,0 | 1,10 | 0,246 | 3,8 / 5,4 | 0,020 | 0,014 | 1,20 | 1,12 / 0,018 | 1,08 / 0,025 | 0,013 / 0,004 | 0,030 / 0,012 | 1,12 / 0,018 |
| petrol_deg60 | dusuk | 100,0 | 2190 | 4,0 / 4,1 | 0,98 | 0,570 | 3,5 / 5,5 | 0,019 | 0,008 | 1,10 | 0,95 / 0,014 | 1,05 / 0,029 | 0,002 / 0,006 | 0,022 / 0,014 | 1,08 / 0,003 |
| sicak50 | dusuk | 100,0 | 2312 | 4,4 / 4,0 | 1,08 | 0,332 | 3,8 / 5,4 | 0,019 | 0,032 | 1,22 | 1,22 / 0,025 | 0,92 / 0,007 | 0,012 / 0,004 | 0,033 / 0,010 | 1,11 / 0,011 |
| gen_dip250 | yuksek | 98,7 | 2250 | 4,4 / 4,0 | 1,11 | 0,274 | 4,0 / 5,4 | 0,018 | 0,038 | 1,25 | 1,26 / 0,020 | 0,94 / 0,015 | 0,003 / 0,005 | 0,028 / 0,010 | 1,33 / 0,023 |
| gen_zirve250 | dusuk | 98,7 | 2236 | 4,7 / 3,9 | 1,19 | 0,128 | 4,3 / 5,3 | 0,018 | 0,041 | 1,24 | 1,25 / 0,016 | 1,13 / 0,021 | 0,024 / 0,000 | 0,032 / 0,008 | 1,20 / 0,021 |
| piy_dd250 | dusuk | 98,7 | 2316 | 4,4 / 3,9 | 1,13 | 0,198 | 4,3 / 5,4 | 0,016 | 0,038 | 1,22 | 1,13 / 0,010 | 1,14 / 0,028 | 0,020 / 0,001 | 0,032 / 0,008 | 1,25 / 0,024 |
| faiz_deg60 | dusuk | 100,0 | 2210 | 4,3 / 4,1 | 1,05 | 0,383 | 4,0 / 5,3 | 0,016 | 0,039 | 1,17 | 1,10 / 0,015 | 1,01 / 0,017 | -0,001 / 0,007 | 0,015 / 0,015 | 1,10 / 0,000 |
| piy_r20 | dusuk | 100,0 | 2243 | 3,9 / 4,1 | 0,95 | 0,648 | 3,7 / 5,4 | 0,014 | 0,059 | 1,06 | 0,95 / 0,014 | 0,95 / 0,015 | 0,017 / 0,003 | 0,029 / 0,011 | 1,10 / 0,019 |
| piy_oyn_deg | yuksek | 100,0 | 2343 | 4,7 / 3,9 | 1,20 | 0,157 | 4,6 / 5,2 | 0,014 | 0,132 | 1,25 | 1,41 / 0,018 | 0,93 / 0,007 | 0,014 / 0,003 | 0,026 / 0,012 | 1,01 / 0,007 |
| kesit_std20 | yuksek | 100,0 | 2302 | 4,6 / 4,0 | 1,16 | 0,129 | 4,5 / 5,2 | 0,014 | 0,072 | 1,21 | 1,29 / 0,019 | 1,00 / 0,003 | -0,002 / 0,007 | 0,020 / 0,015 | 0,93 / 0,003 |
| kucuk_buyuk60 | dusuk | 100,0 | 2221 | 4,3 / 4,0 | 1,07 | 0,322 | 4,2 / 5,3 | 0,014 | 0,096 | 1,19 | 1,31 / 0,014 | 0,78 / 0,013 | 0,004 / 0,006 | 0,019 / 0,015 | 1,05 / 0,002 |
| piy_r500 | dusuk | 91,8 | 2176 | 4,2 / 4,3 | 0,99 | 0,538 | 4,4 / 5,7 | 0,013 | 0,098 | 1,08 | 1,02 / 0,014 | 0,95 / 0,010 | 0,010 / 0,004 | 0,026 / 0,008 | 1,19 / 0,016 |
| ruz_sektor_n | dusuk | 100,0 | 1979 | 4,2 / 4,1 | 1,04 | 0,396 | 4,5 / 5,2 | 0,008 | 0,241 | 1,04 | 0,97 / -0,006 | 1,12 / 0,034 | 0,021 / 0,002 | 0,026 / 0,014 | 1,13 / 0,011 |
| ruz_yeni20 | yuksek | 100,0 | 2184 | 4,0 / 4,1 | 0,97 | 0,578 | 4,8 / 5,2 | 0,003 | 0,408 | 1,03 | 0,93 / 0,004 | 1,04 / -0,001 | 0,020 / 0,002 | 0,026 / 0,013 | 0,91 / -0,010 |
| ruz_pay | dusuk | 100,0 | 2222 | 4,1 / 4,1 | 0,99 | 0,536 | 4,9 / 5,1 | 0,002 | 0,424 | 1,04 | 1,07 / -0,001 | 0,88 / 0,008 | 0,010 / 0,004 | 0,032 / 0,012 | 1,21 / 0,010 |
| ruz_yeni20 | dusuk | 100,0 | 2392 | 3,4 / 4,3 | 0,80 | 0,966 | 4,7 / 5,2 | -0,004 | 0,671 | 0,85 | 0,77 / -0,014 | 0,87 / 0,017 | -0,009 / 0,009 | 0,007 / 0,017 | 1,18 / 0,006 |
| gen_zirve250 | yuksek | 98,7 | 2221 | 4,2 / 4,0 | 1,06 | 0,417 | 5,7 / 5,0 | -0,004 | 0,609 | 1,10 | 0,68 / -0,023 | 1,72 / 0,036 | 0,015 / 0,002 | 0,009 / 0,015 | 0,80 / -0,017 |
| piy_oyn60 | yuksek | 100,0 | 2099 | 4,0 / 4,1 | 0,99 | 0,537 | 5,4 / 5,0 | -0,005 | 0,654 | 1,04 | 0,86 / -0,028 | 1,22 / 0,047 | 0,004 / 0,006 | 0,020 / 0,015 | 0,93 / 0,007 |
| kesit_std20 | dusuk | 100,0 | 2245 | 3,1 / 4,3 | 0,72 | 0,978 | 4,5 / 5,2 | -0,005 | 0,693 | 0,82 | 0,80 / -0,006 | 0,63 / -0,001 | 0,000 / 0,007 | 0,007 / 0,017 | 1,10 / -0,001 |
| faiz_deg60 | yuksek | 100,0 | 2300 | 3,5 / 4,2 | 0,83 | 0,908 | 4,9 / 5,1 | -0,005 | 0,714 | 0,85 | 0,71 / -0,012 | 1,00 / 0,008 | 0,011 / 0,004 | 0,024 / 0,013 | 1,05 / -0,006 |
| kucuk_buyuk60 | yuksek | 100,0 | 2214 | 3,8 / 4,2 | 0,92 | 0,686 | 5,3 / 5,0 | -0,006 | 0,709 | 0,94 | 0,88 / -0,005 | 1,01 / -0,008 | 0,005 / 0,006 | 0,025 / 0,013 | 0,83 / 0,005 |
| ruz_pay | yuksek | 100,0 | 2313 | 3,5 / 4,3 | 0,81 | 0,891 | 5,1 / 5,1 | -0,008 | 0,770 | 0,85 | 0,78 / 0,001 | 0,92 / -0,026 | -0,015 / 0,011 | 0,007 / 0,018 | 0,82 / -0,011 |
| petrol_deg60 | yuksek | 100,0 | 2118 | 3,7 / 4,2 | 0,88 | 0,786 | 5,3 / 5,0 | -0,008 | 0,806 | 0,90 | 0,74 / -0,021 | 1,10 / 0,019 | 0,021 / 0,002 | 0,014 / 0,015 | 1,00 / -0,003 |
| panik | yuksek | 97,3 | 2636 | 4,2 / 4,0 | 1,03 | 0,460 | 6,0 / 5,0 | -0,009 | 0,657 | 0,64 | 1,45 / 0,006 | 0,50 / -0,077 | -0,003 / 0,007 | 0,001 / 0,015 | 1,07 / -0,002 |
| piy_r20 | yuksek | 100,0 | 2145 | 4,0 / 4,1 | 0,97 | 0,573 | 5,8 / 4,9 | -0,010 | 0,812 | 1,06 | 1,00 / -0,023 | 0,98 / 0,021 | 0,015 / 0,003 | 0,005 / 0,017 | 0,90 / -0,012 |
| piy_r500 | yuksek | 91,8 | 2036 | 3,2 / 4,5 | 0,72 | 0,972 | 5,3 / 5,5 | -0,011 | 0,845 | 0,78 | 0,69 / -0,021 | 0,79 / 0,012 | -0,001 / 0,007 | 0,004 / 0,014 | 0,85 / -0,017 |
| piy_oyn20 | dusuk | 100,0 | 2338 | 3,4 / 4,3 | 0,79 | 0,968 | 5,3 / 5,0 | -0,012 | 0,916 | 0,82 | 0,81 / -0,013 | 0,78 / -0,012 | 0,004 / 0,006 | 0,008 / 0,017 | 0,94 / -0,002 |
| piy_oyn60 | dusuk | 100,0 | 2413 | 3,5 / 4,3 | 0,82 | 0,897 | 5,7 / 4,9 | -0,015 | 0,928 | 0,91 | 1,00 / -0,005 | 0,59 / -0,035 | -0,007 / 0,009 | 0,012 / 0,016 | 1,10 / -0,002 |
| piy_r250 | yuksek | 97,3 | 2085 | 3,9 / 4,1 | 0,94 | 0,647 | 6,3 / 5,0 | -0,015 | 0,887 | 0,97 | 0,89 / -0,033 | 1,01 / 0,018 | 0,008 / 0,004 | 0,007 / 0,014 | 0,90 / -0,018 |
| piy_oyn_deg | dusuk | 100,0 | 2200 | 3,2 / 4,3 | 0,74 | 0,981 | 5,5 / 5,0 | -0,017 | 0,952 | 0,79 | 0,79 / -0,023 | 0,68 / -0,004 | 0,001 / 0,007 | 0,010 / 0,017 | 0,94 / -0,009 |
| ruz_sektor_n | yuksek | 100,0 | 2177 | 2,6 / 4,4 | 0,58 | 1,000 | 5,0 / 5,1 | -0,017 | 0,955 | 0,67 | 0,48 / -0,024 | 0,71 / -0,004 | -0,002 / 0,007 | 0,005 / 0,018 | 0,89 / -0,018 |
| gen_dip250 | dusuk | 98,7 | 1808 | 2,9 / 4,3 | 0,69 | 0,965 | 5,8 / 5,0 | -0,020 | 0,957 | 0,76 | 0,68 / -0,018 | 0,70 / -0,025 | -0,000 / 0,006 | 0,013 / 0,014 | 0,74 / -0,024 |
| gen_sma50 | yuksek | 100,0 | 2235 | 3,4 / 4,3 | 0,79 | 0,943 | 6,0 / 4,9 | -0,020 | 0,981 | 0,84 | 0,80 / -0,023 | 0,80 / -0,014 | -0,003 / 0,008 | -0,003 / 0,019 | 0,93 / -0,023 |
| piy_dd250 | yuksek | 98,7 | 2046 | 3,4 / 4,2 | 0,81 | 0,914 | 6,4 / 4,9 | -0,023 | 0,978 | 0,81 | 0,87 / -0,026 | 0,74 / -0,016 | -0,012 / 0,008 | -0,001 / 0,017 | 0,93 / -0,033 |
| gen_sma200 | yuksek | 99,8 | 2139 | 3,2 / 4,3 | 0,75 | 0,967 | 6,1 / 4,9 | -0,023 | 0,991 | 0,78 | 0,80 / -0,021 | 0,71 / -0,028 | 0,007 / 0,005 | -0,002 / 0,019 | 0,89 / -0,025 |
| sicak50 | yuksek | 100,0 | 2298 | 3,4 / 4,3 | 0,78 | 0,927 | 6,4 / 4,8 | -0,026 | 0,994 | 0,80 | 0,62 / -0,029 | 1,06 / -0,019 | -0,007 / 0,009 | -0,002 / 0,019 | 0,81 / -0,014 |
| piy_r60 | yuksek | 100,0 | 2286 | 3,1 / 4,3 | 0,72 | 0,974 | 6,3 / 4,8 | -0,027 | 0,996 | 0,73 | 0,52 / -0,034 | 1,03 / -0,012 | -0,004 / 0,008 | 0,003 / 0,018 | 0,94 / -0,006 |

## Üç liste
- **NET'e göre en güçlü 5:** faiz_artis60 dusuk (UÇ = faiz 60 günde artmamış; NET 0,027, p 0,051; aylar arası), gen_sma50 dusuk (0,025; p 0,009), piy_oyn20 yuksek (0,025; p 0,016), gen_sma200 dusuk (0,023; p 0,017), piy_r60 dusuk / piy_r250 dusuk (0,020; p 0,014 / 0,007). K1 ve K2'de ikisinde de KAT > 1 ve NET > 0: gen_sma50 d, gen_sma200 d, piy_r60 d, piy_dd250 d, gen_zirve250 d, faiz_deg60 d, faiz_artis60 d, kesit_std20 y (K2 KAT 1,005).
- **İki kuyruğu birden büyütenler (KAT > 1, NET <= 0):** gen_zirve250 yuksek (KAT 1,06; NET -0,004; K1 0,69, K2 1,72), panik (KAT 1,03; NET -0,009; K1 1,45 / K2 0,50; OYN-KAT 0,64).
- **Hiçbir şey göstermeyenler (KAT 0,9-1,1 ve |NET| < 0,01):** piy_r20 y, piy_oyn60 y, ruz_pay d, ruz_yeni20 y, ruz_sektor_n d, kucuk_buyuk60 y, gen_zirve250 y, panik.
- Betimleme: NET'i artı olan 'düşük' yönlerin çoğu aynı şeyi ölçüyor: ay içi sıralar arasında gen_sma50 - piy_dd250 0,85, gen_sma50 - gen_sma200 0,81, piy_r60 - sicak50 0,80 (Spearman). piy_oyn20 öteki ölçülerle ilişkisiz (|rho| <= 0,21). faiz_deg60 ve petrol_deg60 piyasa ölçüleriyle ilişkisiz (|rho| <= 0,31).

## Ek tablo: ay düzeyi betimleme (test değil)
Ay başına rüzgâr olaylarında P(BK) / P(BKy) ile ayın özellik ortalaması arasında Spearman (ay sayısı: hepsi 92-108; K1 68-84; K2 24). Nominal: 108 ayda |rho| ≈ 0,19 rastlantı sınırı (ayların bağımsızlığı varsayımıyla).

| özellik | rho BK hepsi / K1 / K2 | rho BKy hepsi / K1 / K2 |
|---|---|---|
| piy_dd250 | -0,44 / -0,39 / -0,05 | -0,23 / -0,16 / +0,45 |
| kesit_std20 | +0,44 / +0,33 / +0,18 | +0,39 / +0,30 / -0,07 |
| piy_oyn60 | +0,41 / +0,40 / +0,36 | +0,02 / +0,04 / -0,31 |
| ruz_pay | +0,38 / +0,36 / -0,24 | +0,45 / +0,35 / +0,51 |
| piy_r500 | -0,38 / -0,19 / -0,04 | -0,03 / +0,19 / +0,43 |
| piy_oyn20 | +0,36 / +0,34 / +0,47 | +0,01 / +0,06 / -0,60 |
| ruz_sektor_n | +0,32 / +0,22 / -0,29 | +0,45 / +0,35 / +0,44 |
| sicak50 | +0,27 / +0,20 / -0,31 | +0,34 / +0,20 / +0,45 |
| faiz_deg60 | -0,19 / -0,10 / -0,39 | +0,18 / +0,22 / +0,15 |
| ocak (ay içi sabit) | -0,05 / -0,03 / -0,22 | -0,04 / -0,04 / -0,20 |

Yılın ayı (9 yıl; P(BK) / P(BKy) %): Oca 2,6 / 5,4; Şub 4,2 / 8,6; Mar 3,4 / 5,2; Nis 3,8 / 3,2; May 3,7 / 3,2; Haz 3,3 / 4,1; Tem 2,4 / 6,0; Ağu 3,2 / 5,0; Eyl 2,9 / 4,6; Eki 6,2 / 5,5; Kas 5,8 / 4,5; Ara 6,9 / 5,3 (her ay 9-10 takvim ayı; etkin n 9).
Betimleme: ay düzeyinde piyasa oynaklığı (piy_oyn20 / 60) P(BK) ile artı, P(BKy) ile hemen ilişkisiz (K2'de eksi); kesit dağılımı ve rüzgâr yaygınlığı (ruz_pay, ruz_sektor_n, sicak50) iki kuyrukla birlikte artı. K2'de 24 ay var.

## Özellik denetimi (sonuca bakmadan)
Dolu pay K1 / K2 / kontrol: piy_r500 0,88 / 1,00 / 0,92 (500 gün geçmiş 2017-06'da başlar); piy_r250, panik 0,96 / 1,00 / 0,97; ötekiler >= 0,98. Sonsuz değer 0; sabit sütun yok (yil_ay / ocak ay içinde sabit, tasarım gereği). Yüzdelikler (1 / 50 / 99): piy_r60 -0,22 / 0,03 / 0,36; piy_oyn60 0,06 / 0,17 / 0,70 (Mart 2020); sicak50 0,004 / 0,037 / 0,33; ruz_sektor_n 6 / 25 / 43; faiz_deg60 -0,95 / 0,08 / 1,12 yüzde puan. piy_r60, rüzgâr panelinin veri['piy'] serisiyle korelasyon 0,99996. Elle yeniden hesap (ayrı döngülü kod; 3 rastgele olay: K_OXY_20210517, K_SSRM_20190626, R_RKLB_20230809; piy_r20, piy_r60, gen_sma50, sicak50, ruz_sektor_n, faiz_deg60): 18 / 18 değer birebir aynı.

## KONTROL LİSTESİ
K1 eş kontrol bk_ortak'ta (fark, kontrol örneklemi); zaman özelliği kontrol olaylarında da hesaplandı (dolu >= 0,92). K2 bütün seriler nedensel (rolling / lag; t_i sonrası satır yok); k36 yalnız yayin <= t (ffill); olaylar tablosu özellikte KULLANILMADI (olay seçimi r60'ın ölçülebilmesine bağlı); gelecek testi 24 / 24. K3 C geçerli bar dışı NaN; geçmiş fiyat en çok 5 satır ffill; evren_bas_i öncesi hisse dışarıda. K4 olaylar bk_ortak; etkin n = ay (yukarıda). K5 bk_ortak (t+1 açılış). K6 tek kip matris; ^TNX yüzde puan; CL=F <= 0 NaN (Nisan 2020). K7 evren yaşayan + k34; silinenler yok (iki kuyruk ölçüleri iyimser). K8 109 ay; K2 24 ay (küçük); BH bütün aileler bitince bk_kapilar. K9 ön liste değerlendirmeden önce yazıldı (sha d7eca822…); değerlendirme bir kez. K10 UYGULANMAZ (ayrıştırma yok; k36 seri adları denetlendi). K11 elle 18 / 18; tablo F9_sonuc.json'dan üretildi. K12 sayı ve betimleme; iddia yok. K13 yasak dosyalara dokunulmadı; commit yok; ağ yok; e-posta yok. K14 UYGULANMAZ.

## HATA
- Kendi kodum: k36 serisi pandas'tan salt okunur dizi döndü, ilk denetim koşusu durdu (ValueError); ön liste ve değerlendirmeden önce düzeltildi (.copy()).
- Veri: k36_surucu'da dolar endeksi (DXY) yok; yalnız USDTRY var (ABD için anlamsız). 'Dolar değişimi' kurulamadı; yerine petrol_deg60 ön listeye yazıldı.
- bk_ortak (hata değil, sınır): ikili özellikte UÇ ay içi sıraya dayanmıyor; panik ve faiz_artis60 aylar arası karşılaştırma ve ay kümeli bootstrap ile etkin n ≈ ay; 'ay içi sıra' korumasının dışında kalırlar. Ay içinde tek günde olayı olan ayda (1 ay) sürekli özelliklerin hepsi bağ (sıra 0,5): o ay UÇ'a giremez.
- Gözlem: kontrol olay kimliğindeki tarih ile tarih sütunu farklı olabiliyor (K_OXY_20210517 -> t 2021-05-25); kimlik rüzgâr olayından geliyor sanılıyor; özellik t_i ile hesaplandığı için etkisi yok.
