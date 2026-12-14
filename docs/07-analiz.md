# Ders 7 · Tur karşılaştırma ve grafikler

`analyze.py` dosyasında `Run.consume`, ID 2 ve ID 6 verilerini oyuncu, genel kare ve oyun karesiyle eşleştirir. Her seans UID’si ayrı işlenir. Son 256 eksik eşleşme bellekte tutulur. Bu yöntem bir paketin önce veya sonra gelmesini tolere eder.

```powershell
python .\analyze.py .\ornekler\demo.pwl --laps 1 2 -o karsilastirma.html
```

Raporu tarayıcıda aç. Birinci tur turkuaz düz, ikinci tur turuncu kesik çizgidir. Hız, gaz, fren ve zaman farkında aynı yatay eksen kullanılır. Örnekte ikinci tur 1,600 saniye geride tamamlanır. Eğitim için kurgulanan fark, frenleme bölgesinde büyür.

## Ortak mesafede zaman farkı

Referans turda 100. metrede 2.000 ms ve 120. metrede 2.400 ms ölçüldüğünü varsay. 110. metrenin süresini doğrusal interpolasyonla 2.200 ms olarak tahmin ederiz. İkinci tur oraya 2.350 ms’de geldiyse fark +0,150 saniyedir. `time_delta` iki turun ortak aralığının dışına çıkmaz. Finiş farkını kesinleşmiş tur sürelerinden hesaplarız.

## Hangi turlar seçiliyor?

Geçersiz, pit veya geri sarma içeren turlar tabloya gerekçesiyle girer. Grafik için süre, pist uzunluğu, en az 10 eşleşme, turun ilk ve son %3’ünde örnek ve ardışık örnekler arasında en fazla %3 pist mesafesi gerekir. Bunlar yerel veri kalitesi eşikleridir. Geri sarma sonrasında etkilenen tur dışarıda kalır. Lastik, hava, yakıt ve trafik değişimleri sürüş farkını etkileyebilir.

Varsayılan seçim en hızlı geçerli tur ve ondan farklı son uygun turdur. Bir tur uygunsa üç grafik, iki tur uygunsa dördüncü olarak zaman farkı çıkar. Birden fazla seans olduğunda program UID’leri listeler.

**Deney.** `--laps 2 1 -o ters.html` ile aynı raporu ters sırada üret. Finiş farkının −1,600 saniyeye döndüğünü kontrol et.

[Sonraki ders · Testler](08-test.md)
