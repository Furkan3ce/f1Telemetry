# Ders 8 · Yerel doğrulama ve gerçek oyun testi

Proje klasöründe `python .\check.py` çalıştır. Bir dosyayı düzenlerken `python .\check.py --watch` açık kalabilir. Bu kip başlangıçta ve Python dosyaları veya rapor şablonu değiştiğinde bütün testleri yeni bir Python işleminde çalıştırır. `Ctrl+C` ile kapanır.

## Protokolü doğrulama

`tests/test_protocol.py` örnek paketi üretim kodundan bağımsız bayt konumlarıyla kurar. Her ID için en az bir alan kontrol edilir. Örneğin 15 numaralı paketin son elemanı, iki boyutlu sıra dizisinin 50. satır ve 22. sütunundadır.

```python
offset = 29 + 2 + 49 * 22 + 21  # 1130
```

Dizi boyutları ile alan sırası yer değiştirirse toplam uzunluk doğru kalabilir. Son sütunu ve satırı okumak bu tür bir hatayı yakalar. Test ayrıca 21 olayın ayrıntı seçimini, hatalı boyut ve sürümü, dizi dışı oyuncu indeksini, dört lastiği ve eski paketleri kontrol eder.

## Baştan sona doğrulama

`tests/test_local.py` gerçek bir yerel UDP soketi açar. Kısa mesajdan sonra geçerli paketlerin işlenmesini, 16 türün kaydını, tekrar oynatmayı, tek paket incelemeyi, JSONL satırlarını ve rapor grafiklerini kontrol eder. Test verileri geçici dizinde oluşturulur.

**Deney.** `python .\listen_udp.py --demo --headers --speed 0` ile 16 türü say. Sonra `python .\listen_udp.py --replay .\ornekler\demo.pwl --speed 0 --headers` ile hazır kaydı say. Her ikisi de 1.778 paket ve sıfır ret vermeli.

## F1 25 kabul testi

1. Antrenmana girmeden önce kayıt başlat. Oyunla birlikte örnek göndericiyi çalıştırırsan iki kaynak aynı porta yazabilir.
2. Pit çıkışından sonra en az iki geçerli hızlı tur tamamla. Son süre kesinleşsin diye çizgiyi geçip birkaç saniye daha ilerle.
3. Düzlükte vites, hız ve gazı, virajda fren ve direksiyonu, lastik ekranında dört köşeyi kontrol et. Lastik setlerini görebilmek için envanter sunan bir yarış hafta sonu kullan.
4. Bir kaydı `--headers` ile tekrar aç. Normal bir sürüşte 2, 6, 7 ve 10 numaralı paketler beklenir. Lobi, yarış sonu, zaman denemesi gibi paketler yalnız ilgili koşullarda gelir.
5. Ham dosyayı koru. Reddedilen paket olursa son uyarıyı, oyun modunu ve UDP formatını kaydet. Aynı kaydın `--replay` çıktısıyla hatayı tekrarla.

[Komut kılavuzu](../KULLANIM.md) · [Ders dizini](../README.md)
