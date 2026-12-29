# Ders 13 · Bir etiketin paketten ekrana yolculuğu

[İki turluk demoyu](../KULLANIM.md#demo) aç. **Live dashboard** sekmesinde **Throttle** değerini bul. Gazı yüzde olarak görüyorsun. Oyunun aynı ölçümü hangi adla ve hangi birimde gönderdiğini birlikte izleyelim.

## Gaz verisini takip et

1. [CarTelemetryData](ALANLAR.md#cartelemetrydata) içinde `m_throttle` alanını bul. Oyun gazı 0 ile 1 arasında bir sayı olarak gönderir. Paket çözülürken [protocol.py](../protocol.py) içindeki `player_sample` oyuncunun aracını seçer.
2. [hud_data.py](../hud_data.py) bu değeri yüzdeye dönüştürüp tarayıcıya `throttle` adıyla yollar. Örneğin oyundaki `0.75` değeri panelde `75%` görünür.
3. [main.tsx](../web/src/main.tsx) içindeki `Pedal` bileşeni sayıyı ve **Throttle** etiketini yan yana gösterir. [Plots.tsx](../web/src/Plots.tsx) aynı ölçümü canlı grafikte ve tur karşılaştırmasında kullanır.
4. [Örnek raporu](../ornekler/Ornek-Rapor.html) aç. Buradaki **Throttle** başlığını [analyze.py](../analyze.py) üretir. HTML raporu tarayıcıdaki React bileşenlerinden bağımsızdır.

## Etiketi değiştirirken neyi kontrol ederiz?

`m_throttle` oyun paketinin alanıdır. `throttle` sunucu ile arayüz arasındaki veri adıdır. **Throttle** ise sürücünün okuduğu etikettir. Bir çeviri sırasında ilk iki adı korumak, kayıtların ve veriyi okuyan araçların çalışmaya devam etmesini sağlar.

Bazı metinler doğrudan sunucudan gelir. Örneğin [Lap.issue](../analyze.py) turun neden karşılaştırılamadığını belirler. Bu açıklamayı hem **Lap analysis** tablosunda hem de HTML raporunda görürsün. Bir başlığı arayüzde bulamadığında verinin üretildiği yeri de kontrol et.

**Deney.** [Restart demosunda](../KULLANIM.md#demo) **Lap restarted** mesajını izle. [session_state.py](../session_state.py) içinde bu mesajın hangi koşulda seçildiğini bul. Ardından [main.tsx](../web/src/main.tsx) içinde `d.event` değerinin nerede gösterildiğini incele. [Belge testlerinde](../tests/test_docs.py) paneldeki sekme adlarının kullanım kılavuzuyla nasıl karşılaştırıldığına bak.

[Sonraki ders · Gerçek yarış turu](14-gercek-tur.md) · [Ders dizini](../README.md) · [Kullanım kılavuzu](../KULLANIM.md)
