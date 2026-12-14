# Ders 5 · Farklı zamanlarda gelen verileri birleştir

Ekrandaki hız değişirken lastik envanteri birkaç saniye aynı kalabilir. [SessionState](../session_state.py) her paket türünün son kabul edilen örneğini ve geliş zamanını saklar. [Dashboard.snapshot](../hud_data.py) her alanı kendi güncellik sınırına göre seçer.

| Paket ID | İçerik | Son güncellemeden itibaren süre |
|---|---|---|
| 0, 2, 6, 7, 13 | Hareket, zamanlama, telemetri, durum ve ek hareket | 1 saniye |
| 10 | Hasar ve aşınma | 2 saniye |
| 1 | Hava, pist sıcaklığı ve anlık seans bilgileri | 3 saniye |
| 11, 12 | Tur geçmişi ve lastik setleri | 5 saniye |

Bunlar uygulamanın seçtiği eşiklerdir. Araç verisi kesilirse hız yerine `—` görünür. Kaydı duraklattığında oynatma saati de durur. Bu yüzden duraklatılmış ölçümler aynı kalır. Pist kimliği, uzunluğu ve sektör sınırları aynı seansın tamamlanmış turlarını inceleyebilmek için korunur.

## Doğru sürücünün setlerini seç

ID 11 ve 12 farklı araçlara ait olabilir. Başlıktaki `m_playerCarIndex` oyuncuyu, gövdedeki `m_carIdx` o paketin sahibini gösterir. İkisi eşleştiğinde oyuncunun geçmişi veya setleri yenilenir.

- ID 6 dört lastiğin sıcaklık ve basıncını, ID 10 tekerlek başına aşınmayı verir.
- ID 7 takılı hamuru, lastiğin yaşını, yakıtı ve ERS enerjisini verir. Panel joule değerini 1.000.000’a bölerek MJ gösterir.
- ID 12 setin uygunluğunu, aşınmasını, tahmini ömrünü ve takılı sete göre süre farkını verir.

Seans kimliği veya oyuncu değiştiğinde önbellek temizlenir. Bir turu geri sardığında hangi kayıtların korunacağını [zaman çizelgesi](09-restart.md) belirler.

**Deney.** [Normal demoda](../KULLANIM.md#demo) **Lastik setleri** sekmesini aç. `Medium C3` takılıdır. İki `Soft C4` setinden biri hazır, diğeri kullanılamaz. Setin tek aşınma değeri ile dört tekerleğin ayrı ölçümlerinin neden farklı olabildiğini kaynak ID’lerinden açıkla.

[Sonraki ders · Demo üretimi](05b-demo.md) · [Ders dizini](../README.md)
