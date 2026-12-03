# GÜÇLÜ HAVUZ — ÖN KAYIT (3 Aralık 2026)

Soru: 'bant daralması + kırılım' küçük yapısı (Y1), SEKTÖR RÜZGÂRI olan ABD hisselerinde, 15 mumda aynı aydaki ikizlerinden (rüzgâr VAR, yapı yok) iyi mi?
Arka plan (IZ_KARNE Ç311): derin düşmüş hisseler havuzunda kalıplar ikizlerinden ayrışmadı; elde artı çıkan tek şey sektör rüzgârı (ABD 2023 sonrası +3,4). Cemal (3 Ara) onayladı: aynı küçük yapı güçlü sektördeki hisselerde ölçülsün. Karar ölçüsü yeni cetvel M2r (CLAUDE.md 'CETVEL DEĞİŞTİ'), karar kuralı 'KARAR KURALI DEĞİŞTİ'. Bu yapı (Y1) için sonuç İLK KEZ okunuyor; 2016-2026 verisi sektör rüzgârı ve soba ölçümlerinde kullanıldı.

Sürücü: arastirma_cikti/guclu_havuz/guclu_havuz.py (`say`, `levha`, `kos_sahte`, `kos`). Mevcut modüller değişmez; yalnız içe alınır. Satır verisi /root/.kasa/ham/guclu/ (gh_olay.pkl, gh_es.pkl, gh_satir.pkl; repoya girmez).

## 1. Veri

