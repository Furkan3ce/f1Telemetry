# Ders 11 · React ve TypeScript ile sürüş paneli

**Hedef** canlı sürüşte bir bakışta anlaşılacak bilgileri öne almak ve turdan sonra ayrıntılı karşılaştırmaya geçmek.

## Veriden ekrana

1. [types.ts](../web/src/types.ts) içinde `Data`, `Wheel`, `Tyre` ve `Lap` tiplerini bul. Her paket aynı sıklıkta gelmez. Örneğin `speed?` alanının olmaması araç verisinin henüz ulaşmadığını gösterebilir. Gerçek sıfır hız korunur.
2. [main.tsx](../web/src/main.tsx) içindeki `useFeed` WebSocket mesajını React durumuna yazar. Bağlantı koparsa eski değerler temizlenir ve bağlantı tekrar denenir.
3. `Driving` hız, vites, gaz ve freni büyük gösterir. `Timing` tur ve sektörleri ayırır. `Tyres` dört lastiği [araç çiziminin](../web/src/Car.tsx) çevresine yerleştirir. UDP sırası arka sol, arka sağ, ön sol, ön sağdır. Python katmanı ekran için önleri başa alır.
4. [Plots.tsx](../web/src/Plots.tsx) içindeki `LivePlot` son saniyeleri, `Analysis` mesafeye göre iki turu çizer. [style.css](../web/src/style.css) kartları ekran genişliğine göre yeniden sıralar.

## İki turu aynı noktada karşılaştır

Bir turda örnek 100 m ve 120 m'de, diğerinde 110 m'de gelmiş olabilir. A turunun süreleri 4.000 ve 5.000 ms ise 110 m için 4.500 ms tahmin edilir. B aynı noktaya 4.700 ms'de gelmişse fark **+0,200 saniye** olur. Bu yönteme doğrusal enterpolasyon denir.

```ts
const oran = (x - x0) / (x1 - x0)
const tahminA = t0 + oran * (t1 - t0)
const farkSaniye = (tB - tahminA) / 1000
```

Ortak mesafe dışında tahmin yapılmaz. Üstteki toplam fark kesinleşen tur sürelerine dayanır. Son örnek finiş çizgisinin biraz önünde olduğunda çizginin son noktası farklı olabilir. Geçersiz, pite girilen, eksik ve tur ortasına geri sarılan turlar seçimden çıkarılır.

## Arayüzü geliştir

Hazır paneli çalıştırmak için bu adım gerekmez. Kaynak kodu değiştirmek istersen Node.js 22 ve npm ile proje klasöründen aşağıdaki komutları çalıştır. İlk komut bağımlılıkları kilit dosyasına göre kurar.

```powershell
Set-Location web
npm.cmd ci
npm.cmd run build
Set-Location ..
.\Panel.cmd --restart
```

Derleme TypeScript denetiminden sonra `web/dist` klasörünü yeniler. FastAPI bu klasörü sunar. Panel zaten açıksa tarayıcıyı yenile. React bileşenlerindeki değişiklikleri tarayıcıda ayrıca kontrol et. `check.py --watch` Python tarafını izler.

**Alıştırma** `LivePlot` içindeki 5, 10 ve 20 saniye seçeneklerine 15 saniyeyi ekle. Yeniden derle. Demoda gaz ve frenin sağ ölçeğe, hızın sol ölçeğe göre değiştiğini kontrol et. Sonra A ve B'yi değiştir ve zaman farkının işaretini gözle.

[Ders dizini](../README.md) · [Kullanım](../KULLANIM.md)
