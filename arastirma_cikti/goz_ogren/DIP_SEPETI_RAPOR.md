# Derin düşmüş dip adayları SEPETİ: RAPOR (27 Aralık 2026)
Ön kayıt: DIP_SEPETI_ON_KAYIT_2026-12-27.md (30a1396). Kontrol listesi ve belirsiz noktaların seçimi getiri okunmadan yazıldı.

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | `TS.puanla`: eş = aynı hafta, aynı oynaklık üçte biri, bütün evren (kapanış >= 2, o hafta sepet durumunda olmayan); giriş / çıkış aynı; plasebo 500; eşlemesiz kol ayrı satır |
| K2 | geleceğe bakma | EVET | `kesme`: ham günlük veri karar haftasında kesilip 300 + 300 olay yeniden kuruldu, fark 0; 12'şer haftada havuz, oynaklık grubu, piyasa ölçüsü farkı 0. Yalnız yığılma dönemi (yan tablo 3) ileriye bakar, betimlemedir |
| K3 | geçerli bar | EVET | Volume > 0 günler; 31.08.2026'yı içeren yarım hafta atılır (`TS.haftalik`) |
| K4 | tekilleştirme | EVET | `TS.tekil`: aynı hissede en az 15 hafta; medyan ve en büyük 10 olay hariç satırları var |
| K5 | giriş fiyatı | EVET | karar haftasından sonraki haftanın ilk işlem günü açılışı |
| K6 | veri birimi | EVET | V_* düzeltilmiş tek kip; yalnız oran; >= 2 fiyat şartı düzeltilmiş fiyatla (sınır) |
| K7 | hayatta kalma | EVET | yalnız yaşayan hisseler; sepetin getirisi YUKARI yanlı, her sonuç bölümünde yazılı |
| K8 | örneklem ve dönem | EVET | `say` getirisiz; hücre < 100 ÖLÇÜLEMEDİ; tek birincil; yan tablolar bilgi; ABD iki dönem ve yıl yıl |
| K9 | ön kayıt | EVET | ön kayıt commit 30a1396, kod ve koşudan önce; eşikler sabit |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırması yok |
| K11 | yeniden üretim | EVET | bilinen cevap kapısı 1.180 / 4.003 ve 288 / 787 (ayrı yazımla) tuttu; birincil ham veriden ayrı kodla yeniden hesaplanır (bölüm 9) |
| K12 | ifade | EVET | etiket ön kayıt sözlüğüyle; sayı ve okuma ayrı; öneri dili yok |
| K13 | süreç | EVET | defter / üretim dosyasına dokunulmadı; commit, indirme, gizli bilgi yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil, ölçüm |

## ÖN KAYITTA BELİRSİZ KALAN (en sade okuma; getiriden önce kodda sabitlendi)
1. Eşte fiyat şartı ve en az eş sayısı: erken şemadaki gibi kapanış >= 2 ve en az 2 eş.
2. 'Sepet olayı olmayan hisse' = o hafta sepet şartını sağlamayan (tekilleştirmeden önce). Son 15 haftada sepette bulunanları da çıkaran kol duyarlılık satırıdır.
3. '52 haftada 2 kat / yarı' giriş fiyatına göre, haftalık kapanışla (erken şemadaki 'dibin 2 katı' değil).
4. 'Evreni beklemek' = ilk giriş haftasının açılışında bütün evreni eşit al, son çıkışa kadar tut. Her hafta yeniden eşitlenen ortalama bilgi satırı.
5. Portföy: giriş tutarı = toplamın onda biri (nakitle sınırlı), boş para 0 kazanır, maliyet yok (yazılmamış; %0,2 maliyetli satır bilgi). Karşılaştırma: 200 dolum sırasının ortancası, 200 rastgele portföyün en az %90'ını geçmeli. Rastgele hisse bütün evrenden (oynaklık eşlemesiz); oynaklık eşlemeli rastgele bilgi satırı.
6. Yığılma: tekilleştirilmiş olay sayısı / o haftaki evren, herhangi bir 4 haftalık pencerede >= %5 ise pencerenin bütün haftaları dönem; bitişik haftalar tek dönem.
7. 'Piyasa' = evrenin (kapanış >= 2) karar haftasındaki 26 haftalık getirisinin ortancası.

