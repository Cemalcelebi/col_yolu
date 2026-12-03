# CETVEL DUYARLILIĞI — ÖN KAYIT (3 Aralık 2026)

Gerekçe (somut kusur; IZ_KARNE Ç310): soba ANA tanımının kontrol barlarında günlük oynaklık ortancası %4,6; mevcut cetvel '15 mumda önce +%5 / önce −%5' olayların %41'inde ilk mumda, %77'sinde ilk 3 mumda vuruluyor. Cetvel 15 mumluk hareketi değil sonraki 1-3 mumun yönünü ölçüyor; gerçek getiriye gömülü bir üstünlüğü ne kadar yakaladığı hiç ölçülmedi. Bu çalışma soba formasyonunda **yöntem 2**'dir (yöntem 1 = M0 cetveli, Ç293 / BT2 / BT_ILERI).

Sürücü: arastirma_cikti/cetvel_duyarlilik/cetvel_duyarlilik.py (`say`, `kalibre`, `olc_sahte`, `olc`). Mevcut modüller değişmez; yalnız içe alınır (bt_ileri.bi_veri yükleyicisi, bt_sonrasi.bts_boot_ort / bts_kova). Satır verisi /root/.kasa/ham/cetvel/ (repoya girmez).

KÖR DEĞİL: bu olaylar (BT-2 / BT-2D, 2016-2026) M0 cetveliyle daha önce ölçüldü ve sonuçları görüldü (BT2, BT_ILERI: tutmadı). Yeni ölçüyle çıkan sonuç bu yüzden en fazla 'ADAY (yöntem 2; kör değil)' olur; iz için yeni veride ileri test gerekir.

## 1. Tanımlar (hepsi yalnız <= t verisiyle; E = t+1 barının açılışı; yol = t+1 .. t+15 barları)

