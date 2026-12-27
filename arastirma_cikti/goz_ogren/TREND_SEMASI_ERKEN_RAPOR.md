# Yükseliş şeması, erken yakalama (2. - 4. hafta): RAPOR
(Ölçümden önce yazılan kısım: kontrol listesi. Sonuçlar altına eklenecek.)

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | `havuz` / `puanla`: eş = aynı hafta, aynı oynaklık üçte biri, derin düşmüş, durumda olmayan, kapanış >= 2 (olayla aynı evren); giriş / çıkış geometrisi aynı; plasebo 500 tekrar |
| K2 | geleceğe bakma | EVET | `kesme`: ham günlük veri karar haftasında kesilir, olay listesi yeniden kurulur; kesitsel ölçüler ayrıca kesilir; dip = yalnız geçmiş 52 hafta. Evren bugünün listesidir (K7) |
| K3 | geçerli bar | EVET | Volume > 0 günler (EK 25 hazırlığı); 31.08.2026'yı içeren yarım hafta atılır; H<=L barlar %0,3 - 0,4 (haftalık kapanışa giriyor, bilgi) |
| K4 | tekilleştirme | EVET | `tekil`: aynı hissede en az 15 hafta, ilk olay kalır; dip başına tek olay; medyan ve en büyük 10 olay hariç satırları var |
| K5 | giriş fiyatı | EVET | giriş = karar haftasından sonraki haftanın ilk işlem günü açılışı (`matris`: Op.shift(-1)) |
| K6 | veri birimi | EVET | V_* düzeltilmiş tek kip; yalnız oran kullanılır; >= 2 fiyat şartı düzeltilmiş fiyatla (EK 25 ile aynı; sınır olarak yazıldı) |
| K7 | hayatta kalma | EVET | yalnız yaşayan hisseler; raporda SINIRLAR'da yazılı, zarar eksik ölçülür |
| K8 | örneklem ve dönem | EVET | `say` getirisiz; hücre < 100 ÖLÇÜLEMEDİ; ABD iki dönem ayrı; tek birincil, yan tablolar bilgi |
| K9 | ön kayıt | EVET | ön kayıt commit 99bf37c, kod ve koşudan önce; eşikler kodda sabit; belirsiz kalanlar raporda ayrı başlıkta |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırması yok, yalnız fiyat-hacim paketi |
| K11 | yeniden üretim | EVET | EK 25 bilinen cevap kapısı (`test`) + birincil hücreler ayrı, döngülü kodla ham veriden yeniden hesaplanır (raporda) |
| K12 | ifade | EVET | etiket ön kayıttaki sözlükle; sayı ve okuma ayrı; öneri dili yok |
| K13 | süreç | EVET | defter / üretim dosyalarına dokunulmadı; commit yok; indirme yok; gizli bilgi yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil, ölçüm |

## SONUÇ (27 Aralık 2026)
**Ön kayıtlı etiket: TUTMADI** (iki pazarda da alt uç <= 0 ve üst uç < +0,05).
Kod `trend_semasi_erken.py`; satırlar `trend_semasi_erken_olay.csv.gz` (1.680 olay). Ön kayıt 99bf37c, koşudan önce. Karar ufku 15 hafta.

### 1. Kapılar
- Sentetik test: 9 / 9 (beklenenler elle). Kesme: 576 gerçek olayda (ABD 300, Avrupa 276) fark 0; 12'şer haftada havuz ve oynaklık grubu farkı 0.
- BİLİNEN CEVAP KAPISI TUTTU: ABD dip 6.549, 2 kata ulaşan %22,3, 'trend başlamış' 1.654; Avrupa 3.565, %8,1, 451 (hepsi EK 25 ile aynı).
- Olay sayısı (getirisiz): ABD 1.444; 15 haftalık ufku 28.08.2026'da dolan ve en az 2 eşi olan 1.409 (k = 2 / 3 / 4: 981 / 318 / 110; <= 2021 602, 2022+ 807; 820 hisse, 102 ay; eş sayısı ortancası 72). Avrupa 276 -> 271 (187 / 63 / 21; 165 / 106; 200 hisse, 58 ay; eş 20,5).
- Plasebo (500): ABD yanlılık -0,0003, 'alt uç > 0' %5,0; Avrupa +0,0012, %6,4: CETVEL TEMİZ (tek taraflı %90 aralıkta beklenen yaklaşık %5).

