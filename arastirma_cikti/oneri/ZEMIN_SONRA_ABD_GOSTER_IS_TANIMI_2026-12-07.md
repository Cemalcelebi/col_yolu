# ZEMİN sonrası ABD: ölçülen BÜTÜN bölgelerin gösterim PDF'i (iş tanımı, 7 Aralık 2026)

Cemal (7 Aralık 2026, Ç358 sonucundan sonra): "Sen bu bölgelerin hepsini bana gönder."

GÖSTERİMDİR: ölçüm, onay seti ya da öneri DEĞİLDİR. Yeni eşik, yeni süzgeç, yeni ölçü yok. Ç358'in sayıları değişmez.

## Kapsam
- Ç358'de karar satırına giren ABD 'ilk görüş' (G) olaylarının bölgeleri: günlük 1.308 + haftalık 948 = 2.256 bölge. Kaynak: arastirma_cikti/oneri/zemin_sonra_abd/zemin_sonra_abd_olaylar.csv.gz (tur G; likit, ufuk var; bayraklı, devralma, tekil atılan değil; sıra ölçüsü dolu). Sayı 1.308 / 948 çıkmazsa PDF üretilmez.
- Fiyat: Ç358'in indirdiği dosya (scratchpad; yeniden indirme yok). Bölge kutusu: kodun bölgeyi İLK gördüğü andaki hali (veri olay mumunda kesik; Ç358 levhalarındaki kutuyla aynı).

## Sayfa düzeni (Cemal'in ekranı gibi)
- Dikey A4; sayfa başına 5 bölge (5 satır). Her satır: üstte tek satır başlık + iki panel.
- SOL panel = KODUN GÖRDÜĞÜ AN: bölgeden önce 90 gün (haftalıkta 60 hafta) + bölge; olay mumunda KESİK (sonrası yok); doğrusal eksen; gri Bollinger(20, 2); turuncu kutu; y sınırı mumlardan.
- SAĞ panel = SONRASI (gösterim): bölge başından 20 mum önce (haftalıkta 15) .. olay mumundan sonra 60 gün (haftalıkta 30 hafta; eldeki veri kadar); aynı kutu; olay mumunda dikey kesik çizgi; sonrası açık renk zeminli. Kendi y sınırı.
- Başlık: sıra no, GÜNLÜK / HAFTALIK, hisse kodu, bölgenin ilk günü - kodun gördüğü gün, mum sayısı (küçük mum sayısı), 15 mum sonra kapanış getirisi (%), bölge nasıl bitti (yukarı çıktı / aşağı çıktı / bozuldu / süre / açık).
- Sıra: önce HAFTALIK, sonra GÜNLÜK; her birinde 'bölge mumu / ekrandaki büyük mumlar' oranı küçükten büyüğe (mumu en bariz küçük olan önce). Bu yalnız sıradır; hiçbir bölge elenmez.
- Kapak: ne olduğu; nasıl okunacağı; sıra; sayılar; sınırlar (kod tek başına; ana model yalnız rastgele 24'üne baktı: 1 çöl, 8 kısmen, 15 değil; hepsine bakmadı; sağ panel gösterimdir, ölçüm değildir; evren yaşayan hisseler; işaret konursa sonrası göründüğü için kör etiket sayılmaz). Ana modelin göz etiketi sayfalarda yazmaz.
- Vektör çizim (yakınlaştırınca net); hedef tek dosya <= 45 MB; aşarsa iki dosya (haftalık, günlük).

## Kod ve çıktı
- Yeni dosya: arastirma_cikti/oneri/kucuk_mum_zemin_sonra_goster.py (test / pdf). Mevcut modüller yalnız import edilir, değiştirilmez.
- test: sayı 1.308 / 948; sol panelde olay mumundan sonraki mum yok (rastgele 50 bölge); kutu Ç358 levha anahtarındaki 24 bölgeyle aynı; sıra anahtarı doğru; başlıktaki getiri csv ile aynı.
- Çıktı (repoya GİRMEZ; büyük dosya): <scratchpad>/oneri_zemin/zemin_sonra_abd/goster/ZEMIN_SONRA_ABD_BOLGELER_2026-12-07.pdf + iki önizleme PNG (ilk bölge sayfası ve ortadan bir sayfa) + ozet json (sayfa sayısı, boyut, bölge sayıları).
