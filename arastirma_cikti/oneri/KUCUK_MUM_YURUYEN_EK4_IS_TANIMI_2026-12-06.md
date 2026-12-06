# EK İŞ TANIMI 4 (DÜZELTME-4): POZ-2 sözlü beklentisinin yazımı - 6 Aralık 2026 gece

Ana iş tanımı ve ek 1 - 3 değişmez. DEDEKTÖR DEĞİŞMEZ (YK3: G2', G3, G4 gövde <= 2,50 x S; en uzun pencere). Bu ek yalnız bir sentetik beklentinin yazımını düzeltir ve bir sıkı vaka ekler. `kos` sonucu görülmedi (test EXIT 1 olduğu için koşmadı).

## Neyi neden yanlış bulduk
EK2'deki POZ-2 beklentisi "kutu başlangıcı yatay bölgenin içinde; yükselen kısmı içine almaz" idi. Bu, kapının kendi payıyla ÇELİŞİYOR (ana modelin test yazım hatası): yatay bandın gövde yüksekliği 1,50 x S, kapı 2,50 x S; aradaki 1,00 x S'lik pay, 'en uzun pencere' kuralıyla komşu küçük mumlu haftalardan floor(1,00 / 0,35) = 2 tanesini kutuya katar. Kutu yine 2,50 x S'ten alçak, yani tanımın kendi ölçüsüyle 'yüksek' değil. Beklenti kapının eşiğiyle aynı ölçüde yazılmalıydı. Bu bir gevşetme değildir: aşağıdaki POZ-2b payın olmadığı durumda sıfır hafta ister.
[Cemal'in gözü kutunun başına bir iki yaklaşma haftasını katıyor mu, bilinmiyor; işaretlerinden okunacak. Kutu başını ayrı kuralla kırpmak ya da eğim kapısı eklemek Cemal'in sözünde yok; EKLENMEDİ.]

## Beklentiler (ANA eşikte TUTMAK ZORUNDA)
- POZ-2 (aynı seri): kutu BULUNUR; kutunun gövde yüksekliği <= 2,50 x S; kutu yükselen basamağın EN ÇOK floor((2,50 - yatay bandın gövde yüksekliği) / haftalık gövde adımı) haftasını içerir (bu seride 2); basamağın kalan haftaları (en az 12) kutu dışındadır; kutunun son haftası yatay bölgenin içindedir.
- Yeni POZ-2b (pay yok): aynı kuruluş, yatay bandın gövde yüksekliği 2,40 x S (pay 0,10 x S < bir basamak adımı) -> kutu BULUNUR ve başlangıcı yatay bölgenin İÇİNDEDİR (basamaktan SIFIR hafta).
- Öteki bütün beklentiler (POZ, NEG-i .. v, POZ-3) aynen.

## Sonra
test (EXIT 0) -> kos -> bağımsız iki hücre -> rapor (EK2 + EK3 rapor ekleri) -> KM_SCR/yuruyen/BITTI_YURUYEN3.md. PDF yok. Yasaklar aynen.
