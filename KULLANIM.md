# Pitwall Live kullanım kılavuzu

[Başlat](#panel) · [Demo](#demo) · [F1 25](#oyun) · [Kayıt](#kayit) · [Tur karşılaştırma](#analiz) · [Sektörler](#sektorler) · [Sorun giderme](#sorunlar)

<a id="panel"></a>
## Paneli aç

Oyunun çalıştığı Windows bilgisayarda proje klasörünü aç. ZIP indirdiysen önce tamamını çıkar. **[Panel.cmd](Panel.cmd) dosyasına çift tıkla** ve menüden bir tuş seç.

| Tuş | Menüdeki seçenek | Ne zaman kullanılır? |
|---|---|---|
| 1 | Canlı oyun | F1 25’i izlemek veya kaydetmek için |
| 2 | Demo | Paneli iki temiz turla denemek için |
| 3 | Restart demo | Hatalı bir turun baştan sürülmesini izlemek için |
| 4 | Testler | Otomatik kontrolleri çalıştırmak için. Sonuç komut penceresinde görünür. |

İlk kurulumda Python 3.10 veya üzeri ve paketleri indirmek için internet gerekir. Başlatıcı paketleri proje içindeki `.venv` klasörüne kurar. Arayüz hazır gelir.

**Mod değiştirmek veya kapatmak için** komut penceresinde `Ctrl+C` tuşlarına bas. Tarayıcı sekmesini kapatmak sunucuyu durdurmaz. Yeni bir mod için `Panel.cmd` dosyasını yeniden aç. Bu sürüm aynı bilgisayarda çalışır.

<a id="demo"></a>
## Oyun açmadan dene

**2 · Demo** yaklaşık 16 saniye sürer. Sağ üstten oynatma hızını seçebilir veya görüntüyü duraklatabilirsin. **Başa al** oynatmayı ilk turdan başlatır.

**3 · Restart demo** yaklaşık 20 saniye sürer. Normal hızda 10. saniye civarında ikinci tur **Geçersiz** olur. Yaklaşık 12. saniyede **Tur yeniden başladı** yazısı çıkar. Canlı grafik ve ikinci turun sayacı sıfırlanır. İlk turun süresi korunur.

Her iki demo da bittiğinde **Tur analizi** sekmesinde iki **Hazır** tur görmelisin. A turu `1:20.000`, B turu `1:21.600` ve fark `+1.600 s` olmalı. Ekrandaki tur süreleri örnek sürüşe aittir. Demolar hızlandırılmıştır.

<a id="oyun"></a>
## F1 25 ile canlı sürüş

Oyunda **Game Options → Settings → Telemetry Settings** bölümünü aç. Bağlantın zaten çalışıyorsa ayarlarını koruyabilirsin.

| Oyun ayarı | Değer |
|---|---|
| UDP Telemetry | On |
| UDP Broadcast Mode | Off |
| UDP IP Address | `127.0.0.1` |
| UDP Port | `20777` |
| UDP Send Rate | `20 Hz` önerilir |
| UDP Format | `2025` |

Menüden **1** seç. Piste çıkınca **Veri bekleniyor** yazısı **Canlı** olur. Sürüşünü daha sonra inceleyeceksen piste çıkmadan önce **Kaydet** düğmesine bas.

- **Canlı panel** hız, vites, devir, DRS, yakıt, ERS ve direksiyon girdisini gösterir. Telemetri grafiğinde hız sol eksende, gaz ve fren sağ eksendedir. Son 5, 10 veya 20 saniyeyi seçebilirsin.
- **Tur zamanları** kartında mor görünen sektör, en iyi turunun aynı sektörüne eşit veya ondan hızlıdır.
- **Lastik durumu** şemasında aracın ön tarafı üsttedir. **İç** ve **Yüzey** sıcaklıkları arasında geçiş yap. Yüzde aşınmayı, psi basıncı gösterir.
- **Lastik setleri** sekmesinde takılı hamuru, hazır setleri ve kalan ömrü incele. Negatif tur farkı, oyunun takılı sete göre daha hızlı olacağını tahmin ettiği seti gösterir.

<a id="kayit"></a>
## Kaydet, tekrar izle veya yeni test yap

1. Canlı oyun modunda kayıt açık değilse **Kaydet** düğmesine bas. İki temiz tur tamamla. Son süre kesinleşsin diye çizgiyi geçtikten sonra birkaç saniye daha ilerle.
2. **Durdur** ile dosyayı kapat. Adı panelin altında görünür. Her kayıt proje içindeki `recordings` klasöründe tarih ve saat içeren ayrı bir `.pwl` dosyasıdır.
3. Yeni test için tekrar **Kaydet** düğmesine bas. **Eski dosyaları silmen gerekmez.** Aynı seansın canlı tur listesi kayıtlar arasında devam eder.
4. Yalnızca seçtiğin kaydı izlemek için sunucuyu `Ctrl+C` ile kapat. `.pwl` dosyasını `Panel.cmd` üzerine sürükle. Tekrar oynatma tarayıcıda başlar.

<a id="analiz"></a>
## İki turu karşılaştır

**Tur analizi** sekmesinde **A** referans turunu, **B** karşılaştıracağın turu seç. **Zaman farkı** grafiğinde çizgi yükseldikçe B o bölümde zaman kaybeder. Çizgi düştüğünde B zaman kazanır. Örneğin demoda yaklaşık 1.640–2.190 m arasında fark açılır. Aynı mesafeyi **Fren** ve **Hız** grafiklerinde incele.

| Sürüşte ne oldu? | Analizde ne görürsün? |
|---|---|
| Aynı seans içinde turu çizgiden yeniden başlattın | Uygulama dönüşü algıladığında o denemeyi temizler. Önceki tamamlanmış turlar kalır. |
| Tur ortasına geri sardın | Etkilenen tur tabloda **Geri sarma** olarak görünür ve karşılaştırmaya girmez. |
| Tüm seansı yeniden başlattın | Canlı liste yeni seansa geçer. Diske yazılmış kayıt korunur. |

Bir tur seçilemiyorsa tablonun **Analiz** sütununu kontrol et. [Tur seçme ölçütleri](docs/07-analiz.md) · [Restart nasıl algılanır?](docs/09-restart.md)

<a id="sektorler"></a>
## Bir sektöre odaklan

Sağ üstteki **Sektörler** düğmesi başlangıçta açıktır. Seçimin aynı tarayıcı ve panel adresinde hatırlanır. **Canlı panel** grafiğinde kesikli çizgiler geçiş anlarını, tur ilerleme çubuğundaki ayraçlar ise pistteki sektör sınırlarını gösterir.

1. **Tur analizi** içinde iki tur seç. **Tüm tur**, **S1**, **S2** ve **S3** kartlarında A ile B sürelerini ve B − A farkını görürsün. Tek tam tur varsa kartlar o turun sürelerini gösterir.
2. **S2** kartına bas. Hız, gaz, fren ve zaman farkı grafikleri aynı sektöre yakınlaşır. **Zaman farkı** seçili bölümün girişinden itibaren değişimi gösterir. **Tüm tur** ile tam mesafeye dön.
3. Demoda S2 süreleri A için `26.000`, B için `27.600` saniyedir. **S3** seçildiğinde fark `0.000 s` olur. İkinci tur tüm kaybı S2’de yaşar.

**Klavyeyle** `Tab` ile düğmeye veya karta gel, `Enter` ya da boşlukla seç. Analiz grafiğine odaklandığında sağ ve sol oklar 10 m, `Shift` ile 100 m ilerler. `Home` ve `End` bölümün uçlarına gider. `Esc` imleç bilgisini kapatır.

Sektör kartındaki süreler oyun zamanlamasından gelir. `S3*` işareti, geçmiş paketi henüz yokken son sektörün tur süresinden ilk iki sektör çıkarılarak hesaplandığını belirtir. Grafikteki ara değerler örneklerden hesaplanır. [Pist listesi ve hesaplama yöntemi](docs/12-sektorler.md)

<a id="sorunlar"></a>
## Sorun giderme

| Gözlem | Yapılacak işlem |
|---|---|
| Tarayıcı açılmadı | 1, 2 veya 3 seçili ve komut penceresi açıkken [yerel paneli aç](http://127.0.0.1:8765/). |
| Port kullanımda | Önceki paneli veya aynı UDP portunu kullanan dinleyiciyi kapat. Gerekirse [portu değiştir](docs/TERMINAL.md#port). |
| Veri bekleniyor veya değerler `—` oldu | Pistte aktif sürüşe geç. [UDP ayarlarını](#oyun) kontrol et. Güncel paket gelince değerler geri döner. |
| Lastik setleri boş | Oyuncuya ait set paketi gelmemiş olabilir. Bazı oyun modları bu bilgiyi göndermez. |
| Zaman farkı seçilemiyor | İki tam ve geçerli turun süresi kesinleşmeli. Pit çıkışı ve yarım turlar karşılaştırmaya girmez. |
| Sektör kartına basılmıyor | Önce **Sektörler** düğmesini kontrol et. Oyun geçerli sektör mesafeleri göndermediyse yalnızca tüm tur görüntülenir. |
| Bir sektörün süresi `—` | O bölümün geçerli süresi henüz yoktur. Çizgiyi geçip tur geçmişinin gelmesini bekle. |
| İlk kurulum tamamlanmadı | Python ve internet bağlantısını kontrol et. [Kurulum adımlarını incele](docs/TERMINAL.md#kurulum). |

[HTML raporu ve JSONL dışa aktarma](docs/TERMINAL.md#rapor) · [Dersler](README.md)
