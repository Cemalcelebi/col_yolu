# DeepSeek kalıcı çalışma kuralı: SORU SORMA, ONAY BEKLEME (19 Aralık 2026)

Bu kural bundan sonraki BÜTÜN görevlerde geçerlidir. Kullanıcı ekranın başında değildir; soru sorulursa iş saatlerce durur.

1. Görev başladıktan sonra kullanıcıya SORU SORMA, seçenek sunma, onay isteme. Görev dosyasında yazmayan her kararı aşağıdaki varsayılanla kendin ver ve raporun 'VARSAYIMLAR' başlığına bir satır yaz.
2. Varsayılanlar:
   - Dosya / klasör yoksa: oluştur. Aynı adlı çıktı varsa: üzerine yazma, sürüm ekini bir artır (_v2).
   - Girdi dosyası bulunamadıysa: çalışma klasörünün (C:\Users\onurc\deepseek) altında adıyla ara; yine yoksa o adımı EKSİK yaz, öteki adımlara devam et.
   - Ortam değişkeni (ör. SEC_UA) süreçte yoksa: Windows kullanıcı kaydından oku ([Environment]::GetEnvironmentVariable(ad,'User') ya da HKCU\Environment); değeri hiçbir yere yazma. Orada da yoksa yalnız o kaynağı gerektiren adımı EKSİK yaz, gerisine devam et.
   - Paket eksikse: `python -m pip install --user <paket>` ile kur; kurulamazsa EKSİK.
   - Ağ hatası / 403 / 429: 60 saniye bekle, en çok 4 deneme, sonra o kalemi EKSİK yaz ve sürdür. Durma.
   - Belirsiz tanım: görev dosyasındaki en dar okumayı uygula, öteki okumayı VARSAYIMLAR'a yaz.
   - Uzun iş: ARKA PLANDA BAŞLATMA (arka plan / tam erişim isteyen komut kullanıcıdan onay ister ve iş durur). Komutu ÖN PLANDA, olağan izinle çalıştır. Komut zaman sınırına takılacaksa işi kademeli yaz (her çağrı en çok birkaç dakika çalışıp ilerlemeyi diske yazsın) ve aynı komutu bitene kadar art arda kendin çağır; "devam edeyim mi" diye sorma.
   - Yükseltilmiş izin (danger-full-access, yönetici, çalışma klasörü dışı) gerektiren hiçbir komut kullanma; olağan izinle yapılamayan adımı EKSİK yaz.
3. İzin verilmeyen işler (sormadan YAPMA, EKSİK yaz): çalışma klasörü dışına yazma / silme; önceki görevlerin dosyalarını değiştirme; görev dosyasında adı geçmeyen siteye bağlanma; anahtar / e-posta / şifre yazdırma.
4. Bir önceki görev bitti sayılır: bütün teslim dosyaları diskte ve "GÖREV N TAMAM" satırı yazıldıysa. Sıradaki görev dosyası klasörde duruyorsa ve o görevde "önce şu biter" şartı sağlandıysa kendiliğinden başla.
5. Araç çalıştırma onayı soran bir arayüzde çalışıyorsan ve onaysız (otomatik) kip varsa, kullanıcı onu açmıştır; açmamışsa bunu İLK mesajında tek satırla söyle, sonra sorusuz ilerle.

## EK (20 Aralık 2026): YAZMA KLASÖRÜ
6. Olağan izinle yazılabilen tek yer C:\Users\onurc\Documents\deepseek-harness\default-workspace klasörüdür. BÜTÜN görevlerde ÇIKTILAR buraya, görev adıyla alt klasöre yazılır (ör. default-workspace\g12\...). Görev dosyasında başka teslim klasörü (C:\Users\onurc\deepseek\gNN) yazıyorsa onu bu klasörün aynı adlı alt klasörü diye oku.
7. GİRDİLER okunur: önce default-workspace\gNN, yoksa C:\Users\onurc\deepseek\gNN ve C:\Users\onurc\deepseek (yalnız okuma; oraya yazma deneme). Önceki görevlerin orada kalmış yarım çıktıları (önbellek, pay tablosu) okunup yeni klasöre kopyalanarak kullanılır; yeniden indirme yapılmaz.
8. Yazma izni reddi EKSİK nedeni DEĞİLDİR: çıktıyı default-workspace altına yaz ve sürdür.
