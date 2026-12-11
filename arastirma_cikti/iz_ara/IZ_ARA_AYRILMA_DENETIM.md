# İZ ARAMA — DEVİR 7 / Y2 'AYRILMA HİSSELERİ' — BAĞIMSIZ DENETİM (8 Aralık 2026)

Denetçi: ayrı alt ajan. Ölçüm ajanının raporları, kodları, kontrol dosyaları ve satır dosyaları OKUNMADI; tanımlar EK16 + EK18 ön kayıtlarından kendi kodumla kuruldu (arastirma_cikti/iz_ara/iz_ara_ayrilma_denetim.py; komutlar liste / olc / sizinti / curut / kars). Ölçümün sonuç json'u (iz_ara_ayrilma2_sonuc.json) yalnız EN SON adımda açıldı. Ara dosyalar: IA_SCR/ayrilma_denetim/ (durum.json, adim1..4 json, olay_S1_denetci.csv, olay_S2_denetci.csv, yeni_kote_S1_denetci.csv). Sonuç: arastirma_cikti/iz_ara/iz_ara_ayrilma_denetim.json. Ağ isteği yok.

## 1. Ayrılma listesi (ham SEC'ten)
- 3.749 ham CIK dosyası (+ ek sayfaları); ilk 10-12B / 10-12B/A tarihi 2012-06-01 ve sonrası: 156 hisse. F (ilk geçerli bar) 0..400 takvim günü içinde: 138 (13 hissede F formdan önce = eski hisse; 5 hissede 400 günden sonra).
- Denetçi listesi 136; ölçüm kimlik dosyası 136; ORTAK 136; ilk 10-12B ve F tarihlerinin hepsi aynı (fark 0).
- Ön kayıt yazımı belirsiz: 'F'den önce panelde barı olan hisse ayrılma sayılmaz' HARFİYEN uygulanınca liste 122 olur: 16 gerçek ayrılma (CARR, CARS, CNXC, CSW, CTRE, ESAB, FOXA, FTDR, FTRE, HONA, MFP, SLVM, STHO, WS, XPEL, XPER) F'den 1-9 gün önce hacimsiz 'when-issued' satırı taşıyor. Birincil liste AMAÇ okumasıyla kuruldu (eski hisse = 10-12B'den önce satır, ya da F = panel başı 2013-01-02); ölçüm de aynı okumayı kullanmış. F = panel başı olan 2 hisse (ABBV, PRTA) iki listede de dışarıda (2013 öncesi işlem bilinemez; ABBV gerçek ayrılmadır: tutucu dışlama).
- Bilinen cevap: PYPL, ABBV (dışarıda; yukarıda), OTIS, KD, GEHC, FTV, HPE, CTVA, DOW, SOLV, GEV, VLTO ham dosyadan doğru tarihle bulundu; KHC, BKR, VTRS, ZTS 10-12B'siz (birleşme / halka arz) doğru olarak listede değil; KVUE, WBD panelde yok.
- Panelde olmayan 10-12B'li CIK: SAYILAMADI (ham dosyalar yalnız panelin 3.749 CIK'ı için indirilmiş).

## 2. S1 ve S2 (EK18 tanımıyla, kendi kodum)
| | denetçi | ölçüm |
|---|---|---|
| S1 n | 111 | 111 |
| S1 SIRA [%95, ay kümeli] | +0,0595 [+0,0025; +0,1213] | +0,0587 [+0,0004; +0,1189] |
| S1 ilk 10 hariç | +0,0211 [-0,0353; +0,0795] | +0,0200 [-0,0383; +0,0725] |
| S1 2013-17 / 2018-21 / 2022-25 | +0,003 (n 42) / +0,074 (31) / +0,111 [+0,012; +0,209] (38) | +0,001 / +0,072 / +0,111 |
| S2 n | 110 | 107 |
| S2 SIRA | +0,0556 [-0,0094; +0,1208] | +0,0535 [-0,0069; +0,1198] |
| S2 ilk 10 hariç | +0,0140 [-0,0478; +0,0772] | +0,0102 [-0,0483; +0,0713] |
| S2 hücreler | +0,049 / -0,038 / +0,139 [+0,046; +0,234] | +0,045 / -0,059 / +0,154 |
| TANI (sonraki 250 gün oynaklık olay / eş) | S1 1,005; S2 1,227 | S1 0,999; S2 1,216 |
| Yeni kote (S1 kuralı) n, SIRA | 722, -0,056 [-0,085; -0,023] | 712, -0,065 [-0,097; -0,031] |
| Ayrılma - yeni kote | +0,115 [+0,047; +0,182] | +0,123 [+0,054; +0,192] |
| Etiket | EMARE (ZAYIF; kalan a2, e) | EMARE (ZAYIF; kalan a2, e) |