## SONUÇ
**Ön kayıtlı etiket: TUTMADI** (iki pazarda da alt uç <= 0, üst uç < +0,05). **Kullanılabilir değil** (iki pazarda da). Karar ufku 15 hafta.
Yalnız yaşayan hisseler: aşağıdaki BÜTÜN sepet sayıları gerçekte olduğundan iyidir (batanlar yok).

### 1. Kapılar
- Sentetik 12 / 12 (beklenenler elle). Kesme: ABD 300, Avrupa 300 olayda fark 0; 12'şer haftada havuz / oynaklık grubu / piyasa ölçüsü farkı 0.
- Bilinen cevap: 'dip gerçekten dip kaldı' ABD 1.180 / 4.003 = %29, Avrupa 288 / 787 = %37: TUTTU (ayrı yazımla).
- Olaylar (getirisiz): ABD 2.863 (ufku dolu 2.820; en az 2 eşli 2.818; 1.026 hisse, 111 ay; eş ortancası 384; <= 2021 1.033, 2022+ 1.785). Avrupa 556 (hepsi dolu; 273 hisse, 86 ay; eş 175; 278 / 278). Girişte fiyatı olmayan 1 ABD olayı düştü: ölçülen 2.817 ve 556. Olayların en oynak üçte birden gelen payı %76 / %91.
- Plasebo (500): ABD yanlılık +0,0002, 'alt uç > 0' %4,4; Avrupa -0,0003, %4,8: TEMİZ.

### 2. Birincil (eş: aynı hafta, aynı oynaklık üçte biri, bütün evren)
| Pazar | n | ortalama p - 0,50 | %90 aralık | medyan p - 0,50 | getiri ort. olay / eş | getiri ortanca olay / eş |
|---|---|---|---|---|---|---|
| ABD | 2.817 | -0,013 | [-0,027; +0,002] | -0,008 | +12,8 / +14,7 | +7,1 / +6,3 |
| Avrupa | 556 | -0,021 | [-0,049; +0,019] | -0,009 | +8,0 / +10,5 | +5,6 / +7,8 |

Yan tablo 4 (oynaklık eşlemesi yok, bütün evren): ABD -0,003 [-0,033; +0,020]; Avrupa -0,004 [-0,036; +0,041]. En büyük 10 olay hariç: ABD -0,015 [-0,029; -0,000]; Avrupa -0,031 [-0,059; +0,011].

### 3. Yan tablo 1: mutlak paylar (%)
Sıra: olay / evren-eş (oynaklık eşli) / bütün evren aynı haftalar / bütün evren BÜTÜN haftalar 2017 - 2026 (sonuncusu ön kayıtsız zemin satırı).

| Ölçü | ABD | Avrupa |
|---|---|---|
| 15 haftada önce +%20 | 53 / 50 / 38 / 28 | 50 / 44 / 32 / 17 |
| önce -%20 | 33 / 28 / 18 / 21 | 23 / 15 / 9 / 11 |
| hiçbiri | 14 / 22 / 44 / 51 | 27 / 41 / 59 / 72 |
| 15 hafta getiri ortancası | +7,1 / +6,3 / +5,1 / +2,5 | +5,6 / +7,8 / +5,8 / +2,0 |
| ortalaması | +12,8 / +14,7 / +10,4 / +5,0 | +8,0 / +10,5 / +8,1 / +2,6 |
| 15 haftada +%50 gören | 25 / 22 / 12 / 7 | 11 / 10 / 4 / 2 |
| 15 haftada -%33 gören | 20 / 15 / 8 / 9 | 10 / 4 / 2 / 3 |
| 52 haftada girişin 2 katı | 30 / 27 / 16 / 10 | 14 / 12 / 7 / 3 |
| 52 haftada yarıya inen | 26 / 20 / 11 / 13 | 12 / 6 / 3 / 5 |