### 2. Birincil
| Pazar | n | ortalama p - 0,50 | %90 aralık | medyan p - 0,50 | en büyük 10 olay hariç |
|---|---|---|---|---|---|
| ABD | 1.409 | -0,025 | [-0,045; +0,002] | -0,040 | -0,029 |
| Avrupa | 271 | -0,028 | [-0,060; +0,025] | -0,025 | -0,046 |

Getiri: ABD ortalama +%15,2 / eş +%20,3 (en büyük 10 olay hariç fark -9,0 puan; bu satır yalnız olay tarafından uç attığı için aşağı yanlıdır), medyan fark -3,6 puan. Avrupa +%6,2 / +%8,7 (hariç -5,7), medyan fark -2,0 puan.

### 3. Üç sayı
| | ABD | Avrupa |
|---|---|---|
| (a) Geriye bakış: 2 kata ulaşan diplerin 2. - 4. haftada durumu sağlayanı | 698 / 1.459 = %48 | 105 / 287 = %37 |
| (a yanında) 2 kata ulaşmayan ama 8 hafta tutunan diplerde | 508 / 5.090 = %10 | 157 / 3.278 = %5 |
| (b) Karar anında: durumu sağlayan adayda dip gerçekten dip kaldı (52 hafta) | 761 / 1.494 = %51 | 168 / 299 = %56 |
| (b yanında) derin düşmüş, 2 hafta tutunmuş bütün adaylarda | 1.180 / 4.003 = %29 | 288 / 787 = %37 |
| (c) Birincil (p - 0,50) | -0,025 | -0,028 |

(b), 52 haftası dolan bütün adaylarda, tekilleştirmesiz sayıldı. OKUMA (hüküm değil): durum gerçek dibi daha iyi ayırıyor (%29 -> %51), ama aynı haftada derin düşmüş benzer hisseler de aynı ölçüde ya da daha çok yükseliyor.

### 4. Mutlak paylar, olay / eş (%)
| Ölçü | ABD | Avrupa |
|---|---|---|
| 15 haftada önce +%20 | 56 / 58 | 44 / 53 |
| önce -%20 | 31 / 34 | 25 / 28 |
| hiçbiri | 14 / 9 | 30 / 19 |
| 15 hafta getiri ortancası | +8,0 / +9,0 | +3,7 / +7,1 |
| 15 haftada +%50 gören | 26 / 33 | 10 / 17 |
| 15 haftada -%33 gören | 20 / 22 | 13 / 13 |
| 44 haftada dibin 2 katı | 53 / 51 | 33 / 30 |
| 52 haftada yarıya inen | 24 / 27 | 12 / 13 |

Paylar haftalık kapanışla. Eş ortancası = her olayın eşleri toplam 1 ağırlıkla havuzlanmış ortanca. 'Dibin 2 katı': eşin dibi karar haftasındaki 52 haftalık en düşük kapanışıdır; olay dibinden zaten en az %15 yukarıdadır. 44 / 52 haftası dolmayanlar o satırda yok (ABD n 1.319 / 1.312; Avrupa 260 / 260).

