# Ders 3 · Sürüş girdileri ve lastik sıcaklıkları

İlk 38 baytı elle çözmek için `struct.Struct("<HfffxbHB11x4s4s")` kullanılabilir. Projede `layouts.CarTelemetryData` aynı alanları isimleriyle tanımlar. `protocol.player_sample` aracı seçer ve değerleri doğrular. Bir sonraki araca geçerken adım hâlâ 60 bayttır.

| Araç kaydındaki konum | Biçim | İçerik |
|---|---|---|
| 0–5 | `Hf` | Hız ve gaz |
| 6–13 | `ff` | Direksiyon (−1 tam sol, 0 merkez, +1 tam sağ) ve fren (0–1) |
| 14–15 | `xb` | Debriyajı atla, işaretli vitesi oku |
| 16–18 | `HB` | Motor devri (dev/dk) ve DRS (0 kapalı, 1 açık) |
| 19–29 | `11x` | Devir ışıklarına ve fren sıcaklıklarına ayrılan alanı atla |
| 30–33 | `4s` | Dört lastiğin yüzey sıcaklığı, °C |
| 34–37 | `4s` | Dört lastiğin iç sıcaklığı, °C |

Her `4s` dört baytlık bir `bytes` nesnesi döndürür. Her bayt tek bir lastiğin sıcaklığıdır. `WheelTemperatures(*surface)` bu dört değere oyunun gönderim sırasına göre ad verir. Panel ön lastikleri üst satırda göstermek için bu adları kullanır.

| Paket sırası | Tekerlek | 15. örnekte yüzey | 15. örnekte iç |
|---|---|---|---|
| 0 | Arka sol | 97 °C | 92 °C |
| 1 | Arka sağ | 95 °C | 90 °C |
| 2 | Ön sol | 93 °C | 88 °C |
| 3 | Ön sağ | 91 °C | 86 °C |

`terminal_view.py` içindeki `format_telemetry` sayıları paneldeki satırlara dönüştürür. Örneğin `steer = -0.5` girdisi `Sol %50` görünür. Bu yüzde, oyundaki tam sol girdisinin yarısını ifade eder. DRS göstergesi kanadın o andaki açık veya kapalı durumunu gösterir.

**Küçük deney.** `python .\listen_udp.py --demo` ile sürüşü başlat. DRS açıkken gaz ve freni izle. Frenleme başladığında ön lastiklerin yüzey ve iç sıcaklıklarını karşılaştır. Demoda ön yüzey sıcaklığına fren girdisine bağlı bir artış ekledik. Bu ilişkiyi `send_demo.py` içindeki `front_heat` satırında bulabilirsin. Oyuna bağlandığında panel doğrudan paketteki sıcaklıkları gösterir.

[EA F1 25 UDP paket dokümanı](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf)

[Sonraki ders · Paket şeması](04-paketler.md)
