# İZ ARAMA EK 16 — AYRILMA: ANA ŞİRKETTEN AYRILAN YENİ ŞİRKETLER (Devir 7 / Y2) — ÖN KAYIT

Tarih: 8 Aralık 2026. Yazan: ana model. Ölçümden ÖNCE commit edilir; sonra DEĞİŞTİRİLMEZ (ek gerekirse yeni EK dosyası).
Üst iş tanımı: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md (K1-K14, yasaklar, ağ kuralları aynen).
Yazıldığı an: Devir 6 (EK14), batan şirket kolu (EK13 F2) ve Y1 (EK15) sonuçları HENÜZ OKUNMADI.

## 0. Neden bu kol (bir cümle)
"İnsanların bakmadığı yön": ana şirketten ayrılan yeni şirketin payları, onu istemeyen ana şirket ortaklarınca (endeks fonları, büyüklük sınırı olan fonlar) ilk haftalarda fiyata bakılmadan satılır; soru, bu zorunlu satış bittikten sonra alınan ayrılma hissesinin bir yılda benzerlerini geçip geçmediğidir. Defterde bu aile ölçülmedi.

## 1. Veri (yeni indirme YOK)
- Ayrılma kaydı: IA_SCR/veri/sec_ham/ ham SEC dosyaları (CIK*.json.gz ve ek sayfaları); form '10-12B' ve '10-12B/A' (borsaya kote edilecek payın kaydı; ayrılmaların standart formu).
- Fiyat: ABD paneli (fiyat_2013.pkl; 3.749 yaşayan hisse; düzeltilmiş fiyat; yalnız ORAN). Sembol - CIK eşlemesi sec_bildirim.parquet / sec_meta.json'dan.
- Yeni kote karşılaştırması için: aynı ham dosyalarda form 'S-1' ya da '424B4' bulunan ve 10-12B'si OLMAYAN yeni hisseler (halka arz).

## 2. Tanımlar (sabit)
- AYRILMA HİSSESİ: ilk '10-12B' dosyası 2012-06-01 ve sonrası olan VE paneldeki ilk geçerli işlem günü F (hacim > 0, en yüksek > en düşük), ilk 10-12B dosya tarihinden sonraki 0 .. 400 takvim günü içinde olan hisse. F'den önce panelde barı olan hisse (eski hisse; form başka nedenle verilmiş) ayrılma SAYILMAZ; sayısı yazılır.
- GİRİŞ: F'den sonraki 20. işlem gününün açılışı (ilk 20 gün zorunlu satış dönemi; bakılmaz). Giriş günü DV20 (ilk 20 günün ortalama işlem değeri) >= 200 bin $ olmalı.
- UFUK: r250 = 250. işlem günü kapanışı / giriş - 1 (birincil). GEREKÇE (yöntem seçimi, ölçümden önce): hipotez zorunlu satışın aylar içinde çözülmesidir; 60 gün bu süreci kapsamaz. r60 bilgi satırıdır. Fon krizi kesiği: 250 günlük pencere 2026-08-31'i aşan olay ölçülmez.
- EŞ (K1): aynı giriş günü, DV20 >= 200 bin $, panelde en az 250 günlük geçmişi olan hisseler içinde, aynı OYN20 beşte biri (son 20 günün günlük getiri oynaklığı; ayrılma hissesinde ilk 20 gün) ve aynı DV20 üçte biri; en az 10 eş yoksa olay ölçülmez (sayısı yazılır). FARK = r250 - eş ortalaması; SIRA = eşler içindeki yüzdelik sıra - 0,50.
- Hücreler: giriş 2013-17, 2018-21, 2022-25.

## 3. Birincil sınamalar (2; çoklu sınama sayısına 2 eklenir)
- H1: SIRA birleşik > 0 (az sayıda büyük kazanana duyarsız ölçü).
- H2: 250 günde ikiye katlama payı (en yüksek kapanış >= 2 x giriş) eşlerinkinden büyük (olasılık tablosu; pay farkı, ay kümeli %95 alt uç > 0).

## 4. Şartlar
(a) SIRA birleşik (olay ağırlıklı), giriş ayı kümeli bootstrap %95 alt uç > 0.
(b) n >= 30 olan hiçbir hücrede anlamlı ters yok.
(c) PL1 (okumadan ÖNCE): her olay yerine aynı gün aynı eş havuzundan rastgele hisse; 200 tekrar; 'alt uç > 0' payı <= %10 VE SIRA ortalama yanlılığı |.| <= 0,01.
(d) YENİ KOTE KONTROLÜ: 10-12B'siz yeni hisseler (halka arz; aynı giriş kuralı F + 20; aynı eş kuralı) için SIRA; şart: ayrılma SIRA - yeni kote SIRA, %95 alt uç > 0 (etki 'yeni hisse' olmaktan değil ayrılmadan mı).
(e) FARK ortalaması > 0 VE r250 ortancası (olay) > eş ortancası VE ilk 10 olay hariç SIRA alt uç > 0.
(f) KULLANILABİLİRLİK: r250 ortancası > 0; 250 günde yarıya inme payı (en düşük kapanış <= 0,5 x giriş) eşlerinkinden büyük DEĞİL (pay farkı üst ucu > 0 olabilir, ortalaması <= 0); 5 yuvalı portföy (250 gün tut) rastgele eş portföylerinin %90'ından büyük (aralıkla).

