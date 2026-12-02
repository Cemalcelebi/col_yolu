# AŞIRI GÜNLÜK SIÇRAMA (MAX) — ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara): 'aşırı günlük sıçrama ... bizim seçtiğimiz hisseler, özellikle QMLS ve DGXX: piyasa iki yükselse de düşse de bunlar en az sekiz düşer ya da yükselir.' Sıradaki tek konu. Kaynak: kurum yöntemleri araştırması L4 (hakemli; 'piyango hissesi' etkisi: bir ayda aşırı günlük sıçrama yapan hisse sonraki ay kötü gider); projede ölçülmedi.
Yazan ve koşan: ana model (bağımsız denetim yok: en fazla ADAY). Bu dosyadan önce sonuç hesaplanmadı; yalnız sayım (max_sayim.json, bu commit'te).

## Tanımlar (sabit; max_etki.py ayar sözlüğü A)
- Veri: MUM_IZI.mi_veri 'acik' (<= 2022-12-31; kasa kapalı). Pazarlar ABD ve AVRUPA.
- Her ay sonu, hisse başına: MAX = o aydaki en büyük günlük kapanış getirisi (ayda en az 15 geçerli gün). Uygunluk: ay sonu 20 gün ortalama işlem değeri >= 500 bin (dolar / euro karşılığı); ABD'de kapanış >= 1 dolar. Ayda en az 50 uygun hisse.
- ONLUK: aynı pazarda aynı ay MAX sırasına göre 1 (en sakin) .. 10 (en çok sıçrayan).
- SONUÇ: R1 = sonraki ayın ilk açılışından son kapanışına getiri (ortalamalarda -%100 / +%200'de kırpılır; ortanca ve paylar ham); R12 = sonraki ayın ilk açılışından 12. ayın son kapanışına. Dönem (sinyal ayı): 2016-01..2019-12 ve 2020-01..2022-11.
- İkincil (oynaklığın etkisinden ayırmak için): aynı ay 60 günlük oynaklık beşliği içinde MAX beşliği; (en yüksek - en düşük) farkın beşlikler ortalaması.

## Sayım (sonuçsuz)
ABD 2016-19: 110.110 hisse-ay (48 ay, 3.098 hisse); ABD 2020-22: 107.945 (35 ay, 3.957 hisse); AVRUPA: 22.440 (48 ay, 533 hisse) ve 18.399 (35 ay, 558 hisse).

## Karar (sabit)
- Aylık (onluk 10 - onluk 1) R1 farkının ortalaması; ay bootstrap (2.000) %95 aralığı. KAÇINMA KURALI ADAYI = dört hücrede (ABD 2, AVRUPA 2) fark < 0 ve üst ucu < 0; yalnız ABD iki hücre = ABD-ADAY; dört hücrede fark < 0 ama aralık sıfırı kesiyorsa YÖN VAR; değilse TUTMADI.
- OLASILIK TABLOSU (karar değil, Cemal için): onluk 1 / orta (5-6) / onluk 10 / hepsi: sonraki ay -%20 ve altı, +%20 ve üstü payı; 12 ayda -%50 ve altı, +%100 ve üstü payı; ortancalar.
- Sınırlar: yaşayan evren (batan piyango hisseleri yok: kötü sonuçlar eksik sayılır; etki olduğundan zayıf görünür); eş ağırlık (küçük hisseler ağır basar); 2023+ bakılmadı.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | aynı ay aynı pazarın öteki onlukları; ikincil ölçüde aynı oynaklık beşliği içinde karşılaştırma |
| K2 | geleceğe bakma | EVET | MAX ve süzgeçler ay sonuna kadar olan veriden; getiri sonraki ayın ilk açılışından başlar |
| K3 | geçerli bar | EVET | veri yükleyici hacmi 0 / yüksek = düşük günleri atıyor; ayda en az 15 geçerli gün şartı |
| K4 | tekilleştirme | EVET | birim hisse-ay; aralıklar aylık fark serisinden (ay kümesi) |
| K5 | giriş fiyatı | EVET | sonraki ayın ilk işlem günü açılışı |
| K6 | veri birimi | EVET | getiri oranı; işlem değeri Avrupa'da Kur sütunuyla euro; ortalamalarda kırpma önceden yazılı |
| K7 | hayatta kalma | EVET | yaşayan evren; yönü yazıldı (etki olduğundan zayıf görünür) |
| K8 | örneklem ve dönem | EVET | iki dönem x iki pazar; sayımlar yukarıda (hücre başına 18 bin - 110 bin hisse-ay; 35-48 ay) |
| K9 | ön kayıt | EVET | bu dosya ve sayım ölçümden önce commit + push (kapı geçmeden commit olmaz) |
| K10 | ayrıştırma | EVET | fiyat kaynağı Ç283-Ç287 ile aynı (ABD gün gün doğrulanmış örnekler: TLRY) |
| K11 | yeniden üretim | EVET | tek komut (max_etki.py kos); çıktı json; bir hücrenin onluk 10 - onluk 1 farkı ayrı kısa kodla yeniden hesaplanır |
| K12 | ifade | EVET | etiketler KAÇINMA KURALI ADAYI / ABD-ADAY / YÖN VAR / TUTMADI; 'iz' sözü yok |
| K13 | süreç | EVET | tek konu; ana model koştu; kasa (2023+) kapalı |
| K14 | boyut (gerçek para) | UYGULANMAZ | alım-satım önerisi değil; olasılık tablosu bilgi |
