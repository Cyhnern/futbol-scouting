# Gerçek test kanıtları

Bu klasördeki SQL sonuçları, `scouting-course-test` adlı izole Docker projesinin SQL Server 2025 Express veritabanında elde edilmiştir. Başlangıç verisi `DATABASE/02_insert_seed_data.sql` dosyasıdır (13 oyuncu). Tarayıcı testindeki rapor ayrı demo ortamına kaydedilmiştir. Yerel 200 oyunculuk çalışma veritabanı bu testlerde değiştirilmemiştir.

- `transaction_evidence.json`: `python -m tests.check_transaction_demo --output ...` çıktısı. Gerçek COMMIT, bilinçli 51010 hatasından sonra ROLLBACK, başlangıç verisine dönüş doğrulanmıştır.
- `report_evidence.json`: `python -m tests.check_report_procedure --output ...` çıktısı. Yordam OUTPUT değeri, INSERT/UPDATE/DELETE sonrası genel not ve geçersiz veri retleri doğrulanmıştır. Test sonunda yazmalar geri alınmıştır.
- `browser_evidence.json`: tarayıcıda filtre ve rapor formundan gözlenen sonuçlar.
- `frontend_filters.jpg`: GET API ile yaş filtresi uygulandıktan sonraki gerçek arayüz görüntüsü.
- `frontend_report.jpg`: POST API üzerinden rapor kaydının gerçek başarı mesajı.
- `procedure_test.png`, `trigger_test.png`, `transaction_commit.png`, `transaction_rollback.png`: yukarıdaki gerçek JSON sonuçlarından `docs/build_report.py` tarafından hazırlanan sonuç görselleri. **SSMS ekran görüntüsü değildir.**

`ssms_database_diagram.png`, kullanıcının raporda kullanılmasını istediği ve doğrudan paylaştığı SSMS diyagram görselidir; önceki tam pencere görüntüsünün yerine aynen kullanılmıştır. Bu görüntü diğer test kanıtlarından farklı olarak yerel `futbol_scouting_db` veritabanının 10 uygulama tablosunu ve ilişkilerini gösterir. Görsel değiştirilmeden kopyalanmıştır; oyuncu ve rapor kayıtları değiştirilmemiştir. Görüntü PDF'nin 6.2 bölümünde kullanılır; ayrıntılı kolonlar ER görselinde ve metin SQL kodlarında ayrıca bulunur. Rapor üreticisi dosya kaldırılırsa eksik görsel uyarısını korur.

Gösterim yalnız ayrı test veritabanında yeniden çalıştırılmalıdır. Mevcut veri ve tarih değiştikçe sayılar/notlar değişebilir. Test çıktıları uygulamanın kalıcı veri deposu değildir; iş verileri SQL Server'da tutulur.

Güncel ek kanıtlar:

- `target_api_evidence.json`: gerçek SQL Server üzerinde transfer POST/PATCH/DELETE, doğrulama, CSRF, bulunamayan hedef ve HTML fallback güncellemesi; test yazmaları rollback ile geri alınır.
- `contract_trigger_evidence.json`: iki oyuncuyu kapsayan INSERT, altı ay sınırı, tekillik, manuel çıkarma ve gerçek sözleşme değişimi testleri; rollback ile temizlenir.
- `browser_target_evidence.json` ve `frontend_target_*.png`: Chrome'da gerçek ekleme, güncelleme ve silme akışı. Test oyuncusu Ali Demir; önerilen bedel 1250000.50, durum Teklif Yapıldı, etiket Chrome API testi. Sunucu günlüğünde JSON API yöntemleri ve başarılı HTTP kodları doğrulanmıştır. Bu görsellerin tamamı ayrı demo veritabanındandır.
- `contract_trigger_test.png`, `target_api_test.png`: yukarıdaki JSON sonuçlarından üretilen görseller; SSMS ekranı değildir.

Rapor şablonundaki numaralandırmaya uyumla SSMS diyagramı artık Bölüm 6.3'tedir; önceki 6.2 atıfları aynı görseli ifade eder.