- Fiyat ve rüzgâr AYNI kaynaktan: `bt_ileri.bi_ruzgar_panel()` -> `ORTAK_CETVEL.oc_veri('ABD')` = /tmp/veri/V_ABD.pkl (1.411 hisse; sha 82871d2c7c28) + /tmp/veri2/k34_yahoo.pkl (1.465 hisse; sha eab8e2147cd1; k34 hisseleri evrene `k34_evren.csv` ilk_giris gününden itibaren girer, öncesinde rüzgâr hesaplanmaz), fon / ETF evren dışı (7); toplam 2.876 hisse; en geç bar 2026-08-31 (kesik; kodda denetim).
- Rüzgâr paneli: `D9_YENIDEN.d9_ruzgar_panel` (D9_PARAM = COL_v1: RUZ_GERI 60, RUZ_ESIK 0,10, RUZ_MUTLAK 0, RUZ_MIN_UYE 4, RUZ_BAYAT 5), sektör `sektor_ABD.csv` 'endustri' (1.416 satır; 1.410 evren hissesi). Panel 2016-01-01'den.
- **Sektör dışı kuralı (sayımda görüldü, sonuçtan önce)**: sektor_ABD.csv'de 138 hissenin 'endustri' etiketi yer tutucu `BILINMIYOR`; mevcut panel bunları bir 'sektör' gibi tek sepette topluyor. İş tanımı 'sektör etiketi olan hisseler' dediği için bu 137 evren hissesinin rüzgârı BİLİNMİYOR sayılır (GH_AYAR 'sektor_disi'); öteki sepetler etkilenmez (her sepet kendi etiketi). Rüzgâr kodu `bi_ruzgar_bayrak` ile 3.000 rastgele barda birebir (bu kural uygulandıktan sonra).
- Bar süzgeci: oc_veri_hazirla (H > L, V > 0, O / H / L / C > 0 sonlu) + açılış [L, H]'ye kırpma (OLCU_SINAMA.os_veri ile aynı; 3 bar) + bi_veri süzgeci. Likidite / fiyat (bt_ileri / BT_AYAR aynen): t'de 20 gün ortalama işlem değeri (C x V x Kur) >= 500.000 USD ve C[t] >= 1.
- Temel süzgeç (olay ve bütün eş barlar): t >= 2016-01-01; t + 15 <= son bar (15 mumluk yol 2026-08-31'i aşmaz); likidite / fiyat; sg hesaplanabilir (> 1e-10); hissenin en az 137 geçerli barı. 4.089.947 bar, 2.756 hisse.

## 2. Tanımlar (hepsi yalnız <= t verisiyle; E = t+1 açılışı; yol = t+1 .. t+15)

- Bollinger: 20 bar, 2 sapma (ddof 0); gen = (üst − alt) / orta.
- **DARALMA** (DEĞİŞİKLİK 1 sonrası; §10): gen[t−1] <= gen'in [t−120 .. t−1] penceresindeki (t−1 dahil, en az 100 geçerli değer) 20. yüzdeliği (doğrusal ara değer; pandas rolling quantile = np.percentile). Bant, kırılımdan önceki barda son 120 barın en dar beşte birinde. Hesaplanamazsa daralma yok.
- **KIRILIM**: Close[t] > en yüksek(Close[t−20 .. t−1]) VE t−10 .. t−1 arasında aynı şartı sağlayan bar yok (ilk kırılım).
- **Y1** = DARALMA ve KIRILIM aynı t'de. Tekilleştirme: temel süzgeçten geçen Y1 barları içinde aynı hissede bir olaydan sonraki 15 bar içinde yeni olay sayılmaz (sıralı).
- **RÜZGÂR**: t kapanışında VAR / YOK / BİLİNMİYOR (panel; bilgi <= t).
- sg = son 60 günlük ln getirinin std'si (t dahil, ddof 0); M2 = Z15 = ln(C[t+15] / E) / (sg·√15), ±4 kırpılır; M2r = olayın Z15'inin eşlerinin Z15'leri içindeki yüzdelik sırası (eşitlikte orta sıra) − 0,50 (`cetvel_duyarlilik` cv_sg_dizi / cv_yol / cv_olcu / _sira aynen).
- Bilgi: ham R15 = C[t+15] / E − 1 (ortalama, ortanca); 15 mumda en yüksek H >= E·(1 + x) gören pay (x = %5 / %10 / %20) ve en düşük L <= E·(1 − x) gören pay (x = %5 / %10), olay ve ikiz (ikiz = olayın ayındaki eşlerin ortalaması, olay ağırlıklı).
- Hücreler (t'nin yılı): 2016-19, 2020-22, 2023-24, 2025-26.

## 3. Karşılaştırmalar (hepsi M2r; eş = aynı takvim ayı; en az 10 eş; eş havuzu ay başına en çok 3.000 rastgele bar, tohum sabit; eş barlar olay barı değildir)

- **A1 (KARAR)**: Y1 ∩ VAR olayları — eş: rüzgâr VAR, Y1 ham şartı yanlış barlar (tohum 20261211).
- A2 (bilgi; daralma kırılıma ne ekliyor): Y1 ∩ VAR — eş: rüzgâr VAR, KIRILIM var, DARALMA yok (yüzdelik hesaplanabilir, gen[t−1] > 20. yüzdelik) barlar (20261212).
- B (bilgi; rüzgârın kendisi): rüzgâr VAR barlar (ay başına en çok 3.000; 20261213) — eş: rüzgâr YOK barlar (20261214).
- C (bilgi; yapı rüzgârsız havuzda): Y1 ∩ YOK — eş: rüzgâr YOK, Y1 ham şartı yanlış barlar (20261215).
- D (bilgi; etkileşim): A1 farkı − C farkı; ay kümeli ortak bootstrap (aynı ay ağırlıkları, bt_sonrasi._boot_agirlik, tohum 2921, 2.000).
- E (bilgi; KÖR DEĞİL — eski cetvelle görüldü): soba + rüzgâr: /root/.kasa/ham/kasa_acilis/bt_ileri_satir.pkl B kolu (BT-2 N = 1) rüzgâr VAR olayları; eş = bt_ileri_kontrol.pkl rüzgâr VAR N = 1 kontrol barları, aynı takvim çeyreği; fiyat /root/.kasa/ham/kasa_acilis/tam/V_ABD.pkl (bt_ileri.bi_veri; bar indeksi tarihle denetlenir).

## 4. Karar kuralı ve etiketler

Hücreler birleşik tek M2r farkı (olay ağırlıklı); ay kümeli bootstrap 2.000 (bt_sonrasi.bts_boot_ort, tohum 2921) %95 alt uç > 0 VE n >= 30 olan hiçbir hücre anlamlı ters değil (kendi %95 üst ucu < 0 değil) -> geçti (`cetvel_duyarlilik.cv_karar` aynen). Dönemsel: n >= 30 hücrelerde en yüksek − en düşük hücre farkı z >= 1,96 ise '(DÖNEMSEL)' eki.

- A1 etiketi: geçerse **'ADAY (mekanik tanım; görsel onay ve ileri test şart)'** (+ DÖNEMSEL eki); geçmezse birleşik %95 üst uç < ANLAMLI ETKİ ise **'TUTMADI'**, değilse **'ÖLÇÜLEMEDİ'**.
- A2 / B / C / E aynı kuralla 'GEÇTİ / TUTMADI / ÖLÇÜLEMEDİ (bilgi)'; karar değildir.
- Yanında bilgi: M2 farkı (bootstrap), ortalama sıra (50 üzerinden), ham R15, mutlak paylar.

## 5. Kalibrasyon ve DUR şartları (ölçümden hemen önce, aynı `kos` içinde, mekanik)

- Havuz: A1 eş havuzu (rüzgâr VAR, yapı yok; sonuçlu). Her benzetim: her ay k = min(o aydaki gerçek A1 olay SAYISI, max(0, m − 10)) rastgele bar sahte olay, kalanlar eş. Kural: `cetvel_duyarlilik._kural_hizli` (analitik ay kümeli se; birleşik alt uç > 0, n >= 30 hücrelerin hiçbiri ters değil). Tohum 20261216.
- S0 (üstünlük yok; 500 benzetim): yanlış alarm oranı. +%3 ve +%5 DÜZGÜN gömülü (300'er; yol bar j'de exp(d·j/15); M2 yalnız C[t+15] kullandığı için Z + d / (sg·√15)): yakalama oranı ve ortalama M2r farkı.
- **ANLAMLI ETKİ = +%5 DÜZGÜN ortalama M2r farkı** (A1 TUTMADI / ÖLÇÜLEMEDİ ayrımı; bilgi karşılaştırmalarında da aynı değer).
- **DUR 1**: S0 yanlış alarmı > %5 ise ölçüm DURUR (A1 .. E hesaplanmaz, sonuç okunmaz) ve rapora yazılır.
- **DUR 2 (sayımda)**: Y1 ∩ VAR ölçülebilir olay toplamı < 300 ise ÖLÇÜLMEZ. Sayım (DEĞİŞİKLİK 1 sonrası): 6.239 -> DUR YOK.
- `kos` başında IZ_KARNE.ik_kontrol_kapisi(bu dosya); guclu_olcum.json varsa `kos` ikinci kez çalışmaz. Kod yolu önce `kos_sahte` ile denendi (sonuç sütunları olay + eş birlikte karıştırıldı, tohum 20261218; kalibrasyon 20 / 10 benzetim; çıktılar scratchpad).
- Öz denetim (`kos` sonunda): 5 rastgele A1 olayının daralma (20. yüzdelik ve şart), kırılım, rüzgâr bayrağı (COL_v1 sektor_ruzgar kopyası d9_ruzgar_ref, seri t'de kesik), E, sg (t'de kesik seride de), M2 ve sırası ham pickle'dan döngülü ayrı kodla; iki A1 hücresi (2023-24, 2025-26) satır dosyasından bağımsız kodla.

## 6. SAYIM (`say`, guclu_sayim.json; getiri sütunu hesaplanmadı; DEĞİŞİKLİK 1 sonrası)

Evren 2.876 hisse (V_ABD 1.411 + k34_yahoo 1.465); sektör etiketli 1.410 (yer tutucu BILINMIYOR 137 -> rüzgâr bilinmiyor); temel süzgeç 4.089.947 bar, 2.756 hisse. Y1 ham bar 42.909; tekil olay 41.682.

| rüzgâr | hücre | olay | ölçülebilir (>= 10 eş) | hisse | ay | en kalabalık ay payı |
|---|---|---|---|---|---|---|
| VAR | 2016-19 | 976 | 976 | 465 | 48 | %5,6 (2019-03) |
| VAR | 2020-22 | 1.726 | 1.726 | 756 | 36 | %10,0 (2020-07) |
| VAR | 2023-24 | 1.688 | 1.688 | 832 | 24 | %8,4 (2023-07) |
| VAR | 2025-26 | 1.849 | 1.849 | 856 | 20 | %9,7 (2025-07) |
| VAR | TOPLAM | 6.239 | 6.239 | 1.094 | 128 | %2,9 (2025-07) |
| YOK | 2016-19 | 6.524 | 6.524 | 766 | 48 | %4,1 |
| YOK | 2020-22 | 5.039 | 5.039 | 1.029 | 36 | %8,4 |
| YOK | 2023-24 | 4.137 | 4.137 | 1.063 | 24 | %9,5 |
| YOK | 2025-26 | 2.870 | 2.870 | 1.035 | 20 | %9,5 |
| YOK | TOPLAM | 18.570 | 18.570 | 1.121 | 128 | %2,3 |
| BİLİNMİYOR | TOPLAM | 16.873 | — | 1.542 | 127 | — |

Eş havuzları (aday -> ay başına en çok 3.000 seçilen): A1 531.990 -> 313.228; A2 6.327 -> 6.327 (A2'de ölçülebilir Y1 ∩ VAR olayı 6.169); B olay 538.426 -> 314.478; B eş 1.821.803 -> 384.000; C 1.802.674 -> 384.000. Eş sayısı ortancası A1 3.000, C 3.000.

Paylar (temel süzgeçli barlar): daralma hesaplanabilir %97,8; DARALMA %21,2 (hesaplanabilirde %21,7); KIRILIM %2,25; Y1 ham %1,05; rüzgâr VAR %13,2 (2016-19 %8,9, 2020-22 %12,2, 2023-24 %14,4, 2025-26 %17,7), YOK %44,5, bilinmiyor %42,3.

Y1 ∩ VAR olaylarının sektörleri: 81 sektör; en kalabalık 5: Biotechnology %15,2, Software - Infrastructure %5,0, Software - Application %4,3, Semiconductors %4,1, Oil & Gas E&P %2,9 (ilk 5 toplam %31,5).

## 7. Sınırlar

- Yaşayan evren (bugün işlem gören hisseler; batanlar yok): mutlak getiriler ve +% payları yukarı yanlı; karar eşli farktan (aynı ay ikizleri aynı evrenden).
- Sektör etiketi bugünkü liste (sektor_ABD.csv); sektör değiştiren hisse geçmişte bugünkü sepetinde sayılır. k34 hisselerinin çoğu etiketsiz -> rüzgâr bilinmiyor (olayların %41'i ölçüme girmez).
- Tanım mekanik; Cemal'in görsel onayı YOK (tespit geçerliliği kuralı: geçen sonuç yalnız 'dedektörün bulduğu bölgeler' için ADAY). Levha (guclu_levha.png) ana modelin gözü içindir.
- DARALMA hissenin kendi son 120 barına göre görelidir (mutlak bant genişliği değil); 120 barı baştan sona sakin bir hissede 'en dar beşte bir' de dardır.
- 2016-2026 verisi sektör rüzgârı ve soba ölçümlerinde kullanıldı; bu yapı (Y1) için sonuç ilk kez okunuyor. E kör değil.
- Tek pazar (ABD), günlük; ADAY çıksa bile iz için ileri test (yeni veri, aynı kural, aynı eşik) ve kasa kuralı gerekir.

## 8. KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş = aynı takvim ayı, aynı evren, aynı rüzgâr durumu, aynı temel süzgeç (likidite / fiyat / ölçülebilirlik), aynı giriş (t+1 açılış) ve aynı ölçü; yapı olmayan barlar (A2'de kırılım var daralma yok); mekanik üstünlük kalibrasyonla sayıyla (S0 yanlış alarm, sahte olay aynı havuzdan); M2r oynaklık birimli sıra (çizgi ölçüsü değil) |
| K2 | geleceğe bakma | EVET | gen / daralma yüzdeliği / kırılım / sg / likidite yalnız <= t (rolling + shift; gh_daralma pencere t−120 .. t−1, gh_kirilim); rüzgâr paneli t kapanışına kadar (d9_ruzgar_panel); yol t+1 .. t+15 yalnız sonuç; öz denetimde daralma / kırılım / sg / rüzgâr seri t'de kesilerek ayrı kodla |
| K3 | geçerli bar | EVET | oc_veri_hazirla süzgeci (H > L, V > 0, OHLC > 0 sonlu) + açılış kırpması + bi_veri süzgeci; bar indeksleri yalnız geçerli barlar; 15 mumluk yol geçerli bar |
| K4 | tekilleştirme | EVET | hisse içi olaydan sonraki 15 bar içinde yeni olay yok (gh_tekil; 42.909 ham -> 41.682 olay); her olay bir kez; ortalama yanında R15 ortanca; n bağımsız olay |
| K5 | giriş fiyatı | EVET | E = t+1 barının açılışı (cv_yol); sinyal t kapanışında oluşur, giriş ertesi açılış |
| K6 | veri birimi | EVET | yalnız ABD, USD (Kur 1), tek kaynak (oc_veri; fiyat ve rüzgâr aynı seriden); ölçüler oran / oynaklık birimi; bölünme denetimi oc_veri / önceki modüllerde |
| K7 | hayatta kalma | EVET | evren bugün işlem görenler (batan yok; k34 ilk_giris öncesi rüzgârsız); olay ve ikiz aynı evrenden; mutlak paylar yukarı yanlı yazılı (§7) |
| K8 | örneklem ve dönem | EVET | A1 dört hücre 976 / 1.726 / 1.688 / 1.849 (hepsi >= 30); DUR 2 eşiği 300; hücre ters denetimi ve dönemsel z; kalibrasyon gerçek ay dağılımıyla |
| K9 | ön kayıt | EVET | tanım + eşik + karşılaştırmalar + etiketler + kalibrasyon + DUR bu dosyada, `kos`tan önce commit (ana model); kod sha json'a yazılır; kos tek koşu (json varsa durur); eşik sonuçtan sonra değişmez |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız fiyat serisi (öz denetimde 5 olay ham pickle'dan ayrı kodla) |
| K11 | yeniden üretim | EVET | rüzgâr kodu bi_ruzgar_bayrak ile 3.000 barda birebir (sayım); öz denetim 5 olay ham fiyattan + iki A1 hücresi satır dosyasından bağımsız kodla; satır dosyası kasada |
| K12 | ifade | EVET | sonuç 'dedektörün (Y1) bulduğu bölgeler' için; mekanik tanım, görsel onay yok; geçen sonuç ADAY (iz değil); bilgi karşılaştırmaları karar değil; E kör değil; sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | IZ_KARNE kontrol kapısı kos başında; çakışma kapısı (_cakisma_kontrol_gh); yasak defter dosyaları ve mevcut modüller değişmez; commit ana modelde; json / md yazımında e-posta / anahtar sızıntı taraması; ağ yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |

## 10. DEĞİŞİKLİK 1 (ölçümden önce; göz kapısı)

- Kaynak: ana model levha sürüm 1'e (guclu_levha_surum1.png; 12 panel: 4 EVET, 4 KISMEN, 4 HAYIR; yargı gh_goz_yargi.json) baktı; SONUÇ OKUNMADI (`kos` hiç koşmadı; yalnız `kos_sahte`, karıştırılmış sonuçla).
- Eski tanım: DARALMA = DOk(t−1) = ortanca(gen[t−25 .. t−1]) / en büyük(gen[t−85 .. t−26]) <= 0,50.
- Kusur: DOk <= 0,50 sıradan hissede gerçek daralma değil: temel süzgeçli barların %45,7'si geçiyor; önceki 60 barda bir sıçrama varsa bant t−1'de genişken de 'daralma' sayılıyor.
- Yeni tanım: gen[t−1] <= gen'in [t−120 .. t−1] penceresindeki (t−1 dahil, en az 100 geçerli bar) 20. yüzdeliği. A2 eşi: rüzgâr VAR, KIRILIM var, yeni DARALMA yok. KIRILIM, tekilleştirme, rüzgâr (BILINMIYOR sektörü bilinmiyor kuralı ana modelce onaylandı), cetvel, karşılaştırmalar, kalibrasyon, DUR şartları AYNEN. Levha tohumu 20261217 -> 20261220 (yeni 12 olay); panel başlığında gen[t−1]'in 120 barlık yüzdelik sırası.
- Eski sayım (DOk tanımı): Y1 ham 44.613, tekil 42.415; Y1 ∩ VAR 961 / 1.888 / 1.644 / 1.954 = 6.447; Y1 ∩ YOK 18.497; A1 eş 313.239; A2 eş 5.981; DOk <= 0,50 payı %45,7.
- Yeni sayım: Y1 ham 42.909, tekil 41.682; Y1 ∩ VAR 976 / 1.726 / 1.688 / 1.849 = 6.239; Y1 ∩ YOK 18.570; A1 eş 313.228; A2 eş 6.327; DARALMA payı %21,2. Temel süzgeç en az bar şartı (20. yüzdelik penceresi için) 122 -> 137 bar: 4.090.002 -> 4.089.947 bar (2 hisse düştü).
- Bu, Y1 formasyonunda YÖNTEM 1'dir (tanım ölçümden önce değişti; sonuç hiç okunmadı).

## 11. Mühür

Kod: arastirma_cikti/guclu_havuz/guclu_havuz.py sha256 (kos_sahte sonrası) = 21c2de0271cbaf271c7608aef94ed1ae923c56bcab7c4b2d0675d5ff37273d60
Sayım: guclu_sayim.json sha256 = 6eda5c315962bac2d592b63e5257ffee976a8a1431706c9bd8475cf5855c0d02
