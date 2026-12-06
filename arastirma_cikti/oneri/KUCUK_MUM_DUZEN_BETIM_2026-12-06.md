# Küçük mum: 'öbek dizilimi / düzen' betimlemesi (2026-12-06)

Sürüm: kucuk_mum_duzen_betim 1.0 (2026-12-06) · iş tanımı (ön kayıt) KUCUK_MUM_DUZEN_BETIM_IS_TANIMI_2026-12-06.md (3a811de) · BETİMLEME: kapı / eşik / kural yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet / sonrası yok.

## Sentetik test (§4.1, EK 1 ile)

İlk `test` asıl ön kayıt beklentileriyle EXIT 1 verdi ((i) D1 ve (iii) D3 beklentileri ölçü tanımıyla çelişiyordu; (iii) kurgusu yazılı değildi); `kos` koşmadı. EK 1 (2d0f0a2) kör etiketlere bakılmadan beklentileri ve (iii) kurgusunu düzeltti.

| pencere | D1_HIZA_DOGRU | D2_HIZA_YATAY | D3_ORTUSME | D4_ADIM | D5_ADIM_VERIMI | D6_DIP_HIZA | D7_BOY_TEKDUZE | D8_ORTUSME_KOK | küçük mum (0,75 S) |
|---|---|---|---|---|---|---|---|---|---|
| i_duz | 0,07 | 0,07 | 0,61 | 0,09 | 0,07 | 0,07 | 0,00 | 2,16 | 12 / 12 |
| ii_merdiven | 0,00 | 1,73 | 0,00 | 0,50 | 1,00 | 1,73 | 0,00 | 0,18 | 12 / 12 |
| iii_daginik_doji | 0,85 | 1,06 | 0,00 | 1,00 | 0,06 | 1,06 | 0,00 | 0,27 | 12 / 12 |
| iv_zikzak | 0,49 | 0,50 | 0,00 | 1,00 | 0,09 | 0,50 | 0,00 | 0,80 | 12 / 12 |

- GEÇTİ: (i) D2 dördün en küçüğü (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (i) D3 dördün en büyüğü (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (i) D1 < (iii) D1 ve < (iv) D1 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (ii) D1 < (iii) D1 ve < (iv) D1 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (ii) D2 > (i) D2 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (ii) D5 > 0,9 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iii) D1 dördün en büyüğü (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iii) D2 > (i) D2 ve > (iv) D2 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iii) D3 < (i) D3 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iii) D4 > (i) D4 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iii) YK4 küçük mum sayımı 12 / 12 (küçük mum kapısı düzeni görmez) (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iv) D5 < 0,2 (5 tohumda 5 / 5; bilgi)
- GEÇTİ: (iv) D2 > (i) D2 ve < (iii) D2 (5 tohumda 5 / 5; bilgi)
- Okuma: EK 1 (2d0f0a2): (iii) haftalar bağımsız U(-2 S; +2 S); (iv) 0 / 1 S sırayla; mum boyu 0,30 S, gövde ~0,017 S. İlk `test` (asıl ön kayıt beklentileriyle) EXIT 1 verdi; `kos` o zaman koşmadı.

## A: kör set 1 (32 sayfa; ✓ 5, ✗ 27; SIKI kol ✓ 4, ✗ 12)

AUC ön kayıtlı yönde (K = küçük düzen, B = büyük düzen; 0,50 = ayırmıyor); aralık sınıf içi bootstrap %95 (2.000; tohum 20261211).

