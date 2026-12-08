# İZ ARAMA DEVİR 7 / Y2 — AYRILMA (ana şirketten ayrılan yeni şirketler) — RAPOR

Ön kayıt: `IZ_ARA_EK16_AYRILMA_ON_KAYIT_2026-12-08.md` (9264d89). Uygulama ayrıntıları: `IZ_ARA_AYRILMA_KONTROL.md` Y1-Y24 (olaydan ve getiriden önce yazıldı). Kod: `iz_ara_ayrilma.py` (test / olay / plasebo / kos; kos bir kez). Sonuç: `iz_ara_ayrilma_sonuc.json`. Satırlar: `IA_SCR/ayrilma/` (olay_ayrilma.csv, olay_yeni_kote.csv, ayrilma_hisseleri.csv, yeni_kote_hisseleri.csv, ileri_liste.csv, olay_sayilar.json, plasebo.json, durum.json).

## ETİKET

**ÖLÇÜLEMEDİ (güç yetersiz).** Ön kayıt 5. bölüm: kalibrasyonda +0,05 sıra üstünlüğünü yakalama %50 (< %60). n 107 (>= 60). Şart tablosu (a)-(f) bilgi olarak hepsi EVET; etiket güç kapısında kalır. H2: TUTMADI.

Ayrıca adı konmuş bir yöntem kusuru bulundu (aşağıda HATA 1): eşler, ayrılma hissesinin ilk 20 günündeki geçici yüksek oynaklığa göre seçildiği için kalıcı oynak hisselerden oluşuyor; (a)-(f)'nin bir bölümü bu mekanikten gelebilir.

## BULGU TABLOSU

