# Ders 1 · UDP bağlantısı ve paket başlığı

Bir UDP paketi tek bir mesaj taşır. Oyunun çalıştığı bilgisayarda PowerShell aç, proje klasörüne gir ve yerel demoyu başlat.

```powershell
python .\listen_udp.py --demo --headers
```

Her satırda paket ID’sini, türünü, beklenen boyutu ve alınan paket sayısını izle. Gerçek oyunda aynı görünümü açmak için `--demo` seçeneğini kaldır.

1. `127.0.0.1` bu bilgisayarı, `20777` ise uygulamanın dinlediği UDP portunu belirtir. `bind` bu adresi ve portu dinleyiciye bağlar.
2. `recvfrom` tek bir datagram ve gönderenin adresini getirir. UDP'de paketlerin teslimi ve sıralaması garanti edilmez.
3. F1 25'in 2025 formatında başlık 29 bayttır. İlk 7 baytı tek başına okumak için `struct.unpack_from("<H3xBB", data)` kullanılabilir. `<` küçük uçlu bayt sırasını belirtir, `H` iki bayttan formatı okur, `3x` üç baytı atlar, iki `B` de paket sürümünü ve türünü okur.
4. `Car Telemetry` geldiğinde ID 6 satırında 1352 baytlık araç telemetrisini görürsün. Sayaç bütün paket türlerini toplar. Oyunda ayarladığın 20 Hz, bu hızda gönderilen her tür için ayrı geçerlidir.


**Deney.** `python .\listen_udp.py --demo --speed 0 --headers` ile beklemeden son tabloya git. Neden `Car Telemetry` 320 kez, `Final Classification` yalnızca bir kez geliyor?

Sürüş kanalları tur boyunca güncellenir. Sıralamayı yarışın sonunda bir kez göndermek yeterlidir. `listen_udp.py` içindeki `live_packets` yerel soketten, `demo_packets` ise ayrı bir test portundan okur. İki yol da `protocol.decode` fonksiyonuna ulaşır.

[Sonraki ders · Oyuncu aracı](02-oyuncu.md)
