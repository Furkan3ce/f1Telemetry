# Ders 7 · Tur farkının nerede oluştuğunu bul

[Normal demoyu](../KULLANIM.md#demo) bitir ve **Tur analizi** sekmesini aç. A turu referanstır. B’nin A’dan ne kadar önce veya sonra aynı noktaya ulaştığını karşılaştıracağız.

## Karşılaştırmaya hangi turlar girer?

[Run.consume](../analyze.py) tur verisini (ID 2) araç telemetrisiyle (ID 6) eşleştirir. Oyuncu indeksi, genel kare sayacı ve oyun karesi aynı olmalıdır. Sırası değişen paketleri beklemek için en fazla 256 eksik eşleşme tutulur.

[Lap.issue](../analyze.py) ilk engeli bulur. Engeli olmayan tur panelde **Hazır** görünür.

| Analiz sütunu | Ne anlama gelir? |
|---|---|
| Geri sarma | Deneme tur ortasında kesildi. [Çizgiden yeniden başlama](09-restart.md) ayrı değerlendirilir. |
| Geçersiz tur | Oyun bu turu geçersiz işaretledi. |
| Pit turu | Pit girişi, çıkışı veya pit durumu algılandı. |
| Süre kesinleşmedi | Son tur zamanı veya geçerli geçmiş kaydı bekleniyor. |
| Yetersiz örnek | Eşleşen ölçüm sayısı 10’un altında. |
| Pist uzunluğu eksik | Seans paketindeki uzunluk alınamadı. |
| Eksik tur | Pistin ilk veya son %3’ünde örnek yok. |
| Veri boşluğu | Ardışık iki örnek arasındaki mesafe pistin %3’ünü aşıyor. |

## Zaman farkını hesapla

A turunda 100 m’de 2.000 ms, 120 m’de 2.400 ms ölçtük. B turunda örnek 110 m’de geldi. A’nın ara süresini iki noktanın tam ortasında 2.200 ms olarak tahmin ederiz. B, 110 m’ye 2.350 ms’de geldiyse fark **+0,150 saniyedir**.

Bu hesap yalnızca iki turun ortak mesafe aralığında yapılır. Grafiğin son örneği finiş çizgisinin önünde olabilir. **Tüm tur** kartındaki fark kesinleşen tur sürelerine dayanır. [Bir sektörü seçtiğinde](12-sektorler.md) o bölümün girişindeki birikmiş fark çıkarılır.

**Deney.** A için 1. turu, B için 2. turu seç. **Tüm tur** ve **S2** için `+1.600 s` görürsün. A’yı 2. tur yapınca B 1. tur olur ve sonuç `-1.600 s` çıkar. Kendi kayıtlarında yorum yaparken yakıt, lastik, hava ve trafiği de hesaba kat.

[HTML raporu](TERMINAL.md#rapor) aynı tur uygunluk kurallarını kullanır. Panelde ham verinin seyreltilmiş bir görünümü, HTML raporunda tüm eşleşmiş noktalar kullanılır.

[Sonraki ders · Testler](08-test.md) · [Ders dizini](../README.md)
