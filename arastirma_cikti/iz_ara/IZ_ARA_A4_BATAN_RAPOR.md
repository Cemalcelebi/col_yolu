# İz arama Devir 5, KOL F2: batan şirket kolu (A4_U1) — RAPOR

Tarih: 8 Aralık 2026. Ön kayıt: IZ_ARA_EK13_A4_DENETIM_BATAN_ILERI2_ON_KAYIT_2026-12-08.md, 'KOL F2' (değiştirilmedi). Uygulama ayrıntıları ve kontrol listesi: IZ_ARA_A4_BATAN_KONTROL.md (Y1 - Y17, K1 - K14). Kod: iz_ara_a4_batan.py. Sonuç: iz_ara_a4_batan_sonuc.json. Satır dosyaları yalnız IA_SCR/batan/ (satir_batan_A4_U1.csv, satir_birlesik_A4_U1.csv, olay_kimlik.csv).

## 0. KAPSAMA SINIRI (önce bunu okuyun)

- Birincil kapsama **%11,2** (338 / 3.031): fiyatı ve 8-K'sı bulunan, serisi 2026-05-29'dan önce biten batan şirket / (yaşayan panelde olmayan SEC şirketi 3.337 − işlem görmediği bilinen 306). Ön kayıtlı eşik %50: **ÖLÇÜLEMEDİ (kapsama)**.
- İkincil kapsamalar (bilgi): uygun batan kümenin (Tiingo'da eşleşen, kodu yaşayan panelle çakışmayan, 2026-05-29'dan önce biten 516 şirket) %65,5'i; eski kodu bilinen 997 şirketin %33,9'u.
- 2013 - 2020 arasında batan şirket HİÇ YOK: eldeki kaynak (k34_bildirim) 2021 sonrası XBRL bildirimidir. Batan kümenin şirketleri 2021 - 2026'da batmış; olaylarının bir kısmı 2013 - 2022 hücrelerine düşer, ama o yıllarda batan şirketler eksiktir. Dış büyüklük fikri: Tiingo listesinde 2013 - Mayıs 2026 arasında biten büyük borsa hisse kodu yaklaşık 7.510 (kod değişikliği dahil).
- SEÇİM YANLILIĞI: kapağına bakılan 1.303 şirket K34 'nakit tükenmesi' olay kümesidir; batan küme rastgele değil, büyük kısmı devralmayla kottan çıkan şirket (aşağıda).
- Tiingo: ön kayıtlı seçim 399 sembol (tohum 20261208, IVAC sınaması dahil). Tiingo'nun ücretsiz katmanında AYLIK 500 sembol sınırı bu ay önceden kısmen harcanmıştı; 352. sembolde (SIX, 16:38 UTC) sınır doldu. İstenen 352: fiyatı inen 350, boş yanıt 1 (CORE), sınırda kalan 1 (SIX); hiç istenmeyen 47; inemeyen toplam 49. Ücretli katman açılmadı, başka kaynak denenmedi (SAPMA 1).

## 1. Batan küme envanteri (getiri okunmadan)

| Adım | Sayı |
|---|---|
| k34_bildirim SEC şirketi (CIK) | 8.474 |
| yaşayan panelde kodu olan | 3.680 (kodsuz 3.337; kodsuzların panelde olanı 0) |
| kapağına bakılan kodsuz (K34 olay kümesi) | 1.303 (kodu olan 997, olmayan 306) |
| Tiingo geçerli eşleşme | 825 |
| Tiingo bitişi 2026-05-29'dan önce | 521 |
| yaşayan panel sembolüyle çakışan (dışarıda) | 5 (toplam çakışma 16) |
| UYGUN BATAN (Y2) | 516 (bitiş yılı 2021: 14, 2022: 96, 2023: 180, 2024: 92, 2025: 93, 2026: 41; 'Q' kodlu 43) |
| Tohumlu seçim | 399 |
| Fiyatı inen | 350 (kullanılabilir 347; CIR ve MPU fiyat serisi 2026-05-29 sonrası bittiği için küme dışı) |
| Kapsanan (OHLCV + 8-K) | 338 şirket |

