# İŞ TANIMI / ÖN KAYIT: '+%20 hedefte sat' kuralına STOP ve 'zararı durduran iz' (10 Aralık 2026)

Cemal'in sözü (10 Aralık 2026): "Main'e al, +%20 hedef + bir yıl stopunu da ölç diyeceğim ama bu çok aptalca
geliyor bu zararı durduran ilaki izler var stop koymak önemli".

SORU: 'dipte al, +%20'de sat' kuralında (Ç398; stop yok: 7 alımdan biri hedefe hiç varmıyor, yuvayı tutuyor) zararı
durduran bir stop / işaret var mı? Hangisi dönmeyecek işlemi keser, hangisi dönecek olanı da keser; 1.000 $ ne olur?

ETİKET SINIRI (sonuçtan önce): ABD 2014 - Ağustos 2026 bu kural ailesi için AÇIK veridir (stopsuz +%20 hedefin
2021 - 24 sonucu görüldü; Ç388'de 13 stop 'üst bantta sat' çıkışına eklenip görüldü). Bu yüzden sonuç en fazla
ADAY'dır; iz için yeni veri (ileri test Eylül 2027) ve batan şirketli veri gerekir. Veride batan şirket YOK.
Avrupa bu ölçümde koşulmaz (Bollinger ailesi için açıldı; grup bayrakları yok).

## Veri ve taban (değişmez)
- Panel, likit evren, bantlar, sinyal: para_denetim/hedef20.py ile AYNI (PA.pa_panel, B7.b7_hl_yukle, B7.b7_bant,
  B7.b7_temas "C1", B7.b7_ham_sinyal, B7.b7_satir_sinir). Giriş g = sinyal günü t'nin ertesi panel satırı, fiyat AO[g].
- Hedef hd = AO[g] x 1,20 (limit). Yeniden giriş kuralı Ç394 (yalnız satıştan sonraki sinyal; sinyali doğuran alt
  temas satış gününden sonra). x3 veri temizliği aynen (sinyal gününden çıkış gününe x3 günü olan işlem atılır).
- Gruplar hedef20.py `etiketle` ile aynı (TUM, KAPI, KALITE, TEMEL, ISARETLI; sinyal gününden en çok 35 gün önceki ay
  sonu satırı). ANA GRUP = KAPI.
- Para: Ç393 V1 (1.000 $; alım 100 $; 10 yuva; maliyet %0,2; PA.pa_sim; 200 kura sırası, tohum PA_TOHUM_TABAN + k).

## Kollar (her kol = +%20 hedef + TEK stop; grup düzeni)
Gün içi sıra (stop EMRİ taşıyan kollar: F, V, BE), geçerli bar d'de, sl = stop seviyesi:
 1. d > g ve AO[d] >= hd  -> hedef, dolum AO[d]
 2. d > g ve AO[d] <= sl  -> stop, dolum AO[d] (boşluklu açılış)
 3. Lf[d] <= sl           -> stop, dolum sl   (aynı gün hedef de görülmüşse ÖNCE STOP sayılır; ihtiyatlı)
 4. Hf[d] >= hd           -> hedef, dolum hd
 Giriş günü (d = g) 1 ve 2 atlanır. Gün içi dolumda u = d, x = u + 1 (para ertesi gün), kilit = u.
Kapanışla tetiklenen kollar (D, B, N60, Z, K): gün içinde önce hedef (1 ve 4); satılmadıysa ve o günün kapanışında
 şart sağlandıysa SONRAKİ geçerli barın açılışında satılır (dolum AO[xo]; x = xo; kilit = xo - 1). Satış günü xo'da
 açılıştan önce başka şey olmaz.
- NOSTOP: stop yok (Ç398 H20; karşılaştırma tabanı).
- F10, F15, F20, F30 (fiyat stopu): sl = AO[g] x (1 - p), p = 0,10 / 0,15 / 0,20 / 0,30.
- V1, V2 (oynaklığa göre stop): sl = AO[g] x (1 - min(0,60; k x oyn60[t] x kök(20))), k = 1 / 2.
- D (dip bozuldu): dl = t-5 .. t satırlarındaki geçerli barların en düşük Lf'si; ACf[d] < dl -> ertesi açılış sat.
- B (alt bandın altında kapanış): ACf[d] < ALT[d] -> ertesi açılış sat.
- N60 (yeni 60 günlük dip): ACf[d] < d-60 .. d-1 satırlarındaki geçerli barların en düşük ACf'si (en az 40 geçerli
  bar; yoksa şart yok) -> ertesi açılış sat.