| ölçü | yön | ✓ değerleri (s.2, 9, 13, 16, 19 sırasıyla) | ✗ ortanca [Q25; Q75] | AUC 32 | AUC SIKI | bootstrap %95 | rho (incelik) | karar |
|---|---|---|---|---|---|---|---|---|
| D1_HIZA_DOGRU | K | 0,17; 0,40; 0,16; 0,08; 0,18 | 0,30 [0,21; 0,44] | 0,80 | 0,88 | [0,54; 0,98] | 0,19 | ADAY SIRALAMA ÖLÇÜSÜ |
| D2_HIZA_YATAY | K | 0,24; 0,74; 0,21; 0,11; 0,23 | 0,43 [0,34; 0,62] | 0,79 | 0,88 | [0,49; 0,99] | 0,18 | BU ETİKETLERLE AYIRMIYOR |
| D3_ORTUSME | B | 0,61; 0,47; 0,46; 0,57; 0,39 | 0,44 [0,39; 0,48] | 0,72 | 0,67 | [0,46; 0,94] | -0,15 | BU ETİKETLERLE AYIRMIYOR |
| D4_ADIM | K | 0,16; 0,21; 0,17; 0,11; 0,16 | 0,23 [0,18; 0,30] | 0,76 | 0,56 | [0,56; 0,92] | 0,01 | BU ETİKETLERLE AYIRMIYOR |
| D5_ADIM_VERIMI | K | 0,29; 0,26; 0,13; 0,23; 0,15 | 0,31 [0,16; 0,57] | 0,65 | 0,67 | [0,47; 0,82] | 0,23 | BU ETİKETLERLE AYIRMIYOR |
| D6_DIP_HIZA | K | 0,10; 0,88; 0,32; 0,20; 0,21 | 0,50 [0,42; 0,68] | 0,82 | 0,96 | [0,49; 1,00] | 0,24 | BU ETİKETLERLE AYIRMIYOR |
| D7_BOY_TEKDUZE | K | 0,58; 0,17; 0,30; 0,27; 0,36 | 0,38 [0,25; 0,55] | 0,62 | 0,44 | [0,38; 0,84] | 0,36 | BU ETİKETLERLE AYIRMIYOR |
| D8_ORTUSME_KOK | B | 1,38; 1,20; 1,13; 1,36; 0,75 | 1,04 [0,92; 1,20] | 0,67 | 0,60 | [0,33; 0,94] | 0,01 | BU ETİKETLERLE AYIRMIYOR |
| şerit inceliği (M9; referans) | K | 0,10; 0,27; 0,19; 0,16; 0,07 | 0,37 [0,25; 0,57] | 0,93 | 0,96 | [0,79; 1,00] | 1,00 | referans |

- En büyük AUC: D6_DIP_HIZA (0,82); permütasyon p (sekiz ölçünün en büyüğü, 2.000) = 0,067.
- KARAR ETİKETİ: ADAY SIRALAMA ÖLÇÜSÜ: D1_HIZA_DOGRU

## A2: inceliği ✓ aralığında olan ✗ sayfalar (incelik <= ✓'lerin en büyüğü; yalnız tablo, n küçük)

| sayfa | kol | Cemal | incelik | D1_HIZA_DOGRU | D2_HIZA_YATAY | D3_ORTUSME | D4_ADIM | D5_ADIM_VERIMI | D6_DIP_HIZA | D7_BOY_TEKDUZE | D8_ORTUSME_KOK |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | S | ✗ | 0,11 | 0,31 | 0,38 | 0,47 | 0,20 | 0,35 | 0,44 | 0,18 | 1,00 |
| 1 | G | ✗ | 0,19 | 0,36 | 0,38 | 0,46 | 0,24 | 0,05 | 0,45 | 0,18 | 1,26 |
| 20 | S | ✗ | 0,19 | 0,24 | 0,50 | 0,38 | 0,15 | 0,60 | 0,64 | 0,25 | 0,85 |
| 8 | G | ✗ | 0,23 | 0,21 | 0,24 | 0,42 | 0,25 | 0,10 | 0,33 | 0,24 | 1,35 |
| 27 | R | ✗ | 0,23 | 1,26 | 2,18 | 0,40 | 1,13 | 0,44 | 3,53 | 0,22 | 0,93 |
| 4 | G | ✗ | 0,24 | 0,15 | 0,44 | 0,45 | 0,26 | 0,48 | 0,50 | 0,35 | 1,11 |
| 5 | G | ✗ | 0,25 | 0,22 | 0,67 | 0,47 | 0,24 | 0,64 | 0,70 | 0,37 | 0,89 |
| 19 | S | ✓ | 0,07 | 0,18 | 0,23 | 0,39 | 0,16 | 0,15 | 0,21 | 0,36 | 0,75 |
| 2 | S | ✓ | 0,10 | 0,17 | 0,24 | 0,61 | 0,16 | 0,29 | 0,10 | 0,58 | 1,38 |
| 16 | S | ✓ | 0,16 | 0,08 | 0,11 | 0,57 | 0,11 | 0,23 | 0,20 | 0,27 | 1,36 |
| 13 | S | ✓ | 0,19 | 0,16 | 0,21 | 0,46 | 0,17 | 0,13 | 0,32 | 0,30 | 1,13 |
| 9 | G | ✓ | 0,27 | 0,40 | 0,74 | 0,47 | 0,21 | 0,26 | 0,88 | 0,17 | 1,20 |

