# Kol B5: çölden ÇIKIŞ sert mi, çıkış yönünde devam ediyor mu (BIST günlük) - ön kayıt, 24 Aralık 2026
Cemal (24 Aralık 2026): "bölge uzun süre kalıyorsa sıkışma / çöl diyoruz; o bölgeden çıkış sert olur; bölge kırıldı: PASEU direkt %15 - 19 aşağı düştü, COLL yukarı çıktı" ve "bu yüzden çıkış alım mumu; kod kural dosyaları en baştan beri bu kuralı uyguluyordu, aşağı kırılımda da çık; ama senin testlerde hepsi iz değil çıktı".
İddia YÖNSÜZ: bölgeden çıkış sert olur; kullanım: çıkış mumunu bekle, yukarı kırarsa al, aşağı kırarsa çık. Önceki ölçümler (Ç358 ABD, Kol B / B2 BIST) olayı 'makinenin bölgeyi gördüğü mum'dan ölçtü; ÇIKIŞ MUMUNDAN, çıkış yönünde ve 'sıradan kırılım' eşiyle ölçmedi. Bu, aynı sorunun 3. yöntemidir; adı konan kusur: olay anı (görülme mumu) Cemal'in tarif ettiği giriş (çıkış mumu) değildi ve eş, kırılım yapmamış hisseydi.
KARAR UFKU: 15 mum (17 Kasım kuralı). Veri 31.08.2026'da kesik (fon krizi kuralı).

## Nüfus ve tanımlar (sonuç görülmeden)
- Nüfus: kolb2_satir.csv.gz, tur = olay, BIST, 1D, karar = 1 (7.749 makine bölgesi; makine BIST'te Cemal'in çölünü 61 / 80 buldu). Bilgi kolu: KÖR 80'de Cemal'in ✓ dediği 61 ve X dediği 13 bölge (kör etiket).
- Mumlar: hacmi > 0 olan günler. p = olay günü, L = L_best. KUTU = p-L+1 .. p mumlarının GÖVDELERİ (Cemal: yükseklik gövdeden): TAVAN = en yüksek max(açılış, kapanış), TABAN = en düşük min(açılış, kapanış).
- ÇIKIŞ: p+1 .. p+60 içinde kapanışı TAVAN'ın üstünde (YUKARI) ya da TABAN'ın altında (ASAGI) olan İLK mum e. Yoksa ÇIKIŞ YOK. Aynı hissede aynı e'ye düşen ikinci olay sayılmaz.
- Giriş G = e+1 mumunun açılışı; e+1 mumu kilitliyse (yüksek = düşük) olay 'alınamaz' sayılır ve ölçüm dışıdır (sayısı yazılır). e+15 mumu veri içinde olmalı.
- SIG = e-1'e kadar son 60 mumun günlük ln getiri std'si. Z15 = ln(kapanış[e+15] / G) / (SIG x kök 15). s = +1 (YUKARI) / -1 (ASAGI). YONLU = s x Z15.
- EŞ-A (sertlik): aynı gün e'de mumu olan, son 120 takvim gününde makine olayı OLMAYAN, o gün SIG beşte biri aynı olan hisseler (en az 5). SIRA_SERT = olayın |Z15|'inin eşlerin |Z15|'i içindeki sırası - 0,50.
- EŞ-B (sıradan kırılım): aynı gün e'de, son 120 günde makine olayı olmayan ve o gün kendi önceki L mumunun gövde kutusunu AYNI yönde kapanışla kıran hisseler (en az 5). SIRA_DEVAM = olayın YONLU değerinin eşlerin YONLU değeri içindeki sırası - 0,50.
- Dönem hücreleri: 2016-22, 2023, 2024-26. Aralık: ay kümeli bootstrap, 2.000 tekrar, %95.

## Birincil sınamalar (üç; Holm düzeltmesi ayrıca yazılır)
B1 SERTLİK (iki yön birlikte): SIRA_SERT ortalaması. Alt uç > 0 ve n >= 30 olan hiçbir dönem anlamlı ters değil -> ADAY (açık veri; iz değil). Üst uç < 0,05 -> TUTMADI. Arası ÖLÇÜLEMEDİ.
B2 YUKARI ÇIKIŞTA DEVAM: YUKARI çıkışların SIRA_DEVAM ortalaması; aynı kural.
B3 AŞAĞI ÇIKIŞTA DEVAM ('aşağı kırılımda çık' kuralının değeri): ASAGI çıkışların SIRA_DEVAM ortalaması; aynı kural.
n < 300 olan birincil ÖLÇÜLEMEDİ.

## Her birincilin yanında (zorunlu bilgi satırları)
Çıkış dağılımı (YUKARI / ASAGI / YOK payı; çıkışa kadar mum ortancası); çıkış günü mumunun büyüklüğü (|günlük ln getiri| / SIG; olay ortancası / EŞ-A ortancası); mutlak paylar: çıkış yönünde önce +%5 mi önce -%5 mi (olay / EŞ-B), +%10 / -%10 aynı; YONLU ortanca; ham 15 mum getirisi ortancası (olay / EŞ-B); fon hisseleri (fon29 = 1) çıkarılınca birinciller; en büyük 10 olay çıkınca ortalama.
Cemal'in 61 ✓ ve 13 X bölgesi: aynı ölçüler, yalnız BİLGİ (n küçük; hüküm verilmez).
Sağlama: EŞ-A havuzundan her olay yerine rastgele bir eş konunca SIRA_SERT ortalaması (200 tekrar) sıfıra yakın olmalı (|ortalama| > 0,01 ise cetvel kusurlu).

## Kontrol listesi
K1 EVET (aynı gün; sertlikte aynı oynaklık beşte biri; devamda aynı gün aynı yönde kırılım yapan hisse). K2 EVET (kutu ve SIG e'den önce biter; çıkış kapanışla, giriş ertesi açılış). K3 EVET (hacimsiz gün yok; kilitli giriş mumu dışarıda). K4 EVET (aynı çıkış bir kez). K5 EVET (e+1 açılış). K6 EVET (yalnız oran). K7 HAYIR giderilemiyor (yaşayan hisseler; yazılır). K8 EVET (üç dönem). K9 EVET (bu dosya koşudan önce commit). K10 UYGULANMAZ. K11 EVET (iki olay elle). K12 EVET (en fazla ADAY). K13 SINIRLI (veri hazır ve iş küçük olduğu için kodu ana model yazıyor; bağımsız denetim ADAY çıkarsa). K14 UYGULANMAZ.
