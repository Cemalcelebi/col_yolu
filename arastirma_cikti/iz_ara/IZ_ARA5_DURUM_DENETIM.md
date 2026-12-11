# İZ ARAMA DEVRİ 4 — B AJANI (D1 = DD, D2 = VB) BAĞIMSIZ DENETİM (9 Aralık 2026)

Denetçi kodu ve çıktıları: `$IA_SCR/denetim5/` (denetim_d.py `hazirla` / `isaret`; olc_d.py; ek_vb.py; ek_spac.py; olc_sonuc.json, isaret_denetim.json, ek_spac.json). Bootstrap B = 5.000, tohum 1 (ön kayıttaki 20.000 değil; aralık uçları ondalığın ikinci basamağında oynayabilir).

## KÖRLÜK BEYANI
- Açtığım dosyalar: `denetim5/ON_KAYIT_D.md`, `denetim5/kimlik_D.parquet`, fiyat paneli (cetvelin `ia_panel_yukle` önbelleği `cetvel/panel.npz` + `fiyat_2013.pkl` yalnız ham kapanış için), `cetvel/kova_500000.npz` (`ia_kova`), `iz_ara_cetvel.py` (okundu, içe aktarıldı, değiştirilmedi), `veri2/sec_tum.parquet`, `veri2/sirket.parquet`, `veri2/companyfacts/*.json.gz`.
- Yasaklı dosyaların HİÇBİRİNİ açmadım: `IZ_ARA5_DURUM*` / `iz_ara5_durum*` / `test_iz_ara5_durum*`, `$IA_SCR/t5b/`, IZ_DEFTERI.md, IZ_KARNE.py; git geçmişine bakmadım. (CLAUDE.md oturum talimatı olarak bağlamdaydı; bu sonuçla ilgili sayı içermiyor.) `bolunme.parquet` kullanılmadı.

## YENİDEN ÖLÇÜM TABLOSU
Evren: cetvelin L evreni, ayın ilk işlem günü 2015-01 .. 2025-08 (128 gün), SIC 6000-6799 hariç → 208.241 satır; kimlik dosyasıyla satır satır BİREBİR aynı (fazla / eksik 0). Giriş = t+1 açılışı (AO), r250 = ACf[t+250] / giriş - 1 (250 panel satırı = işlem günü). Giriş günü geçersiz 42 satır, pencerede x3 sıçrama 422 satır atıldı (DD işaretli 82, VB işaretli 25). Kontrol: aynı gün, OYN beşte biri x LİK yarısı, sınanan işaretsiz, en az 15 (LİK hiç düşmedi; eşsiz atılan 0).

| | D1 = DD | D2 = VB |
|---|---|---|
| kimlikte işaretli satır / şirket | 9.303 / 905 | 15.728 / 1.076 |
| ölçülen işaretli satır / şirket | 9.212 / 899 | 15.696 / 1.076 |
| Z payı işaretli / kontrol | %20,2 / %15,9 | %20,3 / %14,1 |
| K payı işaretli / kontrol | %7,3 / %7,8 | %7,4 / %7,8 |
| ortanca r250 işaretli / kontrol hücreleri | -%6,5 / +%4,9 | -%7,3 / +%5,1 |
| FARK_Z (puan) | +4,29 | +6,19 |
| ay kümeli %95 | [+3,11; +5,43] | [+4,60; +7,87] |
| şirket kümeli %95 | [+2,55; +6,02] | [+4,81; +7,59] |
| 2015-17 | +0,50 [-0,55; +1,55] (n 1.671) | +3,40 [+2,07; +4,79] (n 2.684) |
| 2018-22 | +6,75 [+5,05; +8,42] (n 4.509) | +7,94 [+5,41; +10,37] (n 9.830) |
| 2023-25 | +2,71 [+1,02; +4,32] (n 3.032) | +3,16 [+1,80; +4,52] (n 3.182) |
| yıl yıl FARK_Z | 15 +1,0; 16 -0,4; 17 +0,9; 18 +0,3; 19 +3,1; 20 +1,4; 21 +10,1; 22 +11,0; 23 +5,5; 24 -0,8; 25 +3,7 (9 / 11 artı) | 15 +6,7; 16 +1,7; 17 +1,3; 18 +2,1; 19 -1,0; 20 +1,5; 21 +19,2; 22 +8,6; 23 +4,3; 24 +1,3; 25 +3,6 (10 / 11 artı) |
| şirket başına tek satır (ilk işaretli ay) | +9,57 [+6,99; +12,14]; Z %26,7 / %17,1 (n 899) | +7,78 [+5,52; +10,05]; Z %23,4 / %15,6 (n 1.076) |
| FARK_K (puan) | -0,50 ay [-1,12; +0,13], şirket [-1,46; +0,53] | -0,36 ay [-0,91; +0,24], şirket [-1,16; +0,49] |
| FARK_K tek satır | -1,73 [-3,18; -0,14] | -0,71 [-2,20; +0,77] |

