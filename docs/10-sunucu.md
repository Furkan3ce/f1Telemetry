# Ders 10 · UDP verisini tarayıcıya taşı

[Panelin üç veri kaynağı](../KULLANIM.md#panel) aynı ekranı besler. Kaynak değiştiğinde tarayıcının paket yapısını yeniden öğrenmesi gerekmez.

```text
F1 25 → UDP → Feed.live ─────────────┐
PWL veya demo → Feed.playback ──────┤
                                    ↓
                           Dashboard.ingest
                                    ↓
                           SessionState + Run
                             ↙             ↘
                     WebSocket /ws       GET /api/laps
                     Canlı değerler      Tur noktaları
```

## Veriyi bir kez işle

[hud.py](../hud.py) içindeki `Feed` FastAPI uygulamasıyla başlar. Oyun modunda UDP soketini açar. Kayıt açıksa veriyi zaman damgasıyla diske yazar. [Dashboard.ingest](../hud_data.py) paketi çözer. Anlık panel her kanalın en son taze değerini, karşılaştırma ise eşleşen tur ve araç paketlerini kullanır.

## Zamanı hangi saat belirliyor?

- **Tur süresi** oyunun milisaniye alanından gelir. Geri sarma bu değeri değiştirebilir.
- **Kayıt zamanı** bilgisayarın sürekli ilerleyen saatinden ölçülür. Oynatıcı mesajlar arasındaki beklemeyi bu zamanla belirler.
- **Ekran güncellemesi** yaklaşık saniyede 10 kez gelir. Tarayıcıya gönderilen grafik yaklaşık son 20 saniyeye ait en fazla 420 nokta taşır. Ham kayıt bundan bağımsızdır.

Demo veya kayıt ilk tarayıcı bağlandığında başlar. Duraklatma oynatma saatini de durdurur. Aynı sunucuyu açan sekmeler oynatma ve kayıt durumunu paylaşır.

## Tur verisini sorgula

[Normal demo](../KULLANIM.md#demo) bitince komut penceresini açık bırak ve [tur verisi sorgularını](TERMINAL.md#queries) çalıştır.

İki satırda `ms` değerleri 80000 ve 81600, `valid` değerleri doğru olmalı. Canlı WebSocket iletisinde tur özetleri bulunur. Ayrıntılı sorgu uygun turların noktalarını da verir. Uzun turlar tarayıcı için yaklaşık 800 noktaya seyreltilir. [HTML raporu](TERMINAL.md#rapor) tüm eşleşmiş noktaları kullanır.

Uygun bir turda `splits` üç sektör süresini milisaniye olarak içerir. `derivedS3` üçüncü süre hesaplandığında doğrudur. WebSocket mesajında `boundaries` pistteki iki sınırı metreyle, `crossings` yakın zamandaki geçişleri oynatma veya canlı yayın saatiyle taşır.

`GET /api/reference` etkin pistin kimliğini ve uzunluğunu kullanarak [gerçek yarış turunu](14-gercek-tur.md) ayrı getirir. Böylece aynı referans noktalarını her WebSocket mesajında yeniden göndermeyiz. Normal demodaki pist kurgusal olduğu için bu sorgu `reason` alanında açıklama döndürür.

**Deney.** [Sunucu testinde](../tests/test_server.py) bir kaydın nasıl başlatıldığını, UDP mesajlarının nasıl gönderildiğini ve aynı kaydın nasıl yeniden açıldığını incele. Test kendi geçici portlarını seçer.

## Kayıtları canlı akıştan ayır

**Stop** sonrasında sunucu kapalı dosyayı arka planda indeksler. **Sessions** açıldığında `GET /api/library` klasörü tarar. Dosyaları işleyen iş parçacığı sayesinde UDP dinleyicisi yeni paketleri almaya devam eder. [İki turu sorguladığında](TERMINAL.md#library) yalnızca seçilen eğriler tarayıcıya gelir.

**6 · Session library** modunda sunucu UDP soketi açmaz ve oynatıcı başlatmaz. WebSocket ilk mesajla modu bildirir. [Kütüphane](15-seans-kutuphanesi.md) verilerini HTTP istekleriyle alır.

[Sonraki ders · React ve TypeScript](11-panel.md) · [Ders dizini](../README.md)