A2 içinde AUC (ön kayıtlı yön; ✓ 5 / ✗ 7): D1_HIZA_DOGRU 0,74; D2_HIZA_YATAY 0,80; D3_ORTUSME 0,74; D4_ADIM 0,86; D5_ADIM_VERIMI 0,71; D6_DIP_HIZA 0,83; D7_BOY_TEKDUZE 0,34; D8_ORTUSME_KOK 0,69.
- Ek satır (§5) D1_HIZA_DOGRU: incelikle |rho| = 0,19; A2'de AUC 0,74 -> incelikten ayrı bilgi taşıyor (n küçük).

## B: Cemal'in daire içine aldığı 6 öbek / aynı sayfadaki kod kutusu (GERİYE BAKIŞLI, ± 2 hafta, n = 6; hüküm yok)

| öbek | hisse | hafta (0 = ▲) | taraf | n | D1_HIZA_DOGRU | D2_HIZA_YATAY | D3_ORTUSME | D4_ADIM | D5_ADIM_VERIMI | D6_DIP_HIZA | D7_BOY_TEKDUZE | D8_ORTUSME_KOK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| iki görünüm s.4 | TEHOL | -31 .. -20 | Cemal öbeği | 12 | 0,73 | 0,86 | 0,35 | 0,14 | 0,07 | 0,72 | 1,13 | 0,88 |
| iki görünüm s.4 | TEHOL | -31 .. -20 | kod kutusu | 9 | 0,43 | 0,70 | 0,17 | 0,27 | 0,30 | 1,03 | 1,21 | 0,65 |
| iki görünüm s.5 | GSDDE | -55 .. -40 | Cemal öbeği | 16 | 0,27 | 0,50 | 0,43 | 0,23 | 0,68 | 0,49 | 0,62 | 1,18 |
| iki görünüm s.5 | GSDDE | -55 .. -40 | kod kutusu | 9 | 0,23 | 0,23 | 0,51 | 0,19 | 0,34 | 0,25 | 0,44 | 1,33 |
| iki görünüm s.11 | RKLB | -37 .. -26 | Cemal öbeği | 12 | 0,38 | 0,44 | 0,49 | 0,23 | 0,18 | 0,40 | 0,57 | 1,15 |
| iki görünüm s.11 | RKLB | -37 .. -26 | kod kutusu | 9 | 0,22 | 0,22 | 0,53 | 0,18 | 0,09 | 0,14 | 0,33 | 1,35 |
| iki görünüm s.12 öbek 1 | RKLB | -61 .. -50 | Cemal öbeği | 12 | 0,33 | 0,55 | 0,52 | 0,23 | 0,60 | 0,53 | 0,51 | 1,07 |
| iki görünüm s.12 öbek 1 | RKLB | -61 .. -50 | kod kutusu | 9 | 0,38 | 0,38 | 0,39 | 0,24 | 0,09 | 0,46 | 0,18 | 0,93 |
| iki görünüm s.12 öbek 2 | RKLB | -35 .. -21 | Cemal öbeği | 15 | 0,64 | 0,65 | 0,47 | 0,25 | 0,19 | 0,45 | 0,97 | 1,11 |
| iki görünüm s.12 öbek 2 | RKLB | -35 .. -21 | kod kutusu | 9 | 0,38 | 0,38 | 0,39 | 0,24 | 0,09 | 0,46 | 0,18 | 0,93 |
| iki görünüm s.21 (kör set s.19) | (kör) | -28 .. 0 | Cemal öbeği | 29 | 0,19 | 0,30 | 0,36 | 0,12 | 0,19 | 0,21 | 0,99 | 1,14 |
| iki görünüm s.21 (kör set s.19) | (kör) | -28 .. 0 | kod kutusu | 9 | 0,18 | 0,23 | 0,39 | 0,16 | 0,15 | 0,21 | 0,36 | 0,75 |