## KARAR ŞARTLARI (kendi sayılarımla; (5) plasebo ve (6) kalibrasyon bu denetimde koşulmadı)
- D1: (1) EVET (ay alt uç +3,11, şirket alt uç +2,55); (2) EVET (+6,99); (3) EVET, sınırda (9 / 11 = %82; 2016 ve 2024 eksi); (4) EVET (hiçbir dönem üst ucu < 0; 2015-17 anlamsız). (1) ay aralığının üst ucu +5,43.
- D2: (1) EVET (+4,60 / +4,81); (2) EVET (+5,52); (3) EVET (10 / 11; 2019 eksi); (4) EVET (üç dönem de artı ve anlamlı).
- Etki büyüklüğü: D1 ortalaması (+4,3) ön kayıttaki 'anlamlı etki' (+5) altında; D2 (+6,2) üstünde.

## İŞARET DENETİMİ
- Örnek (tohum 11; 150 işaretli + 150 işaretsiz): DD 300 / 300 uyuştu; VB 300 / 300 uyuştu.
- Bütün 208.241 satır (ek): DD uyuşma %99,999: ekip işaretli / ben işaretsiz 0; ben işaretli / ekip işaretsiz 2 (FENC 2018-04-02 ve 2018-05-01: 4.01 8-K'nın karar_gunu 2017-05-17 = panel satırı 1101; karar satırları 1320 ve 1341, yani 219 ve 240 işlem günü önce; benim yazımla pencere içinde; ekip neden dışarıda saydı bilinmiyor, etkisi yok).
- VB uyuşma %99,86: ekip işaretli / ben işaretsiz 0; ben işaretli / ekip işaretsiz 297 satır (39 şirket). Nedeni tanım okuması: ben 'bir önceki 10-K'yı XBRL'deki bir önceki 10-K olarak aldım (arada yıl eksik ya da mali yıl değişikliği olunca 15 - 24 aylık karşılaştırma oluyor: CYRX, LDOS, SUN, LPG, SEDG; SPAC kabuğundan gelen CHPT; yıl sonu değiştiren SKY, TLRY); ekibin işaretli 15.728 satırının hepsinde iki 10-K dönem sonu arası 365 ± 6 gün (en çok 371): ekip yalnız bir önceki MALİ YILI karşılaştırıyor. Ekibin yazımı daha tutucu; hata değil, ön kayıtta tek cümleyle yazılmamış uygulama ayrıntısı.
- Bilgi günü: ekibin işaretli VB satırlarında kullanılan 10-K'ların hepsinin bilgi günü sec_tum kabul zamanından (kapanış sonrası → ertesi işlem günü) geliyor; 'filed' yedeğine düşen 0.
- GELECEĞE BAKMA ARAMASI: ekibin işaretli satırlarından, yalnız karar gününe kadar bilinen veriyle benim kuramadığım satır 0 (DD 0, VB 0); dolayısıyla karar gününden sonra dosyalanan bildirime dayanan işaret 0. DD'de kapanış sonrası (16:00 sonrası) dosyalanan 8-K'ların ertesi güne kaydırılması ekip işaretleriyle de tutarlı.

## ÇÜRÜTME TABLOSU (FARK_Z puan; ay kümeli %95; n)
| Kol | D1 = DD | D2 = VB |
|---|---|---|
| ana | +4,29 [+3,11; +5,43] n 9.212 | +6,19 [+4,60; +7,87] n 15.696 |
| (1) OYN x MOM x LİK tam kova | +4,06 [+2,89; +5,15] n 9.212 | +5,67 [+4,22; +7,16] n 15.696 |
| (2) + aynı SIC-2 (en az 5) | +5,19 [+3,79; +6,53] n 5.950 (atılan 3.262) | +4,18 [+3,05; +5,31] n 11.235 (atılan 4.461) |
| (3) + aynı fiyat dilimi (< 5 $ / >= 5 $) | +4,26 [+3,12; +5,36] n 9.148 | +6,03 [+4,46; +7,67] n 15.612 |
| (4) 2021 ve 2022 yok | **+1,84 [+0,98; +2,66]** n 6.613 | **+2,22 [+1,49; +2,95]** n 10.297 |
| (5) genç şirket yok (< 500 geçerli bar) | **+1,31 [+0,44; +2,17]** n 7.583 | +6,50 [+4,74; +8,40] n 14.598 |
| (6) şirket başına en çok 3 satır | +5,96 [+4,24; +7,73] n 2.494 | +8,08 [+6,17; +10,09] n 3.111 |
| (7a) koşu başından 12+ ay sonra ('eski') | +4,09 [-0,39; +8,95] n 194 | +10,03 [+6,75; +12,88] n 1.917 |
| (7b) koşunun ilk 3 ayı | +7,30 [+5,68; +8,85] n 3.311 | +7,41 [+4,93; +9,91] n 4.419 |
| (7c) koşunun 3 - 11. ayı | +2,55 [+1,15; +3,95] n 5.707 | +4,83 [+3,08; +6,65] n 9.360 |
| (7d) şirketin ilk işaretinden 12+ ay sonra | +3,12 [+1,50; +4,72] n 1.949 | +5,91 [+4,18; +7,52] n 5.655 |
| (8) aynı şirketin işaretsiz ayları (işaretten >= 12 ay uzak) | +0,28 [+0,05; +0,50] n 43.299 | -0,14 [-0,36; +0,08] n 53.558 |
| (9) en çok katkı veren 20 şirket yok | **+2,25 [+1,31; +3,16]** n 8.814 (398 satır çıktı) | +4,60 [+3,13; +6,18] n 15.192 |
| (10a) r120 ile | +3,08 [+2,22; +3,93] n 9.268 | +2,85 [+1,86; +3,98] n 15.713 |
| (10b) pencere içinde herhangi gün -%50 | +4,00 [+2,78; +5,17] n 9.212 | +7,39 [+5,43; +9,41] n 15.696 |
| duyarlılık: x3 sıçrama atılmadan | +4,36 [+3,18; +5,50] n 9.294 | +6,24 [+4,63; +7,92] n 15.721 |
| EK: SPAC kökenli şirket yok (sirket.formerNames'te 2015 sonrası 'Acquisition' adı; 188 şirket) | **+2,14 [+1,22; +3,06]** n 8.002 | +6,00 [+4,32; +7,82] n 14.872 |
| EK: yalnız SPAC kökenli | +20,36 [+18,35; +22,44] n 1.210 | +18,15 [+14,48; +21,37] n 824 |
| EK: SPAC + 2021-22 + genç şirket birlikte yok | **-0,11 [-0,92; +0,68]** n 5.660 | +1,89 [+1,26; +2,51] n 9.456 |

Okuma: D2 bütün tek kollarda artı ve anlamlı kalıyor; en çok 2021-22 çıkınca zayıflıyor (+6,2 → +2,2) ve bu üç süzgeç birlikteyken +1,9'a iniyor (anlamlı ama +5'in çok altında). D1 kırılgan: 2021-22 (+1,8), genç şirket (+1,3), en büyük 20 şirket (+2,3) ve SPAC kökenli şirketler (+2,1) çıkınca yarıya ya da daha aşağı iniyor; SPAC kökenli + 2021-22 + genç birlikte çıkınca SIFIR. DD işaretli satırların %13'ü SPAC kökenli şirket (VB'de %5) ve onlarda fark +20 puan. Aynı şirketin işaretsiz aylarında fark yok (kol 8): etki şirket türünden değil işaret döneminden geliyor (iki işarette de).

