# Ders 2 · Kendi aracını bul ve üç alanı oku

Yalnızca hız, vites ve gaz konumunu görmek için `python .\listen_udp.py --compact` komutunu kullan. 2025 formatındaki `Car Telemetry` v1 paketi 29 baytlık başlık, her biri 60 bayt olan 22 araç kaydı ve 3 son bayttan oluşur. Toplam uzunluk 1352 bayttır.

Başlıktaki `m_playerCarIndex` alanı, sıfırdan sayınca 27. konumdadır. Oyuncu indeksini her pakette yeniden okuruz. Örneğin demoda indeks 3, yani dördüncü araç seçilir. Kaydın başlangıcına ulaşmak için başlığın ve önceki üç aracın kapladığı baytları atlarız.

```python
offset = 29 + 3 * 60  # 209
speed, throttle, gear = struct.unpack_from("<Hf9xb", data, offset)
```

| Araç kaydındaki konum | Biçim | Okunan bilgi |
|---|---|---|
| 0–1 | `H` | Hız, km/sa |
| 2–5 | `f` | Gaz, 0 ile 1 arasında. Örneğin 0,75 ekranda %75 olur. |
| 6–14 | `9x` | Direksiyon, fren ve debriyaj için ayrılan 9 baytı atla |
| 15 | `b` | İşaretli vites değeri. −1 geri, 0 boş, 1–8 ileri. |

**Küçük deney.** `send_demo.py` içinde ilk araç sabit 270 km/sa hızla 8. viteste gidiyor. Oyuncunun verileri ise 209. konumda başlıyor. Dinleyicideki `offset` hesabını kâğıt üzerinde oyuncu indeksi 0 için tekrarla. İndeksi sabit 0 alırsan ekranda hangi aracın değerlerini görürsün?


**Kontrol.** İndeks sıfırsa başlangıç 29 olur ve demodaki rakibi okursun. `protocol.player_sample` gerçek araç indeksini başlıktan alır. Aralık dışındaki değeri diziye erişmeden durdurur.

```powershell
python .\listen_udp.py --demo --compact
python .\listen_udp.py --demo --inspect 6
```

İkinci komutun çıktısında `m_header.m_playerCarIndex` ve `m_carTelemetryData[3]` alanlarını karşılaştır. İlk karede hız 121 km/sa, vites 3 ve gaz yaklaşık %5 olur. Ondalıklı gaz bilgisinin küçük basamak farkları 32 bit kayan nokta gösteriminden kaynaklanır.

[Sonraki ders · Sürüş girdileri](03-arac.md)
