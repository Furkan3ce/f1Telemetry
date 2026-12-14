# Ders 1 · Oyundan gelen ilk paketi oku

[Paneli](../KULLANIM.md#panel) canlı oyun modunda açtığında [hud.py](../hud.py) içindeki `Feed.live` UDP mesajlarını bekler. Önce bu mesajların hangi türden olduğunu bulalım.

## Bir mesajın yolculuğu

1. Oyun, [oyun ayarlarında](../KULLANIM.md#oyun) seçtiğin yerel adrese ve UDP portuna veri yollar. `bind` alıcı soketi o adrese bağlar.
2. Sunucu `sock_recv` ile bir datagram, yani tek bir UDP mesajı alır. UDP mesajlarının ulaşması veya gönderildikleri sırayla gelmesi garanti edilmez.
3. [protocol.decode](../protocol.py) ilk 29 bayttaki ortak başlığı okur. Tür ve uzunluk eşleşiyorsa mesajı uygun veri yapısına dönüştürür.
4. [Dashboard.ingest](../hud_data.py) kabul edilen paketi işleyerek tarayıcının göstereceği durumu günceller.

## Başlığın ilk yedi baytı

Derslerdeki Python örneklerini proje klasöründe çalıştırabilirsin. [Panelin ilk kurulumundan](../KULLANIM.md#panel) sonra PowerShell’de `.\.venv\Scripts\python.exe` ile Python’u aç ve kodu yapıştır. `exit()` ile çıkabilirsin.

```python
import struct
from send_demo import demo_packet

data = demo_packet(1)
format_id, version, packet_id = struct.unpack_from("<H3xBB", data)
print(format_id, version, packet_id, len(data))  # 2025 1 6 1352
```

`<` küçük uçlu bayt sırasını belirtir. `H` iki baytta formatı okur. `3x` oyun yılı ve sürüm alanlarını atlar. İki `B` paket sürümü ve kimliğini okur. Sonuçta ID 6, 1.352 baytlık araç telemetrisidir.

**Deney.** [Paket sayacı](TERMINAL.md#paket) komutunu çalıştır. Örnekte araç telemetrisi 320 kez, yarış sonucu bir kez gelir. Oyunda hangi paketleri göreceğin seans türüne bağlıdır.

[Sonraki ders · Oyuncu aracı](02-oyuncu.md) · [Ders dizini](../README.md)
