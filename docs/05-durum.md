# Ders 5 · Farklı hızlarda gelen verileri birleştirme

`session_state.SessionState` her paket türünün en son örneğini ve alındığı zamanı tutar. Oyun aynı anda tur, lastik, hareket ve durum verisi yayınlayabilir. Her ekran güncellemesi geldiğinde bunların kendi zamanlarına bakarız.

| Kaynak | Kanallar | Paneldeki süre sınırı |
|---|---|---|
| 0, 2, 6, 7, 13 | Hareket, zamanlama, telemetri, durum | 1 saniye |
| 10 | Hasar ve aşınma | 2 saniye |
| 1 | Seans ve pist | 3 saniye |
| 11, 12 | Tur geçmişi ve lastik envanteri | 5 saniye |

Bu eşikler uygulamanın tercihidir. Son telemetri eskiyse hız kaybolur. Seans UID’si veya oyuncu değişirse önbellek temizlenir. `FLBK` geldiğinde de önceki değerler bırakılır. `m_overallFrameIdentifier` aynı kanaldaki eski paketlerin yeni değeri ezmesini engeller.

## Lastik envanteri

```powershell
python .\listen_udp.py --demo --tyres
```

ID 12 ve ID 11 araçlar arasında sırayla dolaşır. Başlıktaki `m_playerCarIndex` oyuncuyu, gövdedeki `m_carIdx` o paketin sahibini gösterir. Panel iki alan eşleştiğinde güncellenir. JSONL çıktısı diğer araçların paketlerini de içerir.

- ID 6 yüzey ve iç sıcaklığını verir. ID 10 tekerlek başına aşınmayı ve hasarı verir.
- ID 7 takılı hamuru, lastiğin yaşını, yakıtı ve ERS enerjisini verir. Panel joule değerini 1.000.000’a bölerek MJ gösterir.
- ID 12 setin hazır veya takılı olduğunu, aşınmayı, tahmini kalan turu ve takılı sete göre milisaniye farkını verir. Set numarası sıfırdan başlar. Soft, Medium ve Hard pistte görünen etiketlerdir. C0–C6 gerçek hamur kodlarıdır.

**Deney.** Demoda `Medium C3` takılı setini, hazır `Soft C4` setini ve kullanılamayan ikinci Soft setini bul. Mevcut setin toplam aşınması ile tekerlek başına aşınma farklı alanlardan gelir. Çevrimiçi rakipler kısıtlı paylaşım seçtiğinde bazı kanallar sıfır gelebilir.

[Sonraki ders · Kayıt ve oynatma](06-kayit.md)