SEC submissions: 3.337 şirketin hepsi indirildi (3.930 istek, hata 0; yalnız data.sec.gov/submissions, genel istemci adı, e-posta yok). 8-K'sı olan 3.273 şirket; hepsinde kabul saati var.

## 2. Batan şirketlerde A4 olayları (tanım AYNEN: 8-K 2.02, TG >= +%10, DÜŞMÜŞ, U1)

- Ham A4 272, tekil (60 gün) 261, evren dışı 39, dönemde + evrende + geçerli giriş 222; r60 hesaplanamayan 1 (sıçrama kuralı): **221 olay, 124 şirket**. Yaşayan A4_U1 olaylarına oranı **%7,4** (221 / 2.998).
- Hücreler: 2013-17: 26, 2018-22: 137, 2023-26: 58.
- r60 (i) (seri 60 günden önce biterse son fiyat): ortalama **-%0,9**, ortanca **-%3,4**; artı olan %47,5; -%50'nin altında **%9,5** (21 olay); +%50'nin üstünde %8,6; %10 / %25 / %75 / %90 dilimleri -%48 / -%25 / +%16 / +%47. Karşılaştırma (yaşayan A4_U1): ortalama +%7,1, ortanca +%1,7, -%50 altı %3,8.
- Serisi 60 gün içinde biten olay: **3 / 221 (%1,4)**; üçü de devralma işaretli (CSPR, LSEA, NAPA; r60 (i) +%2,0 / +%0,5 / +%1,4).
- r60 (ii) (seri 60 günden önce biterse -%100; alt sınır): ortalama -%2,3, ortanca -%4,0. (ii-b) (devralma -> (i)): (i) ile aynı.
- Devralma / iflas işareti (Y14; bilgi): olayların 198'i devralma işaretli şirketten (şirket düzeyinde 347'nin 252'si: 8-K 2.01 / 5.01 ile 201, yapışık fiyatla 121), 39'u iflas işaretli şirketten (şirket 40).
- Batan olayların kendi eşli farkı (yaşayan EŞ D2'ye göre): FARK_D2 (i) **-2,8 puan [-8,1; +1,9]**, ortanca -4,5; (ii) -4,2 [-10,1; +0,9]. 2023-26 hücresi anlamlı TERS (üst uç < 0). Eşler içindeki ortalama sıra -0,005.

## 3. Birleşik ölçüm (yaşayan 2.998 + batan 221 = 3.219 olay; eş = yaşayan EŞ D2)

| | n | FARK_D2 ort. | %95 (ay kümeli) | ortanca | ters hücre |
|---|---|---|---|---|---|
| Yaşayan yalnız (yeniden üretildi) | 2.998 | **+3,28** | [+1,65; +5,02] | -1,75 | yok |
| BİRLEŞİK (i) | 3.219 | **+2,86** | **[+1,32; +4,42]** | -2,03 | yok |
| BİRLEŞİK (ii) alt sınır | 3.219 | **+2,76** | **[+1,20; +4,36]** | -2,04 | yok |
| BİRLEŞİK (ii-b) | 3.219 | +2,86 | [+1,32; +4,42] | -2,03 | yok |

- Birleşik (i) hücreleri: 2013-17 +1,87 [-0,22; +3,94] (n 393); 2018-22 +1,00 [-1,24; +2,85] (n 1.375); 2023-26 +4,89 [+2,25; +7,86] (n 1.451). En büyük 10 olayın payı %40; onlar hariç ortalama +1,71 (artı).
- Ağırlıklı (bilgi; batan olay ağırlığı 516 / 399 = 1,29): (i) +2,75 [+1,23; +4,31]; (ii) +2,63 [+1,07; +4,23].
- EŞ D2+ (batan hisse-günleri eş havuzuna eklendi; 103.565 batan hisse-günü): birleşik (i) +3,11 [+1,61; +4,65]; (ii) +3,23 [+1,71; +4,78]; aynı havuzla yaşayan yalnız +3,52 / +3,74.
- Yaşayan EŞ D2 yeniden üretimi: 2.998 / 2.998 olayda fark < 1e-9 (en büyük 2,2e-16).

## 4. Ön kayıtlı okuma

- Kural (i): birleşik FARK_D2 (i) +2,86, alt uç +1,32 > 0 -> 'yaşayan evren yanlılığı sonucu değiştirmiyor (kapsanan kümede)'.
- AMA birincil kapsama %11,2 < %50 -> ön kayıtlı hüküm: **ÖLÇÜLEMEDİ (kapsama)**.
- (ii) yalnız alt sınır bilgisidir: +2,76 [+1,20; +4,36]; seri 60 gün içinde biten yalnız 3 olay olduğu için (i) ile (ii) arasındaki fark küçük.
- Düz okuma: elde bulunan batan şirketler eklenince fark +3,28'den +2,86'ya iner, sıfırın üstünde kalır; bulunabilen batanların kendi A4 olayları eşlerinden kötüdür (özellikle 2023-26). 2013 - 2020'de batanlar ve uygun kümenin %35'i ölçülmedi; bu yüzden yanlılığın tam büyüklüğü bilinmiyor. İZ DEĞİLDİR, ÖNERİ DEĞİLDİR.

## 5. Testler ve denetim

- Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): geçti.
- Sentetik test (Y15): seri 30. günde biter -> (i) son fiyat, (ii) -%100; seri sürer / tam 60 gün / giriş yok / sıçrama: hepsi beklenen gibi. Geçti.
- Kesme testi (Y16): 100 batan olay, veri T'de fiziksel kesildiğinde TG / DÜŞMÜŞ / evren / OYN aynı: fark 0.
- K10: rastgele 3 batan A4 olayı (SMLR, RDFN, FNHCQ) ham submissions JSON'uyla eşit (form, kabul saati, madde).
- K11: 5 olayın r60 (i) / (ii)'si ham Tiingo csv'den bağımsız yeniden: 5 / 5 eşit; hücre ortalamaları 2 / 2 kodda, üçüncü hücre (2013-17) satır dosyasından elle: +1,867 = +1,867 (bkz. HATA 4).
- Takvim: Tiingo'da yaşayan takvime düşmeyen 12.771 gün var; hepsi 2013-01-02 öncesi (indirme 2012'den başlıyor); takvim içinde sapma yok.