Mutlak (S1): r250 ortalama olay +%55,9 / eş +%13,7 / likit evren +%12,5; ortanca +%13,8 / eş ortancası +%6,3 / evren +%6,9; artıda bitiren %61 / %55 / %56; 250 günde ikiye katlayan %11,7 / %9,6 / %8,6; yarıya inen %16,2 / %17,4 / %15,5. FARK ortalaması +0,42 [+0,005; +1,16], medyanı +0,048 (ortalama tek olaydan: SNDK +%3.698). İkiye katlama farkı S1 +0,021 [-0,032; +0,077]; S2 +0,090 [+0,024; +0,160]. Yarıya inme farkı S1 -0,011 [-0,077; +0,053].
S2 mutlak: r250 ortalama +%33,8 / eş +%11,7; ortanca +%12,3 / +%5,1; ikiye katlayan %16,4 / %7,3; yarıya inen %13,6 / %12,5.
En iyi 5 (S1): SNDK, CRNC, RHLD, GRAL, GEV; en kötü 5: ORBS, CVEO, RENX, RYAM, KLXE (ölçümle aynı).

## 3. Geleceğe bakma taraması
- 25 olay elle (tohumlu): hepsinde F ilk 10-12B'den sonra; giriş = F + 60 işlem günü açılışı; OYN40 penceresi F+20 .. F+59 (giriş gününden önceki son gün dahil, giriş günü hariç); DV20 penceresi giriş-20 .. giriş-1; kova verisinin son günü < giriş günü (25 / 25).
- Kesme testi (50 olay, S1 ve S2 ayrı): matrisler giriş gününde fiziksel kesilip kovalar ve eş seti yeniden kuruldu: fark 0 / 50 (S1), 0 / 50 (S2). Sızıntılı kopya (pencere 10 gün ileri): 50 / 50 fark (test güçlü).
- Sınır: evren bugün yaşayan hisseler (K7); sektör kolu bugünkü SIC'i kullanır.

