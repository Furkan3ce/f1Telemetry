# Ders 15 · Farklı seanslardaki turları SQLite ile eşleştir

Aynı pistte iki gün antrenman yaptığını düşün. İki kaydın da en iyi turu 1. tur olabilir. Yalnızca tur numarasını saklarsan hangisini referans seçtiğini nasıl anlayacaksın?

[Session library örneğini aç](../KULLANIM.md#library). **Samples** içindeki iki satırı sırayla genişlet. İkisinde de **Lap** sütununda 1 yazar. Dosya adı, seans kimliği ve süre farklıdır.

## Üç tablonun görevi

[session_library.py](../session_library.py) içindeki `SCHEMA` tanımını incele. SQLite, Python ile birlikte gelir. Pitwall ilk taramada `recordings/library.sqlite3` dosyasını oluşturur.

| Tablo | Bir satırın anlamı | Ayrımı sağlayan alanlar |
|---|---|---|
| `recordings` | Tek PWL dosyası | Dosya adı ve örnek kaynağı |
| `sessions` | O dosyanın içindeki bir oyun seansı | Kayıt kimliği ile `uid` |
| `laps` | O seanstaki bir tur | Seans kimliği ile `n` |

`m_sessionUID` işaretsiz 64 bit bir değerdir. Bazı değerler SQLite’ın işaretli tamsayı sınırını aşar. `uid` alanında ondalık metin tutmak hem SQLite hem tarayıcı tarafında basamak kaybını önler. Aynı kimlik iki farklı dosyada görünebilir. Bu yüzden `sessions` tablosunda `UNIQUE (recording, uid)` kuralını görürsün.

## İki örneği tek sorguda getir

`recordings/library.sqlite3` dosyasını salt okunur açan bir SQLite görüntüleyicisinde şu sorguyu çalıştırabilirsin. Aynı veriyi [PowerShell ile](TERMINAL.md#library) panelden de alabilirsin.

```sql
SELECT r.file, s.uid, l.n, l.ms, l.split2
FROM recordings AS r
JOIN sessions AS s ON s.recording = r.id
JOIN laps AS l ON l.session = s.id
WHERE r.present = 1 AND r.sample = 1 AND l.issue IS NULL
ORDER BY l.ms
```

İlk `JOIN` dosyalara seanslarını, ikincisi seanslara turlarını bağlar. `present` ile erişilebilir dosyaları, `sample` ile pakette gelen örnekleri, `issue IS NULL` ile karşılaştırmaya uygun turları seçersin.

| Dosya | UID | Tur | Süre (ms) | S2 (ms) |
|---|---:|---:|---:|---:|
| `monza.pwl` | 1234 | 1 | 81501 | 27981 |
| `monza-practice.pwl` | 4321 | 1 | 82101 | 28581 |

**Deney** — Sorguya `l.id` sütununu ekle. İki `n` değeri aynı kalsa da `id` değerleri farklıdır. [Sessions.tsx](../web/src/Sessions.tsx) içindeki `Comparison` bu iki kimliği sunucuya gönderir. **A** için **Race**, **B** için **Practice 1** seç. **Compare laps** ekranında `82101 − 81501 = 600` ms farkı gör. **S2** kartında da `28581 − 27981 = 600` ms çıkar. **Back to library → Swap laps → Compare laps** adımlarından sonra fark `-0.600 s` olmalı.

## Verinin kayıttan grafiğe yolculuğu

1. **Stop** ham dosyayı kapatır. `index_file` [read_runs](../analyze.py) ile kaydı okur. [Restart ve geri sarma kuralları](09-restart.md) bu aşamada da uygulanır. **Refresh** dosya boyutu ve değişiklik zamanı aynı olan kayıtları tekrar çözmez.
2. Uygun turlarda [lap_points](../hud_data.py) grafiğe yaklaşık 800 nokta ayırır. Son ölçüm korunur. Sıkıştırılmış noktalar `trace` alanına yazılır. Liste açıldığında yalnızca özetler gelir.
3. `compare` iki seçimin farklı seanslara ait olduğunu, [pist ve sektörlerin](12-sektorler.md) uyuştuğunu kontrol eder. Grafik [mesafeye göre](07-analiz.md) çizilir. **A** için **F1 2025 fastest** seçildiğinde referans [yarış veritabanından](14-gercek-tur.md) gelir.
4. **Export HTML** ham dosyayı yeniden okur ve eşleşen tüm ölçümleri rapora koyar. **Session name** raporda yer alır, **Notes** veritabanında kalır. İsim, not ve favoriyi korumak için [kayıt klasörünü yedekle](../KULLANIM.md#library).

[Otomatik testlerde](../tests/test_library.py) aynı UID’ye sahip iki dosyanın nasıl ayrıldığını bul. Sonra `length` değeri değiştirilmiş bir kaydın neden eşleşmediğini incele.

[Ders dizini](../README.md) · [Alanlar](ALANLAR.md#library) · [Kullanım kılavuzu](../KULLANIM.md#library)