## C: rastgele taban (40 hisse x 25 rastgele 9 haftalık pencere, 2016 sonrası, tohum 20261211; geçerli 1000)

| ölçü | Q10 | ortanca | Q90 | ✓ sayfaların yüzdelik sırası (s.2, 9, 13, 16, 19) |
|---|---|---|---|---|
| D1_HIZA_DOGRU | 0,19 | 0,40 | 0,84 | 0,07; 0,50; 0,06; 0,01; 0,08 |
| D2_HIZA_YATAY | 0,32 | 0,67 | 1,53 | 0,05; 0,56; 0,03; 0,00; 0,04 |
| D3_ORTUSME | 0,31 | 0,42 | 0,52 | 0,99; 0,71; 0,70; 0,96; 0,38 |
| D4_ADIM | 0,17 | 0,34 | 0,67 | 0,08; 0,17; 0,10; 0,02; 0,09 |
| D5_ADIM_VERIMI | 0,09 | 0,44 | 0,89 | 0,33; 0,28; 0,15; 0,25; 0,17 |
| D6_DIP_HIZA | 0,35 | 0,73 | 1,63 | 0,00; 0,62; 0,07; 0,01; 0,02 |
| D7_BOY_TEKDUZE | 0,23 | 0,46 | 0,83 | 0,69; 0,03; 0,20; 0,15; 0,32 |
| D8_ORTUSME_KOK | 0,69 | 0,97 | 1,31 | 0,94; 0,82; 0,72; 0,93; 0,17 |

## Göz levhası

- KM_SCR/duzen/duzen_levha.png: D1'e göre en düzenli 6 ve en düzensiz 6 kör sayfa (adsız, tarihsiz, ✓ / ✗ yazılmadı). Sayfa eşlemesi yalnız KM_SCR/duzen/duzen_sonuc.json'da.

## Notlar

- Kör set kaynakları (fiyat, kos sonucu, anahtar) <scratchpad>/oneri_kor/kor/'dan okundu: kucuk_mum_kor_set modül değişkenleri KS_FIYAT / KS_KOS / KS_ANAHTAR bu süreçte o yollara çevrildi (dosya değişmedi); kb_veri anahtar sha256'sını kos sonucuyla denetledi. 6 hisse: <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl; sayfa eşlemesi <scratchpad>/oneri_iki/iki/pdf_meta_iki.json; şerit inceliği kucuk_mum_kor_betim_2026-12-06.csv (M9).
- S: pencereden önceki en çok 156 geçerli haftanın b ortancası, en az 26 (ön kayıt §3); kör set betimindeki S'den (en az 52) yalnız kısa geçmişte farklı olabilir.

## Okuma notları (koşudan sonra yazıldı; ölçü / eşik değişmedi)

