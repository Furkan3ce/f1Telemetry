# Ders 9 · Hatalı turu yeniden başlat

[Restart demosunu](../KULLANIM.md#demo) aç. İkinci turu yarıda bırakıp aynı tur numarasıyla başa döndüğünde ilk turun süresinin korunduğunu izle.

## Neden tur numarası yeterli olmaz?

İkinci turu 1.700 metrede bıraktığını düşün. Önceki noktalar listede kalsaydı, yeni denemenin ilk 1.700 metresi geriye doğru hareket gibi görünebilirdi. İlk denemenin geçersizlik işareti de temiz denemeye taşınabilirdi.

[Timeline.observe](../timeline.py) tur numarasının yanında genel kare sayacını, tur süresini, mesafeyi ve seans saatini izler. [SessionState](../session_state.py) canlı değerleri, [Run](../analyze.py) grafiğe girecek örnekleri yönetir. Canlı panel de kayıt analizi de aynı karar kurallarını kullanır.

## Dönüşün yerini belirle

Genel kare sayacı ilerlerken tur numarası azalırsa uygulama dönüşün yerini inceler. Tur numarası aynı kaldığında iki koşulun birlikte gerçekleşmesini arar. Tur süresi 350 ms’den fazla, mesafe de 5 m’den fazla gerilemelidir. Oyun `FLBK` olayı gönderirse uygulama sonraki geçerli tur paketine bakar.

| Durum | Uygulamanın kararı |
|---|---|
| Tur süresi en fazla 2.500 ms ve mesafe en fazla 200 m | Çizgiye dönüş kabul edilir. O turdan itibaren eski denemeler temizlenir. |
| Dönüş bu sınırların dışında | Tur ortasına dönüş kabul edilir. Etkilenen tur **Mid-lap rewind** gerekçesiyle karşılaştırma dışında kalır. |
| Yeni seans kimliği veya kabul edilen `SSTA` olayı | Canlı oturum temizlenir. Ham kayıt korunur. |
| Tek bir eski kare | Yok sayılır. Genel sayaç da sıfırlanmış görünüyorsa iki tutarlı erken tur paketi aranır. |

Bu sınırlar uygulamanın tahminidir. Çizgiye dönüşün ardından birkaç saniyelik veri kaybı olursa yeni deneme eksik sayılabilir. Oyun modunun gönderdiği paketler sonucu etkileyebilir.

## Denemeyi izle

[restart_demo.py](../restart_demo.py) ikinci turun ilk 80 karesini üretir, denemeyi geçersiz işaretler ve bir `FLBK` olayı ekler. Bir grup eski paket kasıtlı olarak geç gelir. Yeni denemede oyun karesi geriye dönerken genel sayaç artar.

[Hazır kaydı](../ornekler/restart.pwl) izlerken **Lap restarted** uyarısına ve grafiğin temizlenmesine dikkat et. Önceki denemenin sektör geçişleri de silinir. **Restart playback** düğmesi bütün kaydı başa sarar. Oyun içi restart, kaydın içinde gerçekleşen olaydır.

**Deney.** [Restart testlerinde](../tests/test_restart.py) çizgiye dönüş ve tur ortasına dönüş örneklerini karşılaştır. [Panel testlerinde](../tests/test_hud.py) ikinci turda 160 nokta kaldığını doğrulayan satırı bul. Hatalı 80 nokta tutulmuş olsaydı sonuç neden yanıltıcı olurdu?

[Sonraki ders · Veri sunucusu](10-sunucu.md) · [Ders dizini](../README.md)
