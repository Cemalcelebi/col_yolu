# EK İŞ TANIMI — HAFTALIK DESTEK v4 (YATAY BANT; ADAY) ve TARAMA, 6 Aralık 2026 (2. tur)

Yazan: ana model; betimleme (KUCUK_MUM_YATAY_BETIM_2026-12-06.md) okunduktan sonra, tarama koşusundan ÖNCE. Ana iş tanımı KUCUK_MUM_YATAY_IS_TANIMI_2026-12-06.md (Cemal'in sözü, veri, yasaklar) aynen geçerli; çelişen yerde bu EK geçerli.

## 1. Betimlemenin gösterdiği (neyi neden yanlış bulduk)
- Mevcut haftalık kural (v2) Cemal'in ESAB 1. dairesini iki Cuma'da da ELİYOR (16 Eki: K4_SAY 1, K4_MAX 1,57, KUTU4 1,61; 23 Eki: 2 / 1,58 / 1,58). Kusur kapıda: v2 her haftanın boyunu ölçüyor; zikzaklı bant haftası büyük boylu çıkıyor. Cemal'in tarifi boy değil BANT.
- Altı haftalık kutu (BANT_6) ve net kayma (NET_6) Cemal'in örneklerini ayırıyor. Olumlu: ESAB 23 Eki 1,57 / -0,20; TEHOL 6 ve 13 Ara 2024 1,01 / 0,08 ve 1,07 / 0,38; RKLB 13 ve 20 Mar 2026 1,34 / -0,83 ve 1,14 / -0,37. Olumsuz: ESAB 2. daire (4 Ara) 3,03 / 2,20; OZYSR (4 Ara) 2,49 / 2,17. Dört haftalık ölçüler ayırmıyor (OZYSR BANT_4 1,48 < ESAB 1,58; ESAB 2. daire NET_4 -0,02).
- Günlük son bölüm şartı (v3) Cemal'in üç örnek hissesinden ikisini eliyor: ESAB 1. daire (G5_MED 0,78 ve 0,94) ve RKLB (0,86; 1,30); yalnız TEHOL geçiyor.

## 2. HAFTALIK DESTEK v4 (ADAY; eşikler bu satırda sabit, sonuca göre oynanmaz)
Karar gününe kadar son 6 geçerli hafta; normal haftalık mum NH = o 6 haftadan önceki 26 geçerli haftanın haftalık boy ortancası; P = pencerenin haftalık kapanış ortancası.
 (1) BANT_6 = (6 haftanın en yükseği - en düşüğü) / P / NH <= 2,00 (bütün fiyat en çok iki normal haftalık mumluk bantta);
 (2) |NET_6| = |son haftanın kapanışı - ilk haftanın açılışı| / P / NH <= 1,00 (azar azar tek yöne kayma yok).
Günlük mumların büyük ve zikzak olması engel değildir. v2 ölçüleri (K4_SAY, K4_MAX, KUTU4) BİLGİ sütunu olur.
Bilinen cevaplar (kodun testinde; değişmez): ESAB 2026-10-23 GEÇER, ESAB 2026-10-16 KALIR (net kayma -1,41; bant henüz olgunlaşmadı), ESAB 2026-12-04 KALIR, OZYSR 2026-12-04 KALIR, TEHOL 2024-12-06 ve 2024-12-13 GEÇER, RKLB 2026-03-13 ve 2026-03-20 GEÇER. Biri tutmazsa tarama koşmaz.

## 3. Günlük son bölüm (v3) DEĞİŞMEZ; iki grup
Son 5 geçerli günün boy ortancası <= 0,75 x önceki 120 gün ve en büyüğü <= 1,50 (kucuk_mum_haftalik ile aynı fonksiyon).
- GRUP A (liste) = v4 VE v3 günlük.
- GRUP B (izleme) = v4, günlük şart tutmuyor ("bant var, günlük mumlar henüz küçülmedi"). ESAB 23 Eki ve RKLB bu gruptadır. Eşik oynatılmaz; B'nin listeye girip girmeyeceği Cemal'in kararıdır.
Gövde ölçüleri (son 5 günün gövde ortancası ve en büyüğü, %) bilgi sütunu.

## 4. Tarama (karar günü 2026-12-04; etiket 2026-12-06)
- Evren: BIST + ABD taranan havuz; havuz kucuk_mum_haftalik.py'nin kendi evren / likidite süzgecinden hesaplanır (tarihli csv'den OKUNMAZ; kod her hafta `--karar` ile koşabilmeli).
- Ayıklama: kucuk_mum_devralma.csv; kucuk_mum_haftalik'in bozuk veri / sabit fiyat süzgeçleri; son 5 günde sabit fiyat (SABIT5) işaretlenir ve teyide gider. Yatay bant ölçüsü sabit teklife yapışmış hisseleri (devralma, SPAC) öne çıkarır: BANT_6 < 0,50 olan her ad "olağan dışı dar bant" notu alır ve PDF'e ancak web teyidi "temiz" ise girer.
- Sıra: BANT_6 küçükten büyüğe (pazar pazar; A ve B ayrı).
- Rapor sayıları: pazar pazar v4 geçen, A, B; 5 Aralık v3 listesindeki 20 adın her biri için v4 sonucu (geçti / kaldı + BANT_6, NET_6); v2 bölgelerinden (BIST 15, ABD 37) kaçı v4'ten geçiyor; ESAB'ın 4 Ara satırı.
- Web teyidi: PDF'e girecek adlar (her pazar A'nın ilk 12'si + B'nin ilk 4'ü; yedek olarak sıradaki 4'er ad) içinden daha önce teyit edilmemiş olanlar (önceki teyitler KM_SCR/kucuk/sirala/teyit.json, teyit2_BIST.json, teyit2_ABD.json). Teyit dosyası biçimi (KM_SCR/kucuk/yatay/teyit_BIST.json, teyit_ABD.json): {"SEMBOL": {"durum": "temiz" | "sahte" | "teyit_edilemedi", "kaynak": "açılmış sayfanın adresi", "ilan_tarihi": "YYYY-AA-GG ya da boş", "not": "kısa"}}. "temiz" ancak en az bir kaynak sayfası AÇILIP okunmuşsa yazılır; yalnız arama sonucu varsa "teyit_edilemedi". PDF'e yalnız "temiz" adlar girer; "sahte" adlar kucuk_mum_devralma.csv'ye satır olur.