OKUMA (hüküm değil): sepet sıradan hisseden çok daha sık +%20, +%50 ve 2 kat görüyor; ama -%20, -%33 ve yarıya inme de aynı ya da daha büyük oranda artıyor. İki kuyruk birlikte büyüyor. Ortanca kazancın çoğu o haftalarda bütün evrende de var (+2,5 olan olağan ortanca, sepetin çıktığı haftalarda +5,1).

### 4. Yan tablo 2 ve 5: piyasa ayrımı, yıllar, dönemler
p sütunu oynaklık eşli birincil ölçü; son sütunlar 15 haftalık ortanca getiri (%), evren = bütün evren aynı haftalar.

| Kol | ABD n | p - 0,50 [%90] | olay / eş / evren | Avrupa n | p - 0,50 [%90] | olay / eş / evren |
|---|---|---|---|---|---|---|
| piyasa son 26 hafta eksi | 1.634 | -0,007 [-0,026; +0,015] | +13,2 / +11,7 / +8,3 | 389 | -0,022 [-0,052; +0,039] | +7,1 / +9,9 / +7,6 |
| piyasa son 26 hafta artı | 1.183 | -0,021 [-0,042; -0,001] | -2,5 / -0,6 / +1,4 | 167 | -0,020 [-0,069; +0,028] | +1,7 / +3,5 / +2,7 |
| Nisan 2020 hariç | 2.385 | -0,011 [-0,027; +0,004] | +1,9 / +1,7 / +2,3 | 408 | -0,003 [-0,035; +0,030] | +3,1 / +4,2 / +3,2 |
| yalnız Nisan 2020 | 432 | -0,026 (tek ay) | +31,5 / +34,4 / +25,1 | 148 | -0,073 (tek ay) | +9,8 / +19,3 / +15,8 |
| karar <= 2021 | 1.032 | -0,023 [-0,042; -0,003] | +15,3 / +15,4 / +11,0 | 278 | -0,028 [-0,060; +0,056] | +10,5 / +14,6 / +11,0 |
| karar 2022+ | 1.785 | -0,007 [-0,027; +0,010] | +2,2 / +1,6 / +1,8 | 278 | -0,015 [-0,053; +0,025] | +0,6 / +1,7 / +1,6 |
| 2017 | 81 | -0,021 | +3,1 / +2,5 / +3,6 | 4 | | |
| 2018 | 99 | -0,052 | -2,4 / -0,8 / +2,0 | 23 | -0,102 | -1,8 / +3,6 / +2,9 |
| 2019 | 210 | +0,004 | +7,2 / +3,7 / +6,1 | 30 | +0,025 | +8,6 / +7,6 / +6,2 |
| 2020 | 513 | -0,017 | +31,0 / +32,7 / +23,4 | 205 | -0,027 | +14,1 / +19,0 / +14,6 |
| 2021 | 129 | -0,066 | -16,9 / -11,3 / -2,7 | 16 | -0,056 | -11,8 / -3,5 / -1,4 |
| 2022 | 695 | +0,003 | -4,0 / -4,5 / -2,3 | 141 | +0,017 | +1,2 / -0,3 / -0,6 |
| 2023 | 336 | +0,013 | +11,8 / +7,3 / +6,1 | 31 | -0,096 | -8,7 / +3,4 / +3,7 |
| 2024 | 216 | -0,035 | -4,3 / -1,7 / +1,1 | 41 | +0,016 | +1,7 / +2,5 / +2,5 |
| 2025 | 383 | -0,029 | +6,2 / +8,8 / +5,1 | 43 | -0,075 | +1,0 / +3,8 / +3,5 |
| 2026 | 155 | -0,010 | +5,5 / +5,8 / +5,2 | 22 | -0,046 | -3,6 / +4,8 / +4,7 |

