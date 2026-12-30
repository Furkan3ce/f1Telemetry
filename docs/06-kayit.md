# Ders 6 · Sürüşü zamanlamasıyla sakla

[Record ve Stop](../KULLANIM.md#kayit) düğmeleri bir `.pwl` dosyasına yazmayı başlatır ve bitirir. [Feed.toggle_recording](../hud.py) her başlangıçta `recordings` altında yeni bir dosya açar. Kayıt düğmesi o anda izlediğin seansı sıfırlamaz.

## Dosyanın içinde ne var?

[capture.py](../capture.py) dosyasındaki PWL biçimi kendi sürüm baytını taşır. İlk dokuz bayt dosyayı tanımlar. Sonraki üç öğe her UDP mesajı için tekrarlanır.

| Parça | Uzunluk | İçerik |
|---|---|---|
| Dosya başlığı | 9 bayt | `PITWALL` imzası, biçim sürümü 1 ve kaynak baytı |
| Kayıt zamanı | 8 bayt | Başlangıçtan beri geçen nanosaniye |
| Uzunluk | 2 bayt | UDP mesajının bayt sayısı |
| Veri | Değişken | Alındığı hâliyle tek mesaj |

Kaynak baytı demo için 1, normal UDP girişi için 0’dır. `<QH` zaman ile uzunluğu küçük uçlu okur. Sunucu veriyi çözmeden önce diske yazdığı için reddedilen bir mesaj da sonradan incelenebilir. Oyunda zamanı geri aldığında dosya yazılmaya devam eder. Hatalı denemeyi analiz aşamasında ayırırız.

## Kaydın kütüphanedeki karşılığı

**Stop** dosyayı kapatır. [Kütüphane](15-seans-kutuphanesi.md) bu dosyadaki seansları ve turları `recordings/library.sqlite3` içine indeksler. Bir kayıt sırasında oyunda yeni bir seans başlatırsan tek dosyada birden fazla seans bulunabilir. **Sessions** ekranında satırı açıp dosya adıyla seans kimliğini karşılaştır. Ad, not ve favori tur veritabanında tutulur. [Yedek alırken](../KULLANIM.md#library) klasörü birlikte kopyala.

## Aynı kaydı tekrar kullan

[demo.pwl](../ornekler/demo.pwl) dosyasını `Panel.cmd` üzerine sürükle. İlk turu 0,5×, ikinciyi 2× hızla izle. Oynatma hızı mesajlar arasındaki beklemeyi değiştirir. Tur sürelerini doğrudan oyun paketinden alırız.

**Deney.** [Terminal rehberindeki demo kayıt komutuyla](TERMINAL.md#udp) `practice.pwl` dosyasını oluştur. Hedef dosya mevcutsa yeni ad seç. Dosyayı `Panel.cmd` üzerine sürüklediğinde panelin altındaki `PWL · Demo` etiketini kontrol et.

[JSONL dışa aktarma](TERMINAL.md#rapor) her çözülebilen paketi bir satıra yazar. Diziler listelere, sonlu olmayan sayılar `null` değerine dönüşür. 64 bit `m_sessionUID` değerini JavaScript’te kullanırken büyük tam sayıları koruyan bir JSON okuyucusu seç.

[Sonraki ders · Tur analizi](07-analiz.md) · [Ders dizini](../README.md)
