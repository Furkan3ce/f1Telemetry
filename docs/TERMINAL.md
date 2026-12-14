# Terminal komutları ve dosya araçları

[Günlük kullanım](../KULLANIM.md) için `Panel.cmd` yeterli. Bu sayfayı kayıtları dışa aktarmak, paketleri incelemek veya bağlantı sorunlarını çözmek için kullan.

Proje klasöründe Dosya Gezgini’nin adres çubuğuna `powershell` yazıp Enter’a bas. Aşağıdaki örneklerde başlatıcının kurduğu `.venv` kullanılır. Komutları ihtiyacına göre tek tek çalıştır.

## Paneli doğrudan başlat

Menüyü atlamak için tek bir seçenek kullan.

| İşlem | PowerShell komutu |
|---|---|
| Canlı oyun | `.\Panel.cmd --game` |
| İki temiz tur | `.\Panel.cmd --demo` |
| Restart demosu | `.\Panel.cmd --restart` |
| Testler | `.\Panel.cmd --check` |
| Kayıt oynatma | `.\Panel.cmd .\ornekler\demo.pwl` |

<a id="rapor"></a>
## Kayıttan HTML veya JSONL üret

İlk komut hazır örnek kayıttan tarayıcıda açılabilen bir rapor üretir. İkincisi her çözülebilen paketi bütün alanlarıyla ayrı bir JSON satırına yazar.

```powershell
.\.venv\Scripts\python.exe .\analyze.py .\ornekler\demo.pwl --laps 1 2 -o karsilastirma.html
.\.venv\Scripts\python.exe .\listen_udp.py --replay .\ornekler\demo.pwl --speed 0 --export demo.jsonl
```

Kendi sürüşün için örnek yolunu `recordings` altındaki dosyanın yoluyla değiştir. Boşluk içeren yolları çift tırnağa al. Aynı isimde bir çıktı varsa yeni bir isim seç. [Hazır HTML raporunu aç](../ornekler/Ornek-Rapor.html).

- `--laps` ile önce referansı, sonra kıyaslanacak turu belirt. Bu seçeneği atlarsan uygulama en hızlı uygun turu ve ondan farklı son uygun turu seçer.
- `-o` verilmezse HTML, kaydın yanına aynı kök adla yazılır. Rapor bağımsız açılır. Kayıt oynatmak için `.pwl` dosyasını sakla.
- Birden fazla seans kimliği bulunursa program liste verir. Rapora istediğin kimliği örneğin `--session 1234` biçiminde ekle.
- HTML raporunda **Sektörler** kutusu sektör tablosunu ve grafik çizgilerini birlikte açıp kapatır. Tek bir sektöre yakınlaşmak için [panelde tur analizini](../KULLANIM.md#sektorler) aç.

<a id="paket"></a>
## Paketleri incele

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --demo --headers --speed 0
.\.venv\Scripts\python.exe .\listen_udp.py --demo --compact
.\.venv\Scripts\python.exe .\listen_udp.py --demo --tyres
.\.venv\Scripts\python.exe .\listen_udp.py --replay .\ornekler\restart.pwl --inspect 6 --speed 0
```

Sırasıyla paket sayıları, oyuncunun hız/vites/gaz görünümü, lastik envanteri ve ilk araç telemetrisi paketinin JSON çıktısı gelir. `--inspect` tek paketten sonra çıkar. `6` yerine [alan dizinindeki](ALANLAR.md) bir ID’yi yazabilirsin. `--speed 0` demo ve kayıt oynatmada beklemeleri kaldırır.

## Tarayıcı kullanmadan UDP bağlantısını sına

Aynı portu dinleyen paneli kapat. Aşağıdaki ilk komut oyunu 30 saniye dinler. İkinci komut ayrı bir kayıt örneğidir. Kaydı `Ctrl+C` ile bitir.

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --headers --duration 30
.\.venv\Scripts\python.exe .\listen_udp.py --record test.pwl
```

Oyunsuz UDP testi için iki PowerShell penceresi aç. İlkinde alıcıyı başlat.

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --port 20778 --headers
```

İkincisinde göndericiyi çalıştır. Gönderim bitince ilk pencereyi `Ctrl+C` ile durdur.

```powershell
.\.venv\Scripts\python.exe .\send_demo.py --port 20778
```

Bu yöntem normal UDP girişi kullanır. Demo etiketi taşıyan kayıt oluşturmak için [kayıt dersine](06-kayit.md) bak.

<a id="port"></a>
## Bağlantı noktasını değiştir

UDP portu oyundan veri alır. HTTP portu tarayıcıya paneli sunar. Aşağıdaki örneklerden yalnızca ihtiyacına uygun olanı çalıştır.

```powershell
.\.venv\Scripts\python.exe .\hud.py --port 20778 --open
.\.venv\Scripts\python.exe .\hud.py --http 8766 --open
```

İlk örnekte oyunun UDP portunu da `20778` yap. İkinci örnekte oyun ayarları aynı kalır ve tarayıcı `http://127.0.0.1:8766/` adresine bağlanır. Komut satırındaki değişiklikler o çalıştırma için geçerlidir.

<a id="kurulum"></a>
## İlk kurulumu denetle

Önce `Panel.cmd` dosyasını PowerShell’den çalıştırarak hata metnini oku. Başlatıcı ortamı oluşturamadıysa Windows için Python 3.10 veya üzeri, `venv` ve `pip` kurulu olmalı. Python başlatıcın `py` ise eksik ortamı aşağıdaki gibi hazırlayabilirsin.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\Panel.cmd --check
```

`py` bulunamazsa Windows Python kurulumunun `python` komutuyla `python -m venv .venv` çalıştır. Test sonunda `OK` beklenir. [Testlerin kapsamı](08-test.md) · [Paneli aç](../KULLANIM.md#panel)
