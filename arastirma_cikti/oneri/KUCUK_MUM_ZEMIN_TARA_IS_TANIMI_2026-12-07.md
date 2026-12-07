# KÜÇÜK MUM - ZEMİN CANLI TARAMA (kod + göz) ve KÖR SET BİLGİ SATIRLARI: İŞ TANIMI (7 Aralık 2026; ana model yazdı)

## 0. Ön uçuş kontrol listesi (kod yazmadan önce oku; ön kayıtta doldur)
ÖN UÇUŞ KONTROLÜ (zorunlu; hata defterinden): kod yazmaya başlamadan önce oku, ön kayıt dosyasına KONTROL LİSTESİ tablosunu (`python IZ_KARNE.py kontrol`) doldurarak koy, raporunda 'HATA' başlığıyla bulduğun her hatayı ayrı listele.
- K1 kontrol grubu: Eşler aynı giriş günü, aynı momentum x likidite hücresi, aynı giriş / çıkış geometrisi mi; taban rastgele olay sağlamasıyla (200 eş portföy) mi? Mekanik üstünlük (sinyal tanımının kendiliğinden ürettiği fark) dışlandı mı? [geçmiş: 22 kez (H005, H006, H026-H032, H055, H064, H100...)]
- K2 geleceğe bakma: Her girdi alanının bilgi tarihi <= karar günü ve bu KODDA mekanik denetleniyor mu? Satır tarihi mi (sayfa / haber tarihi değil)? Etiket, evren listesi, sektör karar günündeki haliyle mi? [geçmiş: 12 kez (H003, H016, H034, H051, H130...)]
- K3 geçerli bar: H>L ve V>0 olmayan bar sinyal ya da ölçü üretmiyor mu; hacim 0 gün fiyatı bayat sayılıyor mu; seans açıkken yarım bar atılıyor mu? [geçmiş: 2 kez aynı hata (H004, H037), H134, H141]
- K4 tekilleştirme: Aynı hissede olay 60 günde bir mi; n bağımsız olay sayısı mı; aynı işlem bir kez mi sayılıyor; ortalama yanında medyan var mı? [geçmiş: H006 (n 4-5 kat şişkin), H014]
- K5 giriş fiyatı: Giriş = sinyalden (yayın saatinden) sonraki ilk işlem fiyatı mı (ertesi açılış), sinyal günü kapanışı değil mi? [geçmiş: H005, 60 gün ufuk itirazı]
- K6 veri birimi: Fiyat tek kipte mi (ekran fiyatı ya da düzeltilmiş, karışık değil); birim (lot / TL, peni / sterlin, 100x), bölünme marjı (12.03.2020 öncesi +-%20), bedelsiz denetlendi mi; yeni pazar birim denetiminden geçti mi? [geçmiş: veri 34 satır (H007, H017, H060...)]
- K7 hayatta kalma: Evren bugünün listesi mi? Batanlar / kottan çıkanlar yoksa raporda yazılı ve sonuç 'yukarı yanlı' okunuyor mu? [geçmiş: 8 kez (H008, H057, H142...)]
- K8 örneklem ve dönem: n < 30 'örneklem yetersiz' ve olaylar tek tek listeli mi; iki alt dönem aynı yönde mi; çoklu karşılaştırma BH ile mi; küçük örneklemden 'bulgu' denmiyor mu? [geçmiş: H010, Ç169 n 11, K1 / K2 n < 30]
- K9 ön kayıt: Tanım + eşik sözlüğü + kod sha ön kayıtta; ön kayıt commit zamanı < koşu zamanı; sonuçtan sonra yalnız gösterim değişti, aksi SAPMA; eşik sonuca göre oynanmadı mı? [geçmiş: H079, H097 (ön kayıt geç commit)]
- K10 ayrıştırma: Ham kaynaktan rastgele >= 3 satır elle doğrulandı mı; haber türü (günlük / aylık / dönemsel), kurum etiketi (çok kurumlu haber), kenar kuşağı çöpü, güncelleme damgası, kurum adı hisse satırı dört ayrı denetim maddesi olarak kontrol edildi mi? [geçmiş: 5 kez tek günde (H128-H132, H136)]
- K11 yeniden üretim: Raporlanan >= 2 hücre satır dosyasından bağımsız kodla yeniden üretildi mi; metindeki sıra / tarih / sayı ham kayıtla aynı mı? [geçmiş: H136 (PEKGY 1. / 4.), H137 (blok filtresi)]
- K12 ifade: Fiyat değişimi ile gerçekleşen kâr / zarar ayrı mı; aracı kurum akışı ile kurum pozisyonu ayrı mı; 'anlamlı / ters / iz / emare' sözü yalnız bu liste geçince mi; sayı ile yorum ayrı cümlede mi? [geçmiş: yanlış yorum 16 satır (H133, H135...)]
- K13 süreç: Çakışma kapısı korundu mu; kod değiştiyse 'çalışma zamanını yeniden başlat' yazıldı mı; e-posta / anahtar sızıntı taraması yapıldı mı; kota / ücret / yeni dal Cemal onayıyla mı; yasak defter dosyalarına dokunulmadı mı? [geçmiş: süreç 21 satır (H019, H021, H143...)]
- K14 boyut (gerçek para): Öneri işinde boyut tavanı, zarardaki isme ekleme yasağı, olay bazlı çıkış ve 2x kuralı alımdan önce yazılı mı; taban oranlar (10x ~%1) yazılı mı? [geçmiş: karar-boyut 6 satır (H012, H013)]

