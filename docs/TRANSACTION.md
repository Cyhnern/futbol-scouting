# SQL Server transaction ve hata/rollback gösterimi

Kodlar derste gösterilen SQL Server **T-SQL** dilindedir: `CREATE OR ALTER PROCEDURE`, `AS`, `BEGIN`, `BEGIN TRANSACTION`, `COMMIT`, `TRY/CATCH`, `ROLLBACK`, `THROW` kullanılır.

İş operasyonu scout raporu eklemektir. `Scout_Raporlari` kaydı ile `Oyuncular.Genel_Not` güncellemesi tek atomik işlem oluşturur. Genel notu rapor tetikleyicisi günceller. İşlemin biri başarısız olursa diğeri kalıcı hale gelmez.

`DATABASE/05_stored_procedures.sql` içindeki yordam bağımsız çağrılırsa transaction'ı kendisi açıp commit eder. Python/üst SQL kodu önceden transaction açmışsa savepoint kullanır ve dış işlemi commit etmez. `XACT_STATE() = -1` durumunda savepoint rollback yapılamaz; dış işlemin sahibi tam rollback yapar. Flask'ın hata yolu da bunu yapar. `SET XACT_ABORT ON` ve `THROW` hatayı çağırana taşır.

## Gösterimi çalıştırma

**Ayrı bir demo/test veritabanında**, önce proje şemasını ve güncel yordamı kurun. SSMS'te `QUERIES/transaction_demo.sql` dosyasını açıp çalıştırın. Varsayılan veritabanı adı `futbol_scouting_db`'dir; başka test veritabanı için baştaki `USE` satırını değiştirin. Dosyayı zaten açık bir transaction içinde çalıştırmayın.

1. Başarılı senaryoda rapor eklenir; `COMMIT` sonrasında rapor sayısının bir arttığı ve yeni genel not gösterilir.
2. Hata senaryosunda ikinci rapor eklendikten sonra bilinçli `THROW 51010` üretilir. `CATCH` içinde `ROLLBACK` çalışır. Rapor sayısı ve genel notun ilk commit sonrasındaki değerlerini koruduğu doğrulanır; açık transaction sayısı sıfırdır.
3. İlk senaryoda gerçekten commit edilen demo raporu benzersiz işaretiyle temizlenir; başlangıç rapor sayısı ve notu tekrar doğrulanır. Yarım kalan bir gösterim gerçek commit bırakabileceğinden yalnızca demo ortamı kullanılmalıdır. Silinen/geri alınan INSERT'ler IDENTITY boşlukları bırakabilir; sıra numarası bu kimlikle aynı değildir.

Otomatik doğrulama ve gerçek sonuçları JSON olarak kaydetme:

```bash
python -m tests.check_transaction_demo --output transaction_evidence.json
python -m tests.check_report_procedure --output report_evidence.json
```

Docker'da örnek: `docker compose exec web python -m tests.check_transaction_demo`. Yordam testi kendi yazmalarını rollback ile geri alır; transaction gösterimi yukarıdaki commit/temizlik adımlarını uygular. Testler mevcut `.env` bağlantısını kullanır: gerçek çalışma veritabanına yanlışlıkla yönlendirmeyin.

PDF'deki sonuç görselleri `docs/evidence/*.json` içindeki gerçek SQL Server test çıktılarından üretilmiştir; SSMS sonuç ekranı gibi sunulmaz. Tarayıcı görselleri de ayrı Docker demo ortamından alınmıştır. Bu test ortamının kayıt sayıları yerel 200 oyunculuk çalışma veritabanıyla aynı olmak zorunda değildir.