- **Veri**: /root/.kasa/ham/kasa_acilis/tam/V_ABD.pkl, bt_ileri.bi_veri ile (MUM_IZI.mi_veri + bt_veri süzgeci: H > L, V > 0, L > 0, sonlu OHLC; açılış [L, H]'ye kırpılır); 4.450 hisse (yükleyici logu); fiyatlar 2026-08-31'de kesik. Yalnız ABD, günlük. 15 mumluk yolu seriyi aşan bar ölçülmez (olay ve kontrol listelerinde zaten yok; kodda CVHata).
- **sg** = ln(C[j] / C[j−1]), j = t−59 .. t (60 getiri; t dahil son 60 bar) standart sapması, ddof 0. t < 60 ya da sg <= 1e-10 -> bar ölçülmez (sayısı yazılır).
- **M0** (mevcut cetvel): 'önce +%5' göstergesi: ilk H >= 1,05·E mumu, ilk L <= 0,95·E mumundan önce -> 1; aynı mumda ikisi / hiçbiri / önce aşağı -> 0 (bts_sinif ile birebir; kodda kontrol barlarının sinif5'iyle eşitliği assert). Fark = olay − eş kontrol payı.
- **M0b** (bilgi): aynı, ±%10.
- **M1a / M1b**: oynaklık birimli çizgi: üst = E·(1 + k·sg), alt = E·(1 − k·sg), k = 2 / 3; gösterge ve fark M0 gibi (doğrusal çizgi, M0 ile aynı biçim).
- **M2**: Z15 = ln(C[t+15] / E) / (sg·√15), ±4'te kırpılır; olay − eş kontrollerin ortalaması.
- **M2r**: olayın Z15'inin kendi eş kontrollerinin Z15'leri içindeki yüzdelik sırası ((daha küçük sayısı + 0,5 · eşit sayısı) / eş sayısı) − 0,50.
- **M3**: A = (en yüksek H[yol] / E − 1) / sg, B = (1 − en düşük L[yol] / E) / sg; N3 = A − B, ±8'de kırpılır; olay − eş ortalaması. (Bilgi: A ve B ayrı saklanır.)
- **Eşleme** (mevcut düzen aynen): eş hücre = aynı takvim ayı × düşüş kovası (bts_kova; dd = C[t] / 250 bar geri en yüksek H (shift 1) − 1) × aynı N; BT-2D'de kontrol DOk <= 0,50; en az 10 eş; eşsiz olay ölçülmez (sayısı yazılır). Kontrol barları: u <= 2022 /root/.kasa/ham/bollinger_toparlanma/bt2_kontrol.pkl (günlük), u >= 2023 /root/.kasa/ham/kasa_acilis/bt_ileri_kontrol.pkl ('iki kontrol dosyası birleşik'; olay listeleri de aynı ayrımla: t <= 2022 bt2_olay.pkl V1 günlük, t >= 2023 bt_ileri_olay.pkl). Not: bt_ileri_kontrol'ün <= 2022 kısmı bt2_kontrol'den biraz farklıdır (N = 3: 51 bar yalnız bt2'de, 222 yalnız bt_ileri'de; hepsi Eylül-Aralık 2022, son 15 bar / olay maskesi farkı); ortak barlarda DOk, kova, E birebir. Ay bazlı eşlemede bu ayrım yalnız 2022 son aylarını etkiler.
- **Hücreler**: t'nin takvim yılı: 2016-19, 2020-22, 2023-24, 2025-26.

## 2. Karar kuralı (her ölçüde aynı; CLAUDE.md 2 Ara 2026)

Hücreler birleşik tek fark (olay ağırlıklı); ay kümeli %95 güven aralığının alt ucu > 0 VE n >= 30 olan hiçbir hücre anlamlı ters değil (hücrenin kendi %95 üst ucu < 0 değil) -> GEÇTİ. Dönemsel: n >= 30 hücrelerde en yüksek − en düşük hücre farkı z >= 1,96 ise '(DÖNEMSEL)'. Aralık: kalibrasyonda analitik küme se (se = sqrt(Σ_ay (Σ(d − ort))²) / n; ort ± 1,96·se); gerçek ölçümde ay kümeli bootstrap 2.000 (bt_sonrasi.bts_boot_ort, tohum 2921; %2,5 / %97,5 yüzdelik).

## 3. AŞAMA A — KALİBRASYON (gerçek olayların sonucu OKUNMAZ; yalnız kontrol barları)

- Havuz: ANA (BT-2D N = 3, DOk <= 0,50) kontrol barları 2016-2026, sg hesaplanabilen; 11.133 bar (2016-19 1.930; 2020-22 4.062; 2023-24 2.739; 2025-26 2.402).
- Her benzetim: havuzdan tabakalı sahte olay örneği: eş hücre (ay × kova) başına hedef sayı, gerçek ANA olaylarının o hücredeki SAYISI (yalnız sayım; sonuçları okunmaz). Hücrede en az 10 eş kalsın diye k = min(hedef, max(0, m − 10)) (m = havuzun hücre barı). Seçilmeyen barlar eş kontrol olur. Sahte olayın ölçüsü ile eşlerin (kalanların) ortalaması / sırası farkı karar kuralına girer.
- Boyutlar: (i) 2023-24 ve 2025-26, hücre başına 300 (gerçek olay sayılarına orantılı en büyük kalan dağıtımı), (ii) dört hücre, gerçek ANA olay sayıları (toplam 1.420; kırpma sonrası ~1.300), (iii) 2023-24 ve 2025-26, hücre başına 60.
- Senaryolar: S0 üstünlük yok (1.000 benzetim; yanlış alarm oranı); gömülü üstünlük (her biri 500 benzetim): sahte olayın yolundaki H, L, C (ve O) bar j'de (j = 1 .. 15) exp(d·g(j)) ile çarpılır, E değişmez; d ∈ {+0,03, +0,05, +0,10} (ln); biçim DÜZGÜN g(j) = j / 15, GEÇ g(j) = 0 (j <= 5), (j − 5) / 10 (j > 5). (O yolda ölçülerin hiçbirine girmez; E = özgün O[t+1].) Eşler hiçbir senaryoda değişmez.
- Her ölçü × boyut × senaryo: yakalama oranı (kural 'geçti' payı), ortalama fark (ölçü biriminde), ortalama gerçekleşen n. Tohum 20261203.
- Ek tablo (benzetimsiz): havuzda M0, M1a, M1b çizgilerinin ilk vuruş mumu (hangi çizgi olursa olsun ilk vuruş): vurulanlarda ortanca; ilk 1 / 3 / 5 / 15 mumda vurulma payı; hiç vurulmayan pay.

### SEÇİM KURALI (sonuç görülmeden; değişmez)

1. Yanlış alarm oranı (S0) üç boyuttan herhangi birinde %5'i aşan ölçü elenir.
2. Kalanlar (M2r, M2, M3, M1b, M1a, M0; M0b yalnız bilgi, seçime girmez) içinde (ii) boyutunda 'd = +%5 DÜZGÜN' yakalama oranı en yüksek olan KARAR ÖLÇÜSÜ olur; en yükseğe 3 puandan yakın (>= en yüksek − 0,03) olanlar arasında öncelik sırası: M2r, M2, M3, M1b, M1a, M0.
3. İkinci ölçü (bilgi; hep raporlanır): (ii) boyutunda 'd = +%5 GEÇ' yakalaması en yüksek olan (aynı 3 puan yakınlık + öncelik sırası). Seçilenle aynı olabilir.
4. M0 her tabloda bilgi olarak yanında yazılır.
5. Her ölçünün ANLAMLI ETKİ değeri = (ii) boyutunda 'd = +%5 DÜZGÜN' gömülünce ortalama fark (500 benzetim ortalaması). TUTMADI / ÖLÇÜLEMEDİ ayrımında kullanılır.
6. Bütün ölçüler elenirse DUR (Aşama B koşulmaz; işaret dosyasına yazılır).

## 4. AŞAMA B — SOBA YENİDEN ÖLÇÜM (seçilen ölçüyle; BİR KEZ)

- **B1 (karar)**: BT-2D N = 3 (ANA), dört hücre; olay − eş kontrol; karar kuralı §2 (bootstrap). Etiket: geçerse 'ADAY (yöntem 2; kör değil)' (dönemselse '(DÖNEMSEL)' eki); geçmezse birleşik %95 üst uç < seçilen ölçünün ANLAMLI ETKİ değeri ise 'TUTMADI (yöntem 2)', değilse 'ÖLÇÜLEMEDİ (yöntem 2)'. Bilgi: BT-2 N = 1 ve BT-2D N = 5 aynı tabloyla; bütün aday ölçüler (M0 .. M3) yan yana (her biri kendi ANLAMLI ETKİ'siyle etiketlenir; karar yalnız seçilen ölçünün ANA etiketidir); 200 plasebo (her olay yerine kendi eş hücresinden rastgele kontrol barı; kontrolün değeri = ölçü − hücre ortalaması (kendisi dahil; bts_plasebo ile aynı); M2r'de kendisi dışındaki hücre kontrolleri içinde sırası − 0,50; tohum 2921) ile seçilen ölçünün sırası; ham R15 = C[t+15] / E − 1 ortalama / ortanca (olay ve eş).
- **B2 (bilgi; 'bağlamın kendisi sıradan bardan iyi mi')**: BAĞLAM barları = ANA kontrol havuzu (11.133 bar). SIRADAN bar = aynı evren (4.450 hisse), aynı takvim ayı, yalnız likidite / fiyat süzgeci (20 gün ortalama işlem değeri >= 500 bin USD, C >= 1; bt_ileri ile aynı) ve ölçülebilirlik (t + 15 <= son bar, sg hesaplanabilir); kapı, bant, kalıp şartı YOK; her ay en çok 3.000 rastgele bar (tohum 20261204). Fark = bağlam barı − aynı ayın sıradan barlarının ortalaması (M2r: aynı ayın sıradan barları içinde sıra − 0,50); dört hücre + birleşik; aynı karar kuralı (bootstrap). Etiket: geçerse 'BAĞLAM: sıradan bardan iyi'; birleşik üst uç < 0 ve n >= 30 hiçbir hücrenin alt ucu > 0 değilse 'BAĞLAM: sıradan bardan kötü'; öteki 'BAĞLAM: ayrışmıyor'. Seçilen ölçü, ikinci ölçü ve M0 ile. Yanına aynı tabloyla: soba ANA olayı − aynı ayın sıradan barları.
- Kod yolu önce `olc_sahte` ile denenir: olay + kontrol (ve bağlam + sıradan) ölçü sütunları birlikte karıştırılır (tohum 20261205), çıktılar scratchpad'e (cv/sahte), ekrana yalnız anahtarlar ve öz denetim eşitlik bayrakları basılır.
- `olc` başında IZ_KARNE.ik_kontrol_kapisi(bu dosya); cetvel_olcum.json varsa ikinci koşu durur. `kalibre` de kapıdan geçer ve cetvel_kalibrasyon.json varsa durur.
- Öz denetim (`olc` sonunda): 5 rastgele ANA olayın E, sg, M0, M0b, M1a, M1b, M2, M3, R15 ve M2r'si ham kopyadan yükleyicisiz ayrı (döngülü) kodla; sg t'de kesik seride aynı (geleceğe bakma); seçilen ölçünün 2023-24 ve 2025-26 hücre farkı satır dosyasından bağımsız kısa kodla.

## 5. SAYIM (sonuç okunmadan; `say`, cetvel_sayim.json)

Kontrol barları veriyle tutarlı: tar[u] = tarih ve O[u+1] = E 80.459 barın hepsinde (eşit olmayan 0); M0 göstergesi = (sinif5 == 0) bütün kontrol barlarında (assert). sg hesaplanamayan kontrol ya da olay barı: 0.

| tanım | hücre | olay | sg yok | eşli / eşsiz | eş hücre ortancası | hücredeki kontrol barı (sg ortancası) |
|---|---|---|---|---|---|---|
| BT-2 N = 1 (bilgi) | 2016-19 | 449 | 0 | 430 / 19 | 51 | 6.769 (%3,9) |
| BT-2 N = 1 (bilgi) | 2020-22 | 820 | 0 | 797 / 23 | 166 | 15.300 (%5,0) |
| BT-2 N = 1 (bilgi) | 2023-24 | 605 | 0 | 568 / 37 | 134 | 10.261 (%4,4) |
| BT-2 N = 1 (bilgi) | 2025-26 | 544 | 0 | 522 / 22 | 158 | 8.856 (%4,6) |
| BT-2D N = 3 (ANA) | 2016-19 | 255 | 0 | 194 / 61 | 17 | 1.930 (%3,9) |
| BT-2D N = 3 (ANA) | 2020-22 | 508 | 0 | 487 / 21 | 52 | 4.062 (%5,0) |
| BT-2D N = 3 (ANA) | 2023-24 | 322 | 0 | 307 / 15 | 39 | 2.739 (%4,4) |
| BT-2D N = 3 (ANA) | 2025-26 | 335 | 0 | 307 / 28 | 47 | 2.402 (%4,6) |
| BT-2D N = 5 (bilgi) | 2016-19 | 202 | 0 | 120 / 82 | 12 | 1.494 (%4,0) |
| BT-2D N = 5 (bilgi) | 2020-22 | 408 | 0 | 370 / 38 | 45 | 3.015 (%5,2) |
| BT-2D N = 5 (bilgi) | 2023-24 | 253 | 0 | 229 / 24 | 30 | 2.012 (%4,5) |
| BT-2D N = 5 (bilgi) | 2025-26 | 267 | 0 | 240 / 27 | 32 | 1.832 (%4,7) |

ANA eşli toplam 1.295 (2023-26 kısmı BT_ILERI sayımıyla birebir: 307 / 307). Kontrol kaynakları: N = 3: bt2 12.015, bt_ileri 10.531; N = 1: 22.069 / 19.117; N = 5: 8.911 / 7.816 (DOk süzgecinden önce).

## 6. KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş kontrol mevcut düzen aynen (aynı tür bar: orta üstü koşusunun N'inci barı, büyük düşüş kapısı, likidite / fiyat, BT-2D'de DOk <= 0,50, aynı ay x düşüş kovası x N, aynı t+1 açılış girişi ve aynı ölçü); şans tabanı 200 plasebo; kalibrasyonda sahte olaylar aynı havuzdan (mekanik üstünlük yok, S0 yanlış alarmı sayıyla); B2'de sıradan bar aynı ay |
| K2 | geleceğe bakma | EVET | sg, dd / kova, likidite yalnız <= t (cv_sg_dizi geri pencere; sliding_window t'de biter); yol t+1 .. t+15 yalnız sonuç; öz denetimde sg t'de kesik seride yeniden; olay / kontrol listeleri önceki modüllerden (geleceğe bakma denetimleri orada geçti) |
| K3 | geçerli bar | EVET | bt_veri süzgeci aynen (H > L, V > 0, L > 0, sonlu OHLC; açılış kırpması); yol 15 geçerli bar; seri dışı yol CVHata |
| K4 | tekilleştirme | EVET | olay listeleri hisse içi çakışmasız (bt_cakisma_ayikla); kontrol barları ham olay aralıkları dışında; her olay bir kez; ortalama yanında R15 ortanca |
| K5 | giriş fiyatı | EVET | E = t+1 barının açılışı (kontrolde u+1); kontrol dosyasındaki E ile 80.459 barda birebir (sayım) |
| K6 | veri birimi | EVET | yalnız ABD, USD, tek kip (tam seri kopyası, <= 2022 açık kopyayla birebir 4.450 / 4.450; BT_ILERI U1); ölçüler oran / oynaklık birimi |
| K7 | hayatta kalma | EVET | evren bugün işlem gören ABD hisseleri (batanlar yok); olay, kontrol, bağlam ve sıradan bar aynı evrenden; mutlak getiriler yukarı yanlı, eşli fark ana ölçü; raporda sınır |
| K8 | örneklem ve dönem | EVET | ANA dört hücre eşli 194 / 487 / 307 / 307 (hepsi >= 30); n >= 30 şartı ters denetiminde; dönemsel z; kalibrasyonda üç boyut (küçük 2 x 60 dahil) |
| K9 | ön kayıt | EVET | tanım + ölçüler + seçim kuralı + Aşama B etiketleri bu dosyada, kalibrasyon ve ölçümden önce; kod sha json'larda; kalibre ve olc tek koşu (json varsa durur); eşik / ölçü / seçim kuralı sonuçtan sonra değişmez |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız fiyat serisi (öz denetimde 5 olay ham kopyadan ayrı kodla) |
| K11 | yeniden üretim | EVET | M0 = bts_sinif sinif5 (bütün kontrol barlarında assert); 2023-26 eşli sayılar BT_ILERI ile birebir; öz denetim 5 olay + seçilen ölçünün iki hücresi bağımsız kodla; satır dosyaları kasada |
| K12 | ifade | EVET | sonuç 'dedektörün (BT-2 / BT-2D) bölgeleri' için; kör değil (M0 ile görüldü) yazılı; geçen sonuç ADAY (yöntem 2), iz değil; sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | IZ_KARNE kontrol kapısı kalibre ve olc başında; çakışma kapısı (_cakisma_kontrol_cv); yasak defter dosyaları ve mevcut modüller değişmez; commit ana modelde; json / md yazımında e-posta / anahtar sızıntı taraması; ağ yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; yöntem kalibrasyonu ve araştırma ölçümü |

## SEÇİM (kalibrasyondan; Aşama B'den önce)

Kaynak: cetvel_kalibrasyon.json (sha 45f0b918d369; `kalibre` tek koşu, 2026-12-03; gerçek olay sonucu okunmadı). Seçim kuralı §3 mekanik uygulandı:

1. Yanlış alarm (S0, üç boyutun en yükseği): M0 %3,1, M0b %3,8, M1a %3,6, M1b %2,7, M2 %2,8, M2r %3,0, M3 %3,2; %5'i aşan yok, elenen yok.
2. (ii) boyutunda 'DÜZGÜN +%5' yakalama: M2r, M2, M3, M1b, M1a, M0 hepsi %100,0 (doygun). Hepsi en yükseğe 3 puandan yakın; öncelik sırasıyla **KARAR ÖLÇÜSÜ: M2r (hücre içi sıra)**.
3. İkinci ölçü ((ii) 'GEÇ +%5'): M2r %100, M2 %100, M3 %100, M1b %99,4, M1a %89,8, M0 %22,2 -> öncelikle **M2r** (seçilenle aynı). M2 ve M3 tablolarda bilgi olarak yazılır; M0 hep yanında.
4. ANLAMLI ETKİ ((ii), d = +%5 DÜZGÜN ortalama fark): M2r +0,101 (sıra − 0,50); M2 +0,293; M3 +1,088; M1b +0,114; M1a +0,101; M0b +0,102; M0 +0,086 (pay farkı). B1 etiketi: seçilen ölçünün birleşik %95 üst ucu < +0,101 ise TUTMADI (yöntem 2), değilse ÖLÇÜLEMEDİ (yöntem 2).
5. Not (yorum, kuralı değiştirmez): seçim noktası (ii) DÜZGÜN +%5 doygun çıktı (bütün ölçüler %100); seçim bu yüzden öncelik sırasından geldi. Doygun olmayan noktalarda da M2r en yüksek ya da en yükseğe eşit: (ii) DÜZGÜN +%3 M2r %100 / M0 %87; (iii) DÜZGÜN +%5 M2r %94,4 / M2 %88,2 / M3 %83,6 / M0 %50,2; (ii) GEÇ +%5 M0 %22,2.
