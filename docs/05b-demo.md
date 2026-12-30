# Ders 5B · Oyunsuz bir seans üret

[Normal demo ve restart demosu](../KULLANIM.md#demo) farklı sorunları sınar. Normal demo ölçümleri ve tur farkını kontrol eder. Restart demosu bunlara bir de yarıda bırakılan deneme ekler.

## Normal demo hangi verileri üretir?

[send_demo.py](../send_demo.py) içindeki `grid_packets` katılımcıları, lobiyi, araç ayarlarını ve zaman denemesi verisini kurar. `demo_groups` iki turda 320 sürüş karesi oluşturur. Aynı karedeki hareket, tur, durum ve araç telemetrisi aynı kare kimliğini taşır. `slow_packets` diğer kanalları daha seyrek ekler. Son grupta kesinleşmiş geçmiş, sıralama ve seans sonu gelir.

Her tur 160 kare sürer. Saniyede 20 kareyle bir tur yaklaşık 8 saniyede oynar. Tur paketlerindeki süreler ise 80.000 ve 81.600 milisaniyedir. Bu sayede kısa bir testte tam tur karşılaştırması yapabiliriz.

## Demo ile UDP testini ayır

| Deneme | Veri yolu | Neyi kontrol eder? |
|---|---|---|
| Panel menüsü 2 | `demo_groups` → `Feed.playback` | Arayüz ve analiz |
| Panel menüsü 3 | [restart.pwl](../ornekler/restart.pwl) → `Feed.playback` | Hatalı denemeyi temizleme ve kayıt okuma |
| Panel menüsü 5 | [monza.pwl](../ornekler/monza.pwl) → `Feed.playback` | Tek sentetik turu [gerçek yarış turuyla karşılaştırma](14-gercek-tur.md) |
| Panel menüsü 6 → **Samples** | [monza.pwl](../ornekler/monza.pwl) ve [monza-practice.pwl](../ornekler/monza-practice.pwl) → SQLite | [Ayrı seanslarda](15-seans-kutuphanesi.md) aynı numaralı iki turu eşleştirme |
| [Terminal demosu](TERMINAL.md#paket) | Geçici UDP portu → `demo_packets` | Yerel soket ve paket çözme |
| [Sunucu testi](08-test.md) | UDP → `Feed.live` → WebSocket | Kayıt, tekrar oynatma ve panel verisi |

## Farkın oluştuğu yeri bul

İkinci turda frenleme yaklaşık 1.641 metrede, ilk turda yaklaşık 1.750 metrede başlar. Örnek zaman modeli ikinci tura bu bölgede 1,600 saniye ekler. Hız ve mesafe ayrı üretilir. Bu yüzden demodaki farkı gerçek araç için bir frenleme tavsiyesi olarak yorumlama.

**Deney.** **Lap analysis** içinde **S2** kartına tıkla. Önce **Brake**, ardından **Time delta** seç. Farkın arttığı mesafe ile iki fren eğrisinin ayrıldığı mesafeyi karşılaştır. Demoda sektör çizgileri 1.137,5 m ve 2.275 m’dedir. Bunlar turun 52. ve 104. adımlarına karşılık gelir.

[Sonraki ders · Ham kayıt](06-kayit.md) · [Ders dizini](../README.md)
