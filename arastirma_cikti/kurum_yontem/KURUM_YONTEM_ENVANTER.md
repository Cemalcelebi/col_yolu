# KURUM YÖNTEMLERİ ENVANTERİ — hakem özeti (2 Aralık 2026)

Ayrıntı: L1-L8 raporları ve kanit/ klasörü (bu klasörde). Birleşik yöntem tablosu (50 satır) ve beş adayın ön kayıt taslakları: L8_curutme_esleme.md. Sızıntı bulgularının ön sıralaması: L6k_on_siralama.md.

## Sonuç (düz dil)
1. Gizli kurum formülü ÇIKMADI. Kamuya açık ya da sızmış her kural ya eski ve herkesçe bilinen bir anomali / trend kuralı ya da endeks düzeyinde zamanlama göstergesi. Banka göstergelerinin (BofA, Citi, Goldman, JPMorgan, Morgan Stanley) girdileri kapalı; hisse seçmiyorlar.
2. 50 yöntem tekilleştirildi: 22'si projede zaten ölçülmüş, 15'i bireysel yatırımcıya uygulanamaz (ücretli veri, gün içi, açığa satış, yalnız endeks ya da yasadışı), 6'sı kuralsız, 6'sı aday.
3. Projede hiç dokunulmamış tek büyük veri ailesi: 13F (kurumların çeyreklik portföy bildirimleri; ABD; ücretsiz; 45 gün gecikmeli).
4. Sönme her yerde belgeli (ör. S&P 500'e ekleme etkisi %7,6'dan %0,8'e; günlük açığa satış hacmi 2010 sonrası öngörmüyor).
5. Hazır formasyon platformları (Tickeron, TrendSpider, Trade Ideas, Autochartist): başarı oranı bağımsız denetlenmemiş; üçünde ölçülebilir kural yayımlanmamış; dışarı alınabilir sinyal listesi belgelenmedi. Şikâyetlerin ortak noktası: iptal sonrası yenileme, iade reddi, 'başarı oranı' ile canlı sonuç arasındaki boşluk. Bağımsız, uzun süreli olumlu kullanıcı kaydı bulunmadı.

## Hakem kararları: sızıntı / sosyal medya / açık kaynak (ana model; süzgeç iş tanımı 1b)
Gelen: yaklaşık 116 yöntem satırı; tekilleştirince kuralı olan 39; kuralı olmayan 10 grup. En az iki bağımsız kaynakta ya da kamu kaydında geçen: 16. Tek kaynaklı 23 kural ikinci kaynak şartını sağlamadığı için aday olamaz (izlenecek).

| Kural | Karar | Gerekçe |
|---|---|---|
| Ay dönümü (ayın son günü al, yeni ayın ilk günlerinde sat) | ÖLÇÜLDÜ (Ç297, 2 Ara 2026): ÖLÇÜLEMEDİ; 2016-19 eksi, 2020-22 artı (iz sayılmaz) | kural net, mekanizma var (ay sonu akışları), hakemli kaynak; son on yılda zayıfladığı yazılıyor; projede ölçülmedi; hisse seçmez |
| N günlük zirve kırılımı (Donchian / Turtle) | İZLENECEK | en yaygın kural (4 mercek) ama hiçbir bağımsız sınama 'tutuyor' demiyor; projedeki kırılım ve zirve ölçümlerine yakın |
| Sektör 12 ay momentum sıralaması | İZLENECEK | kural net; momentum ailesi projede ters işaret verdi |
| Açık kaynak faktör kodları (319 özellik; küresel faktör kodu) | İZLENECEK (kaynak) | kural değil kütüphane; kullanıcı kayıtları ileriye bakma hatalarını gösteriyor: kod yeniden yazılmadan kullanılmaz |
| Zarar kesme / boyut / işlem düzeni kuralları | İZLENECEK (risk kuralı) | sinyal değil; boyut projede ölçüldü (Ç287) |
| 200 günlük ortalama süzgeci | ÖLÇÜLMÜŞ | projede hisse düzeyinde eksi, endekste düşüşü azaltıyor ama getiriyi de |
| Faber varlık sınıfı trendi | ÖLÇÜLMÜŞ / sönmüş | 2010 sonrası zayıf; endeks zamanlaması |
| Kısa vadeli geri dönüş / aşırı satım dip alımı | ÖLÇÜLMÜŞ | düşüş sonrası ailesi projede eşiği geçmedi |
| Bilanço sonrası sürüklenme (PEAD / SUE) | ÖLÇÜLMÜŞ | K57 / K62; likit hissede tersine döndüğü yazılıyor |
| Magic Formula | ÖLÇÜLMÜŞ (yakın) | kârlılık + ucuzluk bileşiği K59 / K60'ta |
| Japon mum formasyonları | ÖLÇÜLMÜŞ / ÇÖP | projede üstünlük çıkmadı |
| Order block ('akıllı para') | ÇÖP | bağımsız plasebo sınaması: fark yok; satıcı anlatısı |
| SMA kesişimi (10/30, 50/200) | ÇÖP | eski, sönmüş, bağımsız kanıt yok |
| Oynaklığa göre ölçeklenmiş trend | UYGULANAMAZ | vadeli işlem portföyü kuralı |
| Hacim yüzdesi icrası | UYGULANAMAZ | emir bölme yöntemi, sinyal değil |
| Yasadışı manipülasyonlar (mahkeme dosyaları) | UYGULANAMAZ | yasadışı; yalnız kaçınma bilgisi |

Sayım: 16 kısa liste = 1 sınanacak, 4 izlenecek, 6 ölçülmüş, 2 çöp, 3 uygulanamaz.

## Beş aday (L8; seçim sırası iş tanımı bölüm 3)
1. Goldman hedge fon VIP sepeti (13F: yöneticilerin ilk 10 pozisyonunda en sık geçen 50 hisse). Kurum yöntem belgesi; veri ücretsiz; aynı kuralı izleyen borsa fonu 2016 Kasım'dan beri var (dış sağlama).
2. 13F 'En İyi Fikir' (yöneticinin piyasa ağırlığına göre en çok öne çıkardığı pozisyon). Hakemli; yazarları yılda 2,8-4,5 puan bildiriyor, sönme ve ürünleşme notuyla.
3. Robeco 'Conservative Formula' (büyük 1000 içinde düşük oynaklık 500, net dağıtım + momentum en iyi 100). Kurum belgesi; sonuçları brüt.
4. Günlük açığa satış hacmi artışından kaçınma. Hakemli ama 2010 sonrası öngörmediği yazılıyor; projede yakın ölçüm zayıf işaret verdi (Ç285).
5. S&P 500'e ekleme duyurusu. Etki sönmüş; veri toplama riski var.
Hepsi en fazla ABD-ADAY olabilir (Avrupa'da karşılığı ücretsiz yok).

## Denetim (ana model)
Her kanıt dosyasından tohumlu rastgele 3 adres yeniden açıldı ve alıntı sayfada arandı (kanit/denetim_ana_model.json). Uydurma alıntı bulunmadı; reddedilen rapor yok. İki kayıtta ajan 'aynen alıntı' yerine özet yazmış ve bunu kendisi belirtmiş (L6a, L6g).

## Yapılamayanlar
- L6b Reddit (erişilemedi) ve L6j Türkçe kaynaklar (arama kotası bitti; tek sorgu çalıştı): fiilen YAPILAMADI.
- Şikâyet taraması yalnız paralı perakende hizmetlerde yapılabildi; ücretsiz kurum yöntemleri için ÖLÇÜLEMEDİ.
- Neden: bir turda toplam 200 web araması sınırı bütün ajanlarla ortak; 16 arama ajanı aynı turda koşunca son ajanlara kota kalmadı. İki mercek ayrı turda yeniden koşulmalı.
