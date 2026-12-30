# Ders 14 · Oyundaki turunu gerçek bir yarış turuyla karşılaştır

Monza’da bir turu 1:21.501’de bitirdiğini düşün. 2025 İtalya Grand Prix’sinde NOR’un en hızlı yarış turu 1:20.901. Aradaki 600 milisaniyeyi hangi sektörde kaybettin?

[Monza demosunu aç](../KULLANIM.md#fastest). **Lap analysis → F1 2025 fastest** seçildiğinde A gerçek yarış turu, B ise oyuncunun turudur. Bu demoda B’yi [monza_demo.py](../monza_demo.py) üretir. A’nın verisi doğrudan [SQLite dosyasından](../reference/F1_2025.sqlite) gelir.

## 1. Doğru pisti bul

[Seans paketinde](ALANLAR.md#packetsessiondata) `m_trackId` pist kimliğini, `m_trackLength` ise oyundaki pist uzunluğunu verir. Monza’nın kimliği 11’dir. Melbourne için 0 da geçerli bir kimliktir. Pist adı farklı dillerde değişebildiğinden sorguda sayısal kimliği kullanırız.

[race_reference.py](../race_reference.py) veritabanını yalnızca okuma yetkisiyle açar. `reference_laps` tablosundaki seçim ile `laps` tablosundaki süreleri üç alan üzerinden eşleştiririz.

```sql
SELECT driver, lap_number, lap_ms, sector1_ms, sector2_ms, sector3_ms
FROM reference_laps JOIN laps USING (track_id, driver, lap_number)
WHERE track_id = 11 AND role = 'fastest' AND clean = 1
```

Sonuç `NOR`, 53. tur, 80.901 ms. Üç sektörün sürelerini topla. 26.810 + 27.381 + 26.710 = 80.901 ms. Uygulamada pist kimliği sorguya parametreyle aktarılır. Ters yerleşimlerde pist eşleşmesi yoktur. Bu durumda **My laps** ile oyuncunun turlarını inceleyebilirsin.

## 2. Mesafeleri ortak eksene taşı

Gerçek araçla oyundaki araç aynı mesafeyi farklı anda geçebilir. İki dizide aynı sıradaki örnekleri karşılaştırırsan farklı noktalara bakabilirsin.

`pitwall_points` görünümündeki `progress` başlangıçta 0, finişte 1 olur. Bunu oyundaki pist uzunluğuyla çarparız. Örneğin demoda turun yarısı `0,5 × 5.793 = 2.896,5 m` konumuna gelir. [Ders 7’deki ara değer hesabı](07-analiz.md) bu konumda A’nın geçen süresini bulmamızı sağlar.

Bu yöntem pist boyunca yaklaşık hizalama sağlar. **S2** kartında doğrudan kaydedilmiş iki sektör süresini kullanırız. Grafikte ise oyundaki sektörün başlangıç ve bitiş mesafeleri geçerlidir.

## 3. Fren bilgisini doğru yorumla

**Brake** grafiğinde A’nın fren verisi iki durum taşır. Fren bırakıldığında 0, basıldığında 100 gösterilir. İki örneğin arasına kademeli bir geçiş çizmek ölçülmemiş bir fren kuvveti izlenimi verirdi. Bu yüzden çizgi basamaklıdır. B’deki yüzde, oyundaki pedal girdisidir. İki turun frene başladığı noktaları karşılaştırabilirsin.

## 4. Sonucu sınamayı öğren

**Time delta** grafiğinde **S2** kartını seç. B’nin 27.981 ms süresinden A’nın 27.381 ms süresini çıkarınca `+0.600 s` bulursun. Demoda gerçek turun 32. ve 44. saniyeleri arasındaki bölüm %5 uzatılmıştır. Bu yüzden 12 saniyelik bölümde 0,600 saniye kaybedilir. **S3** kartındaki fark sıfırdır. **Full lap** görünümünde S2’de kaybedilen zaman finişe kadar taşınır.

**Deney.** **My laps** görünümüne dön. Tek oyuncu turu olduğu için **Time delta** kapanır. Tekrar **F1 2025 fastest** seç. [Sunucu sorgularında](TERMINAL.md#queries) gerçek turun oyuncu listesine eklenmeden geldiğini doğrula. [Otomatik testler](../tests/test_reference.py) aynı hesabı ve 24 pistin en hızlı temiz turlarını kontrol eder.

**Sessions** ekranında da **A** için **F1 2025 fastest** seçebilirsin. B için aynı pistte kaydettiğin uygun bir tur yeterli. Referans turu kişisel rekorlara katılmaz.

[Sonraki ders · Seans kütüphanesi](15-seans-kutuphanesi.md) · [HTML karşılaştırması](../ornekler/Monza-2025.html) · [Ders dizini](../README.md)