### 5. k, dönem, doz (p - 0,50 [%90]; ortanca olay / eş)
| Kol | ABD | Avrupa |
|---|---|---|
| k = 2 | n 981: -0,031 [-0,053; -0,001]; +7,5 / +9,1 | n 187: -0,055 [-0,097; +0,020]; +2,5 / +7,8 |
| k = 3 | n 318: -0,017 [-0,035; +0,020]; +10,3 / +10,3 | n 63: ÖLÇÜLEMEDİ (+0,025) |
| k = 4 | n 110: +0,002 [-0,034; +0,044]; +2,4 / +1,9 | n 21: ÖLÇÜLEMEDİ (+0,054) |
| <= 2021 | n 602: -0,036 [-0,061; +0,042]; +15,9 / +20,5 | n 165: -0,020 [-0,062; +0,093]; +6,7 / +10,3 |
| 2022+ | n 807: -0,017 [-0,034; -0,001]; -0,8 / +0,7 | n 106: -0,041 [-0,093; +0,013]; -1,1 / +0,7 |
| hız %15 - 25 | n 596: -0,022 [-0,043; +0,007] | n 123: -0,046 [-0,103; +0,002] |
| hız %25 - 40 | n 494: -0,040 [-0,065; +0,002] | n 105: +0,010 [-0,031; +0,129] |
| hız %40 - 70 | n 252: -0,004 [-0,031; +0,042] | n 37: ÖLÇÜLEMEDİ (-0,041) |
| hız >= %70 | n 67: ÖLÇÜLEMEDİ (-0,028) | n 6: ÖLÇÜLEMEDİ |
| 10 haftalık ort. üstünde (bilgi) | n 597: +0,007 [-0,010; +0,025] | n 109: -0,025 [-0,095; +0,043] |
| 10 haftalık ort. altında (bilgi) | n 812: -0,049 [-0,067; -0,009] | n 162: -0,030 [-0,058; +0,057] |

Doz yok (hız arttıkça sonuç büyümüyor). 2020 hariç (ön kayıtsız bilgi): ABD n 1.005 -0,011, ortanca -%1,5 / eş +%0,5; Avrupa n 124 -0,051. Mutlak yükselişin büyük kısmı Nisan 2020'den: ABD olaylarının 346'sı (%25), Avrupa'nınkilerin 103'ü (%38) o ayda.

