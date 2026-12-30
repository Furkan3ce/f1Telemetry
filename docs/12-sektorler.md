# Ders 12 · Pistin sektörlerini grafikte göster

**Soru** İkinci turun sonunda 1,600 saniye gerideysen bu süreyi hangi sektörde kaybettin? [Normal demoyu](../KULLANIM.md#demo) bitir, **Lap analysis** sekmesinde **Sectors** düğmesini aç ve **Time delta** grafiğini seç.

| Bölüm | A turu | B turu | Yalnız bu bölümde B − A |
|---|---:|---:|---:|
| S1 | 26,000 s | 26,000 s | 0,000 s |
| S2 | 26,000 s | 27,600 s | +1,600 s |
| S3 | 28,000 s | 28,000 s | 0,000 s |
| Tüm tur | 80,000 s | 81,600 s | +1,600 s |

Tam tur grafiğinde son sektör boyunca çizgi +1,600 saniyede kalır. İki araç S3’ü eşit sürede geçtiği için **S3** kartındaki fark sıfırdır. **S2** kartına basıp aynı mesafe aralığında fren ve gazı incele.

## Pist kimliğini ve sınırları ayır

[EA’nın F1 25 UDP 2025 belgesi](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf#page=25) 24 normal ve 3 ters yerleşim tanımlar. [Pitwall’ın pist adları](../terminal_view.py) bu kimliklere karşılık gelir. Aynı pistin ters yönü farklı bir kimlik taşır.

| ID | Yerleşim | ID | Yerleşim | ID | Yerleşim |
|---:|---|---:|---|---:|---|
| 0 | Melbourne | 11 | Monza | 26 | Zandvoort |
| 2 | Shanghai | 12 | Singapore | 27 | Imola |
| 3 | Bahrain | 13 | Suzuka | 29 | Jeddah |
| 4 | Barcelona | 14 | Abu Dhabi | 30 | Miami |
| 5 | Monaco | 15 | Austin | 31 | Las Vegas |
| 6 | Montreal | 16 | São Paulo | 32 | Lusail |
| 7 | Silverstone | 17 | Austria | 39 | Silverstone (Reverse) |
| 9 | Hungaroring | 19 | Mexico | 40 | Austria (Reverse) |
| 10 | Spa | 20 | Baku | 41 | Zandvoort (Reverse) |

Bu tablo UDP 2025 biçimini kapsar. [EA’nın UDP sürümleri açıklaması](https://forums.ea.com/blog/f1-games-game-info-hub-en/ea-sports%E2%84%A2-f1%C2%AE25-2026-season-pack-udp-specification/12187347) 2026 Season Pack için ayrı bir paket tanımı sunar.

[Run.consume](../analyze.py) pist adını `m_trackId` ile eşleştirir. Her seansın sektör mesafelerini doğrudan [ID 1 paketinden](ALANLAR.md#packetsessiondata) okur. Ters yönde de o seansın mesafeleri kullanılır.

```python
s2 = packet.m_sector2LapDistanceStart
s3 = packet.m_sector3LapDistanceStart
length = packet.m_trackLength
boundaries = (s2, s3) if 0 < s2 < s3 < length else None
```

İlk sektör 0 metrede başlar. S2 ve S3 sınırları sıralı ve pist uzunluğundan küçük olmalıdır. Bu kontrol başarısız olursa uygulama tüm turu gösterir. Geçerli süreler varsa yine karşılaştırabilirsin. Örnek pistte isim tablosuna girmeyen −1 kimliği ve geçerli sektör mesafeleri vardır.

## Üç farklı ölçü

1. **Mesafe** tur analizinin yatay eksenidir. [ID 2](ALANLAR.md#lapdata) içindeki `m_lapDistance` pistin o noktasını metre olarak verir. [Plots.tsx](../web/src/Plots.tsx) seçilen sektörün uçları iki örnek arasına denk gelirse çizim için ara değer hesaplar.
2. **Geçiş anı** canlı grafiğin zaman eksenindedir. [Dashboard](../hud_data.py) oyuncunun `m_sector` değeri sıradaki sektöre geçtiğinde ilk gözlemin zamanını işaretler. Paket 0, 1, 2 değerlerini gönderir. Ekranda S1, S2, S3 görürsün. Bir saniye veya daha uzun kesintide aradaki geçiş tahmin edilmez.
3. **Sektör süresi** kartın değeridir. [ID 11](ALANLAR.md#laphistorydata) içindeki dakika ve milisaniye alanlarını birleştiririz. `m_lapValidBitFlags` içindeki 1, 2, 4 ve 8 bit değerleri sırasıyla tur, S1, S2 ve S3 geçerliliğini belirtir. Geçmiş paketi yoksa ID 2’den tamamlanan S1 ve S2 alınır. Kalan süre pozitifse `S3*` olarak gösterilir.

## Zoom yapınca fark neden değişir?

Tüm turda eğri, aynı mesafede B’nin geçen süresinden A’nın geçen süresini çıkarır. Bir sektör seçtiğinde o sektörün girişindeki birikmiş farkı eğriden çıkarırız. Grafik, örneklenmiş telemetriyi kullandığı için son nokta ile karttaki zaman arasında küçük farklar olabilir.

**F1 2025 fastest** görünümünde de grafik sınırları oyundan gelir. Gerçek yarışın sektör süreleri doğrudan veritabanından okunur. İki pistin ölçüm noktaları tam çakışmayabilir. [Mesafe eşleştirmesini incele](14-gercek-tur.md).

**Deney.** Referans turunu değiştir. S2 farkı −1,600 saniyeye dönmeli. Ardından [restart demosunu](../KULLANIM.md#demo) izle. Geçersiz denemenin izleri temizlendiğinde iki tamamlanmış turun sektörleri normal demoyla aynı olmalı. [Otomatik testler](../tests/test_sectors.py) iki kayıt üzerinde bu sonucu kontrol eder.

## İki seansta sınırlar değişirse

[Seans karşılaştırması](15-seans-kutuphanesi.md) için pist kimliği ve uzunluğu eşleşmeli. İki seansta da sınırlar biliniyorsa karşılık gelen mesafeler arasında en çok 1 m fark kabul edilir. Bu tolerans Pitwall’un eşleştirme kuralıdır. Bir seansta sınır eksikse **Full lap** aralığı kullanılır.

[Sonraki ders · Arayüz dili](13-arayuz-dili.md) · [Ders dizini](../README.md) · [Kullanım kılavuzu](../KULLANIM.md#sektorler)