## 1. Neden
Ç353: 'ZEMİN v3 adayı VE ana modelin EVET'i' tespiti kör sette geçti (Cemal 16 sayfanın 14'üne ✓ dedi; kod tek başına geçerli değil). Sıradaki iki iş:
- BÖLÜM A: aynı yöntemle GÜNCEL BIST taraması (karar günü 2026-12-04). Kör sette bölgeler BİTMİŞ haliyle gösterildi; canlıda bölge SÜRERKEN görülür. Bu yüzden canlı onay AYRI ölçülür.
- BÖLÜM B: kör setin ön yazılı bilgi satırları (anahtar artık açık).
Bu tarama ADAY listesidir: ölçülmüş sinyal değildir, sonrası / getiri ÖLÇÜLMEZ ve yazılmaz.

## 2. Yasaklar (hepsi geçerli)
- Değiştirme: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, CEMAL_BOLGELER.json, kucuk_mum_ornekler.json, mevcut bütün kucuk_mum_*.py modülleri (kucuk_mum_zemin3.py ve kucuk_mum_zemin_kor.py dahil; yalnız import edilir), commit'li iş tanımı / ön kayıt / göz dosyaları. Yeni iş YENİ dosyada.
- Commit, push, dosya gönderme, Artifact yok (ana model yapar). Token / e-posta hiçbir yere yazılmaz. Ağ engeli dolanılmaz (TLS kapatılmaz).
- Ham fiyat repoya girmez (yalnız KM_SCR altında). /root/.kasa ve başka setlerin anahtarları açılmaz.
- Raporunda hangi A numarasının hangi hisse / kol olduğunu YAZMA (ana model etiketlemeden önce anahtarı görmemeli).
- ZEMİN v3 tanımı ve eşikleri AYNEN (Z3_E değişmez; yeni desen kapısı, yeni eşik YOK). Aşağıdaki veri kapıları desen kapısı değildir.
- Getiri, isabet, 'sonrası' hesabı YOK.

## 3. BÖLÜM A - canlı tarama (yeni dosya: arastirma_cikti/oneri/kucuk_mum_zemin_tara.py; komutlar test / indir / aday / pdf)
Ortam: KM_SCR=<scratchpad>/oneri_zemin (zorunlu); çalışma klasörü KM_SCR/zemin_tara. Ön kayıt: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_KONTROL.md (K1-K14, her satır EVET / UYGULANMAZ + kanıt); `aday` koşmadan önce IZ_KARNE.ik_kontrol_kapisi(yol). Dosya yüklenirken çakışma kapısı (mevcut modüllerdeki kalıp). Loglama + hata yakalama mevcut modüllerdeki gibi.

