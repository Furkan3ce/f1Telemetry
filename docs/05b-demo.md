# Ders 5B · Oyunsuz bir seans üretme

Gerçek oyunu her kod değişikliğinde açmak yerine aynı senaryoyu tekrar üretebilmek için `send_demo.py` içinde üç parça var.

1. `grid_packets` oyuncu ve rakipleri, araç ayarlarını, lobiyi ve zaman denemesi verisini kurar. Oyuncu indeksi 3’tür. İlk araç sabit 270 km/sa giden başka bir sürücüdür.
2. `demo_groups` iki turda 320 sürüş karesi oluşturur. Bir karedeki hareket, tur, durum, genişletilmiş hareket ve araç telemetrisi paketleri aynı kare kimliğini taşır. `slow_packets` diğer kanalları daha seyrek ekler.
3. Son grupta kesinleşmiş geçmiş, tur sıraları, damalı bayrak, sonuç ve seans sonu gelir. Örnekte birçok oyun modu bir arada yer alır.

Her tur 160 kare sürer. Gönderim hızı saniyede 20 kare olduğundan bir tur yaklaşık 8 saniyede ekrana gelir. Oyunun sanal zamanında ise 80,000 ve 81,600 saniyelik turlar vardır. Ekrandaki süreyi duvar saatiyle karşılaştırırken bu farkı hesaba kat.

## Tek ve çift terminal

`python .\listen_udp.py --demo` geçici bir UDP portu açar. Her datagram gerçekten yerel soketten geçer. İki bağımsız süreç arasındaki bağlantıyı denemek için ilk terminalde `python .\listen_udp.py --port 20778 --headers`, ikincide `python .\send_demo.py --port 20778` çalıştır.

## Farkın oluştuğu yeri bul

İkinci turda frenleme yaklaşık 1.641 metrede başlar. İlk turda yaklaşık 1.750 metrede başlar. Demonun zaman modeli ikinci tura bu bölgede 1,600 saniyelik fark ekler. Hız ve mesafe kanalları eğitim için ayrı üretilir. Bu fark bir fizik simülasyonundan hesaplanmış sürüş tavsiyesi değildir.

**Deney.** `python .\listen_udp.py --demo --speed 0 --inspect 4` ile katılımcı adlarını incele. Ardından aynı komutun sonuna 4 yerine 6 yaz ve hız alanlarını karşılaştır.

[Sonraki ders · Kayıt ve oynatma](06-kayit.md)
