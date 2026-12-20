# Ders 4 · Paketleri ve olay kodlarını ayırt et

Pitwall 16 paket türünü ve 21 olay kodunu tanır. **Live dashboard** seçili ölçümleri gösterir. Bir paketin tüm alanlarını incelemek için [alan dizinini](ALANLAR.md) ve [paket inceleme komutunu](TERMINAL.md#paket) kullan.

## Türden yapıya

[protocol.decode](../protocol.py) formatı, türü, paket sürümünü, uzunluğu ve seans süresini doğrular. `PACKETS` tablosu kimliği [layouts.py](../layouts.py) içindeki yapıya bağlar. Yapılar küçük uçlu bayt sırasını kullanır. `from_buffer_copy` verileri alanlar arasında boşluk bırakmadan tanımlanmış yapıya kopyalar.

```python
from send_demo import demo_packet
from protocol import decode, packet_dict

packet = decode(demo_packet(15))
i = packet.m_header.m_playerCarIndex
print(packet.m_carTelemetryData[i].m_speed)  # 135
print(packet_dict(packet)["packetName"])    # Car Telemetry
```

## Aynı paket, farklı olay

ID 3 paketi 45 bayttır. Ortak başlıktan sonra dört karakterlik olay kodu ve 12 bayt ayrıntı gelir. Bu son bölümün yorumunu `EVENTS` tablosu seçer.

| Kod | Ayrıntı | Uygulamadaki anlamı |
|---|---|---|
| `SSTA` | Ek alan yok | Seans başlar. |
| `FLBK` | Geri dönülen kare ve seans zamanı | Etkilenen tur yeniden değerlendirilir. |
| `SGSV` | Araç indeksi ve bekleme süresi | Dur-kalk cezasının tamamlanması kayda geçer. |

Tanınmayan bir olayın baytları JSON içinde `rawHex` olarak saklanır. Olay kodu ile paket ID’sini ayrı düşün. `SSTA` ve `FLBK` aynı ID ile taşınır.

**Deney.** [Tek paket inceleme](TERMINAL.md#paket) örneğindeki `--inspect 6` seçeneğini `--inspect 3` yap. İlk olay `SSTA` olur. `--inspect 4` ile katılımcıların `m_numActiveCars` değerini 22 elemanlı dizi kapasitesiyle karşılaştır.

[Sonraki ders · Anlık durum](05-durum.md) · [Ders dizini](../README.md)
