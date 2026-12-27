# Gerçek test kanıtları

Bu klasördeki SQL sonuçları, `scouting-course-test` adlı izole Docker projesinin SQL Server 2025 Express veritabanında elde edilmiştir. Başlangıç verisi `DATABASE/02_insert_seed_data.sql` dosyasıdır (13 oyuncu). Tarayıcı testindeki rapor ayrı demo ortamına kaydedilmiştir. Yerel 200 oyunculuk çalışma veritabanı bu testlerde değiştirilmemiştir.

- `transaction_evidence.json`: `python -m tests.check_transaction_demo --output ...` çıktısı. Gerçek COMMIT, bilinçli 51010 hatasından sonra ROLLBACK, başlangıç verisine dönüş doğrulanmıştır.
- `report_evidence.json`: `python -m tests.check_report_procedure --output ...` çıktısı. Yordam OUTPUT değeri, INSERT/UPDATE/DELETE sonrası genel not ve geçersiz veri retleri doğrulanmıştır. Test sonunda yazmalar geri alınmıştır.
- `browser_evidence.json`: tarayıcıda filtre ve rapor formundan gözlenen sonuçlar.
- `frontend_filters.jpg`: GET API ile yaş filtresi uygulandıktan sonraki gerçek arayüz görüntüsü.
- `frontend_report.jpg`: POST API üzerinden rapor kaydının gerçek başarı mesajı.
- `procedure_test.png`, `trigger_test.png`, `transaction_commit.png`, `transaction_rollback.png`: yukarıdaki gerçek JSON sonuçlarından `docs/build_report.py` tarafından hazırlanan sonuç görselleri. **SSMS ekran görüntüsü değildir.**

`ssms_database_diagram.png` eklendiğinde SQL Server Management Studio'nun gerçek diyagram ekranından alınmalıdır; ER görselini bu adla yeniden adlandırmak uygun değildir. Rapor üreticisi dosya yoksa eksik görsel uyarısını korur.

Gösterim yalnız ayrı test veritabanında yeniden çalıştırılmalıdır. Mevcut veri ve tarih değiştikçe sayılar/notlar değişebilir. Test çıktıları uygulamanın kalıcı veri deposu değildir; iş verileri SQL Server'da tutulur.
