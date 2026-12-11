# EK ÖN KAYIT — SEÇİLMİŞ LİSTE + BOLLINGER: TREND SÜZGEÇLERİ (10 Aralık 2026; ABD)

Ana iş tanımı: IZ_ARA7_LISTE_BOLL_IS_TANIMI_2026-12-10.md (7f28e1a). Ana ölçüm bitti (etiket: al-sat bu listede beklemeyi geçiyor, seçim rastgele listeden iyi değil; kırılgan). Bu EK, ana sonuç görüldükten SONRA ama EK kolları koşulmadan ÖNCE yazıldı.
Gerekçe (somut kusur; 'sonuç tutmadı' değil): Cemal'in itirazı "kod hisseyi tam düşüş trendi içinde almış, hiçbir şey gözetmeden girmiş". Ana ölçümde puanlı listenin girişlerinin %63'ü 200 günlük ortalamanın altında (puanın P6 maddesi tepeden %30 - 70 düşmüş hisseyi seçiyor): liste düşüş trendini elemiyor. Sıradaki denemeler önceden yazılıydı (Ç399: piyasa süzgeci; Devir 6 - 7: yükselen ortalama).
Açık veri: sonuç en fazla ADAY; ileri test 2027 listesi. Veride batan şirket yok. Öneri değildir.

## KOLLAR (her biri ana kurguda TEK şeyi değiştirir; liste, kural, para, kura sıraları, tarihler ana işle aynı)
- T1 HİSSE TRENDİ (giriş süzgeci): puanlı liste aynı; giriş yalnız sinyal günü t'de kapanış 200 panel satırı ortalamasının ÜSTÜNDEYSE yapılır (ortalamanın tanımı ana işin işlem tablosundaki 'girişte 200 gün ort. altında' ölçüsüyle aynı; 200 satır yoksa giriş yok). Çıkış aynı.
- T2 LİSTE TRENDİ (puan maddesi): P6 (tepeden %30 - 70 aşağı) yerine P6' = karar günü kapanışı 200 panel satırı ortalamasının üstünde; öteki maddeler, eşitlik sırası, N = 20 aynı; liste yeniden kurulur. Giriş süzgeci yok.
- T3 PİYASA SÜZGECİ: puanlı liste aynı; likit evrenin (ev) eşit ağırlıklı endeksi (günlük kapanıştan kapanışa getirilerin o gün evrendeki geçerli hisselerdeki ortalaması, birikimli) sinyal günü t'de kendi 200 satırlık ortalamasının ALTINDAYSA o sinyalle giriş yapılmaz. Çıkış aynı.
- Kontroller (her kol için): aynı değişiklik (a) aynı 200 rastgele liste dizisine, (b) bütün uygun havuza uygulanır; listeyi beklemek (T2'de yeni listeyi beklemek) yazılır.

## YAZILACAKLAR (her kol)
Süren hesap 2021 .. 2026-08-31: ortanca [5; 95], en derin düşüş, en kötü yıl; her yıl baştan 6 yıl (kural / beklemek); taban kolu (süzgeçsiz puanlı liste) aynı kura sırasında geçme payı; puanlı listenin aynı süzgeçli rastgele listeler içindeki yeri; bütün havuzda süzgeçli / süzgeçsiz; işlem düzeyi: işlem sayısı, kârlı pay, ortalama, ortanca, en kötü %5, -%20 ve altı pay, +%20 ve üstü pay; yuvaların ortalama doluluğu (parada kalma).

## ETİKET (kol başına; önceden yazılı)
- a: süren hesapta kol, taban kolunu kura sıralarının en az %90'ında geçiyor.
- b: kol, kendi listesini beklemeyi geçiyor (süren) VE en derin düşüşü taban kolundan küçük.
- c: aynı değişiklik bütün uygun havuzda da süzgeçsiz havuz + kuralı kura sıralarının en az %90'ında geçiyor (etki listeye özgü şans değil).
- a + b + c EVET -> 'SÜZGEÇ İYİLEŞTİRİYOR (ADAY)'; a EVET, c HAYIR -> 'YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)'; a HAYIR, b'nin düşüş kısmı EVET -> 'DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR'; ötekiler -> 'İYİLEŞTİRMİYOR'.

## MEKANİK
- Süzgeçsiz koşu ana işin sayılarını birebir vermeli (1.487 [1.278; 1.574]; havuz 2.007). T1 / T3 süzgeçleri yalnız t gününe kadarki veriyi kullanır (kesme denetimi: en az 300 rastgele (hisse, gün) kararında veri t'de kesilince karar aynı). T2 listesi dosyaya getirisiz yazılır, sonra koşulur.
- Yasaklar, dosya kuralları ve kontrol listesi ana iş tanımındakiyle aynı (K1 - K14 yanıtları değişmedi). Kod: liste_boll.py'ye 'ek' komutu eklenir (ana komutların çıktısı değişmez); sonuç liste_boll_ek_sonuc.json; rapor IZ_ARA7_LISTE_BOLL_EK_RAPOR.md.
