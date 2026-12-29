# ZIP sürümünün karşılaştırılması

`futbol-scouting-duzeltilmis.zip`, `fd56a08` sürümüyle karşılaştırıldı. Arşivde bulunan dosyalar mevcut projenin önceki sürümleriyle örtüşüyor; mevcut geliştirmeleri kaldıracak değişiklikler uygulanmadı.

Korunan özellikler:

- Flask JSON API ve JavaScript ile çalışan oyuncu filtreleme/rapor formları.
- Transfer hedefi ekleme, düzenleme, çıkarma ve JavaScript kapalıyken HTML formları.
- Saklı yordamda transaction sahipliği, savepoint, COMMIT/ROLLBACK ve hata yönetimi.
- SQL test sonuçlarını okuyabilen `sql_runner.py`, entegrasyon testleri ve Docker'daki `QUERIES` dosyaları.
- Grup 18 bilgileriyle tamamlanmış rapor, SSMS diyagramı ve rapor üreticisi.

Kurulum sırasında bilgisayardaki Python 3.13 için eski pyodbc 5.1.0 paketinin hazır dağıtımı bulunamadı. `requirements.txt`, Python sürümüne göre pyodbc seçerek güncellendi. Docker'ın mevcut bağımlılıkları korunur.

Mevcut SQL Server verisi demo üreticileriyle değiştirilmez. `setup_db.py` mevcut veritabanını korur; şema/yordam güncellemesi `update_labels.py` ile yapılır. GitHub'a kod ve rapor aktarılır; yerel SQL Server kayıtları aktarılmaz.

## Kurulum doğrulaması (29/12/2026)

- Windows / Python 3.13 sanal ortamında bağımlılıklar kuruldu; `pip check` başarılı.
- 39 birim testi geçti.
- Gerçek SQL Server üzerinde etiket, HTML transfer işlemleri, API, hedef CRUD, saklı yordam ve sözleşme tetikleyicisi kontrolleri geçti. Test yazmaları geri alındı.
- Önce/sonra sayımları aynı: 200 oyuncu, 200 scout raporu, 18 transfer hedefi, 0 maç ve 0 maç istatistiği.
- Tarayıcıda oyuncu listesi açıldı; JavaScript/API yaş filtresi 23 yaş sınırıyla 53 oyuncu gösterdi. Bu sayı veri ve tarihe göre değişebilir.
- Mevcut 32 sayfalık raporun metin ve kapak kontrolleri geçti; SSMS diyagramı mevcut.

Bu kurulum Windows'taki mevcut SQL Server Express'i kullanır. Docker başlatılmadı. Gerçek COMMIT yapan transaction demosu çalışma veritabanında tekrar çalıştırılmadı; rapordaki ayrı demo ortamı kanıtları korundu.