## HATA AVI
- Kimlikte mükerrer (sembol, karar_gunu): 0. Ayın ilk işlem günü olmayan karar günü: 0 (128 farklı gün). L evreni dışı satır: 0 (evrenle birebir). SIC 6000-6799: 0. SIC'i olmayan: 0.
- İşaretli satır yıl yıl (DD / VB): 2015 590 / 978; 2016 554 / 978; 2017 527 / 730; 2018 565 / 1.126; 2019 639 / 1.437; 2020 741 / 1.877; 2021 1.340 / 2.637; 2022 1.272 / 2.773; 2023 992 / 1.315; 2024 1.072 / 962; 2025 1.011 / 915 (2025 yalnız 8 ay). VB 2021'de evrenin %11,6'sı.
- Art arda işaretli ay koşuları: DD 1.393 koşu, 12 ay 442, 13'ten uzun 30 (en uzun 38, RDNW); 30 uzun koşunun 30'unda pencerede en az iki 4.01 8-K var (beklenen uzama). VB 1.668 koşu, 12 ay 658, 13'ten uzun 151 (24 ay 61, 36 ay 8, 48 ay 5: VCYT, CRSP, W, OKTA, CHGG); örneklerde ardışık mali yıllarda gerçekten +%50 üstü varlık büyümesi var (ör. W 2019 +%56, 2020 +%55); hata değil, ama aynı şirket 2-4 yıl işaretli kalabiliyor (kol 6 bunu sınadı: etki sürüyor).
- DD ve VB birlikte: 1.268 satır.

