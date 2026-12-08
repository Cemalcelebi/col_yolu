# İZ ARAMA EK 17 — EN DERİN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ BÜYÜK HAREKET (Devir 7 / Y3) — ÖN KAYIT

Tarih: 8 Aralık 2026. Yazan: ana model. Ölçümden ÖNCE commit edilir; sonra DEĞİŞTİRİLMEZ.
Üst belgeler: IZ_ARA_IS_TANIMI_2026-12-07.md (K1-K14, yasaklar); IZ_ARA_EK14_YONSUZ_BILANCO_HAREKETI_ON_KAYIT_2026-12-08.md (tanımlar, eş D3, şartlar; burada değişmeyen her şey oradaki gibidir).

## 0. Kaynak ve dürüstlük notu (SEÇİM SONRASI)
Ç380'in BİLGİ kolunda görüldü: etki tepeden daha derin düşmüş dilimde (düşüş oranı < 0,45) +3,8 .. +5,2 puan, 0,45 - 0,60 diliminde sıfıra yakın. Bu sayı seçilmiştir ve o kolda ikiz derinliğe göre eşlenmemişti (derin düşmüş olay, daha az düşmüş ikizle kıyaslandı: K1 kusuru olabilir). Bu ön kayıt aynı soruyu derinliği eşlenmiş ikizle ve önceden yazılı şartlarla sorar. Geçmiş dönem (2013 - Mayıs 2026) bu alt küme için GÖRÜLMÜŞ veridir; ulaşılabilecek en yüksek etiket EMARE'dir. İleri test 1 dönemi (tepki günü 1 Haziran - 8 Eylül 2026) bu alt küme ayrımı için HİÇ OKUNMADI: görülmemiş veri sınaması odur. Çoklu sınama sayısına 2 eklenir.

## 1. Tanımlar (sabit; EK14'ten farkı yalnız derinlik)
- DERİN DÜŞMÜŞ: T-1 kapanışı <= 0,45 x son 250 günün en yüksek kapanışı (tepeden %55+).
- G1D: 8-K madde 2.02 VE DERİN DÜŞMÜŞ VE |TG| >= %10 (yönsüz). G1D+ (TG >= +%10) ve G1D- (TG <= -%10) ayrı satır (bilgi).
- EŞ D3D (ikiz): EK14'teki EŞ D3 kuralı + ikiz de DERİN DÜŞMÜŞ (T'-1 kapanışı <= 0,45 x 250 gün tepesi): +-10 işlem günü içinde 2.02 vermiş, aynı OYN beşte biri, |TG'| < %5. En az 5 ikiz yoksa olay ölçülmez (sayısı yazılır).
- Evren U1 (DV20 >= 200 bin $), giriş T+1 açılış, r60, hücreler, fon krizi kesiği, tekilleştirme: EK14'teki gibi.
- FARK_D3D = r60 - ikizlerin ortalama r60'ı; SIRA_D3D = ikizler içindeki yüzdelik sıra - 0,50.

## 2. Birincil sınamalar
- H1: G1D FARK_D3D birleşik > 0 (ay kümeli %95 alt uç > 0).
- H2: G1D SIRA_D3D birleşik > 0 (alt uç > 0).

## 3. Şartlar
(a) FARK_D3D alt uç > 0. (b) n >= 30 hücrede anlamlı ters yok. (c) PL1-D3D (okumadan önce): her olay yerine ikiz havuzundan rastgele hisse; 200 tekrar; 'alt uç > 0' payı <= %10 VE |yanlılık| <= 0,50 puan.
(e) SIRA_D3D alt uç > 0 VE %1 - %99 kırpılmış FARK_D3D alt uç > 0 VE en büyük 10 olay çıkınca FARK_D3D > 0.
(f) KULLANILABİLİRLİK: olay r60 ortancası > 0 VE > ikiz ortancası; gidiş-dönüş %1 maliyetle FARK alt uç > 0; 10 yuvalı portföy rastgele ikiz portföylerinin %90'ından büyük (sıra karıştırmalı aralıkla).
(g) DERİNLİK ÖZGÜLLÜĞÜ: aynı ölçü 0,45 - 0,60 diliminde (ikizi de o dilimde) G1S diye ölçülür; şart: G1D FARK - G1S FARK, %95 alt uç > 0 (etki gerçekten derinlikle mi geliyor).

## 4. Etiket tablosu
- (c) HAYIR -> ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- (a) HAYIR: üst uç < +3 puan -> TUTMADI (İZ DEĞİL); değilse ÖLÇÜLEMEDİ.
- (a) EVET, (b) HAYIR -> TUTMADI.
- (a) - (c) EVET; (e), (f), (g)'den biri HAYIR -> ETKİ VAR, ŞARTLI (EMARE; kalan şart yazılır).
- Hepsi EVET -> EMARE (GÜÇLÜ; seçim sonrası olduğu için ADAY değil); ADAY ancak ileri test 1 YÖN TUTTU ise ve bağımsız denetimden sonra.

## 5. İleri test 1 (ana sonuçlar yazıldıktan SONRA; bu alt küme için görülmemiş)
Tepki günü 2026-06-01 .. 2026-09-08; G1D, G1D+, G1D-, G1S; ikiz D3D. YÖN TUTTU = FARK_D3D > 0 VE SIRA_D3D > 0. n < 30 -> 'ÖLÇÜLEMEDİ (n az)'; yine de sayılar yazılır. İleri test 2 listesi (tepki günü 2026-09-09 .. 2026-12-03) kimlik sütunlarıyla dondurulur (getiri yok); okuma Mart 2027.

## 6. Tablolar (karar değil)
- Mutlak: r60 ortalama, ortanca, artıda bitiren payı (olay / ikiz); 250 günde ikiye katlayan / yarıya inen payı (olay / ikiz); 60 günde önce +%20 / önce -%20.
- Yıl yıl FARK işareti; işlem değeri dilimleri (SIRA).
- Durum işaretleri (TB, GB, PS) olan / olmayan ayrımı (bilgi).

## 7. Çıktılar ve sıra
Kod arastirma_cikti/iz_ara/iz_ara_g_derin.py (iz_ara_g.py içe aktarılır; değiştirilmez); kontrol IZ_ARA_GD_KONTROL.md; rapor IZ_ARA_GD_RAPOR.md (KONTROL LİSTESİ, HATA, SAPMA); sonuç iz_ara_gd_sonuc.json; liste iz_ara_gd_ileri2_liste.csv; satırlar IA_SCR/gd/.
Sıra: kontrol kapısı -> olay tablosu (yalnız sayılar) -> test (kesme + sentetik) -> PL1 + kalibrasyon (+3, +5 puan) -> ölçüm -> tablolar -> rapor / json -> ileri test 1 -> ileri test 2 listesi.
