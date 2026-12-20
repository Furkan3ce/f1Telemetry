# Ders 2 · Kendi aracının hızını, vitesini ve gazını bul

**Live dashboard → Car telemetry** bölümünde gördüğün hız tek bir araca aittir. ID 6 paketi ise 22 araç kaydı içerir. Oyuncuyu başlıktaki `m_playerCarIndex` alanı belirler.

## Doğru araca git

Başlık 29 bayt, her araç 60 bayt ve sondaki ek alanlar 3 bayttır. Toplam uzunluk `29 + 22 × 60 + 3 = 1352` bayttır. İndeks sıfırdan başladığı için demodaki 3 değeri dördüncü aracı seçer.

```python
import struct
from send_demo import demo_packet
from protocol import decode, player_sample

data = demo_packet(1)
packet = decode(data)
i = packet.m_header.m_playerCarIndex
offset = 29 + i * 60
speed, throttle, gear = struct.unpack_from("<Hf9xb", data, offset)
print(i, offset, speed, gear, round(throttle * 100))  # 3 209 121 3 5
print(player_sample(packet).speed_kmh)               # 121
```

| Araç içindeki bayt | Biçim | Anlam |
|---|---|---|
| 0–1 | `H` | Hız, km/sa |
| 2–5 | `f` | Gaz, 0 ile 1 arasında |
| 6–14 | `9x` | Bu örnekte direksiyon, fren ve debriyajı atla |
| 15 | `b` | Vites, −1 geri, 0 boş, 1–8 ileri |

[protocol.player_sample](../protocol.py) araç indeksini doğrular. Panelde sıfır gaz `0%` olarak görünür. Telemetri henüz ulaşmadıysa değer yerinde `—` görürsün.

**Deney.** Örnekte `i = 0` yapıp başlangıç konumunu yeniden hesapla. Hız 270 km/sa, vites 8 çıkar. Bu değerler demodaki rakibe aittir. Başlıktaki indeksi sabitlemek yanlış aracı göstermeye yol açar.

[Sonraki ders · Sürüş girdileri ve lastikler](03-arac.md) · [Ders dizini](../README.md)
