# Ders 10 · UDP verisini tarayıcıya taşıma

**Hedef** birden fazla görünümün aynı oyuncuyu izlemesini ve tek kayıt oluşturmasını sağlamak. Tarayıcı paneli Python sunucusundan ölçümleri alır. Oyun verisi yerel bilgisayarda kalır.

```text
F1 25 → UDP 20777 → Feed.live ─────────┐
PWL veya demo     → Feed.playback ─────┤
                                      ↓
                      Dashboard.ingest → SessionState + Run
                                      ↓
                        WebSocket /ws → React paneli
                        GET /api/laps → tur analizi
```

## Veriyi bir kez işle

[hud.py](../hud.py) içindeki `Feed`, FastAPI uygulaması başlatıldığında bir arka plan görevi çalıştırır. Oyun modunda yerel UDP soketini açar. Kayıt açıksa ham baytları zaman damgasıyla diske yazar. [hud_data.py](../hud_data.py) içindeki `Dashboard.ingest` paketi çözer ve oyuncunun görüntüsünü yeniler.

Bir tur paketi ve bir araç telemetrisi paketi farklı sırada gelebilir. Analiz için oyuncu ve iki kare sayacı eşleşmeli. Canlı görünüm ise her kanalın en son taze değerini kullanır. Bir saniye araç verisi gelmezse hız ve vites kaybolur. Daha seyrek gelen lastik setlerinin süresi beş saniyedir.

## Üç ayrı saat

- Oyun saati ve tur milisaniyesi pist üzerindeki süreyi gösterir. Geri sarma bunları değiştirebilir.
- Bilgisayarın sürekli ilerleyen saati iki paketin geliş aralığını ölçer. PWL dosyası bu aralıkları saklar.
- Tarayıcı yaklaşık saniyede 10 kez durum alır. Canlı çizgi son 20 saniyeye ait en çok 420 örneği taşır. Ham kayıt, ekranın yenileme hızından bağımsızdır.

Oynatma sırasında duraklatma, sanal saati de durdurur. Böylece duraklatılmış bir kaydın örnekleri eskimez. Oynatma ilk tarayıcı bağlandığında başlar. Aynı sunucuyu açan sekmeler aynı oynatmayı ve kayıt durumunu paylaşır.

## Arabirimi incele

Panel açıkken ikinci bir PowerShell penceresinde aşağıdaki sorguyu çalıştır.

```powershell
Invoke-RestMethod http://127.0.0.1:8765/api/laps | Select-Object n,ms,tyre,issue,valid
```

Canlı WebSocket durumuna yalnız kısa tur özetleri konur. Ayrıntılı sorgu her uygun tur için en çok yaklaşık 800 örnek verir. Büyük kayıtların tam çözünürlüklü örnekleri için `analyze.py` kullan. Oynatıcı komutları ve kayıt düğmesi aynı sunucudaki POST isteklerini kullanır. Sunucu hem UDP hem HTTP için `127.0.0.1` adresine bağlanır. Farklı ağdan bağlantı henüz yoktur.

**Deney** [sunucu testinde](../tests/test_server.py) geçici portların nasıl seçildiğini incele. Test bir kayıt başlatır, UDP üzerinden hatalı turu yollar, geri dönüşü gözler ve kaydı tekrar oynatır. Tek başına çalıştırmak için önce paneli bir kez açıp kapat.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_server.py -v
```

[Sonraki ders](11-panel.md) · [Kullanım](../KULLANIM.md)
