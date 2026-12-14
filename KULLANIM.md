# Pitwall · Kullanım kılavuzu

Windows’ta ZIP’i bir klasöre çıkar. Proje kökünde `Panel.cmd` ve `listen_udp.py` dosyalarını göreceksin. Python 3.10 veya üzeri gerekir. Paket Windows ve Python 3.12 ile denendi.

<a id="panel"></a>
## Canlı paneli başlat

**Panel.cmd dosyasına çift tıkla.** Gerekirse ilk açılışta Python paketlerini internetten projedeki `.venv` klasörüne kurar. Hazır arayüz için Node.js gerekmez. Pencereyi açık bırak. Tarayıcı açılmazsa [127.0.0.1:8765](http://127.0.0.1:8765/) adresine gir.

| Tuş | Ne yapar? | PowerShell karşılığı |
|---|---|---|
| 1 | Oyun verisini bekler | `.\Panel.cmd --game` |
| 2 | İki temiz turu yaklaşık 16 saniyede oynatır | `.\Panel.cmd --demo` |
| 3 | Hatalı denemeyi ve ikinci turun tekrarını yaklaşık 20 saniyede oynatır | `.\Panel.cmd --restart` |
| 4 | Tüm otomatik testleri çalıştırır | `.\Panel.cmd --check` |

**Mod değiştirmek için** önceki komut penceresinde `Ctrl+C` kullan. Gerekirse Windows’un kapatma sorusunu onayla ve menüyü yeniden aç. Tarayıcı sekmesini kapatsan da sunucu dinlemeye devam eder. Aynı UDP portunda hem `listen_udp.py` hem canlı panel çalıştırma.

### İlk deneme için 3 tuşunu seç

1. İlk tur süresi **1:20.000**. İkinci turda yaklaşık 10. saniyede üstteki zaman kutusu **Geçersiz** yazar.
2. Yaklaşık 12. saniyede **Tur yeniden başladı** görünür. İkinci turun sayacı ve canlı grafik sıfırlanır. İlk turun süresi korunur.
3. Oynatma bitince **Tur analizi** sekmesini aç. Tam olarak iki hazır tur ve **1:21.600 − 1:20.000 = +1,600 saniye** görmelisin. **Zaman farkı** grafiğinde kayıp yaklaşık 1.640–2.190 m arasında oluşur.
4. Üstteki hız seçimiyle 0,5×, 1×, 2× veya 4× seç. Duraklatma anlık veriyi dondurur. **Başa al** düğmesi tüm demoyu ilk turdan başlatır. Oyun içi restart, oyunun kendi menüsünden yapılır.

### Gerçek sürüş ve ikinci test

1. [Oyun ayarlarını](#oyun) kontrol et. Önceki bağlantın çalışıyorsa ayarları koru. Menüden **1** seç, panelin sağ üstündeki **Kaydet** düğmesine bas. Piste çıkmadan başlatırsan ilk turu tam yakalayabilirsin.
2. Bir temiz tur at. Sonraki turda hata yapıp çizgiye dön. Aynı seans içinde başa dönen turu bitir, sonra bir sonraki turda birkaç saniye ilerle. **Tur analizi** sekmesinde yeni denemeyi kontrol et. Tur ortasına geri sarılan tur **Geri sarma** gerekçesiyle karşılaştırmaya girmez. Tüm seansı yeniden başlatırsan panel yeni seansa geçer.
3. **Durdur** ile kaydı kapat. Dosya adı panelin altında görünür. Her kayıt `recordings` altında tarih ve saat içeren ayrı bir `.pwl` dosyası oluşturur. **İkinci test için hiçbir HTML veya PWL dosyasını silmen gerekmez.**
4. Kaydı yeniden izlemek için sunucuyu kapatıp dosyayı `Panel.cmd` üzerine sürükle. Komut örneği `.\Panel.cmd .\ornekler\restart.pwl`. Kalıcı bir HTML raporu istersen 4. bölümdeki `analyze.py` komutuna kendi kayıt yolunu ver.

### Ekranı oku

- **Canlı panel** hız, vites, motor devri, DRS, gaz, fren, yakıt, ERS ve direksiyon yüzdesini gösterir. Hızın ölçeği grafiğin solunda, iki pedalın yüzdesi sağındadır. Son 5, 10 veya 20 saniyeyi seç. Değerleri görmek için imleci çizginin üzerine getir.
- **Tur zamanları** mevcut turu, son turu, seansın en iyi geçerli süresini ve sektörleri gösterir. Mor sektör, en iyi turun aynı sektörüne eşit veya daha hızlıdır. Çizgi yeni geçildiyse bazı alanlar sonraki pakette belirir.
- **Lastik durumu** şemasında aracın burnu yukarı bakar. İç ve yüzey sıcaklığı arasında geçiş yap. Her köşedeki yüzde aşınmayı, psi basıncı gösterir. **Setler** ile envantere geç.
- **Tur analizi** sekmesinde A referans, B karşılaştırılan turdur. B − A pozitifse B daha yavaştır. Grafikler aynı pist mesafesini kullanır. Eksik turlarda tablodaki açıklamaya bak.
- Bağlantı kesilirse süresi dolan ölçümler `—` olur. **Canlı** etiketi araç telemetrisi geldiğinde görünür. Yalnız aynı bilgisayarda çalışır.

### Panel açılmazsa

Proje klasörünün adres çubuğuna `powershell` yazıp Enter’a bas. Kurulum eksikse aşağıdaki komutları sırayla uygula. Bu örnekte ikinci bir HTTP portu kullanılır.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\hud.py --demo --http 8766 --open
```

`py` bulunamazsa ilk satırda `py -3` yerine pip ve venv içeren bir Windows Python kurulumunun `python` komutunu kullan. `web/dist/index.html` dosyasını doğrudan açarsan panel veri alamaz. Sunucuyu çalıştır ve tarayıcıdaki yerel adresi kullan.

## Terminal ve çevrimdışı raporlar

Terminal komutları standart Python kütüphanesiyle çalışır. Panel bağımlılıklarını kurmadan `check.py` çalıştırırsan sunucu testi atlanır. Tam test için menüden **4** seç.

```powershell
python --version
python .\check.py
```

Testler başarılıysa son satırda `OK` görünür. Aşağıdaki çıktı adları örnektir. Pitwall mevcut dosyayı korur. Aynı komutu tekrar çalıştırırken yeni bir dosya adı seç.

## 1. Oyunsuz deneme

```powershell
python .\listen_udp.py --demo
```

Tek terminalde yaklaşık 16 saniyelik bir sürüş başlar. İlk turda 1:20.000, ikinci turda 1:21.600 örnek süreleri kullanılır. Hızlanma, DRS, frenleme ve viraj girdileri değişir. Son satırda `16/16 tür | 1778 paket | Reddedilen 0` görünür. Demo ayrı bir yerel UDP portu kullanır. Farklı oyun modlarının paketleri test için birleştirilmiştir.

| Amaç | Komut |
|---|---|
| Paketleri beklemeden say | `python .\listen_udp.py --demo --speed 0 --headers` |
| Lastik setlerini listele | `python .\listen_udp.py --demo --tyres` |
| Hız, vites, gaz görünümü | `python .\listen_udp.py --demo --compact` |
| ID 7’nin ilk örneğindeki tüm araçları aç | `python .\listen_udp.py --demo --inspect 7` |
| Yeni demo kaydı oluştur | `python .\listen_udp.py --demo --record deneme.pwl` |
| Hazır kaydı 2 kat hızda oynat | `python .\listen_udp.py --replay .\ornekler\demo.pwl --speed 2` |

Hazır [örnek raporu](ornekler/Ornek-Rapor.html) tarayıcıda açabilirsin. Örnek hız, mesafe, sıcaklık ve aşınma değerleri eğitim amacıyla üretilmiştir.

<a id="oyun"></a>
## 2. F1 25'e bağla

Dinleyiciyi **oyunun çalıştığı Windows laptopta** başlat. Oyun içinde **Game Options → Settings → Telemetry Settings** bölümünden aşağıdaki ayarları seç ve bir pist seansına gir.

| Oyun ayarı | Değer |
|---|---|
| UDP Telemetry | On |
| UDP Broadcast Mode | Off |
| UDP IP Address | `127.0.0.1` |
| UDP Port | `20777` |
| UDP Send Rate | `20 Hz` |
| UDP Format | `2025` |



Önce dinleyiciyi çalıştır. Oyun ve dinleyici aynı Windows bilgisayarda olmalı. Yeni deneme için örneğin `seans02.pwl` adını kullan.

```powershell
python .\listen_udp.py --record seans01.pwl
```

Piste çık. En az iki temiz tur tamamla, sonraki turun başında birkaç saniye daha sür. Yarış sonu sıralamasını da istiyorsan sonuç ekranına kadar bekle. Kaydı `Ctrl+C` ile kapat. Seans boyunca dinleyici açık kalmalı. Kayıt istemediğinde `python .\listen_udp.py` yeterli.

- **Sayaç** alınan türleri gösterir. Gerçek oyunda 16/16 şartı yoktur. ID 9 lobiye, ID 14 zaman denemesine, ID 8 yarış sonuna bağlıdır.
- **Veri kesintisi** sırasında canlı değerler süreleri dolunca kaybolur. Yeni paket gelince ekran kendiliğinden güncellenir.
- **Lastik setleri** için `--tyres` görünümünde hamur, aşınma, tahmini kalan tur, takılı sete göre süre farkı ve kullanılabilirlik yer alır.
- **Süreli test** için `python .\listen_udp.py --headers --duration 30` komutu 30 saniye dinler ve kapanır. Aynı portu kullanan ilk dinleyiciyi önce durdur.

## 3. Kaydı incele

```powershell
python .\listen_udp.py --replay seans01.pwl --headers --speed 0
python .\listen_udp.py --replay seans01.pwl --tyres --speed 2
python .\listen_udp.py --replay seans01.pwl --inspect 6 --speed 0
python .\listen_udp.py --replay seans01.pwl --export seans01.jsonl --speed 0
```

`--inspect` ilk eşleşen paketi gösterip çıkar. `--export` her çözülebilen paketi bütün dizileriyle ayrı bir JSON satırına yazar. Dosya büyüyebileceğinden canlı sürüşte ham kayıt alıp JSONL’yi sonradan üretmek daha pratiktir. Hız çarpanı olarak `0.5`, `1`, `2` gibi değerler seçebilirsin. `0` tüm beklemeleri atlar ve son durumu gösterir.

[16 ID ve tüm alanlar](docs/ALANLAR.md) · [Kayıt biçimi](docs/06-kayit.md)

## 4. Grafik üret

```powershell
python .\analyze.py seans01.pwl
```

Aynı klasördeki `seans01.html` dosyasını çift tıkla. Varsayılan olarak en iyi geçerli tur ve diğer uygun turların sonuncusu karşılaştırılır. Belirli iki turu seçmek için aşağıdaki örnekte 2 ve 4 yerine tablodaki geçerli tur numaralarını yaz.

```powershell
python .\analyze.py seans01.pwl --laps 2 4 -o tur2-tur4.html
```

Bir kayıtta birden fazla seans varsa komut UID listesini gösterir. Birini `--session 1234` biçiminde ekle. Karşılaştırma yapılamazsa tur tablosundaki durum sütunu eksik veri, pit turu, geri sarma veya geçersiz tur gibi nedenleri açıklar. [Analiz yöntemi](docs/07-analiz.md)

## 5. Sorun giderme

| Gözlem | Kontrol |
|---|---|
| Paket bekleniyor | Pistte aktif sürüşe geç. UDP açık, yayın kapalı, IP ve port eşleşmiş olmalı. |
| Format 2026 geldi | Oyundaki UDP Format seçimini 2025 yap. |
| Port kullanımda | Diğer dinleyiciyi kapat veya oyunu ve uygulamayı birlikte 20778’e geçir. Komut `python .\listen_udp.py --port 20778`. |
| Seçilen ID gelmiyor | Önce kaydı `--headers --speed 0` ile incele. Canlı beklemeyi `Ctrl+C` ile kesebilirsin. |
| Panel sığmıyor | Terminali 80 sütun ve 26 satır veya daha geniş aç. İstersen `--compact` kullan. |
| Yanlış dosya veya yarım kayıt | Kayıt için kullanılan `.pwl` dosyasını seç. Yazma sürüyorsa dinleyiciyi `Ctrl+C` ile kapatıp tekrar dene. |
| Dosya zaten var | Yeni ad seç. HTML için `-o`, ham kayıt için `--record`, JSONL için `--export` kullan. |

## 6. Ayrı gönderici ve sürekli yerel test

İki PowerShell penceresiyle denemek için önce `python .\listen_udp.py --port 20778`, diğerinde `python .\send_demo.py --port 20778` çalıştır. Bu gönderici normal UDP girişini kullanır. Kayıtta DEMO etiketini korumak için yerleşik `--demo` yolunu tercih et.

`python .\check.py --watch` proje dosyaları değiştiğinde testleri otomatik yeniler. Pencere açık olduğu sürece çalışır. `Ctrl+C` ile kapanır.

[Proje ve dersler](README.md) · [EA F1 25 teknik belgesi](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf)
