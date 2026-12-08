# IZ_ARA K5 / EK10 — AŞAMA A (kriptoda ZEMİN v3 + hacim; tespit + adsız levha; SONRASI YOK) — 8 Aralık 2026

Ön kayıt: IZ_ARA_EK10_KRIPTO_ZEMIN_HACIM_ON_KAYIT_2026-12-08.md (f3d5cb4). Uygulama ayrıntıları ve kontrol listesi: IZ_ARA_KZEMIN_KONTROL.md. Kod: iz_ara_kzemin.py (`test`, `olay`, `levha`; `plasebo` / `kos` AŞAMA B, çalıştırılmadı ve bilerek hata verir). Bu aşamada giriş sonrası hiçbir fiyat / getiri hesaplanmadı, okunmadı.

## 1. Sentetik test ve kesme
- ZEMİN v3'ün 8 yapay serisi + kesme testi (ix), iki kripto biçiminde (iş günü dizini + W-SUN hafta; 7 günlük takvim dizini, taban 420 gün): 9 / 9 ve 9 / 9 GEÇTİ (beklentiler z3_test ile aynı; takvim biçiminde mum numaraları +120).
- Gerçek panel kesme testi: 300 rastgele karar (225 coin; tohum 20261208): fark 0. Bilerek sızıntılı kopya: 213 / 300 fark (denetim güçlü). Kararların 242'sinde coin bir bölgenin içindeydi (geçerli ya da değil).

## 2. Olay tablosu (getiri yok)
- Olay (bölgenin ilk geçerli günü; evrende; bölge içi işlem değeri ortancası >= 1 M USDT): 1.064 (379 coin). Atılan: evren dışı 432, bölge öncesi 90 gün yok 0, mutlak 1 M altı 49.
- Grup: CANLI 262, ARA 469, ÖLÜ 333. HO ortancası 0,63.
- Dönem hücreleri (giriş günü): 2019-21 CANLI 48 / ARA 65 / ÖLÜ 70; 2022-23 98 / 120 / 77; 2024-26 116 / 284 / 186.
- 15 günde ölçülebilir (t + 15 <= 2026-11-30): CANLI 262, ARA 469, ÖLÜ 332.
- Bölge uzunluğu t'de (s..t; ortanca): 18 mum (CANLI 18, ARA 18, ÖLÜ 23); kovalar 10-19: 546, 20-39: 157, 40+: 361.
- Bölge mumunun yüzde boyu ((H - L) / C) ortancası: %6,4 (CANLI %6,8, ARA %6,2, ÖLÜ %6,6).
- Açık geçerli bölge payı: gerçek bütün geçerli coin-günlerinde 0,075 (59.954 / 802.954); T4 evrenindeki coin-günlerinde 0,076; karıştırılmış seride 0,026 (20.959 / 802.954).
- Bağımsız ikinci sayım (bölge listesinden ilk geçerli gün): bütün coinlerde aynı.
- Kimlik kopyası: IA_SCR/kzemin/olay_kimlik.csv (coin, t, grup); ayrıntı olay_tam.csv; coin-gün durum matrisi durum.pkl (AŞAMA B eş havuzu için).

## 3. Adsız levha
- Tohum 20261208; 12 CANLI + 12 ÖLÜ, karışık sırada; her hücre t'de fiziksel kesik seriden çizildi (kesik seride olay durumu yeniden doğrulandı). 4 PNG x 6 hücre: IA_SCR/kzemin/levha_A_01.png .. levha_A_04.png. Anahtar: IA_SCR/kzemin/levha_A_anahtar.json (ana model yargıdan önce açmaz). Hücre başlığında yalnız sıra no ve bölge mumu yüzde boyu ortancası; coin adı, tarih, grup yok (y ekseninde fiyat düzeyi görünür).

## SINIRLAR
- Yalnız Binance spot USDT; işlem değeri borsa içi. Listeden çıkanlar dahil (U1), ama ad değişimi birleştirilmez.
- 30 günden uzun veri boşluğu bölge taramasında ayrılmaz (z3_tara geçerli mumları sıralı görür); evren şartı (son kesintisiz parçada >= 60 gün) olay gününde uygulanır.
- Olay 'bölgenin ilk geçerli günü'dür; o gün evren / hacim şartından kalan bölge sonradan olay vermez (A5).
- ZEMİN v3 hissede Cemal'in görsel onayından geçmedi; sonuç 'kodun bulduğu bölgeler'dir.

## KONTROL LİSTESİ
IZ_ARA_KZEMIN_KONTROL.md (K1-K14 dolu; `ik_kontrol_kapisi` test / olay / levha komutlarının başında geçti).

## HATA
1. (Ana ajan, kod) Olay tanımının ilk yazımı 'bölge t'de geçerli ve t-1'de aynı bölgeyle geçerli değil' idi: geçerliliği bozulup (dip savunması) yeniden kazanan bölgeye ikinci olay veriyordu (ilk koşu 1.477 olay; 307 coinde bağımsız sayımla fark). Ön kayıttaki 'İLK kez açık ve geçerli' haline düzeltildi (1.064 olay; fark 0). Getiri okunmadan düzeltildi; KONTROL A4'e DÜZELTME notu yazıldı.
2. (Süreç; SINIR) IZ_ARA_KZEMIN_KONTROL.md ve kod, bu ajan değil ana model tarafından ara commit'le (c8bce13, 07:15 UTC) depoya alındı; `test` koşusu (07:12) bu commit'ten önce bitti. Kontrol dosyası koşudan önce diskte yazılıydı ama commit zamanı koşudan sonradır (K9 için not).
3. (Bilgi) ZEMİN v3'ün kendi yapay serileri 7 günlük takvimde 300 günlük tabanla SW'yi kuramıyor (43 hafta < 52); takvim biçiminde taban 420 güne çıkarıldı (A3; beklentiler kaydırıldı, değişmedi).
