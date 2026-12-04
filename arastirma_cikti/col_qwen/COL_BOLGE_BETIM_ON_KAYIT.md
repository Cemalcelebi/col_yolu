# ÖN KAYIT — CEMAL'İN TARİHLİ BÖLGELERİ: GENEL BÖLGE BETİMLEYİCİ (B01 BINBN 1D, B02 TEHOL 1W, ...)

Tarih: 4 Aralık 2026 (AŞAMA 1: ön kayıt + kod + öz sınama + test + `veri B02` Qwen dosyası; `kos` ÇALIŞMADI, hiçbir bölgede G / F / özet hesaplanmadı).
Kod: arastirma_cikti/col_qwen/col_bolge_betim.py · Test: test_col_bolge.py · Bölgeler: arastirma_cikti/col_qwen/CEMAL_BOLGELER.json (ana modelin dosyası; YALNIZ okunur).

## Amaç ve kapsam

Cemal çöl bölgelerini tek tek, tarihleriyle (ekran görüntüsüyle) veriyor. Her yeni bölgede aynı betimlemeyi tek komutla yapacak genel araç:
özellikler G1-G18 (col_binbn_betim) ve F1-F17 (col_kural_a1), paket tabanına göre yüzdelik, elle okunur özet, bütün tarihli örneklerde ortak
uçta olan özellikler. Bu bir BETİMLEMEDİR: karar, iz iddiası, sonrası getirisi YOK; dil 'betimleme / aday'; n = bölge sayısı (bugün 2).
Saklı sınav açılmaz; ağ yok; seri bölgenin son gününde KESİLİR (bölgeden sonraki bar okunmaz / ölçülmez / yazılmaz).

## KURALLAR (iş tanımından AYNEN)