### 6. Bileşen kolları (p - 0,50 [%90])
| Kol | ABD | Avrupa |
|---|---|---|
| Derin dip, HIZ yok (k = 4'te karar) | n 976: +0,009 [-0,009; +0,026] | n 227: -0,041 [-0,080; -0,002] |
| aynısı, eş bütün evrenden | n 1.009: -0,008 [-0,024; +0,008] | n 254: +0,005 [-0,030; +0,040] |
| Sığ düşüş + HIZ + HACİM | n 44: ÖLÇÜLEMEDİ (-0,045) | n 36: ÖLÇÜLEMEDİ (+0,033) |
| aynısı, eş bütün evrenden | n 66: ÖLÇÜLEMEDİ (-0,080) | n 46: ÖLÇÜLEMEDİ (-0,080) |
| Birincil, eş bütün evrenden | n 1.421: -0,033 [-0,047; -0,017] | n 276: -0,042 [-0,081; +0,015] |

Birincil, eş bütün evrenden: ABD -%33 gören 20 / 14, yarıya inen 24 / 19; Avrupa 13 / 4 ve 12 / 5 (olay sıradan hisseden daha riskli).

### 7. Kullanılabilirlik
Olay ortancası > 0: EVET (iki pazar). Olay ortancası > eş ortancası: HAYIR (iki pazar). Sert düşen payı eşten büyük değil: -%33 gören ile EVET; EK 25'in 'sert düşen' tanımıyla (p <= 0,15; beklenen %15) ABD %15,1 (eşit sayılır), Avrupa %22,5 (büyük). Etiket zaten TUTMADI; kullanılabilir değil.

### 8. Duyarlılık (ön kayıtsız bilgi)
| | ABD | Avrupa |
|---|---|---|
| eşte fiyat >= 2 şartı yok | -0,045 [-0,069; -0,013] | -0,019 [-0,051; +0,031] |
| en az 10 eş | -0,025 [-0,045; +0,002] | -0,029 [-0,060; +0,050] |
| eş: son 5 haftanın birinde derin düşmüş | -0,024 [-0,040; -0,001] | -0,034 [-0,063; +0,006] |
| giriş = karar kapanışı | -0,027 [-0,048; +0,001] | -0,036 [-0,065; +0,014] |

Hiçbir okumada artı değil; etiket hiçbir belirsiz okumaya bağlı değil.

### 9. Yeniden üretim (K11)
Ayrı, döngülü kod (bu kodu içe aktarmadan, ham günlük veriden) iki pazarda aynı 1.409 ve 271 olayı buldu; en büyük p farkı 5e-7 (yuvarlama). Aynı yazarın ikinci yazımıdır, bağımsız denetçi değildir.

## ÖN KAYITTA BELİRSİZ KALAN (en sade okuma, getiriden önce kodda sabitlendi)
1. Eşlerin fiyat şartı yazılmamış: olayla aynı evren (kapanış >= 2) uygulandı.
2. En az eş sayısı yazılmamış: 2 (plasebonun tanımlı olduğu en küçük). 14 ABD, 5 Avrupa olayı bu yüzden dışarıda.
3. 'Durumda olmayan' = o hafta k = 2, 3, 4'ün hiçbirinde durum tutmayan hisse (tekilleştirmeden önce).
4. Olay hızlı çıktığı için karar haftasında kendisi 'derin düşmüş' eş şartını yalnız ABD'de %50, Avrupa'da %37 oranında sağlıyor; eşler o hafta daha dipte. Eş tanımı gevşetilince sonuç aynı (bölüm 8, 3. satır).
5. HIZ yok kolunun karar haftası yazılmamış: k = 4 (üç haftada da HIZ tutmamış). 'Sığ' = t0, önceki 30 haftanın tepesinin 0,75'inin üstünde.
6. 'Sert düşen payı' tanımı yazılmamış: ana okuma -%33 gören; p <= 0,15 yanında verildi.
7. '44 haftada dibin 2 katı' için eşin dibi: 52 haftalık en düşük kapanış.
8. Kriz kesiği: 31.08.2026 Pazartesi tek günlük yarım hafta kuruyor; atıldı, son hafta 28.08.2026.

## SINIRLAR
Yalnız bugün yaşayan hisseler (batan yok: derin düşmüş hissede zarar eksik ölçülür, olayda da eşte de); haftalık kapanış; ABD + Avrupa (BIST yok); düzeltilmiş fiyatla >= 2 şartı ters bölünme yapmış hisseyi içeride tutar; açık veri; olaylar Nisan 2020'de yığılı.

## HATA
1. **EK 25 kriz kesiğini uygulamamış** (`trend_semasi.py`; önceki çalışma): V_ABD 22.10.2026'ya, V_AVR 27.10.2026'ya kadar fiyat taşıyor; kodda 31.08.2026 kesiği yok. 'Trend başlamış' olaylarının ABD'de yaklaşık 45 / 1.654'ü, Avrupa'da 11 / 451'inin 15 haftalık penceresi krize giriyor. 27 Aralık ön kaydındaki 'aynı hazırlık ... kriz kesiği' cümlesi bu yüzden kendi içinde çelişkili. Burada kesik uygulandı; bilinen cevap kapısı kesiksiz koşuldu. EK 25 hükmünü değiştirmesi beklenmez (olayların %3'ü), yeniden ölçülmedi.
2. **EK 25 girişi karar haftasının kapanışı** (r15 = kapanış -> kapanış; K5 kuralı sonraki açılış ister). Burada açılış kullanıldı; bu çalışmada fark yok (-0,025 / -0,027).
3. **Ön kayıtta KONTROL LİSTESİ tablosu yok** (14 Kasım kuralı). Ön kayıt değiştirilmedi; tablo bu raporun başına ölçümden önce yazıldı, `olc` kapıyı bu dosyadan okudu.
4. **Benim gösterim hatam:** ilk `olc` koşusunda 10 ve daha az olaylı hücrede '10 olay hariç' satırı boş ortalama veriyordu ve satır dosyası yuvarlanmıyordu; ikisi düzeltildi, `olc` yeniden koşuldu, birincil sayılar birebir aynı. Tanım / eşik değişmedi.