Ayrılma hissesi sayısı: 10-12B'li CIK (bütün geçmiş) 230; ilk 10-12B'si 2012-06-01 ve sonrası 156; panelde (ham dosyalar yalnız panel CIK'leri) 156; F kuralından geçen 136 (elenen: panelin ilk günü 11, F'den önce bar 4, F 400 gün dışında 5); ölçülebilen 107 (giriş barı geçersiz 1, pencere 2026-08-31'i aşıyor 12, olay sıçrama 1, DV20 < 200 bin $ 15, eş yetersiz 0).

Hücre n: 2013-17 40, 2018-21 30, 2022-25 37.

| Ölçü | Değer |
|---|---|
| SIRA birleşik | +0,104 [+0,052; +0,159], p 0,001 |
| FARK ortalama | +21,5 puan [+0,6; +53,5] |
| FARK medyan | +3,3 puan |
| En büyük 10 olayın toplam farktaki payı | %106 |
| En büyük 10 hariç: FARK ort / medyan | -1,4 / +0,3 puan |
| En büyük 10 hariç SIRA | +0,069 [+0,013; +0,122] |
| Olay r250 ort / ortanca | +%33,4 / +%12,8 |
| Eş r250 ort / ortanca | +%11,9 / -%3,4 |
| Olay r250 > 0 payı | %61,7 |
| Hücre 2013-17 SIRA | +0,074 [-0,023; +0,166]; FARK ort +7,0, medyan +2,7 |
| Hücre 2018-21 SIRA | +0,041 [-0,055; +0,141]; FARK ort -4,9, medyan -3,3 |
| Hücre 2022-25 SIRA | +0,188 [+0,121; +0,264]; FARK ort +58,7, medyan +14,3 |
| Anlamlı ters hücre | yok |
| Sıçrama kuralı 'yok' (duyarlılık) | n 108, SIRA +0,099 [+0,044; +0,154] |

En büyük 10 olay (FARK): SNDK, RHLD, ASIX, GEV, GRAL, MPTI, FG, SLVM, PNTG, CEG.

## YENİ KOTE KONTROLÜ (d)

10-12B'siz yeni hisse (S-1 / 424B4; SPAC 53 ayıklandı): aday 1.087, SPAC sonrası 1.034, ölçülen 760. SIRA -0,077 [-0,106; -0,046]; FARK ort -13,8 puan [-20,5; -6,3], medyan -22,5 puan; r250 ort -%5,3, ortanca -%19,3. Ayrılma SIRA - yeni kote SIRA = +0,181 [+0,117; +0,242]. SPAC dahil: n 765, SIRA -0,076.

## OLASILIK TABLOSU (250 gün)

| | Olay | Eş | Fark [%95] |
|---|---|---|---|
| İkiye katladı (H2) | %15,0 | %15,8 | -0,9 puan [-7,3; +5,8] -> H2 TUTMADI |
| Yarıya indi | %13,1 | %28,9 | -15,8 puan [-22,6; -8,9] |
| Yeni kote: ikiye / yarıya | %18,6 / %43,6 | %16,0 / %29,8 | |

## PLASEBO ve KALİBRASYON

PL1 (200 tekrar): 'alt uç > 0' payı %2,5; SIRA yanlılığı -0,0024 -> temiz.
Kalibrasyon (n 107, 100 tekrar): 0'da yanlış alarm %1 (ters %4); +0,03 yakalama %19; +0,05 %50; +0,10 %98 (karşılık gelen düzgün getiri +4,5 / +7,6 / +15,3 puan).

## ŞART TABLOSU

| Şart | Sonuç | Dayanak |
|---|---|---|
| (a) SIRA alt uç > 0 | EVET | +0,052 |
| (b) anlamlı ters hücre yok | EVET | üç hücre de üst uç > 0 |
| (c) PL1 temiz | EVET | %2,5; -0,0024 |
| (d) ayrılma - yeni kote alt uç > 0 | EVET | +0,117 |
| (e) FARK > 0, olay ortanca > eş ortanca, ilk 10 hariç SIRA alt uç > 0 | EVET | +21,5; +%12,8 > -%3,4; +0,013 |
| (f) ortanca > 0, yarıya inme farkı <= 0, portföy > rastgele %90 | EVET | +%12,8; -15,8 puan; 22,7 kat > 4,8 (sıra aralığı 22,7 - 22,8) |
| GÜÇ (+0,05 yakalama >= %60) | HAYIR | %50 |

Etiket ön kayıt tablosundan: güç kapısı HAYIR -> ÖLÇÜLEMEDİ (güç yetersiz). Sayılar bilgi olarak yazıldı; hüküm yok.

## BİLGİ KOLLARI (karar değil)

- Giriş F + 1 (OYN şartı düştü; yalnız DV üçte biri): n 81, SIRA +0,058 [-0,016; +0,129]; FARK ort +28,9, medyan +1,7 puan.
- Giriş F + 60: n 111, SIRA +0,060 [+0,001; +0,120]; FARK ort +43,3, medyan +2,8 puan.
- İlk 20 gün getirisi (F açılış -> F+20 kapanış): n 127; olay ort +%9,9, ortanca +%1,8; eş ort +%1,1, ortanca +%0,5; fark +8,7 puan [-0,6; +19,8]. Zorunlu satış izi (ilk 20 günde düşüş) görülmedi.
- İlk 20 günde -%10'dan çok düşmüş: n 28, SIRA +0,038 [-0,068; +0,143]; düşmemiş: n 79, SIRA +0,128 [+0,067; +0,188].
- Yıl yıl SIRA işareti: 12 yılın 8'inde artı (2014, 2017, 2018, 2020 eksi); 2021-2025 hepsi artı.
- Mutlak: ayrılma r60 ort +%4,8, ortanca -%0,7.
- Kesme testi: 50 olayda fark 0; sızıntılı kopya 50 / 50 fark verdi.
- K11 yeniden üretim: birleşik SIRA (+0,10423) ve 2018-21 hücresi (+0,04092) ham matristen bağımsız döngüyle aynı.
- İleri liste: 12 ayrılma (girişi 2025-09-01 sonrası; IA_SCR/ayrilma/ileri_liste.csv; getiri hesaplanmadı).

## BİLİNEN CEVAP (elle, ham SEC json + ham fiyat dosyası)

| Hisse | İlk 10-12B (ham) | Kod D10 | İlk geçerli bar (ham) | Kod F |
|---|---|---|---|---|
| CARR | 2020-02-07 | 2020-02-07 | 2020-03-20 | 2020-03-20 |
| GEHC | 2022-10-11 | 2022-10-11 | 2022-12-15 | 2022-12-15 |
| KD | 2021-09-28 | 2021-09-28 | 2021-10-22 | 2021-10-22 |
| CEG | 2021-12-08 | 2021-12-08 | 2022-01-19 | 2022-01-19 |
| FTV | 2015-12-03 | 2015-12-03 | 2016-07-05 | 2016-07-05 |
| LE | 2013-12-06 | 2013-12-06 | 2014-03-20 | 2014-03-20 |

Listede ve ölçülen: CARR, OTIS, GEHC, KD, CEG, VLTO, SOLV, GEV, FTV, CTVA, DOW, OGN, VNT, LW, BHF. ABBV elendi (panelin ilk günü; 2013-01-02 ayrılması, listelenme günü bilinmiyor). KHC'de 10-12B yok (birleşme; doğru). WRK, IAC panelde yok.

## SINIRLAR

- HAYATTA KALMA (K7): panel yalnız bugün yaşayan 3.749 hisse. Panel dışı 10-12B'li CIK sayısı SAYILAMADI (ham SEC dosyaları yalnız panel CIK'lerini kapsıyor). k34_yahoo (nakdi biten şirketler) içinde 10-12B'li hisse SAYILAMADI (k34 için SEC form listesi yok; k34_bildirim yalnız 10-K / 10-Q). Devralınan ayrılmalar (genelde primle) ve batan ayrılmalar eksik: yön belirsiz. Yeni kote kolunda da aynı yanlılık var.
- Yalnız ABD; Avrupa verisi yok.
- F çoğu ayrılmada 'when-issued' işlemin ilk günü (bkz. HATA 2).

