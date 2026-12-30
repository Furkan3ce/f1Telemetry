# Ders 8 · Otomatik kontroller ve oyun testi

[Panel.cmd](../Panel.cmd) menüsünden **4** seç. Komut penceresindeki sonucun `OK` olduğunu doğrula. `skipped` varsa atlanan testin yanındaki nedeni oku. Testlerin sayısı sürüme göre değişebilir.

## Hangi test neyi kontrol eder?

| Dosya | Kontrol |
|---|---|
| [test_protocol.py](../tests/test_protocol.py) | Paket boyutları, alan konumları, olaylar ve oyuncu seçimi |
| [test_local.py](../tests/test_local.py) | Yerel UDP, PWL, JSONL, HTML ve tur farkı |
| [test_restart.py](../tests/test_restart.py) | Çizgiye dönüş, tur ortasına geri sarma ve geciken mesajlar |
| [test_hud.py](../tests/test_hud.py) | Panelin gösterdiği değerler, eski verinin kaybolması ve canlı grafiğin sıfırlanması |
| [test_server.py](../tests/test_server.py) | Geçici portlarda kayıt, WebSocket, tekrar oynatma, çevrimdışı kütüphane ve rapor indirme |
| [test_library.py](../tests/test_library.py) | SQLite indeksi, seans kimlikleri, tur uygunluğu, notlar, pist eşleştirme ve raporlar |
| [test_sectors.py](../tests/test_sectors.py) | Pist kimlikleri, eksik sınırlar, sürelerin geçerliliği, sektör geçişleri ve rapor |
| [test_docs.py](../tests/test_docs.py) | Kılavuzdaki menü, sürüm, yerel bağlantılar, komutlar, paket tabloları ve derlenmiş paneldeki İngilizce etiketler |
| [test_reference.py](../tests/test_reference.py) | 24 pistte en hızlı temiz tur, mesafe ölçekleme, eksik veri ve Monza karşılaştırması |

Örneğin ID 15’in son elemanının konumu `29 + 2 + 49 × 22 + 21 = 1130` bayttır. Satır ve sütunlar yer değiştirirse toplam boyut aynı kalabilir. Bu yüzden protokol testinde boyutun yanında alanın konumu da kontrol edilir.

## Geliştirirken testleri tekrarla

Paneli bir kez kurduktan sonra proje klasöründe PowerShell aç. [check.py](../check.py) Python dosyalarını, Markdown belgelerini, başlatıcıyı, rapor şablonunu, arayüz paket bilgisini, TypeScript ve CSS kaynaklarını ve örnek PWL dosyalarını izler. Değişiklik gördüğünde testleri yeniden başlatır. `Ctrl+C` ile durdurabilirsin.

[Otomatik test takibini başlat](TERMINAL.md#watch).

Otomatik testler oyunu veya tarayıcıyı açmaz. Arayüzü değiştirdiğinde [derleme adımlarını](11-panel.md) uygula. Normal demoda dört sekmeyi, restart demosunda hatalı denemenin temizlendiğini ve [Monza demosunda](14-gercek-tur.md) farkın yalnızca S2’de oluştuğunu ayrıca kontrol et. [Kütüphane örneğini](15-seans-kutuphanesi.md) açıp **Swap laps** işleminin farkın işaretini değiştirdiğini doğrula.

## Gerçek sürüş kontrolü

1. [Canlı oyuna bağlan](../KULLANIM.md#oyun). Antrenmana girmeden önce kaydı başlat. Oyunla birlikte aynı porta örnek veri gönderme.
2. Düzlükte hız, vites ve gazı, virajda fren ve direksiyonu kontrol et. Lastik ekranında ön ve arka değerleri karşılaştır.
3. Pit çıkışından sonra bir temiz tur tamamla. Sonraki denemeyi baştan başlatıp tamamla. Çizgiyi geçtikten sonra birkaç saniye daha ilerle.
4. Kaydı durdur. [Tekrar oynat](../KULLANIM.md#kayit) ve tur sürelerini oyunla karşılaştır. **Sectors** açıkken S1, S2 ve S3 sürelerine de bak. Fark varsa dosyayı, oyun modunu ve paneldeki uyarıyı sakla.

5. Aynı pistte ayrı bir seans kaydet. [Sessions](../KULLANIM.md#library) ekranında iki farklı satırdan birer tur seç. **Export HTML** ile aldığın rapordaki bitiş farkını ekrandakiyle karşılaştır.

Gerçek bir seansta tüm paket türlerinin gelmesi gerekmez. Örneğin lobi, yarış sonu ve zaman denemesi verileri farklı koşullarda gönderilir.

[Sonraki ders · Restart ve geri sarma](09-restart.md) · [Ders dizini](../README.md)