- D1'in AUC'si tam eşikte: 135 çiftin 108'i = 0,800 (>= 0,80). Tek bir çiftin yer değiştirmesi etiketi değiştirir; sınır sonucudur.
- Permütasyon p (0,067) ön kayıt §5'e göre EN BÜYÜK AUC'nin (D6 0,82) p'sidir; D1'in kendi AUC'si (0,80) daha küçük olduğundan onun aile düzeltmeli p'si bundan büyüktür. D6 ve D2 bootstrap alt ucu 0,49 ile aday olmadı.
- D1 ile incelik arasında rho 0,19: iki ölçü büyük ölçüde farklı sayfaları sıralıyor. A2'de (inceliği ✓ aralığında 7 ✗) D1 AUC 0,74; D4 0,86, D6 0,83, D2 0,80 daha yüksek.
- B (geriye bakışlı, n = 6): Cemal'in daire içine aldığı öbeklerin D1'i 6'nın 4'ünde aynı sayfadaki kod kutusundan BÜYÜK (daha az 'hizalı'); öbekler 12 - 29 hafta, kod kutuları 9 hafta. D1 Cemal'in öbeklerini kod kutularından ayırmıyor; hüküm yazılmaz.
- C: ✓ sayfaların D1 yüzdeliği rastgele 9 haftalık pencerelere göre 0,01 - 0,08 (s.9 hariç: 0,50).
- K11: üç hücre (s.16 D1 0,084656; s.2 D3 0,608587; s.9 D6 0,883545) duzen modülü import edilmeden, kucuk_mum_kesme_denetim'in bağımsız haftalamasıyla yeniden üretildi: üçü de aynı.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; taban: aynı havuzda rastgele 9 haftalık pencereler (C) ve kör setin rastgele kolu; permütasyon tabanı |
| K2 | geleceğe bakma | EVET | Her kör sayfa ve öbek ▲ / T'de fiziksel kesik veriden (kb_kesik_w); dz_pencere girişte w.iloc[:t + 1]; S yalnız pencere öncesinden |
| K3 | geçerli bar | EVET | Günlük geçerli bar (yr_haftalik) + pencere içinde haftalık V > 0 ve H > L olmayan hafta atılır (sayılır) |
| K4 | tekilleştirme | EVET | 32 ayrı sayfa; sınıf içi bootstrap; ortanca + çeyrekler verildi |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |
| K6 | veri birimi | EVET | Kaynakla aynı düzeltilmiş tek kip; ölçüler oran / log fark (birimsiz) |
| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem gören hisseler (kör set raporunda yazılı); sonuç yalnız bu 32 sayfa için |
| K8 | örneklem ve dönem | EVET | ✓ n = 5 (SIKI'da 4): örneklem yetersiz; ✓ değerleri tek tek; sekiz ölçü için permütasyonla çoklu deneme düzeltmesi; 'bulgu' denmez |
| K9 | ön kayıt | EVET | İş tanımı 3a811de + EK 1 2d0f0a2 (yalnız sentetik test) koşudan önce commit'li; ölçü / yön / eşik (0,80; 0,50; 0,10) oradan; sentetik test koşudan önce geçti |
| K10 | ayrıştırma | EVET | Anahtar sha = kos sonucu (kb_veri); pencere_bas ve s = t - L + 1 her sayfada denetlendi; Cemal etiketi kb_etiket (32 / 32) |
| K11 | yeniden üretim | EVET | Üç hücre (s.16 D1, s.2 D3, s.9 D6) modülden bağımsız haftalamayla yeniden hesaplandı; fark 0 (Okuma notları) |
| K12 | ifade | EVET | Karar etiketi ön kayıt §5 sözcükleriyle; kapı / eşik / kural yazılmadı |
| K13 | süreç | EVET | Çakışma kapısı; yasak dosyalar değişmedi (git status); eski köklere yazılmadı; anahtar.json / seçki anahtarı açılmadı; ağ yok; commit yok; e-posta taraması |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |

## HATA

- (ön kayıt beklentisi; bulan: sentetik test, ilk `test` EXIT 1) asıl §4.1'de (i) 'D1 en küçük' ile (ii) 'merdivende D1 küçük' birlikte sağlanamıyordu (D1 doğruya uyumu ölçer; gürültüsüz merdiven D1 = 0); EK 1 (2d0f0a2) kör etiketlere bakılmadan düzeltti.
- (alt ajan; kurgu) ilk testte (iii) '± 2 S sıçrıyor' rastgele işaretli ± 2 S diye kuruldu; aynı işaret art arda gelen haftalar aynı seviyede kalıp D3'ü şişirdi (0,545). EK 1 kurguyu i.i.d. U(-2 S; +2 S) diye yazılı belirledi.
- (alt ajan; eksik) ilk `kos` raporunda §5'in ek satırı (A2'de ✓'leri öne koyuyor mu) yoktu; A2 içi AUC ve ek satır eklendi, `test` + `kos` yeniden koşuldu (ölçü tanımı ve sonuç değişmedi).

## ÖNERİ (koşulmadı)

- Düzen ölçüsünü kutu yüksekliğine göre değil, kutunun sağındaki / solundaki mumlara göre (grafik cetveli) ölçmek: Cemal'in 'bölgeler bir arada olunca görüyorum' sözü düzen için de geçerli olabilir.
- Cemal'in 'düzen' tanımı gelince (ör. 'gövde ortaları tek çizgide', 'dipler aynı seviyede') o tanım ön kayıtla tek ölçü olarak yazılır ve YENİ kör etiketle sınanır (bu 32 sayfa artık ölçü seçmede kullanıldı).
