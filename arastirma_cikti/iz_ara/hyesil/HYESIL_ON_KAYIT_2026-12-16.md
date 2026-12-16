# HAFTALIK BÜYÜK YEŞİL MUM — ÖN KAYIT (16 Aralık 2026)

Yazan: ana model. Sonuç görülmeden yazıldı. Cemal'in sözü (16 Aralık 2026 13:57): "büyük yeşil mumun bitişinden sonra gelen mum ya fitille ya da gövde ve fitille o yeşil mumdan daha yukarı çıkar; bu yeşil mum HAFTALIK olmalı ve genelde kırmızı veya küçük mumlardan sonra gelen büyük yeşil mum olmalı; kârı boş ver, önce hipotezin doğruluğunu test edelim; yükseliş trendi olan hisse yükselir, trene zamanında binmek gibi."

## Soru (kâr değil, doğruluk)
S1: Küçük / kırmızı mumlardan sonra gelen büyük yeşil haftalık mumdan sonraki hafta, o mumun kapanışının (ve en yükseğinin) üstü görülüyor mu? Kaçında?
S2: Bu pay, (a) sıradan haftalardan, (b) öncesi küçük / kırmızı OLMAYAN büyük yeşil haftalardan, (c) aynı hafta aynı oynaklık dilimindeki öteki hisselerden yüksek mi?
Uyarı (önceden): 'sonraki haftanın en yükseği > bu haftanın kapanışı' her hafta için zaten sık olur; bu yüzden pay tek başına yazılmaz, kontrolle birlikte ve oynaklık birimli eşiklerle yazılır.

## Veri
ABD (karar) ve BIST (bilgi): islenmis-veri dalı V_ABD.pkl, V_BIST.pkl (günlük; bölünme düzeltmeli). Haftalık mum = takvim haftası (Pzt - Cum): O = ilk gün açılışı, H / L = uç, C = son gün kapanışı; en az 3 işlem günü olan haftalar. Dönem 2014 - 31.08.2026 (fon krizi kesiği; sonuç penceresi kesiği aşan olay ölçülmez). Fiyat >= 1 (yerel para), son 26 haftanın ortanca günlük işlem değeri ABD >= 1 M$, BIST >= 5 M TL (o gün bilinen veriyle). Yalnız yaşayan hisseler: sınır olarak yazılır.

## Tanımlar (Cemal'in sayısı yok; değerler ana modelin, sabit)
- S = hissenin önceki 26 haftasının haftalık boy (H-L)/C ortancası (sinyal haftası hariç).
- BÜYÜK YEŞİL hafta: C > O; boy >= 1,5 x S; gövde (C-O) >= boyun yarısı.
- ÖNCESİ SAKİN: önceki 3 haftanın her biri ya kırmızı (C < O) ya küçük (boy <= 0,75 x S).
- SİNYAL = BÜYÜK YEŞİL VE ÖNCESİ SAKİN. Duyarlılık (bilgi): büyüklük 1,25 / 2,0; önce 2 / 4 hafta.
- Tekilleştirme: aynı hissede ardışık sinyaller ayrı olay; aynı hafta bir hisse bir olay.

## Ölçüler (sinyal haftası kapanışı C0, en yükseği H0; sonraki haftalar 1..4)
- A1: H1 > C0 (Cemal'in cümlesi, en gevşek). A2: H1 > H0. A3: C1 > C0. A4: max(H1..H4) > H0.
- Oynaklık birimli: U1 = (H1 - C0)/C0 / S; U4 = (max H1..4 - C0)/C0 / S; D1 = (L1 - C0)/C0 / S; D4 aynı, en düşük. Paylar: U1 >= 0,5; U4 >= 1,0; D4 <= -1,0; 'önce +1 S mi önce -1 S mi' (4 hafta, günlük yol; aynı gün ikisi = belirsiz).
- Getiri bilgi satırı: C4/C0 - 1 ortanca ve ortalama.

## Kontroller
- K0 sıradan: aynı evrenin bütün uygun hafta-hisseleri.
- K1 öncesi sakin OLMAYAN büyük yeşil haftalar.
- K2 eş: aynı hafta, aynı pazarda, S beşte biri aynı, sinyali olmayan hisseler (olay başına hepsinin ortalaması).
- K3 plasebo: her olay yerine aynı hafta aynı S beşte birinden rastgele sinyalsiz hisse, 200 tekrar; plasebo farkı sıfıra yakın olmalı.

## Karar (ABD; önceden yazılı)
Birincil: A2 payı farkı (sinyal - K2) ve U4 >= 1,0 payı farkı (sinyal - K2); hafta kümeli (ay) bootstrap %95.
- DOĞRU (göreli): iki farkın da alt ucu > 0 ve 2014-19 ile 2020-26 alt dönemlerinde işaret aynı.
- DOĞRU AMA SIRADAN: sinyalde pay yüksek, ama K2 farkı aralığı 0'ı içeriyor (büyük yeşil mumdan sonra yukarı görülür, sıradan haftadan fazla değil).
- YANLIŞ: farkın üst ucu < 0.
D4 <= -1,0 payı ve 'önce -1 S' payı aynı satırda yazılır (iki kuyruk). K1 karşılaştırması 'öncesi sakin şartı katkı veriyor mu' sorusunun yanıtıdır. Mutlak paylar da yazılır. En fazla ADAY; kâr / portföy hesabı YOK.

## Kontrol listesi (K1 - K14 kısa)
Kontrol grubu aynı hafta aynı dilim (EVET); geleceğe bakma: S ve likidite yalnız geçmişten, kesme testi 200 karar (EVET); geçerli bar: hacim > 0, >= 3 gün (EVET); tekilleştirme yazılı (EVET); giriş fiyatı: ölçü C0'a göre, kâr hesabı yok (UYGULANMAZ); veri birimi yerel para (EVET); hayatta kalma: yalnız yaşayanlar, sınır (EVET, yazıldı); iki dönem (EVET); ön kayıt bu dosya (EVET); ayrıştırma (UYGULANMAZ); yeniden üretim: ana model satır dosyasından en az iki hücre (EVET); ifade: 'doğru / sıradan / yanlış' tablosu (EVET); süreç: defter dosyalarına alt ajan dokunmaz (EVET); boyut (UYGULANMAZ).
