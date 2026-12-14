# Pitwall · F1 25 yerel telemetri

Pitwall, Windows üzerinde EA SPORTS F1 25’in **UDP 2025** formatını okur. 16 paket türünü ve 21 olay kodunu çözer. Tarayıcıda canlı sürüş verileri, lastik setleri ve mesafeye göre tur karşılaştırması sunar. Terminal, ham kayıt, tekrar oynatma, JSONL ve çevrimdışı HTML raporu Python 3.10+ standart kütüphanesiyle çalışır.

**[Kullanım kılavuzu](KULLANIM.md)** · **[Örnek rapor](ornekler/Ornek-Rapor.html)** · **[Paket alanları](docs/ALANLAR.md)**

## İlk çalışma

[Panel.cmd](Panel.cmd) dosyasına çift tıkla. İlk açılışta Python panel bağımlılıkları `.venv` içine kurulur. Hazır arayüz pakete dahil. Tarayıcı [yerel panele](http://127.0.0.1:8765) bağlanır. Oyunla aynı bilgisayarda çalışır.

| Tuş | İşlev |
|---|---|
| 1 | F1 25 canlı UDP, isteğe bağlı kayıt |
| 2 | İki temiz tur demosu |
| 3 | İkinci turu bozup yeniden başlatan demo |
| 4 | Panel dahil otomatik testler |

Bir `.pwl` kaydını açmak için [Panel.cmd](Panel.cmd) üzerine sürükle. Terminalde `Ctrl+C` sunucuyu kapatır. **[Paneli kullanma ve restart testi](KULLANIM.md#panel)** bölümünde beklenen sonuçları bulabilirsin.

## Terminalle çalışma

Proje klasöründe PowerShell aç. İlk komut otomatik kontrolleri, ikinci komut yerel UDP demosunu çalıştırır.

```powershell
python .\check.py
python .\listen_udp.py --demo
```

Demonun sonunda 16 paket türü, 1.778 paket ve sıfır ret beklenir. Gerçek oyunda gönderilen türler seans moduna bağlıdır. Oyun laptopunda hedef IP `127.0.0.1`, port `20777`, UDP açık, yayın kapalı ve format `2025` olmalı. Yeni oturuma başlarken kaydı aç.

```powershell
python .\listen_udp.py --record seans01.pwl
```

İki temiz tur tamamla. Son süre kesinleşince `Ctrl+C` ile kaydı bitir. Aşağıdaki komut aynı klasöre `seans01.html` dosyasını yazar.

```powershell
python .\analyze.py seans01.pwl
```

## Dersler

| Aşama | Çıktı | Kod |
|---|---|---|
| [01 · UDP ve paket başlığı](docs/01-udp.md) | Paket sayaçları | [listen_udp.py](listen_udp.py) |
| [02 · Oyuncu aracını seçme](docs/02-oyuncu.md) | Hız, vites ve gaz | [protocol.py](protocol.py) |
| [03 · Sürüş girdileri ve lastikler](docs/03-arac.md) | Terminal paneli | [terminal_view.py](terminal_view.py) |
| [04 · 16 paket ve 21 olay](docs/04-paketler.md) | Tam alanlar ve JSON | [layouts.py](layouts.py) |
| [05 · Kanalların birleştirilmesi](docs/05-durum.md) | Anlık durum ve lastik setleri | [session_state.py](session_state.py) |
| [05B · Yerel demo üretimi](docs/05b-demo.md) | İki sentetik tur ve 16 tür | [send_demo.py](send_demo.py) |
| [06 · Ham kayıt ve oynatma](docs/06-kayit.md) | Tekrarlanabilir seans | [capture.py](capture.py) |
| [07 · Tur analizi](docs/07-analiz.md) | Hız, süre farkı, gaz ve fren grafikleri | [analyze.py](analyze.py) |
| [08 · Yerel ve oyun testleri](docs/08-test.md) | Otomatik kontroller ve gerçek sürüş kontrolü | [check.py](check.py) |
| [09 · Restart ve geri sarma](docs/09-restart.md) | Denemeleri ayırma ve tekrarlanabilir test | [timeline.py](timeline.py) |
| [10 · Canlı veri sunucusu](docs/10-sunucu.md) | UDP, PWL, WebSocket ve kayıt | [hud.py](hud.py) |
| [11 · React ve TypeScript](docs/11-panel.md) | Canlı grafik, lastikler ve tur analizi | [web/src](web/src) |

[Demo üreticisi](send_demo.py) iki sentetik tur oluşturur. [Hazır demo kaydı](ornekler/demo.pwl) aynı akışı içerir.

## Sonraki aşamalar

Sonraki bağlantı aşamasında laptop yerel kaydı sürdürürken farklı ağdaki ikinci PC canlı veriyi alacak. Bu sürüm yalnızca `127.0.0.1` üzerinde dinler.

Protokol kaynağı [EA’nın F1 25 v3 veri belgesi](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf) ve [EA’nın 2025 paket tanımları](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/5/F1%2025%20Telemetry%20Output%20Structures.txt).
