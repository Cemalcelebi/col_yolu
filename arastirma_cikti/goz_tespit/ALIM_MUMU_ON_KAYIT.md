# ALIM MUMU FARK ARAŞTIRMASI — ÖN KAYIT (29 Kasım 2026)

Cemal (29 Kas): "Önce alım mumu gelmeli. Alım mumu gelmeden stop olmuşsa kötü yönde sayılmaz; alım mumu gelip önce zarar yazıyorsa kötü; zarar yazan ile yazmayanın farkını araştırman gerekir. Şimdiye kadarki bütün yapılar için bu kural geçerli."

Yazan ve koşan: ana model (Cemal'in sözüyle limit az; alt ajan yok; BAĞIMSIZ DENETİM YOK, sonuç en fazla BİLGİ / FARK ADAYI). Getiri-özellik ilişkisi bu dosyadan ÖNCE hesaplanmadı; bilinenler: taban paylar (Ç277) ve aşağıdaki sayımlar.

## Tanımlar (sabit)
- ALIM MUMU = bölge [s, t] bittikten sonraki 20 geçerli mumda kapanışı bölgenin TAVANININ (bölgedeki en yüksek High) üstünde olan ilk mum b; ondan önce kapanış bölgenin DİBİNİN altına inerse alım mumu gelmemiş sayılır (olay yok). Tanım Ç272 / Ç277 ile aynı (GOZ_TESPIT.gt_k2k_yon). Cemal'in onayı istenecek (GT12 s. 18'de tavana ve tabana çizgi çekti).
- GİRİŞ = b + 1 açılışı. SONUÇ = sonraki 15 mumda önce +%5 (KÂR ÖNCE) ya da önce −%5 (ZARAR ÖNCE); aynı mumda ikisi ve hiçbiri dışarıda (Ç272 simetrik ilk dokunuş; k3_B.s5).
- OLAYLAR = /root/.kasa/ham/goz_tespit/k3/k3_B.pkl (Ç277'nin tavan kırılımı olayları; hisse başına tekil), yalnız ABD (BIST verisi düzeltilecek: Ç282), kir_kesik hariç. ASIL KOL = ANA (KURAL-3 bölgeleri); ikincil sağlama = üç kol birlikte.
- DÖNEM = d1619 (2016-19) ve d2022 (2020-22).

## Sayımlar (sonuç - özellik ilişkisi yok)
- Kâr / zarar sonuçlu olay (ABD): {'ANA': {'d1619': 593, 'd2022': 1467}, 'PUANSIZ': {'d1619': 571, 'd2022': 1362}, 'ZAMANSIZ': {'d1619': 375, 'd2022': 877}}
- Bütün tavan kırılımı olayları (ABD): {'ANA': {'d1619': 678, 'd2022': 1688}, 'PUANSIZ': {'d1619': 667, 'd2022': 1548}, 'ZAMANSIZ': {'d1619': 437, 'd2022': 1025}}

## Özellikler (11; hepsi alım mumu b ve öncesinden; GIRIS_BOSLUK giriş anında bilinir)
1. BM_BOY = (H[b] − L[b]) / (TAVAN − DİP): alım mumunun boyu, kutuya göre
2. BM_GOVDE = |C[b] − O[b]| / (H[b] − L[b]): gövde payı
3. BM_ASIM = C[b] / TAVAN − 1: kapanış tavanı ne kadar aştı
4. BM_HACIM = V[b] / ortalama V[s..t]: hacim, bölge ortalamasına göre
5. BEKLEME = alım mumu bölgeden sonra kaçıncı geçerli mum (1..20)
6. BM_KAPANIS_YER = (C[b] − L[b]) / (H[b] − L[b]): kapanış mumun neresinde (1 = tepede, üst fitil yok)
7. KUTU_YUZDE = (TAVAN − DİP) / DİP: kutunun yüksekliği
8. ARA_DIP = (min Low[t+1..b] − DİP) / (TAVAN − DİP): bölge sonu ile alım mumu arasında dibe ne kadar yaklaşıldı
9. MOM60 = C[b] / C[b − 60] − 1: önceki 60 mum getirisi
10. BM_GETIRI = C[b] / C[b − 1] − 1: alım mumunun günlük getirisi
11. GIRIS_BOSLUK = O[b + 1] / C[b] − 1: giriş açılışının alım mumu kapanışına göre boşluğu

## Ölçü ve karar (sabit)
- Her özellik, her dönem: AUC (KÂR ÖNCE olayları ile ZARAR ÖNCE olayları arasında; 0,5 = fark yok); giriş ayına göre kümeli bootstrap (500) %95 aralığı.
- FARK ADAYI = ASIL KOL'da iki dönemde de aynı yönde |AUC − 0,5| >= 0,04 VE iki dönemde de aralık 0,5'i dışarıda bırakıyor. Değilse FARK YOK. Aday çıkarsa: özelliğin beşliklerine göre KÂR ÖNCE payı iki dönem ayrı (düz tablo) ve üç kol birlikte sağlaması (aynı yön şartı).
- 11 özellik sınanıyor: iki dönem şartı şans eseri geçişi düşürür; yine de aday sayısı ve 'hiçbiri' sonucu aynen yazılır. Eşik sonuca göre değişmez.
- Ek (BİLGİ; karar değil): Cemal'in ✓ dediği sayfalarda alım mumu gelenlerin sayımı (cemal_isaret_alim_mumu.json).
- Sınırlar: dedektörün bulduğu bölgeler (Cemal'in ✓ payı son setlerde %40-75); yaşayan evren; <= 2022; tek pazar (ABD): en fazla ADAY.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | karşılaştırma aynı olay kümesi içinde (kâr önce / zarar önce); taban pay Ç277 Kontrol 2 (aynı hissenin sıradan tavan kırılımları; k3_B tb_s5) raporda |
| K2 | geleceğe bakma | EVET | özellikler yalnız b ve öncesi; GIRIS_BOSLUK b + 1 açılışı (giriş anı); sonuç b + 1 .. b + 15 |
| K3 | geçerli bar | EVET | olaylar k3_B (gt_k2k_izleme: High > Low); veri MUM_IZI.mi_veri (hacim 0 / H = L atılmış) |
| K4 | tekilleştirme | EVET | k3_B 'tekil' sütunu 6.494 / 6.494 True (hisse başına çakışmasız) |
| K5 | giriş fiyatı | EVET | giriş b + 1 açılış (k3_B E0; betikte O[b + 1] ile eşitlik assert) |
| K6 | veri birimi | EVET | yalnız ABD (bölünme + temettü düzeltmeli; bütün özellikler oran); BIST dışarıda (Ç282) |
| K7 | hayatta kalma | EVET | yaşayan evren; sınır olarak raporda yazılır (batanlar yok) |
| K8 | örneklem ve dönem | EVET | iki dönem ayrı; hücre sayıları yukarıda; tek pazar olduğu için en fazla ADAY |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit + push; 11 özellik ve eşik sabit |
| K10 | ayrıştırma | EVET | betik her olayda d.index[t] == tarih ve O[b + 1] == E0 denetler; tutmazsa durur |
| K11 | yeniden üretim | EVET | tek komut (alim_mumu_fark.py); çıktı json; iki hücre ayrı kısa kodla yeniden sayılır |
| K12 | ifade | EVET | 'dedektörün bulduğu bölgeler'; 'iz' sözü yok; etiket FARK ADAYI / FARK YOK |
| K13 | süreç | EVET | ana model koştu (limit; Cemal 29 Kas); bağımsız denetim yok diye deftere yazılır |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri ya da gerçek para kararı yok |