## 4. Çürütme kolları
| kol | S1 SIRA [%95] | S2 SIRA [%95] | okuma |
|---|---|---|---|
| (i) en büyük 1 hariç | +0,056 [-0,001; +0,116] | +0,052 [-0,014; +0,115] | KIRILGAN (tek olay çıkınca alt uç < 0) |
| (i) 3 hariç | +0,048 [-0,010; +0,108]; FARK +0,04 [-0,06; +0,15] | +0,044 [-0,017; +0,108] | kırılgan |
| (i) 5 hariç | +0,041 [-0,017; +0,096]; FARK +0,01 | +0,035 [-0,023; +0,100] | kırılgan |
| (i) 10 hariç | +0,021 [-0,035; +0,080]; FARK -0,03 [-0,12; +0,05] | +0,014 [-0,048; +0,077]; FARK -0,02 | kırılgan; FARK işaret değiştiriyor |
| (ii) 2022-25 hariç | +0,033 [-0,039; +0,102] (n 73) | +0,012 [-0,067; +0,094] | kırılgan (etki son dönemde) |
| (iii) giriş +10 gün (F+70 / F+30) | +0,046 [-0,011; +0,103] | +0,053 [-0,004; +0,120] | kırılgan |
| (iv) OYN onda bir x DV üçte bir | +0,058 [+0,0005; +0,120] | — | kaldı (sınırda) |
| (iv) OYN beşte bir x DV beşte bir | +0,056 [-0,001; +0,118] | — | kırılgan |
| (iv) OYN onda bir x DV beşte bir | +0,060 [+0,004; +0,122] | — | kaldı (sınırda) |
| (iv) S2 DV onda bir | — | +0,055 [-0,011; +0,120] | değişmedi (S2 zaten geçmiyor) |
| (v) sektör: kova + aynı SIC2 (en az 3 eş) | +0,000 [-0,081; +0,087] (n 48) | +0,042 [-0,039; +0,128] (n 58) | kırılgan; n düşük, SIC bugünkü |
| (v) sektör: SIC2 + DV üçte bir (en az 5 eş) | +0,026 [-0,047; +0,101] (n 66) | +0,025 [-0,056; +0,113] (n 60) | kırılgan |
| (vi) giriş YILI kümeli bootstrap | +0,060 [-0,014; +0,133] | +0,056 [-0,021; +0,127] | kırılgan |
| (vii) gidiş-dönüş %1 maliyet | +0,052 [-0,005; +0,114] | +0,049 [-0,016; +0,114] | kırılgan |
| (viii) ayrılma - yeni kote (S1) | +0,115 [+0,047; +0,182] | — | kaldı; ama yeni kote kendisi eşlerinden geride (-0,056): farkın yarıdan çoğu yeni kotenin zayıflığı |
| (ix) r60 (bilgi) | +0,046 [-0,011; +0,101] | +0,032 [-0,029; +0,096] | — |
| (ix) r120 (bilgi) | +0,085 [+0,032; +0,138] | +0,071 [+0,014; +0,125] | lehte (bilgi; seçim sonrası) |
| (ix) r500 (bilgi) | +0,014 [-0,044; +0,072] (n 103) | +0,022 [-0,046; +0,087] | etki 2. yılda kayboluyor |
| (x) sahte ayrılma plasebosu | 70 aday, 43 ölçüldü: +0,016 [-0,065; +0,101]; ayrılma - sahte +0,044 [-0,055; +0,146] | — | sahte grup sıfır; ama ayrılmadan ayrışma anlamlı değil |
| PL1 (50 tekrar; kendi) | 'alt uç > 0' %6; yanlılık +0,004 | %2; +0,007 | temiz |

Sahte ayrılma tanımı: panelde ilk geçerli işlem günü 2013-01-02'den sonra, ham dosyada 10-12B, 10-12B/A, 10-12G, S-1 ve 424B4 YOK (doğrudan kote, ADR, F-1 ile gelenler vb.). Yeni kote tanımı (denetçinin okuması; EK16 zamanlama yazmıyor): 10-12B / 10-12G yok, S-1 ya da 424B4 F'den 0..400 takvim günü önce, F panel başından sonra, F öncesi panel satırı yok; SPAC = ilk 60 gün kapanış 9,50-10,50 ve boy ortancası < %0,5 ya da SIC 6770 (1.076 aday, 44 SPAC çıktı).

## 5. Karşılaştırma ve hüküm
S1 n 111 / 111; SIRA_S1 farkı 0,0008; S2 n 110 / 107 (ölçümde DV eşiği 15 olay atıyor, bende 4: DV20 hesabının uygulama farkı; kod okunmadığı için nedeni SAYILAMADI; sonuç değişmiyor); hücreler 0,002 - 0,02 farkla; yeni kote 722 / 712, fark +0,115 / +0,123; şartlar a1 EVET, a2 HAYIR, b EVET, c EVET, d EVET, e HAYIR iki tarafta aynı; (f) portföy denetçide yeniden kurulmadı (r250 ortancası > 0 ve yarıya inme farkı <= 0 tuttu).
HÜKÜM: YENİDEN ÜRETİLDİ. Etiket EMARE (ZAYIF; kalan a2, e) doğru. Ancak (a1) çok ince: S1 alt ucu +0,0025; en büyük TEK olay çıkınca, 2022-25 çıkınca, giriş 10 gün kayınca, yıl kümeli bootstrapta, %1 maliyette ve sektör eşlemesinde alt uç sıfırın altına iniyor. Ayrılma etkisi tek bir sonuca dayanmıyor değil ama 'EMARE (ZAYIF)'ın da en zayıf ucunda.

