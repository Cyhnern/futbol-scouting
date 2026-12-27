# Gerçek test kanıtları

Bu klasördeki SQL sonuçları, `scouting-course-test` adlı izole Docker projesinin SQL Server 2025 Express veritabanında elde edilmiştir. Başlangıç verisi `DATABASE/02_insert_seed_data.sql` dosyasıdır (13 oyuncu). Tarayıcı testindeki rapor ayrı demo ortamına kaydedilmiştir. Yerel 200 oyunculuk çalışma veritabanı bu testlerde değiştirilmemiştir.

- `transaction_evidence.json`: `python -m tests.check_transaction_demo --output ...` çıktısı. Gerçek COMMIT, bilinçli 51010 hatasından sonra ROLLBACK, başlangıç verisine dönüş doğrulanmıştır.
- `report_evidence.json`: `python -m tests.check_report_procedure --output ...` çıktısı. Yordam OUTPUT değeri, INSERT/UPDATE/DELETE sonrası genel not ve geçersiz veri retleri doğrulanmıştır. Test sonunda yazmalar geri alınmıştır.
- `browser_evidence.json`: tarayıcıda filtre ve rapor formundan gözlenen sonuçlar.
- `frontend_filters.jpg`: GET API ile yaş filtresi uygulandıktan sonraki gerçek arayüz görüntüsü.
- `frontend_report.jpg`: POST API üzerinden rapor kaydının gerçek başarı mesajı.
- `procedure_test.png`, `trigger_test.png`, `transaction_commit.png`, `transaction_rollback.png`: yukarıdaki gerçek JSON sonuçlarından `docs/build_report.py` tarafından hazırlanan sonuç görselleri. **SSMS ekran görüntüsü değildir.**

`ssms_database_diagram.png`, SQL Server Management Studio 22'nin gerçek diyagram ekranından alınmıştır. Bu görüntü diğer test kanıtlarından farklı olarak yerel `futbol_scouting_db` veritabanına aittir. SSMS'in diyagram destek nesneleri oluşturulmuş, 10 uygulama tablosunun mevcut ilişkileri eklenmiş ve düzen `Diagram_0` adıyla kaydedilmiştir. Oyuncu ve rapor kayıtları değiştirilmemiştir. Görüntü PDF'nin 6.2 bölümünde kullanılır; ayrıntılı kolonlar ER görselinde ve metin SQL kodlarında ayrıca bulunur. Rapor üreticisi dosya kaldırılırsa eksik görsel uyarısını korur.

Gösterim yalnız ayrı test veritabanında yeniden çalıştırılmalıdır. Mevcut veri ve tarih değiştikçe sayılar/notlar değişebilir. Test çıktıları uygulamanın kalıcı veri deposu değildir; iş verileri SQL Server'da tutulur.
