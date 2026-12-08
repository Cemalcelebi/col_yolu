# İZ ARAMA DEVRİ 2 / K5 — EK ÖN KAYIT 10 (8 Aralık 2026): KRİPTODA ZEMİN BÖLGESİ + HACİM ŞARTI

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları ve T4 (kripto) kolunun veri / evren / kova / sıra / plasebo yazımı (iz_ara_t4.py, IZ_ARA_T4_KONTROL.md, IZ_ARA_T4_RAPOR.md; EK3 sağ kuyruk yazımı IZ_ARA_EK3_KRIPTO_SAG_KUYRUK_ON_KAYIT_2026-12-08.md) AYNEN geçerlidir; kodlar değiştirilmez, içe aktarılır. Bölge kodu ZEMİN v3'tür (arastirma_cikti/oneri/kucuk_mum_zemin3.py; z3_tara; eşikler aynen; DEĞİŞTİRİLMEZ, içe aktarılır).

## Neden
Cemal (7 Aralık 2026): "kriptoda [bu bölgeler] çok var; o bölge kriptoda bazen, ölü bölge de çoğu zaman oluyor; kripto için ekstra bir şeyler eklemeliyiz: hacim olmazsa olmazı, işlem çok olmalı". Kriptoda bölge kodu hiç koşulmadı (IK_YAPILMADI). Soru iki parça: (1) hacmi canlı zemin, benzer coinlerden iyi mi; (2) canlı zemin, ölü zeminden iyi mi (Cemal'in cümlesi).

## Sabit tanımlar
- Veri: IA_SCR/t4/panel.pkl (Binance spot USDT günlük mum; 589 coin, listeden çıkanlar dahil; 2019-01-01 .. 2026-11-30). Geçerli bar: işlem değeri > 0 ve en yüksek > en düşük. Hafta = 7 takvim günü (Pazar kapanışlı). Evren likiditesi T4'teki gibi.
- BÖLGE: ZEMİN v3, günlük; kodun kendi 'geçerli' tanımı (en az 10 mum, en az yarısı küçük, ikinci yarının dibi ilk yarının dibinin %1'den fazla altında değil; kutu yüksekliği 2,50 x normal haftalık mum).
- OLAY: kodun bölgeyi İLK kez açık ve geçerli gördüğü gün t (yalnız t'ye kadarki veriyle; kesme testi zorunlu). Aynı coinde yeni olay ancak yeni bölgeyle.
- HACİM ORANI HO(t) = bölge mumlarının (bölge başından t'ye) günlük işlem değeri ortancası / bölgeden önceki 90 geçerli günün günlük işlem değeri ortancası. CANLI: HO >= 1,00 (hacim düşmemiş). ÖLÜ: HO < 0,50 (hacim yarıdan aza inmiş). ARA: ötekiler. [Eşiklerin yazımı ana modelin; Cemal'in sözü 'işlem çok olmalı'dır.] Mutlak şart (hepsi için): bölge içi günlük işlem değeri ortancası >= 1 M USDT.
- Giriş = t+1 açılışı.
- BİRİNCİL SINAMALAR (3):
  - Z1 (karar; yön YUKARI): CANLI zemin olayları, M2r 15 gün; EŞ = aynı gün, likit, aynı oynaklık üçte biri (s60), o gün açık zemin bölgesinde OLMAYAN coinler (en az 8 eş; yoksa komşu dilim; yoksa olay atılır). Anlamlı etki +0,10.
  - Z2 (Cemal'in cümlesi): CANLI - ÖLÜ; her olayın M2r'si kendi eşlerine göre hesaplanır, iki grubun ortalama M2r farkı ve ay kümeli aralığı.
  - Z3 (sağ kuyruk): CANLI zemin olaylarında giriş sonrası 90 gün içinde en yüksek kapanış >= 2 x giriş payı - eşlerde aynı pay (D2X); yanında yarıya inme farkı (D05).
- BİLGİ: yönsüz hareket (|z| ortalaması olay / eş: 'sert sıçrar, yukarı ya da aşağı'); ÖLÜ ve ARA gruplarının aynı ölçüleri; BTC rejimi (BTC 200 günlük ortalamasının üstünde / altında); bölge uzunluğu (10-19, 20-39, 40+ mum); 15 günde önce +%20 / önce -%20; 90 gün olasılık tablosu (olay / eş mutlak pay; ortanca).
- Hücreler: T4'teki dönem hücreleri. Küme = giriş ayı. Bootstrap 2.000.

## Göz kapısı (AŞAMA A; ölçümden ÖNCE; getiri hesaplanmaz)
(1) kontrol kapısı; (2) kodun kripto paneline uyarlanması yalnız veri biçimi düzeyindedir (sütun adları, 7 günlük hafta); bölge mantığına dokunulmaz; ZEMİN v3'ün kendi sentetik testi kripto biçimli veriyle geçmeli; kesme testi gerçek panelde rastgele 300 kararda fark 0; (3) olay tablosu: toplam, CANLI / ARA / ÖLÜ sayıları, dönem hücreleri, bölge uzunluğu ortancası, coin-günlerin yüzde kaçında açık geçerli bölge var; sırası karıştırılmış seride aynı pay; kimlik kopyası (IA_SCR/kzemin/olay_kimlik.csv: coin, t, grup); (4) ADSIZ LEVHA: tohum 20261208; 12 CANLI + 12 ÖLÜ olay, karışık sırada, grup yazılmadan; her hücre: t gününde KESİK günlük mum grafiği (önceki 90 gün + bölge; doğrusal eksen; gri Bollinger(20, 2); bölge kutusu turuncu; altta işlem değeri çubukları; coin adı / tarih yok; başlıkta yalnız sıra no ve bölge mumunun yüzde boyu ortancası); 4 PNG x 6 hücre (IA_SCR/kzemin/levha_A_01..04.png) + anahtar (ana model yargıdan önce açmaz).
Ana model 24 hücreye bakar (EVET = düşüş sonrası / yatay dipte küçük mumlu düz zemin; KISMEN; HAYIR + neden). ÖLÇÜT: EVET + KISMEN >= 12 / 24 ise AŞAMA B aynı tanımla koşar; değilse ölçüm koşmaz, adı konmuş kusur yazılır.

## AŞAMA B
PL1 (olay yerine aynı gün eş havuzundan rastgele coin; 200 tekrar; T4'teki temizlik sınırları), kalibrasyon (+%5 / +%10 15 günde; +5 puan ikiye katlama), ölçüm, olasılık tablosu. Karar şartları T4 / EK3'teki (a) - (f) + kullanılabilirlik (olay ortancası > 0; 10 yuvalı portföy rastgele portföylerin %90'ından büyük; sıra karıştırmalı aralık). Geçen sonuç ADAY'dır (kripto; hisse karar pazarlarından ayrı yazılır).

## Çıktılar
arastirma_cikti/iz_ara/: iz_ara_kzemin.py (komutlar test / olay / levha / plasebo / kos), IZ_ARA_KZEMIN_KONTROL.md, IZ_ARA_KZEMIN_ASAMA_A.md, IZ_ARA_KZEMIN_RAPOR.md, iz_ara_kzemin_sonuc.json. Satırlar IA_SCR/kzemin/.

## Sınırlar
ZEMİN v3 hissede tek başına Cemal'in görsel onayından geçmedi (BIST 10 / 23; ABD göz kapısında kaldı); kriptoda sonuç 'kodun bulduğu bölgeler' içindir. Yalnız Binance spot USDT; işlem değeri borsa içi hacimdir. Kriptoda mum yüzdesi hisseden büyüktür (v3'ün yüzde şartı hissenin kendi geçmişine göredir).
