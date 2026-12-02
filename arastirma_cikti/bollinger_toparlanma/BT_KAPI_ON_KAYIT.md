# BT BÜYÜK DÜŞÜŞ KAPISI — ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara): "Kodun bulduğu bütün bölgelerde fiyat büyük zaman diliminde düşmüş mü? Bu zorunlu." Dedektörün ön koşulu yalnız 'soba başında kapanış, önceki 250 gün / 104 hafta zirvesinin en çok yarısı' idi; tek bir sıçramanın zirvesi de bunu sağlıyordu (IK_HATA, Ç292: 'sürekli düşen' şarta çevrilmemişti).

## Sayım (sonuç OKUNMADAN; bt_kapi_bayrak.py)
V1 günlük 1.844 olay: zirve yaşı ortancası 284 bar; bir yıl öncesine göre fiyat: yüksek ya da eşit %14, 0 ile -%30 arası %11, -%30 ve altı %75. V1 haftalık 325 olay: %21 / %18 / %60.

## Kapı (SABİT; sayımdan önce yazılan eşikler, sonuç görülmeden)
Olay için soba başı s'de, kontrol barı için u'da; yalnız geçmiş barlar:
- a: kapanış, önceki 500 günlük (haftalıkta 104 haftalık) barın en yüksek High'ının en çok yarısı;
- b: o zirve en az 120 günlük (haftalıkta 26 haftalık) bar önce (yeni sıçrama / yeni çöküş değil);
- c: kapanış, 250 günlük (haftalıkta 52 haftalık) bar önceki kapanışın en çok 0,70 katı (sıçrayıp eski yerine dönen hisse değil).
Üçü birden = KAPI. Geçen: V1 günlük 1.264 (2016-19: 447; 2020-22: 817); V1 haftalık 187 (72 / 115); V2 günlük 494 (184 / 310); V2 haftalık 127 (41 / 86).

## Ölçü (BT_SONRASI_ON_KAYIT.md ile AYNI cetvel; eşik değişmez)
- Olay sonuçları bt_sonrasi_satir.pkl'den (giriş t+1 açılış, 15 mum, önce +%5 / önce -%5); yeniden hesap yok.
- Eşli kontrol: bt_kontrol.pkl'deki 'orta bandın üstüne dönüş' barlarından YALNIZ KAPI'dan geçenler (günlük 22.476; haftalık 2.509); eş hücre = aynı takvim ayı x aynı düşüş kovası; eş hücresinde < 10 kontrol olan olay 'eşsiz', ölçüden çıkar.
- Fark_K = ort(önce kâr göstergesi - eş kontrol payı), Fark_Z aynı; ay kümeli bootstrap %95 (2.000 çekim; tohum 2921); güç = Φ(0,05 / se - 1,96); plasebo 200 sahte set.
- HÜCRE TUTAR: n >= 100, Fark_K > 0, GA alt ucu > 0, Fark_Z <= 0.
- KARAR (V1 günlük, kapılı; ANA): iki dönemde TUTAR -> 'AÇIK VERİDE ADAY (dedektör + büyük düşüş kapısı)'; en az bir dönemde tutmuyor ve o dönemde güç >= 0,80 -> 'TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'. Haftalık: aynı kural, ayrı karar (2016-19'da n 72 < 100: baştan tutamaz; en çok ÖLÇÜLEMEDİ).
- Bilgi (karar değil): V2 kapılı; V1 kapıdan geçmeyenler (eski eşli kontrolle); ±%10 payları; R15 ortanca.
- Okuma sınırı: Cemal'in görsel onayı yok; sonuç 'dedektör + kapı bölgeleri' için. Kapı Cemal'in sözünden türetildi ama eşikleri ana modelin seçimi; ilk ölçümün (Ç293) toplam sonucu görüldükten sonra yazıldı (alt küme ayrımı görülmedi). Yalnız ABD; yaşayan evren; 2023+ yok.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | kontrol barları da aynı KAPI'dan geçer; eş hücre aynı ay x düşüş kovası; aynı tür bar (orta bant üstüne dönüş) |
| K2 | geleceğe bakma | EVET | kapı bayrakları yalnız s / u öncesi barlardan (bt_kapi_bayrak.py bayrak(): H[lo:i], C[i - yil]); sonuçlar t+1 sonrası |
| K3 | geçerli bar | EVET | seri dedektörle aynı süzme (H > L, Volume > 0, L > 0); haftalık cuma bitişli toplama |
| K4 | tekilleştirme | EVET | olaylar hisse içi çakışmasız (bt_olay.pkl); ay kümeli bootstrap; ortanca R15 ayrıca |
| K5 | giriş fiyatı | EVET | giriş t+1 açılışı (bt_sonrasi_satir.pkl E sütunu; Ç293 ile aynı) |
| K6 | veri birimi | EVET | yalnız ABD, USD; MUM_IZI açık kopya; bölünme düzeltmesi kaynakta |
| K7 | hayatta kalma | EVET | yaşayan evren (batanlar yok); olay ve kontrol aynı evrenden; raporda sınır olarak yazılı |
| K8 | örneklem ve dönem | EVET | iki dönem ayrı hücre; n >= 100 şartı; güç 5 puan için; haftalık 2016-19 n 72 baştan yetersiz yazıldı |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce ayrı commit + push; kapı eşikleri sayım betiğinde sabit; cetvel Ç293 ile aynı |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok; yalnız fiyat serisi |
| K11 | yeniden üretim | EVET | Ç293 hücreleri ana modelce ayrı kodla üretilmişti; kapılı hücrelerde plasebo ortalaması 0 denetimi |
| K12 | ifade | EVET | sonuç 'dedektör + büyük düşüş kapısı bölgeleri' için; Cemal'in kalıbı için hüküm yok (görsel onay yok) |
| K13 | süreç | EVET | kontrol kapısı bt_kapi_olcum.py başında çağrılır; yalnız kendi dosyaları adıyla commit |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |
