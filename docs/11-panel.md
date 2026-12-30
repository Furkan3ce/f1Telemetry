# Ders 11 · React ve TypeScript ile sürüş paneli

[Paneli aç](../KULLANIM.md#panel) ve iki turluk demoyu başlat. Canlı grafik son birkaç saniyeyi, tur karşılaştırması ise pist üzerindeki mesafeyi gösterir. İkisini aynı çizim bileşeni üretir.

## Veriden ekrana

1. [types.ts](../web/src/types.ts) içinde `Data`, `Wheel`, `Tyre` ve `Lap` tiplerini bul. Örneğin `speed?` alanı paket beklenirken bulunmayabilir. `d.speed ?? '—'` ifadesi gerçek sıfır hızını korur.
2. [main.tsx](../web/src/main.tsx) içindeki `useFeed` WebSocket mesajını React durumuna yazar. Bağlantı koparsa veriyi temizler ve tekrar bağlanmayı dener.
3. `Driving` araç verilerini, `Timing` tur sürelerini, `Tyres` dört tekerleği [araç çiziminin](../web/src/Car.tsx) çevresinde gösterir. `Inventory` lastik setlerini listeler.
4. [Plots.tsx](../web/src/Plots.tsx) içindeki `LivePlot` zaman eksenini, `LapCharts` mesafe eksenini hazırlar. `Graph` seçilen serileri çizer. [style.css](../web/src/style.css) kartları ekran genişliğine göre düzenler.
5. `useReference` etkin pistin yarış turunu ister. `RaceLap` tipi gerçek pilotun kodunu taşır. **F1 2025 fastest** seçiliyse bu tur A olur. [Ders 14](14-gercek-tur.md) fren eğrisinin neden basamaklı çizildiğini açıklar.

6. [Sessions.tsx](../web/src/Sessions.tsx) içindeki `TrackLibrary` pist ve tur seçimini tutar. `Comparison` iki turu sunucudan alır ve **Lap analysis** ile aynı `LapCharts` bileşenine verir. [sessions.css](../web/src/sessions.css) dar ekranda seçim kutularını alt alta dizer.

## İki turu aynı noktada karşılaştır

[Ders 7’deki örnekte](07-analiz.md) A turunun iki ölçümü arasında B’nin bulunduğu mesafeye karşılık gelen süreyi tahmin ettik. `delta` fonksiyonunun yaptığı işlemi şu üç satırla özetleyebiliriz.

```ts
const oran = (x - x0) / (x1 - x0)
const tahminA = t0 + oran * (t1 - t0)
const farkSaniye = (tB - tahminA) / 1000
```

`x0` ve `x1` A’nın ardışık mesafeleridir. `x` B’nin ölçüm noktasıdır. Hesap yalnızca `x0 ≤ x ≤ x1` ve `x1 > x0` olduğunda anlamlıdır.

## Arayüz kodunu değiştirdiğinde

Hazır paneli kullanmak için derleme gerekmez. Arayüzü geliştirmek istersen Node.js 22 ve npm ile [derleme adımlarını](TERMINAL.md#build) uygula. İlk kurulumda veya kilit dosyası değiştiğinde bağımlılıkları kur. Daha sonraki kod değişikliklerinde derleme yeterlidir.

Derleme TypeScript denetiminden sonra `web/dist` klasörünü yeniler. FastAPI bu klasörü sunar. Panel açıksa tarayıcıyı yenile. Kapalıysa [Panel.cmd](../Panel.cmd) ile demoyu aç.

**Deney.** `LivePlot` içindeki 5, 10 ve 20 saniye seçeneklerine 15 saniyeyi ekle. Yeniden derle. Yeni aralığı seçince canlı grafiğin yatay ekseni değişmeli, tur analizinin mesafe ekseni aynı kalmalı.

[Sonraki ders · Pistler ve sektörler](12-sektorler.md) · [Ders dizini](../README.md)
