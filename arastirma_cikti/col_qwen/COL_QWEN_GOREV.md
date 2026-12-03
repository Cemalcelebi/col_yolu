# ÇÖL DESENİ, QWEN 1. TUR: iş tanımı ve protokol (3 Aralık 2026)

## Cemal'in sözü (aynen)
- "Bence ders niteliğindeki benim çöl dediklerimi verelim Qwen'e; dip savunması, küçük mum segmenti bulma; grafikte görsel olarak benim dediğim bölgeye ait ama benim metrik olarak yazmadığım kuralları bulsun, o bölgelerin parmak izini çıkararak."
- "Hayır be, en erken TEHOL, BINBN gibi çöller vardı ya." / "Onların da segmenti hesaplama, küçük mumların oluşturduğu öbek, dip savunması hepsi bir arada çok oluyordu ya."
- "Kısacası her eski çalışmayı derle; … iz değil de o bölgedeki mumların oluşturduğu deseni koda entegre edilmesi için deseni bulsun." / "O iz değil, desen bulma kuralı bulacak; iz mi değil mi testlerini sen yapacaksın."

## İş bölümü
- Qwen: DESEN BULMA KURALI (en çok 6 zorunlu kapılı dedektör + bölge bulucu sözde kodu + yazılmamış en çok 5 kural). Getiri yok.
- Ana model: tanım sağlaması, tespit geçerliliği sınavları, sonra iz testi.

## Paket (COL_QWEN_R1.xlsx; repoda YOK, ham fiyat içerir)
- sha256 e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2; 1,80 MB; 444 pencere, 104.165 bar. Üreteç: `python arastirma_cikti/col_qwen/col_qwen_paket.py paket <klasör>` (belirlenimci; COL_QWEN_GOZ.json ve COL_QWEN_PRIOR_WORK.json'u okur).
- LIB_YES 37: Cemal'in kendi çizdiği çöller (kitaplık 12 + 18 Eylül göz seti 25); LIB_NO 7: aynı setten 'çöl değil' dediği kutular. Pencere = 250 bar bağlam + kutu; kutudan sonrası yok.
- BACKGROUND 400 etiketsiz pencere (TR aynı dönem 200; 2016-22 ABD 140 + TR 60).
- OKU: görev, Cemal'in sözle tarifi (KNOWN 1-8), bugünkü kodun ölçüleri (WRITTEN METRICS W1-W11; COL_v1.py), teslim listesi A-G. PRIOR_WORK: 59 satırlık eski çalışma derlemesi (kaynakla doğrulandı: COL_QWEN_PRIOR_WORK_DENETIM.md).
- reader2_view: ana modelin kaba ayrımı (Cemal'in etiketi değil; eleme yok): 37 çölün 23'ü dipte şerit (B), 4'ü dipten dönüşü içeriyor (R), 7'si yükseliş sonrası raf / tepe (S), 3'ü belirsiz (X).
- Alınamayan kitaplık çölleri: verisi yok VENUS, BURLS, ECOGR, SURGT; V_BIST kusuru (toplu silme günü pencerede) NUGYO, KTLEV, KRVGD, DOGUB; PEKER (18 Eylül seti) verisiz. 18 Eylül setinin sekizinci 'değil' kutusu (GARFA) kriz kesiğini aştığı için alınmadı.
- Kimlik: pakette hisse kodu, tarih, kişi / proje adı yok (test + ana model taraması).

## Sınav kümesi (pakette YOK; COL_QWEN_BOLME.json; barlar repo dışı /root/.kasa/ham/col_qwen/sinav_bars.pkl)
- GT 164 sayfa (Cemal: YES 66, NO 44, EARLY 35, PARTIAL 19; ABD 106, BIST 58) + DS 79 sayfa (dip savunması VAR 30 / YOK 49). Pakete giren bölgelerin GT kopyaları (8 sayfa) çıkarıldı.
- Güç (COL_QWEN_GUC.json): YES'e karşı NO'da gerçek AUC 0,70'i yakalama %96, 0,65'i %76; yalnız BIST %56 (tek başına karar vermez).

## Kurallar gelince (sıra değişmez; CLAUDE.md 'Tespit geçerliliği')
1. Qwen'in yanıtı AYNEN ön kayda (COL_QWEN_ON_KAYIT.md): kapılar, eşikler, bölge bulucu. Eşik değişmez. Karar ölçüleri ve eşikleri (uyum kappa >= 0,60 hedefi; YES / NO geçme payları; AUC) ölçümden önce yazılır ve commit edilir.
2. Tanım sağlaması: aynı kod LIBRARY'de Qwen'in bildirdiği sayıları (kaç LIB_YES geçiyor, kaç LIB_NO reddediliyor, BACKGROUND'da ateşleme payı) birebir üretmeli; tutmazsa Qwen'e sorulur, sınav açılmaz.
3. SINAV-1 (etiket): GT 164 sayfada dedektör sayfanın önerilen bölgesinde koşar; DS 79 sayfa bilgi satırı.
4. SINAV-2 (sentetik): gömülü kalıp pozitifleri + negatifler (aynı gidiş farklı mum; aynı mum farklı gidiş; rastgele seri). Rastgele seride gerçek verideki kadar sık ateşleyen dedektör 'ayırt etmiyor'.
5. Göz: ana model en az 6 bulunan bölgeyi kalıbın yanına koyar (mühürlü ön etiket; eleme yapmaz).
6. GÖRSEL ONAY: Cemal'e 20-24 yeni kör sayfa (sonrası yok, ad yok); en az %80 ✓ olmadan tespit geçerli sayılmaz.
7. Ancak ondan sonra İZ TESTİ (ana model): ön kayıtlı sonrası ölçümü (M2r cetveli, eş kontrol aynı evrenden, plasebo önce; karar hücreleri ABD + Avrupa).

## Açık notlar
- goz_esle/etiket_obek_ARZUM.csv (Cemal'in çizdiği 3 öbek + 1 düşen bıçak) bu tura girmedi; 2. turda eklenebilir.
- kalibre_veri.csv bölünme düzeltmesizdi; üreteç FON_IZI.fi_duzelt ile düzeltti (13 gün).
- 21 Ekim'de kodun çizip Cemal'in reddettiği 21 kutu kriz sonrası (2026-08..10) bittiği için kullanılmadı.
