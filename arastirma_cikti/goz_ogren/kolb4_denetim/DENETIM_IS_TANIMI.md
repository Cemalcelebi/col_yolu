# Bağımsız denetim: ABD'de "makine işareti + temel" kuyruk ölçümü (kör yeniden hesap)

Sen bağımsız denetçisin. Aşağıdaki tanımı HAM VERİDEN kendi kodunla hesapla. Başkasının kodunu ya da sonucunu OKUMA:
/home/claude/col_yolu altındaki hiçbir dosyayı açma (özellikle arastirma_cikti/goz_ogren/, IZ_KARNE.py, IZ_DEFTERI.md, CLAUDE.md). Yalnız bu klasör (/tmp/b4_denetim) ve aşağıdaki üç veri dosyası. Kodunu ve çıktını /tmp/b4_denetim içine yaz. Git'e, deftere dokunma. Yorum / öneri yazma; yalnız sayılar.

## Veri
- /tmp/veri/V_ABD.pkl : pickle; dict sembol -> DataFrame (tarih indeksli; Open, High, Low, Close, Volume; düzeltilmiş fiyat). pandas 3 ile yazılı. Hacmi 0 olan mumları at. En az 320 mumu olmayan hisseyi at.
- /tmp/veri2/k31_fin.pkl : DataFrame; sütunlar sembol, filed (SEC bildirim günü), ocf_ceyrek (son çeyrek işletme nakit akışı), pay_yil (yıllık pay artışı, oran), pist (nakit pisti, çeyrek) ve başkaları.
- /tmp/b4_denetim/isaretler_abd_gunluk.csv : tur, sembol, olay_gunu, puan, karar. OLAY = tur == 'olay' ve karar == 1 ve olay_gunu 2021-06-01 .. 2026-05-31. Bütün satırlar (tur ne olursa olsun) 'makine işareti' sayılır (eş seçiminde kullanılır).

## Tanımlar
- Bantlar (puan): A >= 0.977 ; B 0.9533 <= puan < 0.977 ; C 0.936 <= puan < 0.9533.
- Temel (olay gününde bilinen): hissenin filed <= olay günü ve filed >= olay günü - 200 takvim günü olan EN SON bildirimi. İYİ = ocf_ceyrek > 0 VE pay_yil <= 0.05 (pay_yil boşsa İYİ değil). KÖTÜ = ocf_ceyrek < 0 VE (pay_yil > 0.20 YA DA pist < 8). Öteki = ARA. Bildirim yoksa YOK.
- Giriş = olay gününden sonraki ilk mumun açılışı (g).
- r60 = (olay gününden sonraki 61. mumun kapanışı; yani giriş mumu 1. mum sayılırsa 60 mum SONRAKİ mumun kapanışı: indeks i olay günü ise Close[i+60]) / g - 1.
- İkiye katlama (k2) = girişten itibaren 250 mum içinde (i+1 .. i+250) herhangi bir High >= 2 x g. Yarıya inme (y) = aynı pencerede herhangi bir Low <= 0.5 x g. 250 mum dolmuyorsa bu iki ölçü o olay için boş.
- Tepeden düşüş dd = Close[i] / (son 250 mumun en yüksek kapanışı; en az 60 mum) - 1.
- Oynaklık: iki yazım, AYRI AYRI raporla: sg60 = ln(son 60 mumun günlük kapanış getirisi std'si; en az 40 mum) ; sg250 = aynı, 250 mum (en az 166).
- EŞ: aynı olay gününde mumu olan, temeli İYİ, son 30 takvim gününde (olay günü dahil) hiçbir makine işareti OLMAYAN, olayın kendisi olmayan hisseler; dd, r60 ve oynaklığı dolu olanlar. Bunlar içinde ((dd farkı / o günün aday dd std'si)^2 + (oynaklık farkı / o günün aday oynaklık std'si)^2) en küçük 10 hisse. Olayın eş değeri = 10 eşin ortalaması (r60, k2, y ayrı ayrı; boşlar atlanır). 10'dan az aday varsa olay ölçülmez.
- Güven aralığı: olaylar ay (YYYY-AA) kümelerine ayrılır; aylar yerine koyarak 2.000 kez yeniden çekilir; %2,5 ve %97,5.

## İstenen tablo (her bant A, B, C x her oynaklık yazımı sg60, sg250 x temel İYİ ve KÖTÜ)
n (r60'ı ve eşi dolu olay) ; n250 (k2'si ve eş k2'si dolu olay) ; tekil hisse sayısı ; olay k2 payı ; eş k2 payı ; fark ve aralığı ; olay y payı ; eş y payı ; fark ve aralığı ; r60 farkı ortalaması ve aralığı, ortancası, eşini geçen pay, en büyük 10 fark çıkarılınca ortalama ; hisse başına İLK olayda k2 payı / eş k2 payı ; yıllara göre (olay yılı) n, k2, eş k2, y, eş y.
Ayrıca: bant başına olay sayısı ve temel sınıfı sayımı (İYİ / ARA / KÖTÜ / YOK).

## Çürütme kolları (yalnız temel İYİ; A ve B; sg250)
1. Olay yılı 2025 çıkarılınca k2 farkı ve aralığı.
2. Eş sayısı 10 yerine 30.
3. Giriş fiyatı < 5 $ olan olaylar çıkarılınca (düzeltilmiş fiyatla; not düş).
4. Eşleme üç değişkenle: dd, sg250 ve ln(son 60 mumun ortalama Close x Volume değeri).
5. Sahte olay: her temeli İYİ olayın yerine aynı gün, temeli İYİ, işaretsiz rastgele bir hisse (tohum 7; 200 tekrar): k2 farkının (sahte - eşi) tekrar ortalamalarının ortalaması ve %2,5 / %97,5'i (cetvel yanlı mı).

## Teslim
- /tmp/b4_denetim/denetim.py , /tmp/b4_denetim/denetim_sonuc.json (bütün sayılar) ve /tmp/b4_denetim/DENETIM_RAPOR.md (tablolar; 'HATA' başlığı altında veri / tanım kuşkuları; yorum yok).
- Kendi sağlaman: rastgele 3 olayda giriş, r60, k2, y'yi elle (ham fiyat satırlarını basarak) doğrula ve rapora koy.
- Dönüş mesajın kısa olsun: dosya yolları + A ve B bandı, İYİ, sg250 için k2 / eş k2 / fark [aralık], y farkı [aralık], n250 + beş çürütme kolunun birer satırı.
