# IZ_ARA T4B — Kriptoda kısa vadeli dönüş (dip beşte bir): ölçüm raporu (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK2_KRIPTO_DONUS_ON_KAYIT_2026-12-08.md (eb4dfce, 01:51 UTC); uygulama ayrıntıları IZ_ARA_T4B_KONTROL.md (V1-V14; olay tablosundan ve getiriden önce yazıldı). Kod: iz_ara_t4b.py (komutlar olay, test, plasebo, kos, dogrula). Sonuç: iz_ara_t4b_sonuc.json. Satırlar IA_SCR/t4b/ (olay_R1.csv, olay_R1_tablo.csv, sepet_haftalik.csv, plasebo.json, test_sonuc.json, dogrula.json).

Sıra (gerçekleşen, 8 Aralık UTC): kontrol kapısı -> olay (01:5x; getirisiz) -> test (GEÇTİ) -> plasebo + kalibrasyon (temiz) -> kos BİR KEZ (01:59:54) -> dogrula. Veri: T4 paneli (IA_SCR/t4/panel.pkl), yeni indirme yok.

## EVREN VE OLAY TABLOSU (getiri okunmadan)

- Karar günü: 404 Pazartesi (2019-03-04 .. 2026-11-23); Pazartesi başına sinyal evreni ortancası 200,5 coin, dip beşte bir ortancası 40,5 satır.
- R1 satırı (coin-hafta): 15.078; 571 ayrı coin; giriş barı geçersiz 23 (atıldı); oynaklığı tanımsız 3. Hücreler (giriş barı geçerli): 2019-21 2.917, 2022-23 4.543, 2024-26 7.595.
- Sabit coin süzgeci (60 günlük oynaklık < 0,003; nedensel, kalıcı): çıkarılan 4 parite: PAX (2019-02-10'dan), USDSB (2019-08-28), KGST (2026-02-02), U (2026-02-22). Parite düzeyi ('bütün dönemde bir kez') liste aynı 4 parite (fark 0); hiçbiri süzgeçten önce evrene girmemiş.

## SENTETİK TEST (GEÇTİ)

- Kesme ve bozma testi (t sonrası veri silinip bozulunca t ve öncesinde evren, sabit süzgeci, oynaklık üçte biri, beşte birler): sentetik 0 fark, gerçek panel 0 fark (üç kesim + bir bozma).
- Sentetik sabit coinler (3) süzgeçte yakalandı.
- Etkisiz sentetik veride sıra -0,001 [-0,010; +0,007] (sıfırı kesiyor); gömülü dönüş (dip beşte bir t+2..t+7 günlük +%1) +0,117 [+0,109; +0,125] yakalandı; ilk olay gününde olay seti ve kova gömülü fiyat değişikliğinden etkilenmedi.
- Sıra fonksiyonu kaba kuvvetle 40 satırda fark 0.
- Elle zip (K10): 3 rastgele R1 satırı (XAI 2025-03-10, DODO 2022-02-07, AERGO 2025-01-20): giriş = t+1 açılışı ve 20 günlük sinyal ham zip dosyasından ayrı kodla okunan değerle aynı.

## PLASEBO VE KALİBRASYON (gerçek sonuçtan önce)

| | tekrar | alt uç > 0 payı (sınır %10) | yanlılık (sınır 0,005) | sd | durum |
|---|---|---|---|---|---|
| PL1 (olaysız havuzdan, aynı gün, aynı oynaklık üçte biri) | 200 | %2,0 | -0,0006 | 0,0020 | temiz |
| PL-KARIŞIK (sinyal o gün coinler arasında karıştırıldı) | 200 | %2,0 | -0,0001 | 0,0027 | temiz |

Kalibrasyon (PL1 yapısında 200 boş çekiliş): üstünlük yokken yanlış ADAY %3,0 (hedef <= %5); gömülü +0,03 sıra üstünlüğü %100, +0,06 %100 yakalandı (gerçekleşen kayma 0,029 ve 0,058). Cetvel kusursuz.

## BULGU TABLOSU

R1 DİP BEŞTE BİR (birincil; yön yukarı; ufuk 7 gün; ay kümeli bootstrap 2.000; 93 ay kümesi).

| | değer |
|---|---|
| satır (ölçülen) | 15.052 (ham 15.078; giriş geçersiz 23; ölçü dışı toplam 26; oynaklık üçte biri şartı düşen 68; eş sayısı ortancası 62) |
| birleşik SIRA farkı (M2r) [%95] | +0,0149 [+0,0053; +0,0240] |
| p (iki yanlı) | 0,001 |
| medyan SIRA | +0,027 |
| hücre 2019-21 | +0,032 [+0,010; +0,053] (n 2.917) |
| hücre 2022-23 | +0,026 [+0,011; +0,040] (n 4.540) |
| hücre 2024-26 | +0,002 [-0,012; +0,015] (n 7.595) |
| anlamlı ters hücre | yok |
| en büyük 10 satır (SIRA) | toplamın %2,2'si; çıkınca ortalama +0,0146 (işaret aynı, +) |
| ham 7 günlük getiri, olay | ortalama -%0,26; ortanca -%1,49; artı payı %44,8 |
| ham 7 günlük getiri, eş | ortalama +%0,01; eşlerin artı payı %43,9 |
| ham fark (olay - eş) [%95] | -%0,27 [-%0,76; +%0,20]; p 0,27; medyan -%1,29 |
| ham fark, en büyük 10 satır | toplam fark eksi (pay -0,65: anlamsız oran); 10 satır çıkınca ortalama -%0,44 (işaret eksi) |
| maliyet sonrası fark (gidiş-dönüş %0,3) [%95] | -%0,57 [-%1,06; -%0,12]; p 0,012 |
| listeden çıkan satır (son kapanışla) | 57; ortalama getiri -%29,9 |
| PL1 / PL-KARIŞIK | %2 / -0,0006; %2 / -0,0001 (ikisi temiz) |
| doz (bilgi; dip içinde sinyal ile sıra, Spearman) | -0,01 |
| ÖNERİLEN KARAR | GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL |

Sayı: dip beşte bir coinler 7 günde, oynaklık birimli getiride eşlerinin biraz önünde (sıra +0,015; anlamlı etki +0,10'un yaklaşık yedide biri; aralığın üst ucu +0,024). Ham getiride fark yok (-%0,27, sıfırı kesiyor); %0,3 maliyet düşülünce anlamlı eksi (-%0,57). Ek ön kayıt kuralında sıra anlamlı, kullanılabilirlik şartı sağlanmıyor: "GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL".

Yorum (sayıdan ayrı): etki zamanla küçülmüş: 2019-21 ve 2022-23 hücreleri anlamlı artı, 2024-26 sıfır; en eski ile en yeni hücre farkı z = 2,35 (>= 1,96: CLAUDE.md 'dönemsel' tanımına uyar; etiket ana modelin). Sıra artı iken ham fark eksi: dip coinlerin getirisi sağa çarpık değil, eşlerin ortalaması birkaç büyük kazananla yükseliyor; sıra ölçüsü 'eşlerin çoğunu geçti' der, ortalama para kazandırmadı.

BİLGİ satırları (karar yok):

| | n | SIRA [%95] | ham fark (olay - eş) | not |
|---|---|---|---|---|
| R2 dilim 1 (dip) | 15.052 | +0,015 [+0,005; +0,025] | -%0,27 | |
| R2 dilim 2 | 14.833 | +0,015 [+0,007; +0,023] | -%0,04 | |
| R2 dilim 3 | 14.826 | +0,011 [+0,005; +0,017] | +%0,20 | |
| R2 dilim 4 | 14.830 | -0,005 [-0,012; +0,002] | +%0,33 | 2019-21 hücresi anlamlı eksi |
| R2 dilim 5 (tepe) | 14.965 | -0,037 [-0,046; -0,028] | -%0,30 | üç hücre anlamlı eksi (T4 K3'ün yeniden üretimi: -0,037) |
| R3 ufuk 3 gün | 15.052 | +0,012 [+0,004; +0,020] | -%0,24 | 2024-26 sıfır |
| R3 ufuk 15 gün | 15.009 | +0,009 [-0,002; +0,021] | -%0,75 | sıfırı kesiyor |
| R4 dip + 20 gün ortanca hacim >= 5 M$ | 6.856 | +0,009 [-0,004; +0,021] | -%0,74 | sıfırı kesiyor; 2024-26 -0,010 |
| R5 BTC 200 gün ortalaması üstünde | 8.954 | +0,008 [-0,006; +0,020] | -%0,85 | sıfırı kesiyor |
| R5 BTC 200 gün ortalaması altında / eşit | 5.999 | +0,025 [+0,012; +0,038] | +%0,59 | 2019-21 +0,080 (n 840); 2024-26 +0,008 sıfırı kesiyor |

Sayı: etki dip beşte bire özgü değil: dilim 1, 2 ve 3'ün sırası aynı büyüklükte (+0,011 .. +0,015); belirgin olan yalnız tepe beşte birin eşlerinin gerisinde kalması (-0,037). Eş havuzu tepe dilimi içerdiği için alt dilimlerin artı sırasının bir kısmı tepe diliminin eksisinden gelir (mekanik, karşılıklı). Cemal'in hacim şartı (R4) etkiyi büyütmüyor, sıfırı kesiyor.

## SEPET (R6; her Pazartesi dip beşte birin eş ağırlıklı sepeti, t+1 açılışı -> t+7 kapanışı; 404 hafta; sepet ortancası 40,5 coin)

| | haftalık ort. | ortanca | artı hafta | en kötü hafta | en iyi hafta | en derin düşüş | bileşik (2019-03 .. 2026-11) |
|---|---|---|---|---|---|---|---|
| dip sepet (maliyetsiz) | +%0,36 | -%0,20 | %49,3 | -%45,9 | +%55,5 | -%98,8 | -%83,4 |
| dip sepet (haftada %0,3 maliyet) | +%0,06 | -%0,50 | %47,8 | -%46,2 | +%55,2 | -%99,5 | -%95,1 |
| evren eş ağırlıklı (maliyetsiz) | +%0,73 | +%0,56 | %53,5 | -%43,7 | +%40,8 | -%95,6 | +%21,8 |
| evren eş ağırlıklı (%0,3 maliyet) | +%0,43 | +%0,26 | %51,7 | -%44,0 | +%40,5 | -%98,1 | -%64,1 |
| BTC (aynı pencereler) | +%1,06 | +%0,17 | %50,5 | -%36,6 | +%38,4 | -%76,6 | +%1.504,8 |
| dip - evren (haftalık fark) | -%0,37 | -%0,61 | %38,4 | -%23,2 | +%20,1 | | |

Yıl yıl bileşik (dip maliyetsiz / dip %0,3 maliyetli / evren / BTC): 2019 +%27 / +%11 / +%2 / +%109; 2020 +%28 / +%10 / +%162 / +%313; 2021 +%552 / +%460 / +%760 / +%45; 2022 -%80 / -%83 / -%81 / -%64; 2023 +%90 / +%62 / +%113 / +%165; 2024 -%12 / -%25 / +%20 / +%131; 2025 -%78 / -%81 / -%74 / -%8; 2026 (47 hafta) -%79 / -%82 / -%59 / -%36.

Sayı: dip sepeti 404 haftada eş ağırlıklı evrenin haftada ortalama %0,37 gerisinde kaldı; 8 yılın 6'sında evrenden kötü (2019 ve 2022 hariç); bileşikte maliyetsiz -%83, maliyetle -%95. BTC aynı pencerelerde +%1.505.

## OLASILIK TABLOSU (30 gün; giriş t+1 açılışı; eş = aynı gün, aynı oynaklık üçte biri, dip beşte bir dışı evren)

| | n | olay | eş | KAT [%95] |
|---|---|---|---|---|
| 30 günde ikiye katladı (en yüksek kapanış >= 2 x giriş) | 14.893 | %4,24 | %4,60 | 0,92 [0,81; 1,07] |
| 30 günde yarıya indi (en düşük kapanış <= 0,5 x giriş) | 14.893 | %4,88 | %4,24 | 1,15 [1,01; 1,37] |

Sayı: dip beşte birde 30 günde ikiye katlama payı eşle aynı; yarıya inme payı eşlerden 1,15 kat (alt uç 1,006; sınırda). Plasebosu yok (bilgi).

## SINIRLAR

- Tek borsa (Binance spot USDT), tek veri kaynağı; hacim USDT paritesi hacmi; parite ad değişimleri birleştirilmedi (T4 SINIRI).
- Satırlar coin-hafta, tekilleştirme yok (ek ön kayıt): aynı coin art arda haftalarda tekrar eder; ay kümeli bootstrap haftalar arası bağımlılığı kısmen karşılar.
- Ham getiride sıra ölçüsünden farklı sonuç: sıra ölçüsü 'az sayıda çok büyük kazanan'ı zayıf görür (CLAUDE.md 3 Aralık notu); burada ters yönde: eşlerin büyük kazananları ortalamayı yükseltiyor.
- Maliyet yalnız %0,3 gidiş-dönüş; kayma ve piyasa etkisi (küçük coinlerde, düşüş haftasında) yok: kullanılabilirlik sonucu iyimser.
- Listeden çıkan 57 satır son kapanışla kapandı (ortalama -%29,9); gerçek çıkış fiyatı daha kötü olabilir (iyimser).
- Sabit coin süzgeci yalnız oynaklıkla (< %0,3); düşük oynaklıklı ama sabit olmayan bir varlık yanlışlıkla çıkarılabilirdi: çıkan 4 paritenin dördü sabit / sabit benzeri.
- R4 hacim kolunda yalnız olay süzüldü; eş havuzu R1'inki (V13).
- Satır sayısı büyük (15.052) ve plasebo temiz: sonuç güç eksikliğinden değil; anlamlı etki (+0,10) ölçeğinde 'yok', küçük göreli etki 'var'.

## KONTROL LİSTESİ

IZ_ARA_T4B_KONTROL.md: 13 EVET, 1 UYGULANMAZ (K14). Kapı olay, test, plasebo ve kos komutlarının başında çağrıldı ve geçti. K11: dogrula komutu birleşik ortalamayı ve üç hücreyi olay satır dosyasından bağımsız döngüyle yeniden üretti (fark < 1e-16); 25 rastgele satırın sırası ve eş ortalaması panelden pandas ile ayrı kod yoluyla (evren, sabit süzgeci, beşte bir, üçte bir yeniden kurularak) yeniden kuruldu, en büyük sapma 9e-17. Sızıntı taraması: kod ve raporda e-posta / anahtar yok; ağ kullanılmadı; git status yalnız arastirma_cikti/iz_ara/ altında üç yeni dosya (kod, kontrol, sonuç json) + bu rapor; defter dosyalarına, T4 koduna ve panel dosyasına dokunulmadı.

## HATA

1. (Ajan, test kodu; düzeltildi, test koşmadan önce) İlk yazımda 'gömülü fiyat değişince olay günü aynı mı' denetimi `or True` ile her zaman doğru dönüyordu (anlamsız denetim). Koşmadan önce gerçek karşılaştırmayla (ilk olay gününde beşte birler ve üçte birler eşit mi) değiştirildi ve test geçme şartına eklendi.
2. (Ajan, bilgi alanı adı) olay_ozet.json'daki 'sabit_coin_pazartesi_sinyal_evreni_disinda' = 172 sayısı yaş şartı uygulanmadan sayıldı (yaklaşık; sabit pariteler hacim ve sinyal şartını sağlayan coin-Pazartesi); karara girmez.
3. (Tanım yorumu, iki okuma aynı sonuç) Ek ön kayıttaki 'oynaklığı < %0,3 olan her parite' nedensel kalıcı süzgeç olarak uygulandı (kesme testinden geçsin diye); parite düzeyi okuma aynı 4 pariteyi veriyor ve hiçbiri süzgeçten önce evrene girmemiş: iki okuma özdeş.
4. (Bilgi; hata değil, gözlem) R2 dilim 5 sonucu (-0,037 [-0,046; -0,028]) T4 K3 sonucuyla (-0,037) aynı: aynı soru, ayrı kod; tutarlı. Ek ön kaydın konusu (K3) bu ajan çalışmadan önce biliniyordu.
5. (Gösterim) Ham farkta 'en büyük 10 satır payı' toplam fark eksi olduğu için anlamsız bir oran (-0,65) verir; tabloda yalnız '10 satır çıkınca işaret' yorumlanmalı.
