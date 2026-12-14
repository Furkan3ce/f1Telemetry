# Pitwall · Ders 1 — F1 25 UDP bağlantısı

İlk hedef, oyun laptopunda F1 25'in paket gönderdiğini görmek. Python 3 yeterli. Proje bu aşamada Python'ın standart kütüphanesini kullanıyor.

## Oyunu açmadan dene

Bu klasörde iki PowerShell penceresi aç. İlkinde dinleyiciyi çalıştır.

```powershell
python .\listen_udp.py
```

İkinci pencerede örnek paketleri gönder.

```powershell
python .\send_demo.py
```

İlk terminalde aşağıdaki satırı görmelisin. Sayaç, özetler tamamlandığında 40'a ulaşır. Dinleyiciyi `Ctrl+C` ile kapatabilirsin.

```text
ID 6: Car Telemetry | format 2025 | v1 | 1352 bayt
```

## F1 25'e bağla

Dinleyiciyi **oyunun çalıştığı Windows laptopta** başlat. Oyun içinde **Game Options → Settings → Telemetry Settings** bölümünden aşağıdaki ayarları seç ve bir pist seansına gir.

| Oyun ayarı | Değer |
|---|---|
| UDP Telemetry | On |
| UDP Broadcast Mode | Off |
| UDP IP Address | `127.0.0.1` |
| UDP Port | `20777` |
| UDP Send Rate | `20 Hz` |
| UDP Format | `2025` |

Piste çıktığında terminalde paket sayısı artmalı. `Car Telemetry`, `Lap Data` ve diğer türler geldikçe kendi satırlarını görürsün. **20 Hz** bazı paket türlerinin gönderim ayarıdır. Sayaç bütün türleri toplar.

- Paket bekleniyorsa oyunun UDP ayarlarını kontrol et ve aktif bir seansa gir.
- Farklı format görünüyorsa **UDP Format** ayarında `2025` seç.
- Port kullanımda görünüyorsa oyunun ve dinleyicinin portunu birlikte değiştir. Örneğin `python .\listen_udp.py --port 20778` komutuyla deneyebilirsin.

## Kodda neler oluyor?

1. `127.0.0.1` bu bilgisayarı, `20777` ise uygulamanın dinlediği UDP portunu belirtir. `bind` bu adresi ve portu dinleyiciye bağlar.
2. `recvfrom` tek bir datagram ve gönderenin adresini getirir. UDP'de paketlerin teslimi ve sıralaması garanti edilmez.
3. F1 25'in 2025 formatında başlık 29 bayttır. `<H3xBB`, ilk 7 baytı okur. `<` küçük uçlu bayt sırasını belirtir, `H` iki bayttan formatı okur, `3x` üç baytı atlar, iki `B` de paket sürümünü ve türünü okur.
4. `Car Telemetry` türü geldiğinde paket ID'si, sürümü ve uzunluğu görünür. Bu derste sayaç ve başlığı doğruluyoruz. Sonraki derste aynı paketin gövdesinden kendi aracımızın hızını, vitesini ve gazını okuyacağız.

[EA F1 25 UDP paket dokümanı](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf)