## KONTROL LİSTESİ

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | yaşayan EŞ D2 (aynı gün, düşmüş, aynı oynaklık dilimi, olaysız); EŞ D2+ bilgi kolu; yaşayan eş 2.998 / 2.998 yeniden üretildi |
| K2 geleceğe bakma | EVET | TG / DÜŞMÜŞ / evren / OYN yalnız T ve öncesi; karar günü kabul saatinden; kesme testi 100 olay fark 0; seri sonu yalnız kümeyi seçer |
| K3 geçerli bar | EVET | Volume > 0 ve High > Low; geçersiz giriş atılır (0) |
| K4 tekilleştirme | EVET | 60 gün, evren süzgecinden önce (272 -> 261); medyan yanında |
| K5 giriş fiyatı | EVET | T+1 açılışı; NY 16:00 kabul kuralı |
| K6 veri birimi | EVET | Tiingo ham + adjClose, yaşayan panel kipiyle; x3 sıçrama kuralı (1 olay atıldı); 5 olay ham csv'den |
| K7 hayatta kalma | EVET | kolun konusu; kapsama %11,2 ve 2013-2020 batanların yokluğu raporun başında |
| K8 örneklem / dönem | EVET | batan n 221 (>= 30); üç hücre; ters hücre kuralı |
| K9 ön kayıt | EVET | EK13 F2 ve kontrol dosyası fiyat inmeden commit'li; kos bir kez (işaret dosyası) |
| K10 ayrıştırma | EVET | 3 olay ham JSON'la eşit |
| K11 yeniden üretim | EVET | 5 / 5 r60; 3 / 3 hücre (biri elle) |
| K12 ifade | EVET | yalnız ön kayıtlı okuma cümleleri; (ii) alt sınır; öneri değil |
| K13 süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/batan/; defter dosyalarına dokunulmadı (git status'taki IZ_DEFTERI.md / IZ_KARNE.py değişiklikleri bu kolun değil); commit / push yok; ağ yalnız data.sec.gov/submissions ve Tiingo (352 sembol isteği <= 400); anahtar / e-posta dosyalarda yok (tarandı) |
| K14 boyut | UYGULANMAZ | araştırma ölçümü |

## SAPMA

1. Tiingo aylık 500 sembol sınırı nedeniyle ön kayıtlı 399 sembolün 49'u indirilemedi (352 istendi, 350'sinin fiyatı indi). Okuma kuralı değişmedi; ağırlıklı bilgi satırı ön kayıtlı 516 / 399 ağırlığıyla yazıldı (fiyatı inen 347'ye göre ağırlık 1,49 olurdu; bilgi).
2. iz_ara_a4_batan.py commit'ten sonra iki yerde değişti (commit'lenmedi): (a) ab_k11 ham csv'den r60 yeniden hesabı (kos'tan önce); (b) Tiingo'da kesin yanıt almış sembol (ör. CORE boş yanıt) yeniden istenmez (sayaç harcamasın diye). Ölçü tanımına dokunmaz.
3. Kuru koşu: kos tek seferlik olduğu için, Tiingo sürerken kısmi veriyle AYRI bir klasörde (işaret dosyası ve sonuç yolu ayrı) kos kodu hatasız mı diye koşuldu; yalnız çıkış kodu ve yeniden üretim satırları görüldü, sonuç dosyası okunmadan silindi. Gerçek kos tam veriyle bir kez koştu.