## KONTROL LİSTESİ
| madde | durum | kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eş aynı giriş günü, aynı OYN40 beşte bir x DV20 üçte bir (S1), DV20 beşte bir (S2), en az 10 eş; PL1 temiz; TANI 1,005 |
| K2 geleceğe bakma | EVET | kesme testi 0 / 50 + 0 / 50; 25 olay elle; sızıntılı kopya 50 / 50 fark. SIC bugünkü (yalnız bilgi kolu) |
| K3 geçerli bar | EVET | F = ilk V > 0 ve H > L satırı; geçersiz giriş barlı olay atılır (S2'de 1) |
| K4 tekilleştirme | EVET | hisse başına tek olay; medyan yanında yazıldı |
| K5 giriş fiyatı | EVET | giriş günü açılışı (AO = Open x AC / Close) |
| K6 veri birimi | EVET (not) | yalnız oran; SNDK panel fiyatları gerçek ekran fiyatından ölçekli görünüyor (2025-05-12 açılış 5,14); oran tutarlı, ama +%3.698'lik tek olay FARK ortalamasını taşıyor |
| K7 hayatta kalma | EVET (sınır) | yalnız yaşayan hisseler; batan / devralınan ayrılmalar yok; panelde olmayan 10-12B'li CIK SAYILAMADI |
| K8 örneklem | EVET | n 111 / 110; hücreler 31-42; yıl yıl yazıldı; küçük örneklem 'bulgu' denmedi |
| K9 ön kayıt | UYGULANMAZ (denetçi) | EK16 / EK18 okundu, değiştirilmedi; denetçi eşik oynatmadı |
| K10 ayrıştırma | EVET | 12 bilinen ayrılmanın 10-12B ve F tarihi ham dosyadan; 136 / 136 tarih eşit |
| K11 yeniden üretim | EVET | S1, S2, hücreler, yeni kote bağımsız kodla |
| K12 ifade | EVET | 'emare / kırılgan' yalnız sayılarla |
| K13 süreç | EVET | defter dosyalarına, .claude'a dokunulmadı; commit yok; ağ yok; e-posta / anahtar yok |
| K14 boyut | UYGULANMAZ | öneri işi değil |

## HATA
1. ÖN KAYIT YAZIMI (EK16 §2): 'F'den önce panelde barı olan hisse ayrılma sayılmaz' harfiyen 16 gerçek ayrılmayı (when-issued hacimsiz satırı olan) eliyor; ölçüm ve denetçi amaç okumasını kullandı. Ölçüm raporunun bunu SAPMA / yorum olarak yazıp yazmadığını denetçi göremez (rapor okunmadı); ana model kontrol etmeli.
2. DENETÇİ (kendi): ilk liste koşusu harfî okumayla 122 verdi; fark nedeni bulunup amaç okumasına geçildi, harfî liste varyant olarak saklandı (ayrilma_liste_harfi.csv); sonucu harfî listeyle yeniden ölçmedim.
3. DENETÇİ (kendi): sızıntılı kopya testi pencereyi ve giriş gününü birlikte kaydırıyor (zayıf negatif kontrol; fark vermesi beklenirdi). PL1 bootstrap'ı 500 tekrar (birincil 2.000).
4. DENETÇİ (kendi): (f) koşulunun 5 yuvalı portföy kısmı yeniden kurulmadı.
5. S2 olay sayısı 110 / 107: DV20 eşiğinde uygulama farkı; neden ölçüm kodu okunmadan SAYILAMADI. Yeni kote 722 / 712: yeni kote tanımında zamanlama EK16'da yazılı değil (her iki tarafın okuması farklı olabilir).
6. K6 notu: SNDK fiyat ölçeği doğrulanmadı (ağ yok); FARK ortalaması (+0,42) bu tek olaya bağlı, SIRA değil.
