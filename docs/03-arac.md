# Ders 3 · Sürüş girdilerini ve lastikleri ekrana yerleştir

[Normal demoyu](../KULLANIM.md#demo) aç. **Live dashboard** içinde direksiyon, gaz, fren ve dört lastiği izle. Bunların çoğu aynı araç kaydından gelir.

## Araç kaydını oku

[CarTelemetryData](ALANLAR.md#cartelemetrydata) içinde her konum aracın ilk baytına göre ölçülür. Bir sonraki araç 60 bayt ileridedir.

| Bayt | Alan | Ekranda nasıl okunur? |
|---|---|---|
| 0–5 | Hız ve gaz | Hız km/sa, gaz yüzde |
| 6–13 | Direksiyon ve fren | −0,5 direksiyonda sola %50 girdi demektir. Fren 0–1 aralığındadır. |
| 14–15 | Debriyaj ve vites | Vites işaretli tek bayttır. |
| 16–18 | Motor devri ve DRS | Devir dev/dk, DRS açık veya kapalı |
| 19–29 | Devir göstergesi ve fren sıcaklıkları | Fren sıcaklığı ile lastik sıcaklığı ayrı ölçümlerdir. |
| 30–37 | Yüzey ve iç sıcaklık | Dörder adet °C değeri |
| 38–39 | Motor sıcaklığı | °C |
| 40–55 | Dört lastiğin basıncı | psi |
| 56–59 | Dört tekerleğin temas yüzeyi | Yüzey türü kodu |

## Aracın önünü yukarı çevir

Paketin ilk iki değeri arka lastiklere aittir. [Dashboard.snapshot](../hud_data.py) aynı `2, 3, 0, 1` sırasını sıcaklık, basınç ve aşınmada kullanır. [Tyres](../web/src/main.tsx) ölçümleri araç çiziminin doğru köşesine koyar.

| Paneldeki konum | Paket indeksi | İlk demo karesinde yüzey | İç |
|---|---:|---:|---:|
| Ön sol | 2 | 93 °C | 88 °C |
| Ön sağ | 3 | 91 °C | 86 °C |
| Arka sol | 0 | 97 °C | 92 °C |
| Arka sağ | 1 | 95 °C | 90 °C |

**Deney.** İlk frenlemede demoyu duraklat. **Inner** ve **Surface** düğmeleriyle ön lastikleri karşılaştır. [send_demo.py](../send_demo.py) içindeki `front_heat` örnek fren girdisini ön yüzey sıcaklığına ekler. Canlı sürüşte ölçümler doğrudan oyundan gelir.

[Sonraki ders · Paketler ve olaylar](04-paketler.md) · [Ders dizini](../README.md)
