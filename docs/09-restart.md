# Ders 9 · Hatalı bir turu yeniden başlatmak

**Hedef** aynı numara ile iki kez sürülen bir turun örneklerini birbirine karıştırmamak. Önce [Panel.cmd](../Panel.cmd) menüsünden **3** seç. Birinci tur biter, ikinci tur geçersiz olur ve çizgiye dönülür. İkinci deneme bitince iki tam tur görmelisin.

## Neden yalnız tur numarası yetmiyor?

İkinci turu 1.700 metrede bırakıp başa döndüğünü düşün. Önceki 1.700 metreyi listede bırakırsak mesafesi daha küçük olan yeni noktaları yanlışlıkla atlayabiliriz. Eski geçersizlik işareti de temiz denemeye taşınabilir.

[Timeline.observe](../timeline.py) oyuncunun son tur paketinden genel kare sayacını, tur numarasını, tur süresini, mesafeyi ve seans saatini tutar. [SessionState](../session_state.py) canlı değerleri, [Run](../analyze.py) ise mesafeye göre çizilecek örnekleri yönetir. Canlı panelde ikisi de aynı kararı kullanır.

| Gözlem | Karar |
|---|---|
| Tur numarası normal ilerliyor | Önceki turu koru ve son süreyi al. |
| Aynı numarada süre 350 ms'den fazla, mesafe de 5 m'den fazla geriliyor | Çizgiye yakınlığı incele. |
| Tur numarası geriliyor veya FLBK sonrasındaki ilk tur paketi geliyor | Dönülen turun başlangıcını incele. |
| Dönüşte saat en fazla 2.500 ms ve mesafe en fazla 200 m | O tur numarasından itibaren denemeleri temizle, yeni örnekleri al. |
| Dönüş tur ortasında | O turun başıyla sonunu birleştirme. Turu geri sarılmış olarak işaretle. |
| SSTA veya yeni seans kimliği | Canlı oturum verilerini temizle. Ham kayıt korunur. |
| Eski kare geliyor | Eski veriyi atla. Sayaç da sıfırlanmış görünüyorsa peş peşe iki tutarlı erken tur paketiyle doğrula. |

Bu eşikler projede seçilen yaklaşık değerlerdir. Oyun moduna ve veri kaybına göre değişebilir. Örneğin çizgiye dönüldükten sonraki ilk birkaç saniye hiç paket gelmezse tur ihtiyatlı olarak karşılaştırma dışında kalabilir. Genel kare sayacı da sıfırlanırsa ilk şüpheli örnek kullanılmaz. Paket sırasıyla gerçek bir oyun içi geri dönüşü her koşulda kusursuz ayırmak mümkün değildir.

## Denemeyi tekrarla

[restart_demo.py](../restart_demo.py) ilk turun ardından ikinci turun 80 karesini gönderir. İlk deneme geçersizdir. Ardından bir FLBK olayı ve gecikmiş bir paket grubu gelir. Yeni denemede oyun karesi geçmişe dönerken genel kare sayacı artmaya devam eder.

```powershell
python .\restart_demo.py deneme-restart.pwl
python .\analyze.py deneme-restart.pwl
.\Panel.cmd .\deneme-restart.pwl
```

[Hazır kaydı](../ornekler/restart.pwl) da kullanabilirsin. Yeni bir isim seçersen önceki dosya korunur. [Otomatik testler](../tests/test_restart.py) paket sırasının değişmesini, olaysız dönüşü, gecikmiş paketi, seans başlangıcını ve tur ortasındaki geri sarmayı kontrol eder. [HUD testleri](../tests/test_hud.py) temiz denemenin 160 örnekten oluştuğunu doğrular.

**Alıştırma** test dosyasında `test_partial_flashback_is_not_a_clean_lap` ile çizgiye dönüş testinin ilk örneğini karşılaştır. Mesafe artarken tur süresini tek başına sıfırlamak neden yeterli kanıt olmaz?

[Sonraki ders](10-sunucu.md) · [Kullanım](../KULLANIM.md)
