# GÜÇLÜ HAVUZ — RAPOR

Sürüm guclu_havuz v1.0 (2026-12-03); kod sha 21c2de0271cb; ön kayıt sha 16d989ee779b; satır dosyası sha 22154ea43da0; koşu 2026-12-03 07:05:38 .. 2026-12-03 07:05:50.

## Kalibrasyon (A1 eş havuzundan sahte olaylar; ölçümden önce)

Havuz 313228 bar, 128 ay; sahte olay 6239 (gerçek A1 sayısı 6239, ayda en az 10 eş kalacak biçimde kırpılmış).

| senaryo | benzetim | kural geçti payı | ortalama M2r farkı |
|---|---|---|---|
| S0 | 500 | %3,2 | +0,000 |
| DUZGUN|+0.03 | 300 | %100,0 | +0,099 |
| DUZGUN|+0.05 | 300 | %100,0 | +0,158 |

Yanlış alarm (S0) %3,2 (eşik %5); ANLAMLI ETKİ (+%5 DÜZGÜN ortalama fark) = +0,158.

## Sonuç

**A1 kararı: TUTMADI**

### A1 (KARAR): Y1 ∩ rüzgâr VAR — eş: rüzgâr VAR, yapı yok, aynı ay

Olay 6239, eşsiz (ayda < 10 eş) 0, ölçülen 6239; eş sayısı ortancası 3000.0.

| hücre | n | M2r farkı [%95 GA] | ortalama sıra (50 üzerinden) |
|---|---|---|---|
| 2016-19 | 976 | -0,003 [-0,026; +0,020] | 49,7 |
| 2020-22 | 1726 | -0,022 [-0,054; +0,006] | 47,8 |
| 2023-24 | 1688 | -0,006 [-0,023; +0,010] | 49,4 |
| 2025-26 | 1849 | -0,004 [-0,017; +0,012] | 49,6 |
| BİRLEŞİK | 6239 | -0,010 [-0,022; +0,002] | 49,0 |

Etiket: **TUTMADI**; dönem farkı 2016-19 − 2020-22 = +0,019, z +0,97

Ham R15: olay ort %1,3, ortanca %0,4; ikiz (ay ortalaması) %1,6; M2 (oynaklık birimli getiri) farkı -0,026 [-0,065; +0,011].
Mutlak paylar (15 mumda, olay / ikiz): +%5 %59,4 / %59,9; +%10 %33,5 / %34,1; +%20 %13,0 / %13,2; −%5 %57,0 / %56,0; −%10 %29,7 / %29,3.

### A2 (bilgi): Y1 ∩ VAR — eş: rüzgâr VAR, kırılım var, daralma yok (gen[t-1] > 120 barlık 20. yüzdelik)

Olay 6239, eşsiz (ayda < 10 eş) 70, ölçülen 6169; eş sayısı ortancası 64.0.

| hücre | n | M2r farkı [%95 GA] | ortalama sıra (50 üzerinden) |
|---|---|---|---|
| 2016-19 | 907 | -0,009 [-0,036; +0,020] | 49,1 |
| 2020-22 | 1725 | +0,003 [-0,028; +0,038] | 50,3 |
| 2023-24 | 1688 | -0,006 [-0,037; +0,021] | 49,4 |
| 2025-26 | 1849 | +0,017 [-0,001; +0,037] | 51,7 |
| BİRLEŞİK | 6169 | +0,003 [-0,012; +0,018] | 50,3 |

Etiket: **TUTMADI (bilgi)**; dönem farkı 2025-26 − 2016-19 = +0,026, z +1,51

Ham R15: olay ort %1,3, ortanca %0,3; ikiz (ay ortalaması) %1,2; M2 (oynaklık birimli getiri) farkı +0,017 [-0,031; +0,069].
Mutlak paylar (15 mumda, olay / ikiz): +%5 %59,3 / %60,3; +%10 %33,6 / %35,1; +%20 %13,0 / %14,7; −%5 %57,2 / %58,8; −%10 %29,8 / %31,5.

### B (bilgi): rüzgâr VAR barlar — eş: rüzgâr YOK barlar

Olay 314478, eşsiz (ayda < 10 eş) 0, ölçülen 314478; eş sayısı ortancası 3000.0.

| hücre | n | M2r farkı [%95 GA] | ortalama sıra (50 üzerinden) |
|---|---|---|---|
| 2016-19 | 82051 | -0,017 [-0,029; -0,004] | 48,3 |
| 2020-22 | 102950 | -0,014 [-0,037; +0,007] | 48,6 |
| 2023-24 | 69649 | -0,029 [-0,043; -0,014] | 47,1 |
| 2025-26 | 59828 | +0,000 [-0,026; +0,024] | 50,0 |
| BİRLEŞİK | 314478 | -0,015 [-0,026; -0,005] | 48,5 |