- Z20, Z40, Z60, Z120, Z250 (süre stopu): g + n - 1. satırın sonuna kadar hedef yoksa, satırı >= g + n olan ilk
  geçerli açılışta sat. (Z250 Cemal'in 'bir yıl stopu'; 'aptalca' dediği kol, karşılaştırma için.)
- BE (başa baş): Hf[d1] >= AO[g] x 1,10 görülünce ERTESİ günden itibaren sl = AO[g] stop emri (gün içi sıra).
- K (kaçınma işareti çıktı): hissenin ay sonu satırlarında tarihi >= giriş günü olan ve ISARETLI (ters bölünme /
  geç bildirim / piyasa değeri < 50 M$) çıkan ilk satır; tarihi o satırdan SONRA olan ilk geçerli açılışta sat.
  Ay sonu satırı olmayan hissede stop yok.
Toplam 16 stop kolu + NOSTOP.

## Aşama 1: EĞİTİM (seçim) - yalnız 2015-01-02 .. 2019-12-31
KAPI grubu, SÜREN hesap, 200 kura. Her kol için: son para ortancası [5.; 95. yüzdelik], en derin düşüş ortancası,
kura sırası eşli NOSTOP'u geçme payı; işlem düzeyi (giriş 2015 - 19): n, stoplanan pay, kapanan işlem getirisi
ortalama / ortanca. İKİ SEÇİM (ikisi de mühürlenir):
- SEC_PARA = son para ortancası en yüksek kol (NOSTOP yarışır; eşitlikte listede önce gelen).
- SEC_KORUMA = son para ortancası >= NOSTOP'unki olan stop kolları içinde en derin düşüş ortancası en küçük olan;
  böyle kol yoksa en derin düşüşü en küçük stop kolu.
Çıktı: para_denetim/hedef_stop_secim.json (iki seçim + 17 kolun eğitim tablosu). Bu aşamada 2020 ve sonrası girişli
hiçbir sayı BASILMAZ / YAZILMAZ. MÜHÜR: ana model secim dosyasını commit eder; `sinama` komutu, secim dosyası git'te
kayıtlı ve çalışma kopyası HEAD ile aynı değilse DURUR.

## Aşama 2: SINAMA (ikinci bakış) - mühürden sonra, tek kez
Bütün kollar (şeffaflık), KAPI: süren hesap 2021-01-04 .. 2024-12-31 ve 2015-01-02 .. 2024-12-31: ortanca [5; 95],
en derin düşüş, eşli NOSTOP'u geçme payı, sonda açık pozisyon / 250 günden eski pozisyon sayısı; işlem düzeyi
(giriş 2021 - 24 ve 2015 - 24): stoplanan pay; stoplananlarda STOP YANLIŞ KESTİ (stopsuz bırakılsa stop gününden sonraki
250 satırda hedefe varacaktı) / GEÇ (250'den sonra varacaktı) / DOĞRU KESTİ (panel sonuna kadar varmayacaktı) payı;
getiri ortalama / ortanca; -%20 ve altı pay.
İki SEÇİLEN kol için ek: beş grup; her yıl baştan 2015 .. 2024; yanında NOSTOP, aynı grubu beklemek, 'üst bantta sat'
(temel_genis_sonuc.json, hedef20_sonuc.json); RASTGELE GİRİŞ, AYNI ÇIKIŞ kontrolü (KAPI; 5 çekim; tohum 20261210;
işlem düzeyi: getiri ortalama / ortanca, stop payı); DUYARLILIK: (i) aynı gün stop + hedef görülünce önce hedef,
(ii) hedef dolumu hep tam hedeften.
ERKEN UYARI TABLOSU (bilgi; NOSTOP işlemleri; KAPI ve TUM; giriş 2015 - 24): girişten 10 ve 20 satır sonra hâlâ açık
işlemlerde kâğıt getiri dilimi (<= -%20; -%20 .. -%10; -%10 .. 0; 0 .. +%10; > +%10) x {n; sonraki 250 satırda hedefe
varan pay; panel sonuna kadar hiç varmayan pay}.

## Karar (yalnız iki seçilen kol; KAPI; süren 2021 - 24; sonuçtan önce yazılı)
a = kura sırası eşli, kolun son parası NOSTOP'unkinden büyük olan sıra payı >= %90
b = son parası 'aynı grubu beklemek'ten (KAPI 2021 - 24: 1.122 $) büyük olan sıra payı >= %90
c = en derin düşüş ortancası NOSTOP'unkinden küçük VE 'her yıl baştan' 2022 ortancası NOSTOP'unkinden (426 $) büyük
| a | b | c | etiket |
|---|---|---|---|
| E | E | E / H | ADAY (ileri test gerekir) |
| E | H | E | STOP İYİLEŞTİRİYOR VE KORUYOR; BEKLEMEYİ GEÇMİYOR (kullanılabilir değil) |
| E | H | H | STOP PARAYI ARTIRIYOR, KORUMUYOR; BEKLEMEYİ GEÇMİYOR |
| H | E / H | E | DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR |
| H | E / H | H | STOP İYİLEŞTİRMİYOR |
Seçilen kol NOSTOP ise: 'EĞİTİMDE HİÇBİR STOP STOPSUZU GEÇMEDİ' yazılır, sınama tablosu yine basılır (bilgi).
Çoklu bakış: 16 kol denendi; yalnız seçilen iki kol hüküm taşır; öteki kolların 2021 - 24 sayıları BİLGİ'dir ve
'en iyi kol' diye sonradan seçilmez.

## Mekanik denetimler (koşunun içinde; geçmeden ölçüm yok)
1. NOSTOP kolu $SCR/denet_para/h20/islem_H20.parquet tablosunu (17.966 işlem) birebir üretir (j, t, g, x, acik, r).
2. `test` komutu: her kol türü için elle hesaplanmış yapay seri (en az: F boşluklu açılışta açılıştan dolum; aynı gün
   stop + hedef -> stop; boşluklu hedef; D tetik -> ertesi açılış; Z(n) satırı; BE ertesi gün etkin; K olay satırı;
   V tavanı 0,60; N60 en az 40 bar).
3. KESME: panel R satırında kesilince (üç ayrı R) çıkışı < R - 1 olan işlemler tam koşudakilerle birebir aynı.
4. `IZ_KARNE.ik_kontrol_kapisi(<bu dosya>)` egitim ve sinama başında çağrılır.

## Dosyalar
- Kod: arastirma_cikti/iz_ara/para_denetim/hedef_stop.py (komutlar: test / egitim / sinama). hedef20.py işlevleri
  içe aktarılarak kullanılır; mevcut hiçbir dosya DEĞİŞTİRİLMEZ.
- Çıktı: para_denetim/hedef_stop_secim.json, para_denetim/hedef_stop_sonuc.json, IZ_ARA7_HSTOP_RAPOR.md; işlem
  tabloları yalnız $SCR/denet_para/hstop/ altında (repoya girmez).
- YASAK: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/, üretim zinciri dosyaları;
  commit / push (ana model yapar); /root/.kasa; ağ indirmesi yok.
- Rapor başlıkları zorunlu: KONTROL LİSTESİ, HATA (bulunan her hata ayrı satır), tablolar, sınırlar.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | NOSTOP aynı giriş; rastgele giriş + aynı çıkış kontrolü; aynı grubu beklemek; kura eşli karşılaştırma |
| K2 | geleceğe bakma | EVET | stop kararı yalnız o güne kadarki bar; KESME denetimi (madde 3); ay sonu satırı tarihi < satış günü |
| K3 | geçerli bar | EVET | bütün tetik ve dolumlar gec[d, j] geçerli barlarda; hedef20.py ile aynı kapı |
| K4 | tekilleştirme | EVET | hisse başına aynı anda tek işlem (makine kilidi); ortalama yanında ortanca yazılır |
| K5 | giriş fiyatı | EVET | giriş sinyalden sonraki panel satırı açılışı AO[g]; kapanış tetikli stop ertesi açılıştan |
| K6 | veri birimi | EVET | tek kip düzeltilmiş seri (AO, ACf, Hf, Lf); x3 veri temizliği aynen |
| K7 | hayatta kalma | EVET | veride batan şirket yok: raporda ve her zarar sayımında yazılır; stopun faydası eksik ölçülür |
| K8 | örneklem ve dönem | EVET | eğitim 2015-19 seçim, 2021-24 ikinci bakış; 16 kol sayısı yazılı; yalnız iki seçilen kol hüküm taşır |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit; seçim mühürü commit; sinama kapısı git denetimli |
| K10 | ayrıştırma | UYGULANMAZ | yeni ham kaynak ayrıştırılmıyor; panel ve ay sonu satırları önceki işlerde denetlendi |
| K11 | yeniden üretim | EVET | NOSTOP = islem_H20 birebir; ana model seçilen kol + bir kol için bağımsız gün gün makineyle yeniden üretir |
| K12 | ifade | EVET | etiket tablosu önceden yazılı; açık veri: en fazla ADAY; öneri dili yok |
| K13 | süreç | EVET | mevcut dosya değişmez; yasak dosya listesi; gizli bilgi yok; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil; DGXX / COLL / JBS için öneri ya da çıkış çağrısı yazılmaz |
