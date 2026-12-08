# İZ ARAMA DEVRİ 1 — ORTAK CETVEL (T0a) RAPORU

Tarih: 7 Aralık 2026. Kod: `arastirma_cikti/iz_ara/iz_ara_cetvel.py` (sürüm 1.1; önek `ia_`; çakışma kapısı var), testi `arastirma_cikti/iz_ara/test_iz_ara_cetvel.py` (10 test, hepsi geçti). Küçük sonuç dosyası: `arastirma_cikti/iz_ara/iz_ara_cetvel_kalibrasyon.json`. Önbellek ve ham çıktılar: `IA_SCR/cetvel/` (panel.npz, kova_200000 / 500000 / 5000000.npz, kalibrasyon_*.json, pl1_kalibrasyon.json, kesme.json).

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md` bölüm 1. Tanımlar oradan alındı; değiştirilen tek şey kalibrasyonun bulduğu veri kusurunun düzeltmesidir (aşağıda HATA 1).

## 1. SONUÇ (kısa)

- Kalibrasyon (gerçek panel, olaysız rastgele kümeler, 400 tekrar): düzeltmeden sonra yanlış ADAY payı her n'de %5'in altında (yukarı %0,25 - %1,0; kaçınma %3,25 - %4,25). Gömülü +5 puanlık 60 günlük üstünlük n = 300'de %97,75, n = 1.000'de %100 yakalanıyor; +3 puan n = 300'de %62, n = 1.000'de %99.
- Düzeltmeden önce (sürüm 1.0) kaçınma yönünde yanlış ADAY n = 300'de %6,25, n = 1.000'de %5,25 idi (> %5). Kusur bulundu ve düzeltildi (HATA 1).
- KESME testi: gerçek panel üç günde (2016-06-30, 2020-03-16, 2024-11-29) fiziksel kesilip yeniden kuruldu: 17,5 milyon hücre-gün kararında evren / kova / DV20 / OYN / MOM farkı 0; 90 rastgele olayın eş adayı listelerinde fark 0. Sentetik testte de (olay gününden sonraki bütün fiyat / hacim bozulunca) fark 0.
- PL1, olaysız rastgele kümelerde temiz: "aralık sıfırı kesmiyor" payı ortalama %2,0 (en çok %3,5), yanlılık ortalama -0,03 / -0,01 puan (en büyük |.| 0,28 puan); 40 kümenin 40'ı temiz.
- Hız: 20.000 olay: satır tablosu 1,0 sn, karar istatistiği 0,1 sn, PL1 (200 tekrar) 1,4 sn, PL2 (200 tekrar) 2,4 sn, olasılık tablosu 0,5 sn. Aylık kesit (158 ay) 0,3 sn. Panel önbellekten 0,4 sn; ilk kurulum yaklaşık 20 sn.

## 2. API ÖZETİ (ölçüm ajanları için)

İçe alma (Colab / komut satırı; `python -I` ile çalıştırırken yol eklenir):

```python
import sys; sys.path.insert(0, "/home/user/col_yolu/arastirma_cikti/iz_ara")
import iz_ara_cetvel as C
P = C.ia_panel_yukle()            # ABD paneli (3.436 gün x 3.749 sembol); IA_SCR/cetvel/panel.npz önbelleği
```

Sabitler: `IA_ESIK_L = 500_000`, `IA_ESIK_KUCUK = 200_000` (E2 ve T2 ailesi), `IA_ESIK_B = 5_000_000` (bilgi kolu B), `IA_KESIK = 2026-08-31`, `IA_HUCRELER` (2013-17, 2018-22, 2023-26), `IA_MIN_ES = 15`, `IA_B = 2000`, `IA_HARIC_GERI = 59` (son 60 işlem günü = t-59 .. t), `IA_SICRAMA_MOD = "yukari"`.

### Panel ve kova
- `ia_panel_yukle(yol=None, yenile=False) -> P` : sözlük; `P["tarih"]` (DatetimeIndex), `P["sem"]`, `P["j"]` (sembol -> sütun), matrisler `AO`, `ACf` (AC, yalnız ileri doldurulmuş), `gec` (Volume > 0 ve High > Low), `DV`, `dv20`, `ngec`, `oyn60`, `mom60`.
- `ia_panel_kur(veri, ad, kesik=IA_KESIK, baslangic=None) -> P` : başka pazar (ör. V_AVR) için. `Adj Close` yoksa AC = Close (temettü düzeltmesi yok: SINIR); `Kur` sütunu varsa DV = Close x Volume x Kur (EUR).
- `ia_kova(P, esik=500_000) -> K` : `K["ev"]` (evren), `K["k1"]` OYN (0..4), `K["k2"]` OYN x MOM (0..14), `K["k3"]` OYN x MOM x LİK (0..29); evren dışı -1. ABD için IA_SCR/cetvel/kova_<eşik>.npz.

### Olay satırları
- `ia_satirlar(olaylar, h=60, esik=500_000, kova="tam", haric=None, haric_geri=59, haric_ileri=0, min_es=15, sira=True, kesik=IA_KESIK, P=None, ek_getiri=0.0, sicrama=None) -> DataFrame`
  - `olaylar`: sütunlar `sembol`, `t` (karar günü: bilginin kamuya açık olduğu ilk işlem günü). Başka sütunlar (ör. doz) aynen taşınır.
  - Giriş = t+1 açılışı (AO); r = AC[t+h] / giriş - 1 (giriş günü + h - 1 kapanışı).
  - Eşler: aynı t, evrende, aynı kova, geçerli giriş barı, `haric` olaylarından birini [t - haric_geri, t + haric_ileri] aralığında yaşamamış. `haric=None` -> olayların kendisi (atılanlar dahil). En az 15 eş; yoksa LİK, yine yoksa MOM düşer (`kova_duzey` sütunu; sayım `attrs`). `kova="oyn"`: yalnız OYN beşte biri (P2 eşi).
  - Çıktı sütunları: `sembol, t, giris_gunu, giris, r, es_ort, es_n, fark, sira, hucre` + `cikis_gunu, kova_duzey, oyn_kova, ay, sicrama` + girdi sütunları.
  - `out.attrs["sayim"]`: girdi, olculen ve atılma nedenleri (`sembol_yok`, `t_takvimde_degil_kaydirildi` (sonraki işlem gününe kaydırılır), `kesik_asan`, `evren_disi`, `giris_gecersiz`, `r_yok`, `sicrama_atilan`, `es_yetersiz`, `kova_lik_dustu`, `kova_mom_dustu`). Raporda yazılmalı.
- `ia_satirlar_pencere(olaylar, esik, kova, haric, haric_geri, haric_ileri, min_es, sira, kesik, P, sicrama)` : özel pencere (P1, P2). Sütunlar `sembol, giris_gunu, cikis_gunu`; t = giriş gününden önceki işlem günü; giriş = giris_gunu açılışı, çıkış = cikis_gunu kapanışı (takvimde değilse önceki işlem günü); eşler aynı giriş ve çıkış gününde. `haric` verilirse sütunu `t` olmalı (P1: beklenen bilanço günleri, P1 için haric_geri = -1, haric_ileri = 7 gibi pencereyi kapsayan aralık çağıran tarafından seçilir).
- `ia_es_adaylari(sembol, t, esik, haric, haric_geri, haric_ileri, P)` : denetim için; yalnız t'ye kadarki bilgiyle olayın evren durumu, kova kodları ve üç düzeydeki eş aday listeleri.
- `ia_csv_yaz(satirlar, yol)` : olay satırları (zorunlu sütunlar önde); yol IA_SCR dışında ise durur.

### Karar istatistiği ve öneri
- `ia_karar_istatistigi(satirlar, yon="yukari"|"kacinma", kume="ay"|"yil", B=2000, seed=20261207, deger="fark", tarih="giris_gunu") -> dict` : `n, fark_ort, fark_medyan, ci_alt, ci_ust, p` (iki yanlı, küme bootstrap yüzdelik), `kume_sayisi, sira_ort, ilk10_pay, ilk10_haric_ort, ilk10_haric_isaret, hucreler {ad: n, fark_ort, ci_alt, ci_ust}, ters_hucre, hucre_sayilari, sicrama_olay, mutlak {olay_r, es_r, olay_arti_pay}`. "En büyük 10" beklenen yöndeki en büyük 10 farktır (kaçınmada en negatif 10). Ters hücre = n >= 30 ve kendi aralığı beklenenin tersinde sıfırı kesmiyor.
- `ia_seri_istatistik(seri, yon, kume, B, seed)` : aylık kesit / takvim dizisi (sütunlar `tarih, fark`) için aynı istatistik.
- `ia_oneri_karar(ist, pl1=None, pl2=None, anlamli=0.05, min_n=100) -> {"karar", "neden"}` : ADAY / TUTMADI / ÖLÇÜLEMEDİ / TERS. İş tanımında karşılığı olmayan durum (aralık beklenen yönde anlamlı ama başka bir ADAY şartı eksik) "BELİRSİZ" + eksik şartlar döner; kararı ana model verir. P1 / P4 için `anlamli=0.005`.

### Plasebo ve doz
- `ia_pl1(satirlar, yon, esik, kova, haric, haric_geri, haric_ileri, tekrar=200, seed=11, kume="ay", B=2000, min_es=15, P=None, olay_farki=False, sicrama=None)` -> `pay` (aralık beklenen yönde sıfırı kesmiyor; <= 0,10), `pay_ters_yon`, `yanlilik` (puan; |.| <= 0,5), `temiz`. ÖNEMLİ: `haric=olaylar` (hipotezin BÜTÜN olayları) verilmeli; verilmezse yalnız ölçülmüş satırlar hariç tutulur.
- `ia_pl2(satirlar, yon, esik, kova, haric, haric_geri, haric_ileri, uzaklik=120, tekrar=200, seed=22, kume, B, min_es, kesik, P, sicrama)` -> `ort` (PL2 farklarının ortalaması), `gercek_eksi_pl2` (olay başına fark - o olayın 200 PL2 farkının ortalaması), `alt`, `ust`, `p` (ay kümeli), `olay_pl2_yok`. `haric=olaylar` verilmeli (uzaklık şirketin bütün olaylarından ölçülür). P1'in "aynı hissenin rastgele 7 günlük penceresi" plasebosu bu işlevle, pencere satırlarıyla ve uygun `uzaklik` ile kurulabilir.
- `ia_doz(satirlar, doz_sutunu, deger="fark")` -> Spearman `rho, p, n` (PL3; bilgi).

### Olasılık tablosu ve aylık kesit
- `ia_olasilik(olaylar, esik, ufuk=250, haric, haric_geri, haric_ileri, kesik, kume="ay", B, seed, P, sicrama)` -> `n, p100_olay, p100_es, kat100, kat100_alt, kat100_ust, p50_olay, p50_es, kat50, kat50_alt, kat50_ust` ve "_son" (250. gün kapanışı) sürümleri. Pencere = giriş günü .. giriş + 249; kesiği aşan olay girmez. Eş payı: aynı gün, L evreni, aynı OYN beşte biri, hariç olayı olmayan.
- `ia_aylik_panel(P=None, esik, kesik) -> {"getiri", "oyn", "evren", "karar_gunu"}` : ay x sembol; getiri = ayın ilk günü açılışı (AO) -> son günü kapanışı; evren ve OYN önceki ayın son işlem gününde.
- `ia_aylik_kesit(sinyal, getiri, oyn, evren, n_dilim=5, min_hisse=10, pazar="ABD") -> DataFrame(tarih, fark, n_dilim, n_hisse, pazar)` : her ay, aynı OYN beşte biri içinde sinyalin üst beşte biri - alt beşte biri; ayın değeri OYN dilimlerinin ortalaması. Sinyalin karar gününde bilinmesi çağıranın sorumluluğu. Avrupa için: `PA = C.ia_panel_kur(V_AVR, ad="AVR")`, `C.ia_aylik_panel(PA)`; iki pazarın dizileri birleştirilip `ia_seri_istatistik`'e verilir.

### Örnek çağrı

```python
ol = pd.DataFrame({"sembol": [...], "t": [...], "oran": [...]})          # olay tablosu (getiri okunmadan)
s = C.ia_satirlar(ol, h=60, esik=C.IA_ESIK_L, P=P)                     # satırlar + attrs["sayim"]
pl1 = C.ia_pl1(s, yon="yukari", haric=ol, P=P)                          # gerçek sonuçtan ÖNCE
pl2 = C.ia_pl2(s, yon="yukari", haric=ol, P=P)
ist = C.ia_karar_istatistigi(s, yon="yukari")
doz = C.ia_doz(s, "oran")
ot = C.ia_olasilik(ol, P=P)
karar = C.ia_oneri_karar(ist, pl1, pl2)
C.ia_csv_yaz(s, C.IA_SCR + "/t1/olay_E1.csv")
```

Komutlar: `python -I iz_ara_cetvel.py hazirla` (önbellek), `kalibre --tekrar 400 --nler 100,300,1000`, `pl1kal`, `kesme` (EXIT 0 = fark yok), `bilgi`.

## 3. KALİBRASYON (gerçek panel; sürüm 1.1)

Kurgu: olaysız rastgele kümeler; ay ağırlığı Gamma(0,3) (aylara kümelenmiş), ayda en çok 3 gün, gün içinde L evreninden rastgele hisse (geçerli giriş barı). Her n için 400 tekrar, ay kümeli bootstrap 2.000. Gömülü etki: olayın 60 günlük getirisine +3 / +5 / +10 puan eklendi. "ADAY" ölçütü burada: aralık beklenen yönde sıfırı kesmiyor + ters hücre yok + en büyük 10 hariç işaret aynı + ortalama SIRA aynı yönde (plasebo şartı kalibrasyonun kendisidir; n >= 100 şartı uygulanmadı).

| n | yanlış ADAY yukarı | yanlış ADAY kaçınma | yanlış aralık yukarı | yanlış aralık kaçınma | +3 puan yakalama (ADAY / aralık) | +5 puan | +10 puan | boşta ters hücre (yukarı) |
|---|---|---|---|---|---|---|---|---|
| 100 | %0,25 | %3,50 | %1,25 | %5,75 | %17,5 / %29,0 | %54,0 / %63,75 | %99,75 / %99,75 | %11,25 |
| 300 | %0,75 | %4,25 | %1,25 | %4,25 | %62,25 / %66,5 | %97,75 / %97,75 | %100 / %100 | %14,25 |
| 1.000 | %1,00 | %3,25 | %2,00 | %3,25 | %99,0 / %99,0 | %100 / %100 | %100 / %100 | %18,0 |

Boşta ortalama fark (400 tekrarın ortalaması): n = 100 -0,09 puan, n = 300 +0,12, n = 1.000 +0,04.

Düzeltme öncesi (sürüm 1.0, aynı tohumlar):

| n | yanlış ADAY yukarı | yanlış ADAY kaçınma | yanlış aralık kaçınma | +3 puan ADAY | +5 puan ADAY |
|---|---|---|---|---|---|
| 100 | %0,25 | %4,00 | %6,50 | %14,5 | %47,75 |
| 300 | %0,25 | %6,25 | %6,50 | %50,5 | %89,0 |
| 1.000 | %0,50 | %5,25 | %5,75 | %89,25 | %98,75 |

Yöntem karşılaştırması (aynı 400 x 3 olaysız küme; yanlış "üst uç < 0" payı): yüzdelik bootstrap %7,5 / %5,5 / %7,25; studentize (bootstrap-t) %6,5 / %4,75 / %7,25; normal %6,75 / %4,5 / %6,75 (n = 100 / 300 / 1.000). Kümelemeyi kaldırmak (her olay kendi kümesi) %8,0 / %4,25 / %8,0. Aralık yöntemi değiştirmek kusuru gidermedi; kusur veride idi (HATA 1). Sıçrama düzeltmesinin iki yazımı (yalnız yukarı x3 / iki yön) aynı sonucu verdi (n = 1.000'de %4,5 ve %4,25); kaçınma hipotezlerinin öngördüğü gerçek /3 çöküş günlerini silmemek için "yukari" seçildi.

## 4. KESME TESTİ

- Gerçek panel (`python -I iz_ara_cetvel.py kesme`, EXIT 0): veri kesim gününde fiziksel kesildi, panel ve kovalar yalnız kalan veriden yeniden kuruldu, tam panelle karşılaştırıldı.

| kesim | gün | sembol | hücre-gün | evren / k1 / k2 / k3 farkı | DV20 / OYN / MOM farkı | 30 olayın eş adayı farkı |
|---|---|---|---|---|---|---|
| 2016-06-30 | 881 | 2.306 | 2.031.586 | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| 2020-03-16 | 1.813 | 2.729 | 4.947.677 | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| 2024-11-29 | 2.999 | 3.498 | 10.490.502 | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 |

- Sentetik (`test_kesme_gelecek_degisince_secim_degismez`): kesim gününden sonraki bütün fiyatlar rastgele çarpanla, hacimler rastgele bozuldu (bozmanın sonraki kovaları değiştirdiği ayrıca doğrulandı: test boş değil); ayrıca 8 olayda olay gününden sonra bütün barlar geçersiz yapıldı. Kesim gününe kadar evren, kovalar, DV20 / OYN / MOM ve eş adayları birebir aynı.

## 5. PL1'İN OLAYSIZ RASTGELE KÜMELERDEKİ DAVRANIŞI

Her n için 20 rastgele küme, her birinde PL1 200 tekrar (yön yukarı):

| n | "aralık sıfırı kesmiyor" payı ort. / en çok | yanlılık ort. / en büyük |.| (puan) | temiz küme | süre (sn, ort.) |
|---|---|---|---|---|
| 300 | %1,98 / %3,5 | -0,027 / 0,28 | 20 / 20 | 0,11 |
| 1.000 | %1,88 / %3,5 | -0,006 / 0,18 | 20 / 20 | 0,15 |

Hız ölçümünde 20.000 olaylık kümede PL1 payı %6,0, yanlılık +0,008 puan (temiz).

## 6. TESTLER (`python -I arastirma_cikti/iz_ara/test_iz_ara_cetvel.py`: 10 / 10 geçti)

1. Gömülü etki: 200 olayda girişten sonra fiyat +%10 kaydırıldı: ortalama fark 0,07 - 0,15 aralığında, alt uç > 0, SIRA > 0,10.
2. Etki yok: 300 rastgele olay: |fark| < 2 puan, aralık sıfırı kesiyor, |SIRA| < 0,05; PL1 yanlılığı < 1 puan; PL2 gerçek - PL2 aralığı sıfırı kesiyor.
3. KESME (yukarıda).
4. Geçersiz bar: giriş günü Volume = 0 ve High = Low olan iki olay atılıyor (`giris_gecersiz` 2); H = L bar geçerli bar sayısına girmiyor; kesiği aşan olay atılıyor (`kesik_asan`), çıkışı tam kesik günündeki olay ölçülüyor.
5. Bilinen cevaplı el hesabı: bağımsız pandas koduyla DV20, OYN, MOM, kovalar, eş kümesi, r, eş ortalaması ve SIRA (eşitlik yarım) yeniden hesaplandı, birebir aynı; sabit farklı 40 satırda ortalama 0,02, aralık [0,02; 0,02], en büyük 10 payı 0,25.
6. Özel pencere (r elle aynı; t = giriş öncesi gün; çıkış günü) ve aylık kesit (kâhin sinyalde her ay fark > 0; rastgele sinyalde aralık sıfırı kesiyor).
7. Olasılık tablosu ve doz (Spearman).
8. Sıçrama: x10 günlü pencere olaydan ve eş havuzundan çıkıyor; /5 düşüş atılmıyor; `sicrama="yok"` ile olay ölçülüyor ve bayrağı taşıyor.
9. Çakışma kapısı: bellekte başka dosyanın `ia_kova` adı varken yükleme duruyor; aynı dosyanın yeniden yüklenmesi serbest.
10. Olay satırları IA_SCR dışına yazılamıyor.

## 7. SINIRLAR

- Evren yalnız BUGÜN YAŞAYAN 3.749 ABD hissesi (hayatta kalma yanlılığı): batan şirket yok; kaçınma hipotezlerinde etki küçülür, olasılık tablosunda "yarıya indi" payı olduğundan düşük.
- Sıçrama düzeltmesi (bir günde x3'ten fazla artış) veri hatasını gerçek sıçramadan ayırmaz: panelde 1.538 böyle gün var (481 sembol), bunların 59'u evren içindeki bir hissede; 60 günlük pencerede olayların yaklaşık %0,04'ü atılıyor (20.000 olayda 7). Gerçek x3 günü (ör. ilaç sonucu, devralma) de atılır; olay ve eşte simetrik. Atılan sayı `attrs["sayim"]["sicrama_atilan"]` ve olasılık tablosunda `sicrama_atilan` olarak raporlanmalı. Bir günde /3'ten fazla düşüş (1.267 gün) ölçüde kalır; bunların bir kısmı düzeltilmemiş ileri bölünme olabilir. `sicrama` sütunu (iki yön) bilgi olarak her satırda.
- Boşta "ters hücre" payı yüksek (%11 - %18): 3 hücrenin her biri ayrı sınanıyor ve rastgele kümelerde bir hücrede az ay olabiliyor. Bu kural yukarı hipotezlerde ADAY'ı engelleyen yönde (tutucu); gerçek ölçümde ters hücre çıkarsa hücrenin ay sayısı da yazılmalı.
- n = 100'de güç düşük (+5 puanı %54) ve kaçınma yönünde ham aralık payı %5,75 (ADAY ölçütüyle %3,5); n < 100 iş tanımı gereği ÖLÇÜLEMEDİ.
- 60 günlük fark dağılımı çok sağa çarpık (olaysız 560.000 olayda ortanca -1,0 puan, ortalama ~0; en büyük %0,1 ölçüyü taşıyor). Bu yüzden medyan, SIRA ve en büyük 10 hariç işaret mutlaka yanında okunmalı. `ilk10_pay` toplam fark sıfıra yakınken anlamsız büyür (ör. -42); o durumda `ilk10_haric_ort` okunur.
- Kalibrasyonun "ADAY" ölçütü PL1 / PL2 ve n >= 100 şartını içermez; olay kümeleri rastgele hissedir (bir şirket TÜRÜ seçmez); PL2 kalibre edilmedi (yalnız testte ve hız ölçümünde sıfır civarı: gerçek - PL2 20.000 olayda -0,27 puan [-0,64; +0,08]).
- DV20 penceresi t-19 .. t (karar günü dahil; giriş t+1 olduğu için geleceğe bakma yok), pencerede en az 15 dolu gün. OYN = AC'nin günlük log getirisi standart sapması (60 gün, en az 40 gözlem); MOM = AC[t] / AC[t-60] - 1. "Önceki 20 gün" ifadesi t'yi içerecek biçimde okundu.
- Çıkış günü barı geçersizse (hacim 0) o günün AC'si (ileri doldurulmuş son fiyat) kullanılır; yalnız giriş barı geçerlilik şartı taşır (iş tanımındaki kural).
- Kovalarda eşit değerler sütun sırasıyla (alfabetik) bölünür.
- Avrupa paneli için `Adj Close` yok: AC = Close (temettü düzeltmesi yok); P4'te yazılmalı.
- Kalibrasyonun kümelenme biçimi (Gamma 0,3; ayda 3 gün) bir varsayımdır; gerçek olaylar daha az kümeliyse yanlış alarm daha düşük olur.

## 8. KONTROL LİSTESİ (T0a cetveli için)

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler aynı t, aynı OYN x MOM x LİK, aynı giriş / çıkış günü; PL1 / PL2 işlevleri; kalibrasyon tablosu |
| K2 | geleceğe bakma | EVET | kova / evren yalnız t'ye kadar; gerçek panelde kesme testi 17,5 M karar fark 0; sentetik kesme testi |
| K3 | geçerli bar | EVET | gec = Volume > 0 ve High > Low; giriş barı geçersiz olay atılıyor (test 4) |
| K4 | tekilleştirme | UYGULANMAZ | olay tekilleştirmesi hipotez ajanınındır; cetvel n'yi olay satırı olarak sayar, medyan verir |
| K5 | giriş fiyatı | EVET | giriş = t+1 açılışı AO = Open x AC / Close (test 5, 6) |
| K6 | veri birimi | EVET | tek kip: düzeltilmiş AC / AO; x3 sıçrama kusuru bulundu ve düzeltildi (HATA 1) |
| K7 | hayatta kalma | EVET | yalnız yaşayan hisseler; SINIRLAR'da yazılı |
| K8 | örneklem ve dönem | EVET | üç hücre ayrı yazılıyor; n < 100 ÖLÇÜLEMEDİ; ters hücre kuralı |
| K9 | ön kayıt | EVET | iş tanımı c68af18 ölçümden önce; cetvel hipotez ölçmedi |
| K10 | ayrıştırma | UYGULANMAZ | cetvel ham metin ayrıştırmıyor; fiyat dosyası yapı denetimi var |
| K11 | yeniden üretim | EVET | el hesabı testi bağımsız pandas koduyla birebir; kalibrasyon json'u |
| K12 | ifade | EVET | rapor sayı ile yorumu ayırıyor; karar ana modelin |
| K13 | süreç | EVET | çakışma kapısı (test 9); defter dosyalarına dokunulmadı; commit yok; sızıntı taraması temiz |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |

## 9. HATA

1. VERİ KUSURU (kalibrasyonla bulundu; düzeltildi): fiyat dosyasında düzeltilmemiş ters bölünme / kayıt hatası benzeri günler var (ör. NFE 2026-01-02 x48,7; CHRD 2020-11-20 x258; COSM 2022-12-16 x69,7). Olaysız 560.000 rastgele olayın yalnız %0,09'u penceresinde bir günde x3 ya da /3 hareket taşıyor ama ortalama farkları +463 puan; bu olaylar boşta ortalamayı yaklaşık +0,4 puan yukarı çekiyor ve eş ortalamalarını şişiriyordu. Sonuç: böyle günü taşımayan tipik kümede fark ortancası -0,25 puan, kaçınma yönünde yanlış ADAY %5,25 - %6,25 (> %5), yukarı yönde güç düşük. Düzeltme (sürüm 1.1): 60 günlük (ya da verilen) pencerede AC'nin bir günde x3'ten fazla arttığı olay ve eş ölçülmez (`IA_SICRAMA_MOD = "yukari"`; `sicrama="yok"` ile kapatılabilir). Sonra kaçınma yanlış ADAY %3,25 - %4,25, +3 puan yakalama n = 300'de %50,5 -> %62,25.
2. Kendi hatam (yayından önce düzeltildi): PL2'de uygun gün maskesi ilk yazımda karışık bir sıralama ifadesiyle kuruluyordu; açık bir gün x sembol maskesiyle (havuz maskesi) değiştirildi.
3. Kendi hatam (düzeltildi): kova / ileri ekstrem önbellek anahtarı ilk yazımda `id(P)` idi; bellekte yeni panel aynı kimliği alırsa eski kova kullanılabilirdi. Panele tekil kimlik (`_kimlik`) verildi.
4. Kendi hatam (düzeltildi): PL2'de bütün tekrarlarda PL2'si olmayan olay için "boş dilim ortalaması" uyarısı; açık sayımla yazıldı (sonuç değişmedi).
5. Not (hata değil, iş tanımı boşluğu): iş tanımı KARAR maddesi "aralık anlamlı ama başka bir ADAY şartı eksik" durumunu adlandırmıyor; `ia_oneri_karar` bunu "BELİRSİZ" + eksik şartlar diye döndürür, karar ana modelindir.
6. Not: `ia_pl1` / `ia_pl2` varsayılan `haric` değeri ölçülmüş satırlardır; ölçüm ajanı hipotezin bütün olaylarını `haric=olaylar` ile vermelidir (atılan olaylar da eş havuzundan çıksın).