Etiket: **TUTMADI (bilgi)** (ters hücre: ['2016-19', '2023-24']); dönem farkı 2025-26 − 2023-24 = +0,029, z +1,95

Ham R15: olay ort %0,9, ortanca %0,3; ikiz (ay ortalaması) %1,0; M2 (oynaklık birimli getiri) farkı -0,045 [-0,081; -0,009].
Mutlak paylar (15 mumda, olay / ikiz): +%5 %56,3 / %54,6; +%10 %30,7 / %28,2; +%20 %11,3 / %9,4; −%5 %56,0 / %50,2; −%10 %29,5 / %24,9.

### C (bilgi): Y1 ∩ rüzgâr YOK — eş: rüzgâr YOK, yapı yok

Olay 18570, eşsiz (ayda < 10 eş) 0, ölçülen 18570; eş sayısı ortancası 3000.0.

| hücre | n | M2r farkı [%95 GA] | ortalama sıra (50 üzerinden) |
|---|---|---|---|
| 2016-19 | 6524 | -0,014 [-0,026; -0,000] | 48,6 |
| 2020-22 | 5039 | -0,025 [-0,044; -0,010] | 47,5 |
| 2023-24 | 4137 | -0,023 [-0,045; -0,002] | 47,7 |
| 2025-26 | 2870 | -0,009 [-0,031; +0,013] | 49,1 |
| BİRLEŞİK | 18570 | -0,018 [-0,027; -0,010] | 48,2 |

Etiket: **TUTMADI (bilgi)** (ters hücre: ['2016-19', '2020-22', '2023-24']); dönem farkı 2025-26 − 2020-22 = +0,017, z +1,16

Ham R15: olay ort %0,9, ortanca %0,6; ikiz (ay ortalaması) %1,5; M2 (oynaklık birimli getiri) farkı -0,057 [-0,089; -0,026].
Mutlak paylar (15 mumda, olay / ikiz): +%5 %51,4 / %54,2; +%10 %25,1 / %27,3; +%20 %7,9 / %8,7; −%5 %48,1 / %45,9; −%10 %22,3 / %21,2.

### D (bilgi): etkileşim = A1 farkı − C farkı

+0,009 [-0,002; +0,020] (ay kümeli ortak bootstrap).

### E (bilgi; kör değil): soba BT-2 N = 1 ∩ rüzgâr VAR — eş: soba kontrol barı N = 1, rüzgâr VAR, aynı çeyrek

Olay 176, eşsiz (ayda < 10 eş) 4, ölçülen 172; eş sayısı ortancası 107.0.

| hücre | n | M2r farkı [%95 GA] | ortalama sıra (50 üzerinden) |
|---|---|---|---|
| 2016-19 | 24 | +0,050 [-0,087; +0,205] | 55,0 |
| 2020-22 | 27 | +0,078 [-0,054; +0,189] | 57,8 |
| 2023-24 | 62 | -0,022 [-0,127; +0,084] | 47,8 |
| 2025-26 | 59 | +0,018 [-0,060; +0,098] | 51,8 |
| BİRLEŞİK | 172 | +0,017 [-0,039; +0,077] | 51,7 |

Etiket: **TUTMADI (bilgi)**; dönem farkı 2025-26 − 2023-24 = +0,040, z +0,58

Ham R15: olay ort %2,9, ortanca %2,2; ikiz (ay ortalaması) %2,9; M2 (oynaklık birimli getiri) farkı +0,029 [-0,150; +0,213].
Mutlak paylar (15 mumda, olay / ikiz): +%5 %73,8 / %70,5; +%10 %58,1 / %52,7; +%20 %34,3 / %26,1; −%5 %72,1 / %72,2; −%10 %48,8 / %46,5.

## Öz denetim

