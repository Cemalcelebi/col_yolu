# BK aile F11 — GÖRSEL HİPOTEZLER — ÖN KAYIT

Tarih: 3 Aralık 2026. Tanımlar ana modelin (değiştirilmez); kod ve bu dosya alt ajanın. Bu dosya yazıldığında hiçbir F11 getiri ilişkisi
hesaplanmadı (yalnız dolu / bayrak payları ve bağımsız yeniden hesap; §5). Ana BK ön kaydı (BK_ON_KAYIT.md) aynen geçerlidir.

## 1. Hipotez kaynağı ve sınırı

- Kaynak: etiketli grafik levhaları A (12 büyük kazanan) / B (12 öteki) üzerine bir okuyucunun gözle yaptığı sayımlar (etiketli_opus.md).
  Sayımlar: G1 hacimli yukarı boşluk + tutunma A 4 (+1 emin değil) / B 0-1; G3 koşu sonrası bayrak A 5 / B 3; G4 dikey koşu A 2 / B 4;
  G5 çöküş A 1 / B 3; G6 hacimli sert düşüş A 0 / B 2-3. 'Hiçbiri anlamlı değil; hepsi sınanacak hipotez' (okuyucunun kendi notu).
- SINIR: bu 24 olay keşif kümesinin İÇİNDEDİR (11.557 rüzgâr olayının %0,2'si). Hipotez keşif verisinden türedi; keşif ölçümü bu 24 olayı da
  içerir (etkisi sayıca küçük, ama bağımsız değildir). Bağımsız sınama yalnız ileri testtir.

## 2. Özellikler (ana model tanımı; hepsi ikili; pencereler hissenin GEÇERLİ barlarında, t dahil ve öncesi; yalnız oranlar)

Geçerli bar = O, H, L, C, V beşi sonlu (paket geçersiz barı NaN yapar). 'Son N bar' = hissenin son N geçerli barı (t dahil); g-1 = g'den
önceki geçerli bar. Yeterli geçmiş yoksa değer NaN (G1 / G1b / G6: t >= 89. geçerli bar sırası, yani pencerenin her g'si için 50 önceki bar;
G3: >= 60 bar; G4: >= 120 bar; G5: >= 200 bar). Eşitsizlikler yazıldığı gibi (katı / katı olmayan).

| kod | ad (ön liste) | yön | tanım |
|---|---|---|---|
| G1 | bosluk_tutunma | yuksek | son 40 geçerli barda en az bir gün g: O_g / H_(g-1) - 1 > 0,10 VE V_g > 5 x (g'den önceki 50 geçerli barın ortalama hacmi) VE C_t > C_(g-1) (birden çok gün varsa en sonuncusu için) |
| G3 | kosu_sonrasi_bayrak | yuksek | M = son 40 barın en yüksek kapanışı; 1,10 <= M / C_t <= 1,50 VE M >= 1,40 x (son 60 barın en düşük kapanışı) |
| G4 | dikey_kosu | iki | C_t / C_(t-20) - 1 > 0,30 VE C_t >= 0,95 x (son 120 barın en yüksek kapanışı) |
| G5 | cokus | iki | (son 10 barın en düşük kapanışı) / (son 40 barın en yüksek kapanışı) < 0,60 VE C_t < SMA50_t VE C_t < SMA200_t |
| G6 | hacimli_sert_dusus | iki | son 40 barda en az bir gün g: C_g / C_(g-1) - 1 < -0,15 VE V_g > 3 x (g'den önceki 50 barın ortalama hacmi) |
| G1b | bosluk_tutunma_genis | yuksek | G1 ile aynı; boşluk eşiği 0,05, hacim katı 3 (G1'in tek ön kayıtlı gevşek hali, seyreklik için) |

Toplam 6 özellik, 9 test (G4, G5, G6 'iki': iki test). Başka özellik / eşik / pencere denenmez.
Ön liste: onliste/F11_onliste.json (bk_onliste_yaz; sha b0479035f4eaa17e7b35710f136fb766a650f2df075b0dca31e3e7a16e87982d; dosya sha256
769eca9e9bd55be3a222fb1ffe7ecbce15d6f24994aff54771373911c4a9c33f).

## 3. Ölçü (BK_ON_KAYIT §5; aynen)

bk_ortak.bk_degerlendir (ikili: UÇ = bayrak 1 'yuksek', bayrak 0 'dusuk'); KAT, NET, OYN-KAT, ay kümeli bootstrap 1.000 (p tek yanlı),
K1 / K2 hücreleri, kontrol örnekleminde KAT / NET. Her test bir kez değerlendirilir (günlük degerlendirme.jsonl).

## 4. Seçim (§7 + §14) ve iki geçiş

- GEÇİŞ 1 (koşulsuz): bütün keşif rüzgâr olayları. GEÇİŞ 2 (oynak taban): sg60 >= 0,030 olan olaylar (rüzgâr ve kontrol); aynı ölçü
  bk_tablo saf fonksiyonuyla (aynı tohum), satırlar /root/.kasa/ham/bk/gunluk/degerlendirme_kosullu.jsonl'a bk_birlestir.bb_gecis biçimiyle eklenir.
- S1: KAT > 1 ve BH q <= 0,10; BH önceki testler (bk_birlestir gecis.pkl G1 / G2; ayna hariç 354 test, biri p'siz) + F11'in 9 testi birlikte,
  her geçiş ayrı. AYNA kuralı bk_birlestir'deki gibi: ön listede yön 'iki' olan İKİLİ özelliğin 'dusuk' testi (bayrak 0) aynadır, BH'ye ve
  havuza girmez (G4 / G5 / G6 dusuk). Böylece BH m = dolu p sayısı = 353 + 6 = 359 (bk_bh tanımı: m = dolu p sayısı).
- S2: NET > 0 ve p_NET <= 0,05. S3: K1 ve K2'de KAT > 1 ve NET > 0 (K1 dolu payı < %30 olan özellikte K2 yarıları; F11'de beklenmez).
  S4: OYN-KAT > 1. S5: keşif rüzgâr olaylarında en çok BK çıkaran 3 sektör-ay kümesi çıkarılınca ve Biotechnology çıkarılınca KAT > 1 ve
  NET > 0 (bk_birlestir._s5; taban içi; bayrak = 1 'yuksek').
- Karar etiketi: S1-S5'in hepsinden geçen (ayna olmayan) test 'KEŞİF ADAYI (ileri test bekler)'; geçmeyen 'keşifte ayırmıyor'.
  Kural biçimi / eşik seçimi / birleşik kural / doğrulama F11 için bu işte YAPILMAZ.

## 5. Aşama 1 denetimi (getiri ilişkisi yok; sonuçlar /root/.kasa/ham/bk/f11/denetim.json)

- Gelecek testi (kesikler 2018-12-31, 2021-06-30, 2023-12-29): 6 / 6 geçti, red yok.
- Dolu pay (rüzgâr) K1 / K2: G1 %98,6 / %99,5; G3 %100 / %100; G4 %98,2 / %99,3; G5 %94,4 / %98,3; G6 %98,6 / %99,5; G1b %98,6 / %99,5.
- Bayrak payı (dolu içinde) K1 / K2 / oynak taban (4.714 rüzgâr) / kontrol: G1 %2,10 (159) / %3,31 (127) / %5,41 (250) / %1,62;
  G3 %9,17 (706) / %12,85 (496) / %23,89 (1.126) / %9,58; G4 %3,47 (262) / %3,91 (150) / %7,95 (366) / %1,19;
  G5 %1,10 (80) / %2,21 (84) / %3,59 (160) / %2,31; G6 %2,48 (188) / %5,88 (226) / %8,65 (400) / %3,58;
  G1b %6,50 (493) / %9,29 (357) / %12,91 (597) / %4,96.
- Bağımsız yeniden hesap (ayrı kod, döngü; F11_gorsel._elle): rastgele 3 olay (R_TXG_20220405, R_RGNX_20240313, R_RTX_20230210) 6 / 6 sütun
  eşit; ayrıca geliştirmede 6 rastgele olay eşit.
- G1 bayraklı 3 olay: R_HNRG_20241216 boşluk 2024-11-13 (22 bar önce; O/H-1 = 0,152; V / ort50 = 5,48; C_t / C_(g-1) = 1,134);
  R_MDXG_20230522 boşluk 2023-05-03 (13 bar; 0,123; 6,84; 1,530); R_NWL_20240814 boşluk 2024-07-26 (13 bar; 0,118; 6,12; 1,093).
- Aşama 2 kod yolu, sonuç sütunları satır karıştırılmış (ilişkisi yok edilmiş) veride, günlüklere yazmadan provadan geçti (scratchpad).

## 6. Mühürlü dönem bilgisi (karar DEĞİL)

Aşama 2'de, ana model izin verdikten sonra: aynı 6 özellik mühürlü dönemde (giriş >= 2025-04-01) bayrak = 1 için n, P(BK) içi / dışı,
P(BKy) içi / dışı, KAT, NET, ay kümeli bootstrap 5.000 (giriş ayı, tohum 20261203) %95 aralıkları; tüm rüzgâr olayları ve oynak taban.
Etiket: 'mühür açıldıktan SONRA eklenen hipotez'. Doğrulama ön kaydı bu hipotezleri içermez; bu satırlar karar üretmez ve keşif günlüğüne yazılmaz.

## 7. KONTROL LİSTESİ (`python IZ_KARNE.py kontrol`)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | BK §5 ölçüsü (UÇ / UÇ dışı aynı ay; NET ve OYN-KAT oynaklık yanlılığına karşı); GEÇİŞ 2 oynak taban içinde; kontrol örneklemi (aynı ay, rüzgârsız bar) KAT / NET bilgi; S5 küme sağlamlığı. Eşli fark rb_satir'den (bk_ortak) |
| K2 | geleceğe bakma | EVET | ozellik() yalnız t_i satırı ve öncesi (sıkıştırılmış geçerli bar dizisinde k sırasındaki değer yalnız k ve öncesinden); bk_gelecek_testi 3 kesikte 6 / 6 geçti (gelecek.jsonl). SINIR: matris bölünme / temettü düzeltmeli (BK §14c); G1-G6 oran olduğu için ölçek etkisi yok, fakat düzeltilmiş hacim / fiyat geçmişi gelecek düzeltmeyi taşır (oran değişmez) |
| K3 | geçerli bar | EVET | geçerli bar = O, H, L, C, V beşi sonlu; pencereler geçerli barlarda; t barı geçersizse NaN (keşifte t barı geçersiz olay 0) |
| K4 | tekilleştirme | EVET | olaylar rb_satir (aynı hissede 60 gün tek olay; BK §10 K4); n = 11.557 bağımsız rüzgâr olayı |
| K5 | giriş fiyatı | EVET | giriş t+1 açılışı (rb_satir / bk_ortak r60 tanımı); özellik t kapanışına kadar |
| K6 | veri birimi | EVET | tek kip V_ABD düzeltilmiş USD matrisleri (bk_veri_yukle); yalnız oranlar, fiyat düzeyi yok (§14 DEĞİŞİKLİK 2) |
| K7 | hayatta kalma | EVET | evren yaşayan + nakdi biten ama işlem gören; borsadan silinen yok (BK §9); BKy eksik, NET yukarı yanlı okunur |
| K8 | örneklem ve dönem | EVET | bayrak n K1 / K2: G5 80 / 84 en küçük (>= 30); S3 iki hücre; BH 359 test; hipotez kaynağı 24 grafik (küçük, keşif içi; §1) |
| K9 | ön kayıt | EVET | tanımlar ana modelin iş tanımından aynen; ön liste bk_onliste_yaz (sha b0479035f4ea); kod sha256 aşağıda; aşama 2 yalnız ana model commit + f11_kos sonrası |
| K10 | ayrıştırma | EVET | metin ayrıştırması yok; 3 rastgele olayda ve 3 G1 bayraklı olayda matristen bağımsız döngüyle yeniden hesap (§5) |
| K11 | yeniden üretim | EVET | _elle bağımsız hesap 3 / 3 eşit; GEÇİŞ 2 bk_tablo saf fonksiyonu (bk_birlestir ile aynı tanım); BH önceki testler gecis.pkl'den |
| K12 | ifade | EVET | rapor yalnız sayı ve iki etiket ('KEŞİF ADAYI (ileri test bekler)' / 'keşifte ayırmıyor'); mühür satırları 'mühür açıldıktan SONRA eklenen hipotez' |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_f11; yasak dosyalara dokunulmadı; commit yok; ağ yok; e-posta / anahtar yok; veri repo dışında (/root/.kasa/ham/bk) |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; keşif ölçümü |

## 8. Kod sha

- aile/F11_gorsel.py sha256: `ae20810defd79f4d4a55de99508e12edf7cff5f346dd0baa6d6712a9f1c5dd17`
- bk_ortak.py sha256: `2e6e84ce87d79c693893d4d55e38302b8cf7da979fc384050c9c48223ed89a60` (BK §12 ile aynı); bk_birlestir.py sha256: `311182b543d1bfaaccc1ee78ed411fcc94ff65815b550dfe0195bbfa9044fc14`