## 5. Etiket tablosu (önceden)
- GÜÇ: ölçülebilir olay n < 60 ise ya da kalibrasyonda (6. bölüm) +0,05 sıra üstünlüğünü yakalama < %60 ise -> ÖLÇÜLEMEDİ (güç yetersiz); sayılar bilgi olarak yazılır, hüküm yok.
- (c) HAYIR -> ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- (a) HAYIR: SIRA %95 üst ucu < +0,05 -> TUTMADI (İZ DEĞİL); değilse ÖLÇÜLEMEDİ.
- (a) EVET, (b) HAYIR -> TUTMADI.
- (a) - (c) EVET, (d) HAYIR -> ETKİ AYRILMAYA ÖZGÜ DEĞİL (İZ DEĞİL; yeni hisse etkisi).
- (a) - (d) EVET, (e) HAYIR -> ETKİ VAR, KIRILGAN (EMARE).
- (a) - (e) EVET, (f) HAYIR -> ETKİ VAR, KULLANILABİLİR DEĞİL (EMARE).
- (a) - (f) EVET -> ABD-ADAY (Avrupa verisi yok; iz değil; ileri test + bağımsız denetim + batan şirket kolu + kasa kuralı gerekir).
- H2 ayrı satırda yazılır (TUTTU / TUTMADI / ÖLÇÜLEMEDİ); etiketi tek başına değiştirmez.

## 6. Kalibrasyon (ölçümden önce)
Eş havuzundan çekilen sahte olaylara r250'de sıra üstünlüğü +0,03, +0,05, +0,10'a karşılık gelen düzgün getiri eklenir (n = gerçek olay sayısı); (a) şartının yakalama ve yanlış alarm oranı (100 tekrar).

## 7. Bilgi kolları (karar değil)
- Giriş F + 1 ve F + 60 ile aynı ölçüm (zorunlu satış dönemini beklemek fark ediyor mu).
- İlk 20 günün getirisi (F açılış -> F + 20 kapanış): olay / eş (zorunlu satış izi var mı).
- İlk 20 günde düşmüş (getiri < -%10) / düşmemiş alt kümeleri.
- Mutlak tablo: r60, r250 ortalama, ortanca; 250 günde +%100 / -%50 gören payı (olay / eş / yeni kote).
- HAYATTA KALMA (K7): panel yalnız yaşayan hisseleri taşır; ham SEC dosyalarında 10-12B'si olup panelde OLMAYAN CIK sayısı sayılabiliyorsa yazılır (sayılamıyorsa 'SAYILAMADI'); devralınan çocuklar (genelde primle) ve batanlar eksik: yön belirsiz, sınır olarak yazılır. /tmp/veri2/k34_yahoo.pkl (nakdi biten şirketler) içinde 10-12B'li hisse varsa r250'leri bilgi satırı olarak eklenir.
- Yıl yıl SIRA işareti.

## 8. İleri bakış (ölçülmez; liste)
Girişi 2025-09-01 sonrası olan ayrılma hisseleri (250 günlük pencere dolmamış) LİSTE olarak dondurulur (IA_SCR/ayrilma/ileri_liste.csv; getiri hesaplanmaz); okuma penceresi dolunca.

## 9. Denetim kapıları
- Kontrol listesi kapısı: arastirma_cikti/iz_ara/IZ_ARA_AYRILMA_KONTROL.md + IZ_KARNE.ik_kontrol_kapisi.
- Bilinen cevap: en az 5 ayrılma hissesinde F ve ilk 10-12B tarihi elle (ham dosyadan) okunup koddakiyle karşılaştırılır; hisse adları raporda yazılır (iyi bilinen ayrılmalar listede mi: sağlama).
- Kesme testi: eş kovaları ve OYN20 / DV20 giriş gününden sonraki veriyi kullanmıyor (rastgele 50 olay; fark 0).
- Sentetik: gömülü pozitif yakalanır; sızıntılı kopya kesme testinde fark verir.

## 10. Çıktılar
Kod arastirma_cikti/iz_ara/iz_ara_ayrilma.py (test / olay / plasebo / kos); IZ_ARA_AYRILMA_KONTROL.md; IZ_ARA_AYRILMA_RAPOR.md (KONTROL LİSTESİ, HATA, SAPMA); iz_ara_ayrilma_sonuc.json; satırlar yalnız IA_SCR/ayrilma/.

## 11. Sıra
kontrol kapısı -> olay tablosu (yalnız sayılar) -> güç / kalibrasyon -> test -> PL1 -> ölçüm -> yeni kote kontrolü -> bilgi kolları -> rapor / json.