## HATA
1. (Uygulama ayrıntısı, hata değil; ön kayıtta eksik) VB'de 'bir önceki 10-K' ekipçe 'bir önceki mali yıl' (dönem sonları arası <= 371 gün) diye uygulanmış; ön kayıt cümlesi araya giren eksik yıl / mali yıl değişikliği durumunu yazmıyor. Benim okumamla 297 satır daha işaretlenirdi; sonucu değiştirecek büyüklükte değil (%1,9).
2. (Küçük) DD'de FENC iki satırı (2018-04-02, 2018-05-01) benim yazımla pencere içinde (219 ve 240 işlem günü), ekipte işaretsiz. Neden görülemedi (kod körlüğü); etkisi yok.
3. (Rapor riski, hata değil) D1'in etkisinin büyük kısmı 2021-22 SPAC dalgasından ve genç şirketlerden geliyor; bu kollar ön kayıttaki karar şartlarında yok, ama 'ADAY' etiketi yazılırken sınır olarak yazılmalı. Ekip raporunu görmediğim için yazıp yazmadıklarını bilmiyorum.
4. Yöntem notu: r250'yi 250 panel satırı (işlem günü) olarak ölçtüm; ön kayıt '250. geçerli bar' diyor. Hissede boş gün varsa iki yazım az farklı çıkar; atılan satır sayılarının ekibinkiyle aynı olup olmadığını göremedim.

## SONUÇ
İddia benim kodumla ve ham kaynaktan yeniden kurulan işaretlerle ayakta: işareti taşıyan ABD hissesi bir yıl sonra benzerinden daha sık yarıya iniyor (DD +4,3 puan, VB +6,2 puan; ay ve şirket kümeli aralıklar sıfırın üstünde; şirket başına tek satırda +9,6 ve +7,8), ön kayıttaki (1) - (4) şartları iki işarette de sağlanıyor (DD'de yıl şartı 9 / 11 ile sınırda), işaretler ham kaynakla %99,9 üstünde uyuşuyor ve geleceğe bakan işaret bulunmadı; ikiye katlama tarafında üstünlük yok (FARK_K sıfıra yakın, DD tek satırda biraz eksi). SINIR: D2 (VB) çürütme kollarının hepsinde sürüyor ama 2021-22 çıkınca +2,2'ye, SPAC kökenli + 2021-22 + genç şirket birlikte çıkınca +1,9'a iniyor (anlamlı, +5'in altında); D1 (DD) kırılgan: etkinin yarıdan fazlası 2021-22, genç ve SPAC kökenli şirketlerden geliyor ve üçü birlikte çıkınca sıfır (-0,1 [-0,9; +0,7]). Yalnız yaşayan hisseler, aynı veride seçilmiş işaretler; plasebo ve kalibrasyon bu denetimde koşulmadı. Bu yüzden D2 için 'ADAY (büyüklüğü dönemle değişen)', D1 için 'ADAY ama 2021-22 / SPAC dalgasına bağlı' okuması verilerle uyumlu; hiçbiri ileri test olmadan iz değil.
