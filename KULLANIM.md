# Pitwall · Kullanım kılavuzu

Windows’ta ZIP’i bir klasöre çıkar. Dosya Gezgini’nde `listen_udp.py` dosyasının bulunduğu klasörü aç. Adres çubuğuna `powershell` yazıp Enter’a bas. Python 3.10 veya üzeri ve standart kütüphane yeterli.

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