## KONTROL LİSTESİ

`IZ_ARA_AYRILMA_KONTROL.md`: K1-K13 EVET, K14 UYGULANMAZ; `IZ_KARNE.ik_kontrol_kapisi` olay / plasebo / kos başında geçti. K1 için bkz. HATA 1 (eş kuralı ön kayıttaki gibi uygulandı, ama mekanik bir kusuru var).

## SAPMA

- Yok (tanım, eşik, sıra ön kayıttaki gibi). İlk `kos` denemesi olasılık tablosunda bir tür hatasıyla (indeks float) sonuç üretmeden durdu; düzeltilip bir kez koştu (HATA 3). PL1 ve kalibrasyon getiriden önce koştu.

## HATA

1. YÖNTEM KUSURU (adı konmuş; K1, mekanik üstünlük): ayrılmanın OYN20'si ilk 20 günden (çoğunda when-issued dönemi dahil) ölçülüyor ve geçici olarak şişkin: ortanca günlük %4,44. Sonraki 250 günde ayrılmanın gerçekleşen oynaklığı ortanca %2,61, eşlerinki %3,70; olayların %82'sinde ayrılma eşlerinden daha sakin kaldı (ön kayıtsız tanı ölçümü). Eşler böylece kalıcı oynak hisselerden seçiliyor; yarıya inme farkı (-15,8 puan), eş ortancasının eksi olması (-%3,4) ve SIRA'nın bir bölümü bu mekanikten gelebilir. Yeni kote kontrolü bu mekaniği tam ayırmaz (halka arz hisseleri sonra da oynak kalıyor). Öneri (ana modelin kararı; yeni EK ön kayıtla): eşleme ilk 20 günün oynaklığıyla değil, örneğin yalnız DV / büyüklükle ya da ana şirketin oynaklığıyla; ya da OYN eşlemesi F + 60'tan sonra.
2. VERİ / TANIM NOTU: Yahoo panelinde F, ayrılmaların çoğunda 'when-issued' işlemin ilk günü (CARR 2020-03-20, düzenli işlem 2020-04-03; GEHC 2022-12-15 / 2023-01-04; KD 2021-10-22 / 2021-11-04; CEG 2022-01-19 / 2022-02-02). Bu yüzden F + 20 girişi düzenli işlemden yaklaşık 10 işlem günü sonraya düşüyor (ön kaydın 'ilk 20 gün zorunlu satış' varsayımından kısa). Tanım değiştirilmedi.
3. KOD (kendi hatam): `ay_olasilik`, `ay_k11` ve r60 döngüsünde olay sütunu `j` float geldiği için indeks hatası; `astype(int)` ile düzeltildi. Sonuç üretilmeden durmuştu (kos_bitti yazılmamıştı).
4. Çalışma ağacında başka ajanların dosyaları değişmiş / eklenmiş görünüyor (iz_ara_a4_batan.py değişmiş; IZ_ARA_GD_KONTROL.md, iz_ara_g_derin.py, iz_ara_ruzgar.py yeni): bu işe ait değil, dokunulmadı.