## 5. Kod
kucuk_mum_yatay.py genişletilir (çalışan test / betim kısmına dokunma): `tara --karar [--etiket] [--cikti]` ve `pdf --karar [--etiket] [--cikti]`; zincir: kontrol kapısı -> test (bilinen cevaplar dahil) -> tara; pdf teyit dosyaları olmadan çalışmaz; commit'li çıktının üzerine yazmaz (git ls-files kapısı). kucuk_mum_haftalik.py ve kucuk_mum_sirala.py DEĞİŞTİRİLMEZ (fonksiyonları içe aktarılır).

## 6. Çıktılar
- arastirma_cikti/oneri/kucuk_mum_yatay_2026-12-06.csv (yalnız v4 geçenler + 5 Aralık'ın 20 adı + ESAB; bütün ölçü sütunları, grup, ayıklama, teyit durumu, notlar).
- arastirma_cikti/oneri/KUCUK_MUM_YATAY_2026-12-06.md: başta düz dille 6-8 satır (kaç hisse bantta, A / B, dünkü 20'den kaçı kaldı, ESAB bugün neden yok, sınırlar), sonra tablolar, sonda KONTROL LİSTESİ ve HATA.
- arastirma_cikti/oneri/KUCUK_MUM_YATAY_GRAFIK_2026-12-06.pdf: kapak (kural düz dille; sayılar; "aday listesi; ölçülmüş sinyal değil; karar senin"; ESAB örneği bir satır) + GRUP A sayfaları (pazar başına en çok 12) + GRUP B sayfaları (pazar başına en çok 4; başlıkta "izleme: günlük mumlar henüz küçülmedi") + son sayfa tablo (gösterilmeyen A / B adları, dünkü 20'nin v4 sonucu). Sayfa: üstte haftalık 1 yıl (son 6 hafta gri), altta günlük 6 ay + hacim (son 6 haftanın bant üstü ve altı yatay kesik çizgi; son 5 gün koyu gri); başlık: pazar, sıra, hisse, "bant X normal mum, net kayma Y, günlük son 5 gün Z (küçük / değil)"; altta ✓ / ✗ kutusu ve soru: "fiyat yatay bantta mı?". PDF metninde e-posta / hesap bilgisi yok; Türkçe karakterler doğru.
- Levhalar (ana modelin gözü için): KM_SCR/kucuk/levha/levha_YATAY_NN.png (2 x 3; yalnız PDF'teki adlar, PDF sırasıyla; günlük son 120 gün; son 6 hafta açık gri + bant çizgileri; son 5 gün koyu gri; başlıkta grup, pazar, sıra, hisse, BANT_6, NET_6, G5_MED).
- Scratch: KM_SCR/kucuk/yatay/BITTI_YATAY2.md (düz yanıt, sayılar, PDF adları sırayla ve grubuyla, dünkü 20'nin tablosu, ayıklananlar, dosya ve levha yolları, KONTROL LİSTESİ, HATA, git status); DENETIM_YATAY2.md (bağımsız denetim).