1 VERİ: /tmp/veri/V_BIST.pkl[hisse] günlük. 1W = pazartesi-cuma haftaları (O ilk, H en yüksek, L en düşük, C son, V toplam; en az 1 işlem günü olan hafta). Seri bölgenin son gününde KESİLİR. Çarpan = 'dogrulama' mumlarındaki fiyat oranlarının ortancası; bir mumun dört oranı %0,7'den fazla ayrışıyorsa ya da mumlar arası çarpan %0,7'den fazla ayrışıyorsa o bölge 'DOĞRULANAMADI' yazılır ve ölçülmez. Fiyat adımı sınaması yalnız mümkünse (BINBN'deki gibi) yapılır; değilse 'yalnız ekran mumuyla doğrulandı (n mum)' yazılır. Ek güvenlik: bölge ve öncesindeki 250 günlük barda |günlük kapanış getirisi| > %25 olan gün varsa 'DÜZELTME İZİ ŞÜPHESİ' diye tarihleriyle listelenir (BIST günlük sınırı %10; ölçüm durmaz, raporda uyarı).

2 ÖZELLİKLER: G1-G18 (19 istatistik) col_binbn_betim tanımlarıyla, F1-F17 col_kural_a1 tanımlarıyla; tanımlar DEĞİŞMEZ, 'bar' = o görünümün mumu.

3 GÖRÜNÜMLER: her bölge KENDİ periyodunda ölçülür. Ayrıca: 1W bölge için GÜNLÜK görünüm (aynı takvim aralığı, günlük barlar); 1D bölge için HAFTALIK görünüm yalnız bölge >= 8 haftalık mum içeriyorsa (değilse 'haftalıkta n mum: ölçülmedi').

4 KARŞILAŞTIRMA TABANI: paket çöl 37 ve sözde-bölge 400 dağılımları (günlük pencereler; col_binbn_betim ile aynı hesap). Yüzdelik sıra yalnız GÜNLÜK görünüm için 'karşılaştırılabilir'; haftalık görünümün yüzdelikleri ayrı sütunda ve 'ölçek farklı (bilgi)' notuyla.

5 ORTAK ÖZELLİK KURALI (önceden sabit): bir özellik 'BÜTÜN TARİHLİ ÖRNEKLERDE UÇTA' = sinif 'col' olan bütün bölgelerin günlük görünüm değeri rastgele 400 içinde aynı yanda uçta (yüzdelik <= 10 hepsi ya da >= 90 hepsi). 'KISMEN' = en az biri uçta, hepsi değil. Bu bir betimlemedir (n = bölge sayısı; bugün 2): karar, iz, sonrası getirisi yok; dil 'betimleme / aday'.

6 ELLE OKUNUR ÖZET (her bölge, kendi periyodunda; rapora tablo): bölge mum sayısı; öncesindeki tepe ve tepeden bölge başına bar sayısı ve düşüş yüzdesi; bölge dibi ve hangi barlarda; dibin %1 içine inen mum sayısı; tam eşit dip sayısı (ekran fiyatına çevrilmiş, ekranın hane sayısına yuvarlı); dip dizisi yükseliyor mu (bölgenin ilk yarı en dibi / ikinci yarı en dibi); alt fitil ort. / üst fitil ort.; yeşil mum payı; ortalama kapanış yeri (G5); bölge ortanca hacmi / önceki 30 barın ortanca hacmi; düşüşün son barının hacmi / önceki 30 barın ortancası (dipte hacim patlaması); en büyük iki üst sivri (bar, H, kapanış).

7 `veri <kimlik> <klasör>`: o bölge için Qwen dosyası (BINBN'deki İNGİLİZCE istek metni AYNEN, yalnız ilk cümlede 'daily' yerine görünümün adı: 'daily' / 'weekly'; CSV: bar,open,high,low,close,volume,in_region; kimliksiz; sonrası yok; fiyatlar ekran ölçeğinde, ekranın hane sayısıyla) + anahtar json; yalnız repo DIŞI klasöre yazar. Haftalıkta bölgeden önce en çok 80 mum verilir.

8 kos başında: IZ_KARNE.ik_kontrol_kapisi(onkayit), ön kayıt commit'li ve değişmemiş, kod sha, içe aktarılan kodların sha'sı, CEMAL_BOLGELER.json sha'sı ön kayıtta YAZILI DEĞİL (dosya büyüyecek); bunun yerine koşulan bölge listesi ve json sha'sı SONUC.json meta'ya yazılır. Çakışma kapısı, loglama, tek dosya.

## YORUM KARARLARI (kodda aynen; sonuç görülmeden)

- Y1 Haftalık etiket = haftanın CUMA günü (o gün işlem olmasa da; W-FRI dönemi). 1W doğrulama mumu bu cuma etiketiyle eşlenir.
- Y2 Bölge barları: günlükte tarih [ilk_mum, son_mum]; haftalıkta bölgenin en az bir gününü içeren haftalar (1D bölgenin haftalık görünümünde ilk / son hafta kısmi olabilir; son hafta zaten son günde kesik).
- Y3 Ölçüm penceresi: her görünümde bölgeden önce en çok 250 bar + bölge (paket kitaplık pencerelerinde bölge öncesi en çok 250 bar; ortanca 250). F17 / G13 / RSI bu pencereye göre hesaplanır.
- Y4 Fiyat adımı sınaması 'mümkün' sayılır = ölçülen en geniş aralığın (bölge + öncesi 5 x 250 = 1.250 günlük bar; haftalık 250 mumu kapsar) bütün günlük barları ölçek fiyatıyla kendi BIST bant adımında (0,01 / 0,02 / 0,05 / 0,10 ...; tolerans 0,001 TL). Tutarsa ölçek fiyatı bant adımına YUVARLANIR (birebir ekran; B01'de col_binbn_betim ile aynı fiyatlar). Tutmazsa fiyat YUVARLANMAZ (dosya / çarpan) ve 'yalnız ekran mumuyla doğrulandı (n mum); ızgara şu günden itibaren tutuyor' yazılır.
- Y5 Hacim = dosya hacmi x çarpan (tam sayı); ekran hacmiyle bağıl fark yalnız bilgi (> %1 ise uyarı); çarpan yalnız fiyattan.
- Y6 Ekran hanesi 2 (BIST TL fiyatı; JSON sayısında sondaki sıfır kaybolduğu için hane JSON'dan okunmaz). Tam eşit dip ve Qwen CSV bu haneyle.
- Y7 Düzeltme izi: dosya günlük kapanışından, bölgenin ilk gününden önceki 250 gün + bölge; 1. bar karşılaştırmasız.
- Y8 Elle özet: tepe = bölgeden önceki son 120 geçerli barın en yüksek H'si (eşitlikte bölgeye en yakın; G13 ile aynı geri bakış), 'tepeden bölge başına bar' = tepe barından (hariç) bölgenin ilk barına (dahil) geçerli bar sayısı (G14 paydası ile aynı); düşüş iki biçimde: tepe -> bölgenin ilk açılışı ve tepe -> bölge dibi (%). Bar no = bölge içi 1..m. Yarılar G8 gibi (taban(m / 2); tek m'de ortadaki dışarıda). 'Dipte hacim patlaması' barı = bölgeden hemen önceki geçerli bar; paydası ondan önceki 30 geçerli barın ortancası. Üst sivri = H - max(O, C) en büyük iki bar.
- Y9 Ortak kural: tanımsız değer uçta sayılmaz (o özellik 'BÜTÜN' olamaz); DOĞRULANAMADI bölge kurala girmez; yalnız sinif 'col' ve günlük görünüm (1W bölgenin günlük görünümü dahil).
- Y10 Paket tabanı: col_binbn_betim.kos ile aynı maddeler (LIB_YES 37, sözde-bölge 400; K4.r1_sozde_denetim; sayılar 37 / 7 değilse DURUR) ve aynı hesap; yüzdelik = BB.yuzdelik ((küçük + 0,5 x eşit) / n).
- Y11 Tutarlılık kapısı: B01'in günlük G değerleri COL_BINBN_BETIM_SONUC.json ile (bağıl 1e-6) aynı değilse kos DURUR.
- Y12 Qwen: istek metni BB_ISTEK; yalnız 'You are given the daily OHLCV bars' içindeki 'daily' görünüm adıyla değişir. Not: metinde 'Rows with in_region = 0 are all the bars before the zone' cümlesi aynen kalır; haftalıkta yalnız son 80 mum verilir (ana modele bildirildi).
- Y13 Repo çıktılarında elle özetin birkaç fiyatı (tepe, dip, sivri H / C) ve tarihleri yazılır (kural 6 bunu istiyor); ham fiyat SATIRI (OHLCV dizisi) yazılmaz; paket penceresi kimliği yazılmaz.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; taban paket çöl 37 / sözde-bölge 400, col_binbn_betim ile aynı maddeler ve aynı hesap (paket_matris; R1 eşitlik denetimi); yüzdelik yalnız günlük görünümde karşılaştırılabilir, haftalık 'ölçek farklı (bilgi)' |
| K2 | geleceğe bakma | EVET | gunluk_al seriyi bölgenin son gününde keser; öz sınama: bölge sonrası barlar değişince görünümler, G / F, özet ve Qwen metni aynı; G / F yalnız <= e barları (col_binbn_betim / col_kural_a1 sınamaları) |
| K3 | geçerli bar | EVET | G / F K1.dizi geçerli barı (H > L, V > 0); elle özet yalnız geçerli barlar; haftalıkta en az 1 işlem günü olan hafta |
| K4 | tekilleştirme | EVET | Her bölge tek madde; bölge kimliği tekil (bolgeler_oku); görünümler ayrı sütunda; ortanca kullanılır |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş / sonrası yok; betimleme |
| K6 | veri birimi | EVET | Çarpan doğrulama mumlarından, dört oran ve mumlar arası %0,7 ayrışma reddi (öz sınama, test); BIST bant adımı sınaması; düzeltme izi (> %25 gün) listesi; B02 çarpanı 0,5164104 (1 mum, dört oran yayılımı 2,4e-8; hacim farkı %0,001); bant adımı 2024-09-09'dan itibaren tutuyor, öncesi yuvarlanmadı |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; bölgeler Cemal'in verdikleri; paket aynen |
| K8 | örneklem ve dönem | EVET | n = bölge sayısı (2): kural çıkarılmaz, dil betimleme / aday; ortak kural yalnız 'uçta' betimlemesi |
| K9 | ön kayıt | EVET | Kurallar aynen, yorum kararları, kod sha bu dosyada; kos ön kaydın commit'li / değişmemiş olduğunu, kod ve içe aktarılan kod sha'larını ve kontrol kapısını denetler (on_kapi); AŞAMA 1'de kos koşmadı |
| K10 | ayrıştırma | EVET | V_BIST.pkl sha; ekran mumu (B02 15 Kas haftası) Qwen CSV'de birebir (test); Qwen CSV geri okunup çerçeveyle eşit (veri_komut); bölge şeması denetimi (bolgeler_oku) |
| K11 | yeniden üretim | EVET | Öz sınamada haftalık toplama ve elle özet elle hesapla; olc = BB.g_ozellik / A1.ozellik birebir; kos'ta B01 günlük G'leri col_binbn_betim sonucuyla eşitlik kapısı; koşu sonrası >= 2 hücre bağımsız kodla |
| K12 | ifade | EVET | 'iz / anlamlı / tuttu' yok; etiketler yalnız 'BÜTÜN TARİHLİ ÖRNEKLERDE UÇTA / KISMEN' (betimleme); rapor yalnız sayı |
| K13 | süreç | EVET | Çakışma kapısı _cakisma_kontrol_bl; saklı sınav yolu kapalı, ağ / süreç modülü yok (test); CEMAL_BOLGELER.json yalnız okunur (test); defter dosyalarına dokunulmadı (test); Qwen dosyası repo içine yazılamaz (test); commit / push yok; kod değişirse çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; betimleme |

- Kod: arastirma_cikti/col_qwen/col_bolge_betim.py
- Kod sha256: `365b1eece44ec829bdbf64ea1a694e0edc25ead5e101e3827c93b0c1cb5a3f81`
- İçe aktarılan (değiştirilmez; kos denetler): col_binbn_betim.py `71705a3502dbdb229faa459d6b40f6daea71e30d2cd0930c089921a9bc30555b`; col_kural_a1.py `abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40`; col_qwen_kesif / 2 / 3 / 4 (col_kural_a1.A1_KOD_SHA); paket col_qwen_kesif.QK_PAKET_SHA; V_BIST.pkl `bbd09faa33fc5d1350c72fdfd038962e8079f950b5ae6eddc19c1efa881b1f51`.