## HATA

1. Tiingo aylık sembol sınırı (500) iş tanımında ve planda hesaba katılmadı; bu ay daha önce başka işlerde harcanan semboller yüzünden 49 sembol inemedi (kapsama kaybı; SAPMA 1).
2. Önceki oturumda Tiingo süreci 08:42 UTC sonrası kesildi (oturum kesintisi); fark edilince 10:57'de yeniden başlatıldı. Yeniden başlatmada boş yanıt veren sembolün tekrar isteneceği görüldü ve kod düzeltildi (SAPMA 2b).
3. ab_k11 ilk yazımında r60'ı ham veriden yeniden hesaplamıyordu (kullanılmayan değişken); kos'tan önce düzeltildi.
4. ab_k11 hücre denetimi IA_HUCRELER[1:] ile yalnız 2 / 3 hücreyi denetliyor; 2013-17 hücresi satır dosyasından elle yeniden üretildi (eşit). Kod düzeltilmedi (kos tek seferlik).
5. 'Kapakta kodu olmayan = işlem görmemiş' (306 şirket, birincil paydadan düşülür) bir varsayımdır (K34 kuralı); yanlışsa birincil kapsama daha da düşer (%10,1).
6. Uygun küme 521 değil 516: 5 Tiingo kodu yaşayan panel sembolüyle çakıştığı için dışarıda (kod yeniden kullanımı); toplam 16 çakışma.
7. Devralma 'yapışık fiyat' işareti geniş olabilir (121 şirket); yalnız (ii-b) bilgi kolunu etkiler, o da 3 olayda (i)'ye eşit.
8. Süreç: ön plan 'sleep' ortamda engelli; bekleme arka plan döngüleriyle yapıldı (veri etkisi yok).