### 3.1 `indir --karar 2026-12-04`
- Evren: kucuk_mum_zemin_kor.py `_evren()` ile aynı kaynak (sektor_BIST.csv; 583 sembol). DIŞLAMA YOK (canlı tarama bütün evrene bakar).
- Yahoo günlük (`<S>.IS`), 2013-01-01'den; karar gününden SONRAKİ bar atılır (index <= karar). İndirme biçimi zk_indir ile aynı (auto_adjust=False; Adj Close dahil; tek deneme). Fiyat: KM_SCR/zemin_tara/fiyat.pkl.
- Başarı < %80 -> EXIT 2. Karar günü barı başarılı sembollerin < %90'ında varsa çıktılara 'EKSİK VERİ UYARISI' yazılır.
- Veri hazırlığı kör setle AYNI: Z3.z3_hazirla(d, False) (ZM.zm_duzelt_yeni) -> Z3.z3_seriler -> Z3.z3_sw -> Z3.z3_tara -> Z3.z3_bilgi (kucuk_mum_zemin_kor.py `_zk_hesap` kalıbı).

### 3.2 `aday --karar 2026-12-04`
- ADAY = karar gününde kesilmiş seride Z3'ün son bölgesi `acik == True` VE `gecerli == True` (z3_tara'nın kendi alanları). Haftalık (W-FRI; son hafta 2026-12-04'te biten hafta) ve günlük ayrı ayrı. Bölgenin ilk / son mumu, n, k, kutu (lo, hi) Z3'ün verdiğidir; son küçük mumdan sonra gelen (en çok 19) mum sayfada görünür ama kutunun x aralığına girmez.
- VERİ KAPILARI (aday olmadan önce; her birinin sayısı rapora ve csv'ye):
  (V1) çerçeve dolu: bölgeden önce haftalıkta 60, günlükte 90 mum var;
  (V2) işlem: karar gününe kadar son 20 işlem gününün en az 15'inde geçerli bar (hacim > 0 ve en yüksek > en düşük) var; yoksa 'İŞLEM AZ' (aday olmaz);
  (V3) BOŞLUK: çerçevede (bölgeden önceki 60 hafta / 90 gün + bölge + karar gününe kadar) düzeltilmiş günlük seride |ln(açılış / önceki kapanış)| > 0,25 olan bar varsa aday 'BOŞLUK' işareti alır: levhaya ve tam sayfaya GİRMEZ, son tabloda görünür.
- Bilgi sütunları (kapı değil): Z3 bilgi alanları (YUK, NET, kayma, YER, kucuk_pay ...); son_kucukten_beri (karar günü ile bölgenin son küçük mumu arasındaki mum sayısı); karar günü kapanışının kutuya göre yeri (içinde / üstünde / altında).
- RASTGELE PENCERE (göz denetimi için; PDF'e girmez): aday sayısının sekizde biri (en az 6, en çok 12); adayı OLMAYAN hisselerden; periyot ve uzunluk rastgele çekilen bir adayınkiyle aynı; pencere karar gününde biter; Z3'ün hiçbir geçerli bölgesiyle kesişmez; V1-V3 aynen. Kutu = penceredeki gövdelerin aralığı (zk_rastgele_pencere kalıbı).
- ADSIZ LEVHALAR (ana model bakacak): adaylar + rastgele pencereler karıştırılır (tohum 20261209), A01..ANN. Çizim kör setle AYNI işlev (ZK.zk_ciz): doğrusal eksen, gri Bollinger(20, 2), y sınırı mumlardan, çerçeve = bölgeden önce 60 hafta / 90 gün; sayfa KARAR GÜNÜNDE biter; turuncu kutu; x ekseni mum numarası; fiyat = fiyat / bölgenin kapanış ortancası x 100; başlık yalnız "A07 · günlük · 44 mum". 6 hücre / levha (2 x 3), 1600 x 1560 piksel: KM_SCR/zemin_tara/levha/levha_ADAY_NN.png. Düzen denetimi (ZK.zk_duzen_denetimi kalıbı): levhada sembol adı / tarih metni yok.
- Aday anahtarı: KM_SCR/zemin_tara/aday_anahtar.json (A no -> kol (KOD / RASTGELE), hisse, periyot, ilk, son, n, k, kutu, bilgi sütunları, veri notları). Ana model etiketini commit etmeden AÇMAZ.
- Adsız özet: KM_SCR/zemin_tara/aday_ozet.json (yalnız sayılar: evren, indirilen, karar günü barı olan, haftalık / günlük aday, V1 / V2 / V3'ten kalan, rastgele pencere, levha sayısı).

### 3.3 `pdf --karar 2026-12-04 --yargi <json> [--teyit <json>] [--cikti <klasör>]`
- Girdi: yargı {"A01": "EVET" | "KISMEN" | "HAYIR", ...} (bütün numaralar; eksikse EXIT 3). Teyit (isteğe bağlı): {"SEMBOL": {"durum": "temiz" | "devralma" | "tedbir" | "teyit_edilemedi", "not": "..."}}; 'devralma' olan ad tam sayfa OLMAZ (tabloda 'ayıklandı: devralma'); öteki notlar sayfanın altına tek satır yazılır.
- ADLI PDF (Cemal'e gider): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_2026-12-04.pdf
  1. Kapak (düz dil; ölçü adı / jargon yok): "Turuncu bölge senin gözünle çöl zemini mi? Her sayfaya ✓ ya da ✗ koy."; "Karar günü: 4 Aralık 2026. Bölgeler SÜRÜYOR (kör sette bitmiş halleriyle görmüştün; burada daha kısa olabilirler)."; "Çerçeve hep aynı: bölgeden önce 60 hafta / 90 gün."; "Tam sayfalar: kodun bulup benim gözümle 'evet' dediklerim. Sonda küçük resimler: kodun bulup 'kısmen' ya da 'hayır' dediklerim (gizlenmedi)."; "Aday listesidir; ölçülmüş sinyal değildir; sonrası ölçülmedi; karar senin."; "Yalnız BIST."; sayılar (kaç aday, kaç EVET / KISMEN / HAYIR).
  2. EVET adayları: aday başına TAM sayfa; aynı çizim (zk_ciz) ama GERÇEK fiyat ekseni ve x ekseninde tarih; başlık "HISSE · günlük · 44 mum (31 küçük) · 2026-10-01 .. 2026-12-04"; sağ üstte boş ✓ / ✗ kutusu; sıra: hisse adına göre (aynı hissenin haftalık sayfası önce).
  3. ÖTEKİ ADAYLAR: KISMEN ve HAYIR adayları küçük resim (6 / sayfa; adlı; başlıkta etiket).
  4. SON TABLO: bütün adaylar (hisse, periyot, ilk, son, mum, küçük mum, etiket, veri notu: BOŞLUK / devralma / teyit notu). Rastgele pencereler PDF'e girmez.
- arastirma_cikti/oneri/kucuk_mum_zemin_tara_2026-12-04.csv (adlı; bütün adaylar + etiket + bilgi sütunları) ve KUCUK_MUM_ZEMIN_TARA_2026-12-04.md (özet: sayılar, EVET adları pazar / periyot ayrı, sınırlar: yalnız BIST; bölge sürerken görüldü; göz kod değil; sonrası ölçülmedi; evren bugünün listesi; 31 Ağustos 2026 sonrası fon krizi dönemi çerçevenin içinde).
- `pdf`i teslimden önce UYDURMA yargıyla ve `--cikti KM_SCR/zemin_tara/deneme` ile dene (repo yollarına yazma); gerçek `pdf`i ana model koşar.

### 3.4 `test` (EXIT 0 olmadan `aday` koşmaz)
- Z3 `test`i EXIT 0.
- Sentetik (elle hesaplanmış beklentiyle; sınır mumu dahil): (i) sonunda SÜREN gömülü zemin -> aday çıkar (ilk, n, k beklenenle aynı); (ii) aynı seride zeminden sonra kutudan çıkış kapanışı eklenince -> aday YOK (bölge kapalı); (iii) son küçük mumdan sonra 20 mum geçince -> aday YOK; (iv) çerçeveye 0,30'luk açılış boşluğu konunca -> 'BOŞLUK'; (v) son 20 günün 10'u hacimsiz -> 'İŞLEM AZ'; (vi) karar gününden sonraki barlar değişince sonuç DEĞİŞMEZ (geleceğe bakma yok); (vii) rastgele pencere geçerli bölgeyle kesişmez; (viii) düzen denetimi bilerek ad yazılmış levhada yakalar; (ix) karıştırma aynı tohumla iki koşuda aynı.

### 3.5 Canlı onay ölçütü (Cemal işaretlemeden ÖNCE yazıldı; değişmez)
- Cemal'in ✓ payı, EVET tam sayfalarında >= %80 -> 'kod + göz' CANLIDA da geçerli; altı -> 'olgun bölgede geçerli, sürerken geçerli değil' (bölgenin ne zaman gösterileceği yeni soru olur). Küçük resimlerde (KISMEN / HAYIR) Cemal'in ✓ dedikleri ayrı sayılır (gözün kaçırdıkları).
- Bu sonuç kör set oranıyla (14 / 16) karıştırılmaz: adlı, tarihli sayfalardır (kör değil).

## 4. BÖLÜM B - kör setin bilgi satırları (yalnız KM_SCR/../denetim altına yazar; repoya DOKUNMAZ)
Girdi: arastirma_cikti/oneri/kucuk_mum_zemin_kor_anahtar_2026-12-07.json (sayfa -> ano, kol, hisse, periyot, ilk, son, goz), kucuk_mum_zemin_kor_aday_anahtar_2026-12-07.json (aday -> n, k, lo, hi, bilgi ...), kucuk_mum_ornekler.json `cemal_zemin_kor_2026_12_07` (sayfa -> cemal: ✓ / ✗); fiyat <scratchpad>/oneri_zemin/zemin_kor/fiyat_zemin_kor.pkl; veri hazırlığı kör setle aynı (Z3.z3_hazirla -> z3_seriler).
24 sayfa için hesapla ve <scratchpad>/denetim/kor_bilgi_0712.json + kor_bilgi_0712.md yaz:
- (B1) ÇERÇEVE ORANI: tanım AYNEN arastirma_cikti/oneri/KUCUK_MUM_CERCEVE_ON_KAYIT_2026-12-07.md ve <scratchpad>/denetim/cerceve.py + cerceve_lib.py'deki gibi (bölgedeki mum boyu ortancası / bölgeden önce ekranda görünen 60 hafta / 90 gün mumlarının boylarının 90. yüzdeliği; fiyat birimiyle). ✓ / ✗ sıralama payı (✓'lerin oranı küçük mü; rastgele bir ✓'nin rastgele bir ✗'den küçük olma olasılığı): 24 sayfada ve yalnız kod adaylarında (E + H; 20 sayfa). Ön yazılı okuma: >= 0,75 destek; <= 0,60 ret.
- (B2) ŞERİT İNCELİĞİ: tanım <scratchpad>/denetim/serit_v3.py'deki gibi (gövdeden kutu yüksekliği / kutudan önceki 104 haftanın tepesinden düşüş); aynı iki sıralama payı.
- (B3) UZUNLUK (mum sayısı): ✓ ve ✗ ortancaları, sıralama payı (✓ uzun mu); E kolunda ayrıca.
- (B4) BOŞLUK: hangi sayfaların çerçevesinde (bölgeden önce 60 hafta / 90 gün + bölge) düzeltilmiş günlük seride |ln(açılış / önceki kapanış)| > 0,25 var; boşluklu sayfalar hariç E kolunda ✓ sayısı / sayfa sayısı; H + R'de aynı.
- (B5) Z3 bilgi alanları (YER, NET, kayma, kucuk_pay) ✓ / ✗ ortancaları (yalnız betim; eşik arama YOK).
Raporda: her ölçü için düz sayılar; sayfa tablosu (sayfa, kol, cemal, periyot, n, çerçeve oranı, şerit inceliği, boşluk). Yorum yazma; eşik önermek YASAK.

## 5. Teslim
- BÖLÜM A sırası: KONTROL.md -> kod -> `test` -> `indir` -> `aday` -> uydurma yargıyla `pdf` denemesi. Bitince KM_SCR/zemin_tara/BITTI_ADAY tek satır: `EXIT <kod> | evren <n> | indirilen <n> | aday_h <n> | aday_g <n> | bosluk <n> | islem_az <n> | rastgele <n> | sayfa <n> | levha <n>`.
- Rapor (kısa): KONTROL LİSTESİ (K1-K14 tek satırlar), HATA (bulduğun her hata; yoksa "yok"), sayılar, dosya listesi, bilinen sınırlar. Hangi A numarasının ne olduğu YOK. Ad listesi YOK (adlar ana modelin etiketinden sonra açılır).
