# Ders 4 · 16 paket ve 21 olay

Bir datagramın ilk 29 baytı ortak başlıktır. `protocol.decode` önce formatı, türü, sürümü, toplam uzunluğu ve seans süresini doğrular. `PACKETS` tablosu ID’yi beklenen yapıya bağlar. `layouts.Record` sınıfı küçük uçlu bayt sırasını ve boşluksuz yerleşimi kullanır.

```python
from send_demo import demo_packet
from protocol import decode, packet_dict

packet = decode(demo_packet(15))
i = packet.m_header.m_playerCarIndex
print(packet.m_carTelemetryData[i].m_speed)  # 135
print(packet_dict(packet)["packetName"])    # Car Telemetry
```

`from_buffer_copy` gelen baytları yapıya kopyalar. İç içe dizilerdeki adlar EA’nın TXT şemasına uygundur. PDF’deki `m_carSetups` TXT dosyasında `m_carSetupData`, `m_vehicleFiaFlags` ise `m_vehicleFIAFlags` olarak geçer. Her iki belgedeki konumlar aynıdır.

## Olayların değişken içeriği

ID 3 toplam 45 bayttır. Başlıktan sonraki dört karakter olay kodudur. Son 12 baytı bu koda göre yorumlarız. Örneğin `SGSV` bir araç indeksi ve saniye cinsinden bekleme süresi, `FLBK` ise kare ve zaman taşır. Bazı olaylarda ayrıntı boş gelir. Tanınmayan olayın verisi `rawHex` alanında korunur.

```powershell
python .\listen_udp.py --demo --inspect 3
python .\listen_udp.py --demo --inspect 15 --speed 0
```

İlk komutun çıktısında `SSTA` olayını bul. İkincisinde `m_positionForVehicleIdx` dizisini incele. Bu dizi en çok 50 satır ve her satırda 22 araç tutar. `m_lapStart` ilk satırın tur indeksidir. `m_numLaps` geçerli satır sayısını verir.

**Deney.** `--inspect 4` ile isimleri ve renkleri oku. 22 kayıtlık bir dizinin yalnızca ilk dört elemanı demoda doludur. Gerçek seansta aktif araçları ayırt etmek için `m_numActiveCars` ile birlikte tur paketindeki `m_resultStatus` değerini kontrol et.

[Alan ve bayt tablosu](ALANLAR.md) · [Sonraki ders · Kanalları birleştirme](05-durum.md)
