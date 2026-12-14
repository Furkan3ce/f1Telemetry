# Pitwall sürümlerinde dokümantasyon

Her yeni sürümde belgelerin tamamını o sürümün çalışan uygulamasına göre gözden geçir. Değişen adımları yerinde güncelle. Eski akışı, geçiş notlarını ve planlanan özellikleri güncel kullanım adımlarına ekleme.

- `README.md` kısa giriş ve ders dizinidir. Arayüz sürümünü `web/package.json` ile eşleştir.
- `KULLANIM.md` kullanıcının günlük akışını anlatır. Menü, sekmeler, düğmeler, kayıt yolları ve demo sonuçlarını çalışan panelden doğrula.
- İsteğe bağlı komutları `docs/TERMINAL.md` içinde tut. Her geliştirme aşamasını ayrı öğretici dosyada açıkla. Değişen konuları önceki derslerde ve `docs/ALANLAR.md` içinde de güncelle. Tekrar eden adımlar yerine ilgili bölüme bağlantı ver.
- `Panel.cmd --check` ile testleri çalıştır. Otomatik kontrollerin kapsamadığı açıklamaları ve örnekleri ayrıca gözden geçir. Dağıtım ZIP’i hazırladığında güncel belgeleri ekle ve paketi açarak doğrula.
