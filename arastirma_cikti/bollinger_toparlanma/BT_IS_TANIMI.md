# BOLLINGER TOPARLANMA KALIBI — TESPİT VE KÖR ONAY SETİ (2 Aralık 2026)

Cemal (2 Ara; DGXX aylık grafiğinde iki işaretle): "Sürekli düşen hissenin toparlanması benzerlik gösteriyor: önce fiyat Bollinger alt bandının birazcık üstünde, banda değmeden (bant sıcak soba gibi) bekliyor ve bandın sıkışmasını bekliyor; sıkışmayla fiyat üst banda gidiyor (1); sonra alt banda dokunuş (2); sonra üst bant ile orta arasında git-gel ile yükseliyor." Sonra: "aylık çok büyük, bekleyemem; haftalık ve günlükte de oluyor, onları ölç." İşaretli grafik: arastirma_cikti/goz_tespit/CEMAL_bollinger_toparlanma_DGXX_20261202.jpg (bak).

BU İŞTE GETİRİ / SONRASI HESABI YOK. CLAUDE.md 'Tespit geçerliliği' sırası uygulanır: (1) tespit kodu, (2) sentetik artı / eksi testler, (3) bulunan bölgelerin kalıpla karşılaştırması (ana model yapar), (4) Cemal'in kör görsel onayı; sonrası ölçümü ancak ondan sonra, ayrı iş.

## Kesin kurallar
- YASAK DOSYALAR (dokunma): IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, arastirma_cikti/kural_defteri/, arastirma_cikti/goz_tespit/ ve arastirma_cikti/kurum_yontem/ altındaki mevcut dosyalar, mevcut bütün modüller ve testleri (yalnız import). GT11 / GT12 anahtar ve seçim dosyalarını AÇMA. `git add -A` / `commit -a` yasak; yalnız kendi dosyalarını adıyla ekle; commit mesajının gövdesine model adı yazma.
- Veri: `import MUM_IZI as MI, GOZ_TESPIT as GT; V = MI.mi_veri('ABD', GT.GT_YOL['acik'])['V']` (sembol -> günlük DataFrame Open/High/Low/Close/Volume; <= 2022-12-31; hacmi 0 / yüksek = düşük günler atılmış). YALNIZ ABD (BIST verisi bozuk: kullanma). Haftalık mum = günlüğün cuma bitişli haftaya toplanması (Open ilk, High en yüksek, Low en düşük, Close son, Volume toplam).
- Olayın SON barı t'den sonraki hiçbir bar okunmaz, çizilmez, kaydedilmez (testle kanıtla: t sonrası barlar değişince tespit ve sayfa değişmez).
- Kod: yeni tek dosya `BOLLINGER_TOPARLANMA.py` (repo kökü; KURAL_MOTORU düzeni, tam hata yakalama, loglama, çakışma kapısı) + `test_bollinger_toparlanma.py`. Komutlar: `tara` (ABD, günlük ve haftalık olay listesi), `sentetik`, `set` (kör set PDF + mühürlü anahtar + ana model için levha).

## Tanım (zaman diliminden bağımsız, bar sayısıyla; parametreler tek ayar sözlüğünde, SABİT)
Bollinger: 20 bar ortalama (orta bant), 2 standart sapma. %B = (Close - alt) / (üst - alt). Genişlik = (üst - alt) / orta.
- ÖN KOŞUL (düşmüş hisse): SOBA'nın ilk barındaki Close, önceki 250 bar (günlük) / 104 bar (haftalık) en yüksek High'ın en çok yarısı (düşüş >= %50).
- A. SOBA: art arda en az 8 bar; bu barların HİÇBİRİNDE Low alt banda değmiyor (Low > alt bant); barların en az %75'inde %B <= 0,40 (fiyat bandın alt kısmında, alt banda yakın); SOBA'nın son barında genişlik, SOBA başından önceki 20 barın en büyük genişliğinin en çok 0,70'i (bant sıkışmış). SOBA, bu şartlar bozulana ya da (1) gelene kadar uzar.
- 1. ÜST BANDA GİDİŞ: SOBA'nın bitiminden sonraki en çok 10 barda High >= üst bant olan ilk bar (b1). Arada Low alt banda değerse kalıp bozulur.
- 2. ALT BANDA DOKUNUŞ: b1'den sonraki en çok 30 barda Low <= alt bant olan ilk bar (b2). b2'de ve b1..b2 arasında Close, SOBA'nın en düşük Low'unun altına inerse kalıp bozulur (dip korunmalı).
- 3. SİNYAL: b2'den sonraki en çok 15 barda Close > orta bant olan ilk bar = t (olayın son barı). Yoksa olay yok.
- Hisse başına olaylar çakışmasın (bir olayın [SOBA başı, t] aralığı ötekiyle kesişmesin; önce gelen tutulur). t <= 2022-12-31 ve t'den sonra en az 15 bar veri kalmalı (ileride ölçülebilsin diye; yalnız indeks sayılır, fiyat okunmaz). Likidite: t'de önceki 20 bar ortalama işlem değeri >= 500 bin dolar (haftalıkta 2,5 milyon) ve Close >= 1.

