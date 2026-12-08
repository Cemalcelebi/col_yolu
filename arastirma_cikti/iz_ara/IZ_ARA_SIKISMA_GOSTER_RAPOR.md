# HAFTALIK SIKIŞMA — RASTGELE 100 GÖSTERİM DOSYASI: RAPOR (8 Aralık 2026)

Bu bir ÖLÇÜM DEĞİLDİR; ölçülmüş nüfustan (IA_SCR/sikisma/satir_H1.csv, 15.935 S olayı) 100 olayın gösterimidir.
İş tanımı: IZ_ARA_SIKISMA_GOSTER_IS_TANIMI_2026-12-08.md. Kod: iz_ara_sikisma_goster.py (test / r100 / pdf [--bakilan N]).

## Ne üretildi
- PDF: IA_SCR/sikisma/goster/SIKISMA_RASTGELE100_2026-12-08.pdf — 73 sayfa (A4 dikey), 15,7 MB (her sayfa 140 dpi raster).
  - s.1 kapak (tanım, işaretleme, ön yazılı ölçüt, ölçüm sonucu cümlesi iş tanımındaki sayılarla, "2. bölüm gösterimdir", "Ana model 12 bölgeye düzen denetimi için baktı; eleme yapmadı").
  - s.2 ASPN örneği (adıyla; Yahoo düzeltilmemiş; sol 10.04.2026'da kesik son 60 hafta, sağ sonraki 26 hafta). 100'e dahil değil.
  - s.3-36 1. bölüm "BÖLGE DOĞRU MU" (34 sayfa, sayfada 3 bölge; ad yok, tarih yok, x ekseni -59..0 hafta; son üç hafta sarı; ✓ / ✗ kutusu).
  - s.37-70 2. bölüm "SONRASI" (aynı numara; sol kesik, sağ +26 hafta; giriş, giriş x 2, giriş x 0,5 çizgileri eksen içindeyse; 15. hafta mor kesikli; başlıkta ad, pazar, olay haftası, "15 hafta: olay %..; benzer hisseler %..").
  - s.71-72 100 olayın tablosu; s.73 örnek / nüfus özeti.
- Levhalar (110 dpi; ilk 6 sayfa): IA_SCR/sikisma/goster/levha_01.png .. levha_06.png.
- Anahtar: arastirma_cikti/iz_ara/iz_ara_sikisma_r100_anahtar.json (numara, pazar, sembol, t, hücre, bant genişliği, sıkışma payı, r, es_r; paylar; atılanlar).
- Grafik: doğrusal fiyat ekseni, gri Bollinger(20; 2; ana kütle sapması) bandı + orta çizgi, yeşil / kırmızı haftalık mum, y sınırı mumlardan ve banttan (alt sınır 0'ın altına inmez). Haftalık mumlar ölçüm kodunun IA_SCR/sikisma/hafta_<pazar>.npz panelinden okundu (yeniden kurulmadı); bant ve sıkışma payı ölçüm kodunun `_sk_tek_seri` işleviyle hesaplandı (iz_ara_sikisma.py değiştirilmedi). Fiyatlar düzeltilmiş (bölünme + temettü): kapakta yazılı.

## Örnek
Tohum 20261208; en büyük kalan yöntemi; hücre içinde rastgele; dosya sırası aynı tohumla karıştırıldı.

| Hücre | Nüfus | Örnek |
|---|---|---|
| ABD 2014-17 | 3.326 | 21 |
| ABD 2018-22 | 4.949 | 31 |
| ABD 2023-26 | 4.719 | 30 |
| AVR 2016-19 | 1.019 | 6 |
| AVR 2020-22 | 765 | 5 |
| AVR 2023-26 | 1.157 | 7 |
| Toplam | 15.935 | 100 (ABD 82, AVR 18) |

Bozuk veri yüzünden atılan / yerine konan olay: 0 (ölçüt: 60 haftalık pencerede 30'dan az geçerli hafta ya da en yüksek < en düşük / fiyat <= 0). Tanımı tutmayan olay: 0 (100 olayın hepsinde sıkışma payı <= 0,10 ve son üç geçerli haftanın kapanışı orta ile üst bant arasında; yalnız t'ye kadarki veriyle yeniden hesaplandı; panel sembolü ve hafta tarihi satır dosyasıyla aynı).

Özet (gösterim): örnek 15 hafta getirisi ortalama +%5,1, ortanca +%0,3, benzerler ortalaması +%1,4, artıda biten %52,0; nüfus +%2,1 / +%1,3 / +%2,1 / %53,3. Örnek ortalaması nüfustan yüksek (birkaç büyük kazanan: ör. +%154); ortanca ve artı payı nüfusa yakın.

## Test (`python iz_ara_sikisma_goster.py test`; hepsi GEÇTİ)
- tohum aynıyken örnek aynı: EVET
- hücre payları orantılı (her hücre |pay - beklenen| < 1, en az 1, toplam 100): EVET
- kesik veri: olay haftasından sonrası fiziksel silinmiş seriden hesaplanan bant / pay, tam seriyle t'ye kadar aynı; kesikte t'den sonra mum yok: EVET
- 1. bölüm çizimlerinde çizilen son hafta = olay haftası, x en çok 0: EVET
- 1. bölüm sayfalarının bütün metinlerinde (başlık, eksen, tik etiketleri) sembol yok: EVET; 1900-2099 yılı yok: EVET (fiyat tikleri binlik noktayla yazılır, "1.040" gibi)
- seçilen 100 olayın hepsinde tanım tutuyor: EVET
- negatif sınama: denetim sızıntılı sahte sayfayı (sonrası çizili, sembol ve yıl yazılı) yakalıyor: EVET
- `pdf` komutu da üretilen 1. bölüm sayfalarında aynı denetimi koşar: sonrası yok / sembol yok / yıl yok hepsi EVET.

## Düzen denetimi (ilk 6 sayfaya bakıldı: 12 bölge + ASPN; eleme yapılmadı)
Yazılar üst üste binmiyor (2. bölümde başlık ile panel başlığı çakışıyordu; düzeltildi, s.37 yeniden bakıldı), mumlar okunuyor, bant çizili, eksen doğrusal. Bilgi notu (göz, eleme değil): 12 bölgenin çoğu (yaklaşık 9) süren ya da yeni biten bir yükselişin içinde / üstünde daralan bant; düşüş sonrası dipte ASPN türü görüntü az (yaklaşık 2: Bölge 8, 12). Sert düşüşten sonra bandın ilk haftalarda çok geniş olduğu grafiklerde (ASPN, Bölge 9) y ekseni bant yüzünden geniş, mumlar küçük görünür.

## KONTROL LİSTESİ (gösterim işi; K1-K14)
K1 UYGULANMAZ (ölçüm yok; benzer hisse sayıları satır dosyasından aynen). K2 EVET (1. bölüm kesik seriden; mekanik test). K3 EVET (geçerli hafta tanımı ölçüm panelinden). K4 UYGULANMAZ (nüfus değişmedi). K5 EVET (giriş = satır dosyasındaki t+1 açılışı; ASPN'de 17.04 haftası açılışı). K6 EVET (tek kip: düzeltilmiş; ASPN düzeltilmemiş Yahoo, sayfada yazılı). K7 EVET (kapakta yaşayan evren sınırı). K8 UYGULANMAZ. K9 EVET (tohum ve ölçüt iş tanımında, işaretlerden önce). K10 EVET (100 olayın sembol / tarihi panelle eşleştirildi). K11 EVET (tanım 100 olayda bağımsız yeniden hesaplandı). K12 EVET ("gösterimdir, ölçüm değildir"; kesin / al-sat dili yok). K13 EVET (defter / ön kayıt / ölçüm koduna dokunulmadı; e-posta / anahtar yok; commit yok). K14 UYGULANMAZ.

## HATA
- H-1 (düzeltildi, PDF'ten önce): 2. bölümde "15 hafta: …" satırı sol panelin başlığıyla üst üste biniyordu; metin yukarı alındı.
- H-2 (düzeltildi): fiyat ekseninde 0 değeri "0,000" yazılıyordu; ondalık sayısı eksen aralığına göre seçildi.
- Bilgi: iz_ara_sikisma_goster.py ara teslimde (62c5bd3) commit edilmişti; bu iki düzeltme çalışma ağacında, commit edilmedi.
