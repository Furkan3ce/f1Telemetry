# Pitwall Live · F1 25

**[Kullanım kılavuzunu aç](KULLANIM.md)** · [Oyun ayarları](KULLANIM.md#oyun) · [Kayıt ve tekrar](KULLANIM.md#kayit) · [Sektörleri karşılaştır](KULLANIM.md#sektorler) · [Sorun giderme](KULLANIM.md#sorunlar)

[Panel.cmd](Panel.cmd) dosyasına çift tıkla. İlk deneme için **2** tuşuyla iki turluk demoyu aç. Kendi sürüşünü izlemek için **1** tuşunu kullan. Panel, oyunun çalıştığı Windows bilgisayarda açılır.

| Görünüm | Ne bulacaksın? |
|---|---|
| Canlı panel | Hız, vites, pedallar, tur ve sektör süreleri, dört lastiğin sıcaklığı ve aşınması |
| Tur analizi | Tur veya sektör bazında hız, gaz, fren ve zaman farkı |
| Lastik setleri | Takılı ve yedek setler, tahmini ömür ve süre farkı |

[Arayüz sürümü](web/package.json) **1.1.0** · Oyun veri biçimi **UDP 2025** · Bağlantı yalnızca yerel bilgisayarda çalışır.

## Projeyi adım adım öğren

Dersleri sırayla takip edebilir veya merak ettiğin bölümü açabilirsin. Örnekleri denemek için [hazır demolar](KULLANIM.md#demo) yeterli.

| Ders | Yanıtladığı soru |
|---|---|
| [01 · UDP ve başlık](docs/01-udp.md) | Oyundan gelen baytların hangi pakete ait olduğunu nasıl anlarız? |
| [02 · Oyuncu aracı](docs/02-oyuncu.md) | 22 araç arasından kendi hızımızı, vitesimizi ve gazımızı nasıl buluruz? |
| [03 · Sürüş ve lastikler](docs/03-arac.md) | Dört tekerleğin değerleri ekranda nasıl doğru konuma gelir? |
| [04 · Paketler ve olaylar](docs/04-paketler.md) | Aynı olay paketini farklı kodlar için nasıl okuruz? |
| [05 · Anlık durum](docs/05-durum.md) | Farklı sıklıkta güncellenen veriler nasıl birleştirilir? |
| [05B · Demo üretimi](docs/05b-demo.md) | Oyun olmadan aynı sürüşü nasıl tekrarlarız? |
| [06 · Ham kayıt](docs/06-kayit.md) | Bir sürüşü zamanlamasıyla nasıl saklarız? |
| [07 · Tur analizi](docs/07-analiz.md) | İki turun süre farkı nerede açılıyor? |
| [08 · Testler](docs/08-test.md) | Otomatik testler neyi doğrular, oyunda neyi kontrol ederiz? |
| [09 · Restart ve geri sarma](docs/09-restart.md) | Aynı numaralı iki denemenin karışmasını nasıl önleriz? |
| [10 · Python sunucusu](docs/10-sunucu.md) | FastAPI ve WebSocket veriyi tarayıcıya nasıl taşır? |
| [11 · React ve TypeScript](docs/11-panel.md) | Canlı grafik ve tur karşılaştırması nasıl çizilir? |
| [12 · Pistler ve sektörler](docs/12-sektorler.md) | Sektör sınırlarını nereden alırız ve iki turun farkını nasıl ayırırız? |

## Teknik başvuru

- [Terminal komutları ve HTML raporu](docs/TERMINAL.md) · [Hazır örnek rapor](ornekler/Ornek-Rapor.html)
- [Paketler, olaylar ve alan konumları](docs/ALANLAR.md) · [Uygulamadaki veri yapıları](layouts.py)