## Sentetik testler (test dosyasında; eşikler önceden)
- ARTI: kalıbın gömüldüğü yapay seriler (en az 30 farklı tohum; günlük ve haftalık uzunlukta): yakalama >= %80.
- EKSİ (her biri en az 30 seri; kabul <= %10): (a) soba yok: beklerken alt banda dokunan seri + aynı (1), (2), (3); (b) soba ve (1) var, (2) yok (alt banda dönmeden yükselen); (c) (2)'de dip kırılan; (d) sıkışma yok (genişlik daralmıyor); (e) rastgele yürüyüş (gerçek hisse oynaklığına benzer). Rastgele yürüyüşte bulunma sıklığı ile gerçek verideki sıklık raporlanır (bar başına olay); rastgelede gerçektekine yakın çıkıyorsa 'dedektör ayırt etmiyor' diye AÇIKÇA yaz.

## Tarama ve kör set
- `tara`: ABD, 2016-01-01 .. 2022-12-31 arası t'ler; günlük ve haftalık ayrı; çıktı /root/.kasa/ham/bollinger_toparlanma/bt_olay.pkl (zaman dilimi, sembol, SOBA başı / sonu, b1, b2, t indeksleri ve tarihleri, ölçüler: düşüş, soba uzunluğu, sıkışma oranı, b1-b2 arası bar); sayım tablosu (zaman dilimi x yıl; hisse sayısı) rapora.
- `set` (tohum 2921): 24 sayfalık kör PDF `arastirma_cikti/bollinger_toparlanma/BT_ONAY.pdf`: günlük 10 olay + haftalık 10 olay (rastgele; hisse başına en çok 1 sayfa; DGXX ve QMLS hariç) + 4 KONTROL (2 günlük, 2 haftalık: aynı ön koşulu ve likiditeyi sağlayan düşmüş hisselerden, kalıbın OLMADIĞI rastgele bir t; aynı çizimle, işaret konumları olarak yalnız pencere gösterilir). Sayfa sırası karışık.
- SAYFA (dikey 597,6 x 1044 pt; telefonda okunur): tek büyük mum grafiği: SOBA başından 60 bar öncesinden t'ye kadar (t SON bar; sonrası YOK); Bollinger üst / alt bant (çizgi) ve orta bant (kesik); olay sayfalarında işaretler: SOBA aralığı açık renk zemin + 'soba' yazısı, b1 üstünde '1', b2 altında '2', t'de 'S' (sinyal). Kontrol sayfalarında aynı düzen için: pencerenin ortasına yakın rastgele üç bar '1', '2', 'S' diye işaretlenir ve bir aralık 'soba' diye boyanır (Cemal kontrolü işaretten ayırt edemesin; hangi barların seçildiği anahtarda). Alt panel: hacim. Başlıkta yalnız 'Sayfa N' ve zaman dilimi ('günlük mum' / 'haftalık mum'). HİSSE ADI, TARİH, FİYAT EKSENİNDE GERÇEK FİYAT YOK (y ekseni son kapanışa göre yüzde). Altta üç işaret kutusu: '✓  kalıp bu', 'K  kısmen', '×  değil' (kutular GOZ_TESPIT kör setlerindeki gibi büyük; istersen GOZ_TESPIT'teki yardımcıları import et).
- Kapak (düz dil): Cemal'in dört adımı kendi sözleriyle; 'her sayfada kodun bulduğu soba, 1, 2 ve S işaretli; soru: bu senin anlattığın kalıp mı; arada kalıp olmayan birkaç sayfa da var; sonrası gösterilmiyor; her sayfada tek kutu işaretle'. Kapakta 'kontrol', 'rastgele' sözcükleri sayfa bazında ipucu vermeyecek biçimde genel geçsin.
- MÜHÜRLÜ ANAHTAR: `arastirma_cikti/bollinger_toparlanma/BT_onay_anahtar.json` (sayfa -> tür (OLAY / KONTROL), zaman dilimi, sembol, indeksler, tarihler; pdf sha256).
- ANA MODEL İÇİN LEVHA: /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/bt/LEVHA_1.png ve LEVHA_2.png (her birinde 12 sayfanın küçültülmüş grafiği, 4 sütun; yalnız sayfa numarası; işaretler görünür; tür YAZMAZ).
- PDF denetimi (kodla): sayfalarda sembol adı, tarih, 'KONTROL', 'OLAY', 'rastgele' geçmiyor; sayfa sayısı 25 (kapak + 24).

## Teslim ve rapor
Dosyalar: BT_IS_TANIMI.md, BOLLINGER_TOPARLANMA.py, test_bollinger_toparlanma.py, BT_ONAY.pdf, BT_onay_anahtar.json, BT_RAPOR.md (sayımlar, sentetik sonuçlar, rastgele - gerçek sıklık karşılaştırması, KONTROL LİSTESİ, HATA). Commit + push (yalnız bu dosyalar).
BANA RAPOR (kısa; anahtarın içeriğini YAZMA: hangi sayfanın olay / kontrol olduğunu bana söyleme): olay sayıları (günlük / haftalık; yıl yıl; hisse sayısı); sentetik yakalama ve beş eksi türünün kabul payları; rastgele yürüyüş sıklığı - gerçek sıklık; tanımda uygularken yaptığın yorumlar / belirsizlikler; testlerin sonucu; HATA (kendi hataların ve bu iş tanımındaki kurgu hataları); commit sha. Uzun işi arka plana atıp bekleme; ön planda koş.

## DEĞİŞİKLİK 1 (Cemal, 2 Ara)
TANIM DEĞİŞİKLİĞİ 1 (Cemal, 2 Ara, iş sürerken; hemen uygula, set üretildiyse YENİDEN üret).
Cemal'in sözü: "Üstteki Bollinger dokunuşu fitil de olur, üst üste iki üç gün dokunuş da sayılır; çok farklı dokunuşları kabul et, burada fazla titizlik yok; alt banda geri dönüşte de öyle titizlik yok."

Uygula (parametreler ayar sözlüğünde, SABİT):
1. ÜST DOKUNUŞ (1): High >= üst − 0,10 × (üst − alt) yeter (High'a göre %B >= 0,90); fitil ya da kapanış fark etmez. Art arda dokunan barlar TEK dokunuştur: b1 = ilk dokunan bar, b1s = art arda dokunuşun son barı. (2) araması b1s'den SONRA başlar ("en çok 30 bar" b1s'den sayılır).
2. ALT DOKUNUŞ (2): Low <= alt + 0,10 × (üst − alt) yeter (Low'a göre %B <= 0,10). Art arda dokunuşlar tek dokunuş: b2 = ilk, b2s = son. (3) SİNYAL araması b2s'den sonraki en çok 15 barda Close > orta bant.
3. DEĞİŞMEYENLER: SOBA şartları (soba barlarında Low > alt bant, tolerans YOK: Cemal "banda değmeden" diyor); soba sonu ile b1 arasında Low <= alt bant olursa kalıp bozulur; dip şartı (b1..b2s arasında Close soba dibinin altına inmez; fitil serbest); ön koşul, likidite, çakışmasızlık, t sonrası okunmaz.
4. SENTETİK: artı örneklere 'yakın dokunuş' (banda tam değmeyen; %B 0,90-0,99 / 0,01-0,10) ve 'çok barlı dokunuş' (2-3 bar üst üste) çeşitleri ekle (yakalama eşiği yine >= %80). Eksi (b) '(2) yok' serilerinde b1s sonrasında Low'a göre %B hiçbir barda 0,10'un altına inmesin (yoksa eksi örnek değil). Eksi kabul eşikleri aynı (<= %10); rastgele yürüyüş sıklığı - gerçek sıklık karşılaştırması yeni tanımla yeniden.
5. RAPORA HUNİ TABLOSU (günlük / haftalık ayrı): ön koşul -> soba -> (1) -> (2) -> dip korundu -> (3) -> likidite; her kapıdan sonra kalan aday sayısı. Yanına eski (tam dokunuş: High >= üst, Low <= alt) tanımla olay sayısı (yalnız sayı; set yeni tanımla).
6. SAYFA: '1' b1'in, '2' b2'nin üstünde / altında; çok barlı dokunuşta ayrıca işaret gerekmez. Set tohumu aynı (2921); PDF, anahtar ve iki levha yeni tanımla üretilir.
7. BT_IS_TANIMI.md'ye bu metni "DEĞİŞİKLİK 1 (Cemal, 2 Ara)" başlığıyla ekle; BT_RAPOR.md'de 'tanım değişikliği' diye belirt. Yasaklar aynı (defter dosyalarına dokunma, getiri / sonrası hesabı yok, anahtar içeriğini bana yazma).