n < 100 olan yıllar ÖLÇÜLEMEDİ sayılır, yalnız gösterimdir. Hiçbir yılda ve kolda oynaklık eşli alt uç > 0 değil. Eşlemesiz tek artı yıl ABD 2020 (+0,064 [+0,046; +0,134]): oynak hisseler o yıl daha çok sıçradı, oynaklık eşlenince kayboluyor.

### 5. Yan tablo 3: yığılma (betimleme, hüküm yok; dönem penceresi ileriye de bakar)
ABD'de 8, Avrupa'da 3 ayrı dönem.

| | ABD içinde | ABD dışında | Avrupa içinde | Avrupa dışında |
|---|---|---|---|---|
| hafta sayısı | 64 | 431 | 20 | 475 |
| olay (pay) | 1.448 (%51) | 1.369 (%49) | 238 (%43) | 318 (%57) |
| olay 15 hafta ortancası | +16,7 | -3,9 | +10,6 | +1,7 |
| olay ortalaması | +22,0 | +3,0 | +14,2 | +3,3 |
| evren ortancası, aynı haftalar (olay ağırlıklı) | +11,5 | +0,4 | +13,0 | +2,5 |
| evren ortancası, dönemin bütün haftaları | +8,1 | +1,6 | +9,7 | +1,6 |
| olayın p - 0,50'si (oynaklık eşli) | +0,001 | -0,028 | -0,040 | -0,007 |

| Dönem | olay | 4 haftada en yüksek evren payı | olay ortancası | evren ortancası |
|---|---|---|---|---|
| ABD 14.12.2018 - 25.01.2019 | 72 | %6,6 | +20,2 | +13,5 |
| ABD 13.03.2020 - 08.05.2020 | 452 | %42,4 | +31,4 | +23,3 |
| ABD 21.01.2022 - 04.03.2022 | 105 | %6,9 | -32,3 | -9,8 |
| ABD 06.05.2022 - 05.08.2022 | 310 | %11,4 | -4,4 | -3,3 |
| ABD 07.10.2022 - 18.11.2022 | 152 | %8,8 | +18,8 | +8,8 |
| ABD 20.10.2023 - 01.12.2023 | 102 | %6,0 | +27,6 | +13,8 |
| ABD 28.03.2025 - 16.05.2025 | 178 | %11,9 | +20,7 | +9,9 |
| ABD 03.04.2026 - 01.05.2026 | 77 | %5,4 | +14,4 | +6,5 |
| Avrupa 13.03.2020 - 08.05.2020 | 165 | %29,8 | +10,8 | +14,2 |
| Avrupa 24.06.2022 - 22.07.2022 | 30 | %5,3 | -11,9 | -6,2 |
| Avrupa 14.10.2022 - 18.11.2022 | 43 | %6,2 | +25,9 | +12,8 |

(Evren ortancası = dönem haftalarının haftalık evren ortancalarının ortancası.) OKUMA (hüküm değil): ABD'de 8 dönemin 6'sında piyasa sonraki 15 haftada yükseldi, 2'sinde (ikisi de 2022) düştü ve sepet daha çok düştü. Sepetin mutlak kazancı bu dönemlerden geliyor; dönemler dışında ABD ortancası eksi. İki pazarın dönemleri aynı piyasa olaylarıdır; bağımsız sayı değildir.

