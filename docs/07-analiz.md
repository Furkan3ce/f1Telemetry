# Ders 7 · Tur farkının nerede oluştuğunu bul

[Normal demoyu](../KULLANIM.md#demo) bitir ve **Lap analysis → My laps** görünümünü aç. A turu referanstır. B’nin A’dan ne kadar önce veya sonra aynı noktaya ulaştığını karşılaştıracağız. **F1 2025 fastest** seçeneğinde A turu [gerçek yarış verisinden](14-gercek-tur.md) gelir.

## Karşılaştırmaya hangi turlar girer?

[Run.consume](../analyze.py) tur verisini (ID 2) araç telemetrisiyle (ID 6) eşleştirir. Oyuncu indeksi, genel kare sayacı ve oyun karesi aynı olmalıdır. Sırası değişen paketleri beklemek için en fazla 256 eksik eşleşme tutulur.

[Lap.issue](../analyze.py) ilk engeli bulur. Engeli olmayan tur panelde **Ready** görünür.

| Analysis sütunu | Ne anlama gelir? |
|---|---|
| Mid-lap rewind | Deneme tur ortasında kesildi. [Çizgiden yeniden başlama](09-restart.md) ayrı değerlendirilir. |
| Invalid lap | Oyun bu turu geçersiz işaretledi. |
| Pit lap | Pit girişi, çıkışı veya pit durumu algılandı. |
| Time unconfirmed | Son tur zamanı veya geçerli geçmiş kaydı bekleniyor. |
| Too few samples | Eşleşen ölçüm sayısı 10’un altında. |
| Missing track length | Seans paketindeki uzunluk alınamadı. |
| Incomplete lap | Pistin ilk veya son %3’ünde örnek yok. |
| Data gap | Ardışık iki örnek arasındaki mesafe pistin %3’ünü aşıyor. |

## Zaman farkını hesapla

A turunda 100 m’de 2.000 ms, 120 m’de 2.400 ms ölçtük. B turunda örnek 110 m’de geldi. A’nın ara süresini iki noktanın tam ortasında 2.200 ms olarak tahmin ederiz. B, 110 m’ye 2.350 ms’de geldiyse fark **+0,150 saniyedir**.

Bu hesap yalnızca iki turun ortak mesafe aralığında yapılır. Grafiğin son örneği finiş çizgisinin önünde olabilir. **Full lap** kartındaki fark kesinleşen tur sürelerine dayanır. [Bir sektörü seçtiğinde](12-sektorler.md) o bölümün girişindeki birikmiş fark çıkarılır.

**Deney.** A için 1. turu, B için 2. turu seç. **Full lap** ve **S2** için `+1.600 s` görürsün. A’yı 2. tur yapınca B 1. tur olur ve sonuç `-1.600 s` çıkar. Kendi kayıtlarında yorum yaparken yakıt, lastik, hava ve trafiği de hesaba kat.

[HTML raporu](TERMINAL.md#rapor) aynı tur uygunluk kurallarını kullanır. Panelde ham verinin seyreltilmiş bir görünümü, HTML raporunda tüm eşleşmiş noktalar kullanılır.

## Aynı tur numarası iki kez gelirse

Farklı seansların ilk turlarında tur numarası 1 olur. [Session library](15-seans-kutuphanesi.md) her birine ayrı kimlik verir. Grafik yine aynı mesafedeki B − A farkını gösterir. **Swap laps** ile referansı değiştirince bitiş farkının işareti değişir.

[Sonraki ders · Testler](08-test.md) · [Ders dizini](../README.md)
