# İZ ARAMA DEVRİ 2 / K2 — EK ÖN KAYIT 7 (8 Aralık 2026): KISA KUTU ÇIKIŞI (Ç124 / Ç300 ADAYI) YENİ CETVELLE

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları ve IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md'nin cetvel yazımı (M2r 15 mum, PL1, kalibrasyon, karar şartları (a) - (f), etiket tablosu, olasılık tablosu) AYNEN geçerlidir; farklar aşağıdadır.

## Neden (adı konmuş yöntem kusuru)
Ç124 / Ç300 adayı '20 mumda önce +%8 / önce -%8' ÇİZGİ ölçüsüyle ölçüldü (ABD n 317 +11,2 puan; Avrupa n 117 +15,0). 3 Aralık 2026 (Ç310): çizgi ölçüleri oynak hissede ilk 1 - 3 mumu ölçer ve oynaklığı farklı gruplar arasında mekanik yanlıdır; karar ölçüsü M2r oldu. Bu aday yeni cetvelle, aynı gün eşleriyle ve plaseboyla HİÇ ölçülmedi; aynı aileden mekanik tanımlar (Ç311, Ç312) yeni cetvelde ikizlerinden ayrışmadı. Soru: aday gerçek mi, cetvel yanılgısı mı.

## Olay listesi (DEĞİŞMEZ)
FON_IZI.py içindeki K44 (INTEM parmak izi eşleşmeleri) ve K45 sürücüsünün ürettiği olay tablosu (pazar, pencere, sembol, giriş), kod değiştirilmeden, Ç124'te kullanılan veriyle (islenmis-veri: /tmp/veri/V_ABD.pkl, V_AVR.pkl; fiyat 2026-08-31'de kesik). BİLİNEN CEVAP KAPISI: Ç124'ün sayıları yeniden üretilir (ABD: +%8 önce %54,9, oynaklık eşli rastgele %43,7; Avrupa %50,4 / %35,5; n 317 / 117; hangi pencere olduğu K45 çıktısından okunur). Sayılar +-2 puan ve n +-%5 içinde tutmazsa DUR ve raporla (tanım uydurma). BIST ölçülmez.

## Göz kapısı (AŞAMA A; ölçümden önce; sonrası hesaplanmaz)
Olay tablosu kurulduktan ve bilinen cevap tuttuktan sonra: tohum 20261208 ile rastgele 12 olay (ABD 8, Avrupa 4) + K44'ün kalıp örneği (INTEM bölgesi; hücre 0, 'ÖRNEK' yazılı) adsız levha: giriş gününde KESİK günlük mum grafiği (önceki 120 gün; doğrusal eksen; gri Bollinger(20, 2); hacim; ad / tarih / pazar yok); 2 PNG (IA_SCR/kutu45/levha_A_01..02.png) + anahtar (ana model yargıdan önce açmaz). Ana model: örneğe benziyor mu (EVET / KISMEN / HAYIR). ÖLÇÜT: EVET + KISMEN >= 6 / 12 ise aşama B koşar; değilse sonuç 'dedektörün bulduğu bölgeler' diye sınırlı okunur ve bu, aşama B'den ÖNCE deftere yazılır (aşama B yine koşar: soru zaten 'eski aday cetvel yanılgısı mı').

## AŞAMA B: ölçüm
- Giriş: K45 tablosundaki giriş günü açılışı (aynen).
- KARAR ÖLÇÜSÜ: M2r 15 mum (z = ln(kapanış(giriş+14) / giriş açılışı) / (s60 x kök 15); s60 = girişten önceki 60 günlük getiri oynaklığı). Bilgi: 20 mum M2r; eski çizgi ölçüsü (+%8 önce / -%8 önce) aynı eşlerle; ham 15 ve 20 mum getirisi (ortalama, ortanca).
- EŞ: aynı pazar, aynı giriş günü, likit (DV20 >= 200 bin $ / EUR; olayların kendi evreni: V_ABD / V_AVR), aynı s60 beşte biri, son 20 barda K44 eşleşmesi olmayan hisseler; en az 10 eş (yoksa +-2 işlem günü; yine yoksa olay atılır, sayısı yazılır).
- Hücreler: Ç124'teki dönemler (2016-22, 2023, 2024-26) pazar pazar; birleşik = bütün hücreler olay ağırlıklı; küme = giriş ayı; bootstrap 2.000.
- PL1 (gerçek sonuçtan önce; 200 tekrar; temizlik sınırı EK4'teki gibi); kalibrasyon: +%3 ve +%5 (15 mum) gömülü üstünlüğün yakalanma oranı ve yanlış alarm (n 434 düzeyinde).
- Kullanılabilirlik: ham 15 mum olay - eş farkının alt ucu > 0; olay ortancası > 0; 10 yuvalı portföy (15 mum tut) aynı gün eş havuzundan çekilen 200 rastgele portföyün %90'ından büyük.
- Birincil sınama sayısı: 1.

## Çıktılar
arastirma_cikti/iz_ara/: iz_ara_kutu45.py (komutlar test / olay / levha / plasebo / kos), IZ_ARA_KUTU45_KONTROL.md, IZ_ARA_KUTU45_RAPOR.md, iz_ara_kutu45_sonuc.json. Satırlar IA_SCR/kutu45/ (satir.csv; kimlik kopyası olay_kimlik.csv: pazar, sembol, giriş günü).

## Sınırlar
Kalıp tespiti (K44) Cemal'in görsel onayından geçmedi; evren yaşayan hisseler; n küçük (dönem hücreleri 8 - 240); eski sonuç kör değildi (dönem sınaması sonradan). Geçerse etiket ADAY'dır (ileri test Mart 2027 aynen bekler); geçmezse Ç300 satırına 'yeni cetvelde tutmadı / ölçülemedi' notu düşülür.