### 6. Kullanılabilirlik (10 yuva, başlangıç 1,00)
| | ABD (Oca 2017 - Ağu 2026) | Avrupa (Eyl 2017 - Ağu 2026) |
|---|---|---|
| sepet, 200 dolum sırasının ortancası [%5; %95] | 0,94 [0,49; 1,84] | 1,37 [1,13; 1,65] |
| rastgele evren portföyü ortancası; %90'lığı | 3,47; 6,17 | 1,83; 2,31 |
| sepetin geçtiği rastgele portföy payı (şart %90) | %0 | %9 |
| oynaklık eşli rastgele portföy (bilgi) | 4,55 (sepet %0,5'ini geçti) | 2,05 (%5,5) |
| evreni beklemek; her hafta eşitlenmiş (bilgi) | 3,49; 4,90 | 1,96; 2,05 |
| en derin düşüş, sepet / rastgele / beklemek | -%68 / -%41 / -%38 | -%35 / -%24 / -%32 |
| %0,2 maliyetle sepet (bilgi) | 0,83 | 1,26 |
| dolan işlem / olay; yuva doluluğu | 312 / 2.817; %93 | 200 / 556; %64 |

Şartlar: rastgelelerin %90'ı HAYIR / HAYIR; beklemek HAYIR / HAYIR; olay ortancası > 0 EVET / EVET. 'Beklemek' de yalnız yaşayanlarla hesaplı.
NEDEN olay ortalamasından bu kadar kötü (bağımsız kodla sayıldı): 10 yuva yığılma haftalarındaki yüzlerce olaydan birkaçını alabiliyor; dolan işlemlerin ortalama getirisi ABD'de +%1,8 (aynı dolumlarda evren +%5,1), bütün olaylarınki +%12,8 (evren +%10,6). Yani olay ağırlıklı ortalama, birkaç kalabalık haftayı sayar; zamana yayılmış para onu alamaz.

### 7. Duyarlılık (ön kayıtsız bilgi; p - 0,50)
Son 15 haftada sepette bulunan hisse de eşten çıkarılınca: ABD -0,018 [-0,034; -0,000], Avrupa -0,034 [-0,071; +0,020]. En az 10 eş: aynı sonuç. Etiket bu okumalara bağlı değil.

### 8. Soruya yanıt (ölçülen)
Karşılaştırma değişti (düşmüş ikiz yerine bütün evren), sonuç değişmedi. Mutlak yükseliş gerçek; ABD ortancası +%7,1, ama aynı haftalarda bütün evren +%5,1, aynı oynaklıktaki hisse +%6,3. Kazanç o haftaların piyasasından ve oynaklıktan geliyor, sepetin kendisinden ölçülebilir ek kazanç çıkmadı.

### 9. Yeniden üretim (K11)
Ayrı kod (bu dosyaları içe aktarmadan, ham günlük veriden) aynı 2.817 ve 556 olayı buldu; en büyük p farkı 5e-7 (yuvarlama). Portföy ayrı kurguyla (yuva başına ayrı kasa): ABD 0,85, aynı dolumlarda evren 3,91; Avrupa 1,61 / 1,91: aynı yön. Aynı yazarın ikinci yazımıdır, bağımsız denetçi değildir.

## SINIRLAR
Yalnız yaşayan hisseler (derin düşmüş sepette batan yok: getiri yukarı yanlı, -%33 / yarıya inme eksik); haftalık kapanış; Avrupa yerel para; düzeltilmiş fiyatla >= 2 şartı; açık veri; BIST yok; olayların yarısı 8 döneme yığılı, gerçek bağımsız gözlem sayısı n'den çok küçük (ay kümeli aralık bunu kısmen taşır).

## HATA
1. Ön kayıtta KONTROL LİSTESİ tablosu yok (14 Kasım kuralı; erken şemadaki eksiğin tekrarı). Ön kayıt değiştirilmedi; tablo getiri okunmadan rapora yazıldı, `olc` kapıyı buradan geçti.
2. Ön kayıtta 'evreni beklemek' (al-tut mu, her hafta eşitleme mi) ve rastgele portföyün oynaklık eşlemesi yazılmamış; en sade okuma kullanıldı, ötekiler bilgi satırı. Sonuç hepsinde aynı.
3. Ölçüm kodunda sonucu değiştiren hata bulunmadı.