- olay 4433: q20 0.195933 / 0.195933; daralma True; kırılım True; rüzgâr VAR; E 5.3200 / 5.3200; sg 0.047093 / 0.047093 (t'de kesik 0.047093); M2 -0.69105 / -0.69105; sıra 0.74906 / 0.74906 -> eşit
- olay 4264: q20 0.068421 / 0.068421; daralma True; kırılım True; rüzgâr VAR; E 52.0000 / 52.0000; sg 0.023292 / 0.023292 (t'de kesik 0.023292); M2 0.74044 / 0.74044; sıra 0.81427 / 0.81427 -> eşit
- olay 5083: q20 0.067366 / 0.067366; daralma True; kırılım True; rüzgâr VAR; E 19.2600 / 19.2600; sg 0.017290 / 0.017290 (t'de kesik 0.017290); M2 -1.56825 / -1.56825; sıra 0.03967 / 0.03967 -> eşit
- olay 1318: q20 0.281290 / 0.281290; daralma True; kırılım True; rüzgâr VAR; E 3.3800 / 3.3800; sg 0.067786 / 0.067786 (t'de kesik 0.067786); M2 0.43610 / 0.43610; sıra 0.71600 / 0.71600 -> eşit
- olay 4815: q20 0.148557 / 0.148557; daralma True; kırılım True; rüzgâr VAR; E 23.7400 / 23.7400; sg 0.027661 / 0.027661 (t'de kesik 0.027661); M2 -1.68460 / -1.68460; sıra 0.03977 / 0.03977 -> eşit
- İki A1 hücresi satır dosyasından bağımsız kodla: 2023-24 n 1688 -0,00609 / json -0,00609 (eşit); 2025-26 n 1849 -0,00396 / json -0,00396 (eşit)

## Düz dille

- Bant daralması + ilk 20 gün kapanış kırılımı (Y1), sektör rüzgârı olan ABD hisselerinde, 15 mumda aynı aydaki rüzgârlı ikizlerinden İYİ DEĞİL: 6.239 olay, sıra farkı −0,010 [−0,022; +0,002]; dört dönemin dördünde de sıfıra yakın ya da hafif eksi. Anlamlı etki (+%5'lik düzgün üstünlük) +0,158 olurdu; aralığın üst ucu +0,002. Karar: **TUTMADI** (Y1 için yöntem 1; tanım ölçümden önce bir kez değişti, sonuç bir kez okundu).
- Mutlak: olayların %33,5'i 15 mumda +%10 gördü, ikizlerin %34,1'i; +%20: %13,0 / %13,2; −%10: %29,7 / %29,3. Göz farkı görmez çünkü fark yok.
- Daralma kırılıma bir şey katmıyor (A2: daralmasız kırılımlara karşı +0,003 [−0,012; +0,018]).
- Rüzgârsız havuzda aynı yapı ikizlerinden hafif KÖTÜ (C: −0,018 [−0,027; −0,010]; 2016-19, 2020-22, 2023-24 hücreleri anlamlı ters). Rüzgâr bu kötülüğü biraz siliyor ama artıya çevirmiyor (D: +0,009 [−0,002; +0,020], anlamlı değil).
- Rüzgârın kendisi (B; 15 mum, oynaklık birimli sıra): rüzgâr VAR barlar YOK barlardan iyi değil, hafif kötü (−0,015 [−0,026; −0,005]; 2016-19 ve 2023-24 ters; 2025-26 sıfır). Ham paylarda VAR barlar hem yukarı (+%10 %30,7 / %28,2) hem aşağı (−%10 %29,5 / %24,9) daha çok gidiyor: daha oynak, yönsüz. Bu Ç311'deki 'ABD 2023 sonrası +3,4' satırıyla aynı ölçü değildir (orada r60 / 60 gün; burada 15 mumluk sıra); iki sonuç birlikte 'rüzgâr 15 mumda yön vermiyor' diye okunur.
- E (soba + rüzgâr; kör değil, n 172): +0,017 [−0,039; +0,077], ölçülemeyecek kadar küçük örneklem; +%20 gören pay %34,3 / %26,1 (bilgi).

## Sınırlar

- Yaşayan evren (batan yok; k34 hisseleri ilk_giris gününden önce rüzgârsız): mutlak paylar yukarı yanlı; karar eşli farktan.
- Sektör etiketi bugünkü liste; k34 hisselerinin çoğu etiketsiz (Y1 olaylarının %40'ı 'rüzgâr bilinmiyor', ölçüme girmedi).
- Tanım mekanik; Cemal'in görsel onayı yok. Sonuç yalnız 'dedektörün (Y1, DEĞİŞİKLİK 1 tanımı) bulduğu bölgeler' içindir.
- Kalibrasyon kuralı analitik ay kümeli se ile (cetvel_duyarlilik ile aynı), karar bootstrap ile; bu havuzda anlamlı etki +0,158 (soba havuzunda +0,101): havuz daha az oynak, aynı +%5 daha büyük sıra farkı demek.
- Tek pazar (ABD), günlük; 2016-2026 verisi rüzgâr / soba ölçümlerinde görüldü (bu yapı için ilk okuma). E kör değil.

## KONTROL LİSTESİ

GUCLU_ON_KAYIT.md §8 tablosu (14 satır; K10 ve K14 UYGULANMAZ, öteki 12 EVET); IZ_KARNE.ik_kontrol_kapisi `kos` başında açıldı (geçti). Ön kayıt commit be2b6a6 (2026-12-03 07:02:31 UTC) < `kos` başlangıcı (07:05 civarı; json 'baslangic'); kod sha 21c2de0271cb ön kayıttaki mühürle aynı. Koşudan sonra yeniden okundu: HAYIR olması gereken EVET yok. K11 kanıtı tamamlandı (öz denetim: 5 olay ham pickle'dan döngülü kodla birebir; rüzgâr bayrağı COL_v1 sektor_ruzgar kopyasıyla seri t'de kesik birebir; iki A1 hücresi satır dosyasından bağımsız kodla birebir). Yasak dosyalara dokunulmadı (git status yalnız guclu_havuz klasörü).

## HATA

1. (mevcut modül / veri; HATA ADAYI, etkisi önceki ölçümlerde ölçülmedi) sektor_ABD.csv'de 138 hissenin 'endustri' etiketi yer tutucu `BILINMIYOR`; D9_YENIDEN.d9_ruzgar_panel ve bt_ileri.bi_ruzgar_bayrak bunları gerçek bir sektör gibi tek sepette topluyor (138 ilgisiz hisse 'aynı sektör'). Önceki sektör rüzgârı ölçümleri (D9_YENIDEN, BT_RUZGAR, Ç311 'ABD 2023 sonrası +3,4') bu sepeti içeriyor olabilir. Bu çalışmada bu 137 evren hissesinin rüzgârı BİLİNMİYOR sayıldı (ana model onayladı); eski tanımla Y1 ∩ VAR 6.641 -> 6.447 (%2,9). Öneri: önceki rüzgâr sonuçları bu sepet dışarıda yeniden hesaplanmalı (ayrı iş).
2. (tanım; göz kapısında yakalandı, ölçümden önce) İlk DARALMA tanımı (DOk <= 0,50) barların %45,7'sini geçiriyordu; bant t−1'de genişken de daralma sayıyordu. DEĞİŞİKLİK 1 ile 120 barın 20. yüzdeliği tanımına geçildi (ön kayıt §10); sonuç hiç okunmadan.
3. (gösterim; kendi kodum, sahte koşuda düzeldi) Rapor üreticisi sıra sütununu işaretli (+48,2) basıyordu; `rapor` komutu json yokken yakalanmamış FileNotFoundError veriyordu. İkisi de `kos`tan önce düzeltildi.
4. (süreç) guclu_levha.png .gitignore '*.png' kapsamında; commit için `git add -f` gerekir; be2b6a6'da sürüm 2 (365.690 bayt, ölçülen tanımın levhası) ve sürüm 1 işlenmiş, denetlendi.
5. (bilgi) DEĞİŞİKLİK 1 temel süzgeçteki en az bar şartını 122 -> 137'ye çıkardı (2 hisse, 55 bar düştü); karşılaştırmaların hepsine aynı biçimde uygulandı.
6. (not; `rapor` komutu) GUCLU_RAPOR.md'nin bu son bölümleri elle eklendi; `python guclu_havuz.py rapor` yeniden çalıştırılırsa bu bölümler silinir.

## Önerilen defter satırı (ana model yazar)

Ç3xx GÜÇLÜ HAVUZ (3 Ara 2026; arastirma_cikti/guclu_havuz): Y1 = bant genişliği t−1'de son 120 barın en dar %20'sinde + ilk 20 gün kapanış kırılımı, sektör rüzgârı VAR ABD hisseleri 2016-2026, M2r (yöntem 1; tanım göz kapısıyla ölçümden önce 1 kez değişti). 6.239 olay: birleşik −0,010 [−0,022; +0,002] < anlamlı etki +0,158 -> TUTMADI. Kalibrasyon: yanlış alarm %3,2, +%3 ve +%5 yakalama %100. Bilgi: A2 (daralma katkısı) +0,003; B (rüzgâr VAR vs YOK, 15 mum) −0,015 [−0,026; −0,005] (VAR daha oynak, yönsüz); C (Y1 rüzgârsız) −0,018 [−0,027; −0,010]; D +0,009 [−0,002; +0,020]; E (soba + rüzgâr, kör değil) +0,017 [−0,039; +0,077], n 172. Mutlak +%10: %33,5 / %34,1. HATA adayı: sektor_ABD 'BILINMIYOR' yer tutucusu D9 panelinde sektör sepeti sayılıyor. İleri test: Mart 2027 (kriz sonrası yeni veri, aynı tanım ve eşik).

