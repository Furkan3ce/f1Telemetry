# Ders 6 · Ham kayıt, tekrar oynatma ve dışa aktarma

Bir oturumu yeniden incelemek için paketi gelme anıyla birlikte saklarız. `capture.py` dosyası Pitwall v1 biçimini uygular. Dosya `PITWALL` imzası, sürüm baytı ve kaynak baytıyla başlar. Kaynak baytı yerleşik demo için 1, normal UDP girişi için 0’dır.

| Parça | Uzunluk | Anlam |
|---|---|---|
| Dosya başlığı | 9 bayt | İmza, sürüm ve kaynak |
| Kayıt zamanı | 8 bayt | Başlangıçtan beri geçen nanosaniye, uint64 |
| Uzunluk | 2 bayt | UDP gövdesi uzunluğu, uint16 |
| Veri | Değişken | Alındığı haliyle tek datagram |

`<QH` ilk iki kayıt alanını küçük uçlu okur. UDP verisini çözmeden önce diske yazmak, sonradan desteklenmeyen veya bozuk bir paketi de incelemeyi sağlar. Kayıt dosyasındaki zaman tekrar hızını belirler. Tur süreleri için oyunun milisaniye alanlarını kullanırız.

```powershell
python .\listen_udp.py --demo --record deneme.pwl
python .\listen_udp.py --replay deneme.pwl --speed 2
python .\listen_udp.py --replay deneme.pwl --speed 0 --export deneme.jsonl
```

JSONL’de her satır bir paket içerir. İsim alanları UTF-8 metne, diziler listelere, sonlu olmayan ondalıklar `null` değerine dönüşür. 64 bit `m_sessionUID` alanını JavaScript’e aktarırken hassasiyeti korumak için JSON okumadan önce büyük tam sayıları koruyan bir okuyucu kullan.

**Deney.** Aynı kaydı 0,5 ve 2 kat hızda aç. Komutlarda ondalık ayıracı olarak nokta kullan. Son paket sayısı ve tur zamanları eşit kalmalı. Üçüncü komut tüm alanları açtığı için JSONL dosyası daha fazla yer kaplar.

[Sonraki ders · Tur analizi](07-analiz.md)
