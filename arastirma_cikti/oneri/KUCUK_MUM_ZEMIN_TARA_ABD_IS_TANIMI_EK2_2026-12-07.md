# ZEMİN çalışma taraması ABD: iş tanımı EK 2 (7 Aralık 2026; aday anahtarı açılmadan yazıldı)

Gerekçe (somut kusur): iş tanımı PDF'te yalnız ana modelin EVET dediği adayı tam sayfa, KISMEN / HAYIR'ı küçük resim yapıyor. Gözün eleme yetkisi Ç355'te geri alındı (27 Kasım kuralı aynen); KISMEN'in küçük resme inmesi mobilde fiilen elemedir. Bu koşuda ana modelin etiketi EVET 1, KISMEN 9, HAYIR 20 çıktı: tek tam sayfayla Cemal'in ABD etiketi birikmez.

Değişiklik (yalnız gösterim; aday kuralı, sıralama, eşik değişmez):
1. `pdf` komutuna `--tam` seçeneği: virgülle ayrılmış etiket listesi; varsayılan `EVET` (eski davranış). Bu koşuda `--tam EVET,KISMEN`.
2. Tam sayfa olan adayın sayfasında ana modelin etiketi YAZILMAZ (Cemal'in işaretini etkilemesin). Sıra: haftalık önce; içinde çerçeve oranı (mevcut sıra).
3. Kapak ve md metni `--tam` değerine göre: "Tam sayfalar: kodun bulup benim gözümle 'evet' ya da 'kısmen' dediklerim (hangisi olduğu sayfada yazmaz). Sonda küçük resimler: 'hayır' dediklerim."
4. Teyit dosyasında durumu 'devralma' olan aday tam sayfa OLMAZ (mevcut kural); son tabloda 'devralma (teyitli)' notuyla görünür.
5. Test: `--tam EVET,KISMEN` ile uydurma yargıda tam sayfa sayısı = EVET + KISMEN (devralma teyitliler hariç); varsayılanla eski sayı.

Yasaklar ve öteki maddeler aynen (ana iş tanımı + EK).
