# Futbol Kulübü Scouting ve Transfer Yönetim Sistemi

Üç kişilik ekibimiz için kurulum ve çalışma rehberi. Uygulama **Python + Flask**, veritabanı **Microsoft SQL Server** kullanır. Docker kurulumu Windows, macOS ve Linux içindir; Docker kullanmadan kurulum bölümü Windows PowerShell içindir.

Her ekip üyesi aşağıdaki kurulumu kendi bilgisayarında bir kez yapar. GitHub kodları paylaşır; bilgisayarınızdaki veritabanı kayıtlarını otomatik paylaşmaz.

### ZIP sürümünden güncelleme

`futbol-scouting-duzeltilmis.zip` ile karşılaştırılan sürümde Web API, transfer hedefi düzenleme, transaction yönetimi ve tamamlanmış Grup 18 raporu korunmuştur. Eski ZIP dosyalarını güncel projenin üzerine kopyalamayın; güncel sürümü bu depodan alın. Karşılaştırma ayrıntıları [ZIP inceleme notundadır](docs/ZIP_IMPORT.md).

Python 3.13 kullanıyorsanız da `pip install -r requirements.txt` komutu geçerlidir: bu sürümde pyodbc 5.5.0, daha eski Python sürümlerinde mevcut pyodbc 5.1.0 seçilir. Windows'ta SQL Server ve ODBC sürücüsü ayrıca kurulu olmalıdır. Mevcut veritabanını koruyarak güncellemek için sanal ortamınızdan `python update_labels.py`, ardından `python app.py` çalıştırın; adres [http://localhost:5000](http://localhost:5000).

## Docker ile kurulum — Windows / Mac / Linux

Docker yönteminde bilgisayara ayrıca Python, ODBC veya SQL Server kurmanız gerekmez; bunlar konteynerlerde hazırlanır. **SQL Server 2025 Express ve T-SQL kullanmaya devam ederiz.** Aşağıdaki komutlar GitHub'dan klonlanan deponun kökünde çalıştırılır.

### Gerekenler

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ve Git. Linux'ta Docker Engine + Compose eklentisi de kullanılabilir.
- Windows'ta Docker Desktop Linux containers modunda, Mac'te işlemcinize uygun Docker Desktop sürümüyle çalışmalı.
- İmajların ilk indirmesi için internet ve disk alanı gerekir. SQL Server ile uygulama için Docker'a en az 4 GB, mümkünse 6 GB RAM ayırın.

| Bilgisayar | Kullanılacak yol |
| --- | --- |
| Windows / Linux x86-64 | A: uygulama ve SQL Server birlikte |
| Intel Mac | A: Docker'ın Linux ortamında uygulama ve SQL Server birlikte |
| Apple Silicon Mac (M1/M2/M3/M4/M5…) | B önerilir: uygulama ARM64 Docker konteynerinde, SQL Server başka bir x86-64 bilgisayarda |

**Apple Silicon ayrıntısı:** Microsoft SQL Server imajı yalnızca x86-64 içindir. A seçeneği veritabanında `platform: linux/amd64` belirtir; Apple Silicon'da bu emülasyon gerektirir ve Microsoft bu ortamı test edilmiş/desteklenen bir yapılandırma olarak kabul etmez. Dolayısıyla her M serisi Mac'te yerel SQL Server'ın açılacağını garanti edemeyiz. [Microsoft'un platform notu](https://learn.microsoft.com/en-us/sql/linux/quickstart-install-connect-docker). B seçeneği Mac'te SQL Server çalıştırmaz ve bu kısıtı aşar.

### A. Uygulama ve veritabanını birlikte başlatma

```bash
git clone https://github.com/Cyhnern/futbol-scouting.git
cd futbol-scouting
```

`.env.example` dosyasını `.env` adıyla kopyalayın:

```bash
# Mac / Linux
cp .env.example .env
```

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

`.env` dosyasında **MSSQL_SA_PASSWORD** ve **FLASK_SECRET_KEY** örneklerini kendi değerlerinizle değiştirin. SQL şifresi en az 8 karakter olmalı ve büyük harf, küçük harf, rakam, sembol gruplarından en az üçünü içermeli; uzun ve güçlü bir değer kullanın. Oturum anahtarı için uzun rastgele bir değer girin. `$` içeren değerleri Compose değişkeni sayılmaması için `.env` içinde tek tırnağa alın. Bu dosyayı paylaşmayın/commit etmeyin.

Docker Desktop açıkken:

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f web
```

İlk indirme/kurulum birkaç dakika sürebilir. SQL Server hazır olmadan uygulama başlamaz. İlk açılışta veritabanı, tablolar, 13 örnek oyuncu, görünümler, prosedür ve tetikleyici otomatik hazırlanır. Sonraki açılışlar mevcut kayıtları korur. Web loglarında Gunicorn başladıktan sonra [http://localhost:5000](http://localhost:5000) adresini açın. Log izlemeyi Ctrl+C ile bırakabilirsiniz; `-d` ile başlatılan konteynerler çalışmaya devam eder.

İsteğe bağlı **tam 200 oyunculuk demo**:

```bash
docker compose exec web python generate_real_players.py --evet
```

Bu komut mevcut oyuncu, rapor, maç ve transfer verilerini silerek demo oluşturur; çalışma verisi girildikten sonra çalıştırmayın. Veriler rastgele üretilir; üç kişinin aynı kayıtları görmesi için ortak bir veritabanı gerekir.

Güncelleme ve durdurma:

```bash
git pull --ff-only origin main
docker compose up --build -d

# Durdur: SQL kayıtları named volume içinde korunur.
docker compose down
```

`docker compose down -v` veritabanı volume'unu siler; verilerinizi korumak için `-v` kullanmayın. Konteynerleri yeniden oluşturmak veriyi eşitlemez veya yerel Windows SQL Server kayıtlarını otomatik taşımaz. Bu Docker kurulumu ayrı bir veritabanıdır. Mevcut 200 oyuncunuz Windows SQL Server'daysa Docker'da onları görmek için SQL yedeğini ayrıca taşımanız gerekir.

Port 5000 doluysa `.env` içinde `APP_PORT=5050` yazıp yeniden başlatın; adres `http://localhost:5050` olur. Veritabanının portu varsayılan olarak bilgisayarınıza/ağa açılmaz. Web de varsayılan olarak yalnızca kendi bilgisayarınızdaki tarayıcıdan erişilir.

### B. Apple Silicon için: Docker uygulaması + mevcut SQL Server

Bu seçenek uygulama imajını bilgisayarın kendi mimarisinde derler; SQL Server başka bir x86-64 sunucuda çalışır. Örneğin ekipteki Windows bilgisayarının erişilebilir SQL Server'ını kullanabilirsiniz. Böylece üç ekip üyesi de aynı verilerle çalışabilir.

1. Projeyi klonlayıp `.env.example` → `.env` kopyalayın.
2. `.env` içine aşağıdaki ayarları ekleyin; IP, kullanıcı ve şifre örneklerini kendi SQL Server'ınızla değiştirin:

```dotenv
FLASK_SECRET_KEY=uzun-rastgele-bir-oturum-anahtari
APP_PORT=5000
DB_SERVER=192.168.1.10,1433
DB_NAME=futbol_scouting_db
DB_USER=scout_app
DB_PASSWORD='SQL-kullanicisinin-sifresi'
DB_TRUST_SERVER_CERTIFICATE=no
AUTO_INIT_DB=false
```

3. A seçeneği aynı bilgisayarda çalışıyorsa önce `docker compose down` ile kapatın; iki seçenek aynı web portunu kullanır. Ardından yalnızca uygulamayı çalıştırın:

```bash
docker compose -f compose.external.yaml up --build -d
docker compose -f compose.external.yaml logs -f web
```

Adres yine [http://localhost:5000](http://localhost:5000). Durdurmak için:

```bash
docker compose -f compose.external.yaml down
```

Uzak SQL Server'da yöneticinizin **TCP/IP bağlantısını**, sabit portu ve ekip bilgisayarlarına erişimi ayarlaması gerekir. SQL Server SQL Authentication (Mixed Mode) kabul etmeli; Windows Authentication konteynerde kullanılmaz. `DB_USER`, veritabanı tablolarına erişebilen ve rapor prosedürünü çalıştırabilen bir SQL login olmalı. `localhost\SQLEXPRESS` yerine erişilebilir **IP/hostname,port** kullanın; Mac'teki `localhost` Windows bilgisayarını göstermez. SQL Server aynı Docker host bilgisayarındaysa `host.docker.internal,1433` kullanılabilir.

`AUTO_INIT_DB=false` mevcut ortak veritabanının açılışta değiştirilmesini önler. İlk veritabanı kurulumunu yöneticiniz yapsın. Tamamen boş ve bu projeye ayrılmış bir SQL Server'da ilk kurulumu konteynerin yapması istenirse, veritabanı oluşturma yetkili login ile `AUTO_INIT_DB=true` kullanılabilir; sonra tekrar `false` yapın. Güncel şema/view/tetikleyiciler ortak sunucuda da bulunmalı; eski bir veritabanında kod güncellendikten sonra yetkili hesapla bir kez `update_labels.py` çalıştırın, yoksa uygulama açılmaz.

Geçerli sunucu sertifikasıyla `DB_TRUST_SERVER_CERTIFICATE=no` bırakın. Yalnızca kendi yerel geliştirme sunucunuz kendinden imzalı sertifika kullanıyorsa `yes` seçilebilir. Bu durumda sertifika kimliği doğrulanmaz. A seçeneğinde Docker içindeki yerel SQL Server için bu ayar `yes` olarak tanımlıdır.

### Docker sorun giderme ve kontroller

- `Cannot connect to Docker daemon`: Docker Desktop'ı açıp hazır olmasını bekleyin.
- `db unhealthy`: `docker compose logs db` ile kontrol edin; şifre politikasını, RAM'i ve işlemci mimarisini inceleyin.
- `no matching manifest` / `exec format error` / SQL Server çökmesi (Apple Silicon): SQL Server ARM imajı yoktur; B seçeneğine geçin.
- `Login failed`: `.env` şifresi ile volume'daki SQL login şifresi eşleşmeli. Mevcut volume varken `.env` şifresini değiştirmek SQL Server'daki şifreyi değiştirmez.
- Uzak sunucuda bağlantı zaman aşımı: TCP/IP, IP/port, ağ erişimi ve login yetkilerini kontrol edin.
- Docker içindeki değişikliklerin görünmesi için `docker compose up --build -d` çalıştırın.

```bash
docker compose exec web python -m unittest discover -s tests -v
docker compose exec -e PYTHONPATH=/app web python tests/check_database_labels.py
docker compose exec -e PYTHONPATH=/app web python tests/check_transfer_management.py
docker compose exec -e PYTHONPATH=/app web python tests/check_report_procedure.py
```

Doğrulama notu (önceki sürüm için): AMD64 tam kurulumunda SQL Server 2025 Express, ilk açılış, sayfalar, transfer işlemleri ve konteynerler yeniden oluşturulduğunda kayıtların korunması kontrol edildi. ARM64 uygulama imajı da derlenip x86-64 SQL Server’a bağlandı; fiziksel Mac cihazında test yapılmadı. Apple Silicon üzerinde yerel SQL Server emülasyonunun desteğiyle ilgili yukarıdaki kısıt devam eder.

Son üç kontrol test yazmalarını geri alır. B seçeneğinde komutlarda `docker compose` sonrasına `-f compose.external.yaml` ekleyin. `.env` yalnızca Compose tarafından okunur; Docker kullanmadan Python çalıştırıyorsanız ortam değişkenlerini terminalde ayarlamanız gerekir.

---

## Docker kullanmadan Windows kurulumu

Aşağıdaki bölümler Docker kullanmadan yerel Windows SQL Server Express ile çalışmak isteyenler içindir.

## 1. Gerekli programları kurun

| Program | Ne için? | Resmî indirme adresi |
| --- | --- | --- |
| Git for Windows | Projeyi indirmek, değişiklikleri paylaşmak | [Git kurulumu](https://git-scm.com/install/windows) |
| Python 3.12, 64 bit | Flask uygulaması ve Python paketleri | [Python 3.12.10 Windows kurucusu](https://www.python.org/downloads/release/python-31210/) |
| SQL Server Express | Veritabanı sunucusu | [Microsoft SQL Server indirmeleri](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) — Express bölümünü seçin |
| Microsoft ODBC Driver 17 for SQL Server, x64 | Python ile SQL Server bağlantısı | [Microsoft ODBC indirmeleri](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server) — Driver **17** bölümünü seçin |
| SQL Server Management Studio (SSMS) | Tabloları görmek, sorgu çalıştırmak | [SSMS kurulumu](https://learn.microsoft.com/en-us/ssms/install/install) — uygulamayı çalıştırmak için zorunlu değil |

Python kurulumunda **Add python.exe to PATH** ve Python Launcher seçeneklerini etkinleştirin. Mevcut `requirements.txt` ile ortak ortam için Python 3.12 kullanıyoruz.

SQL Server Express kurulumunda **Database Engine Services** bileşenini kurun; adlandırılmış örnek (named instance) adını **SQLEXPRESS** olarak seçin/kontrol edin. **Windows Authentication** kullanın ve kendi Windows hesabınızı SQL Server yöneticisi olarak ekleyin. Kurulum sonunda sunucu adresi `localhost\SQLEXPRESS` olmalı. Yalnızca SSMS kurmak veritabanı sunucusunu kurmaz.

Projede Driver 17 adı kullanılıyor. Bilgisayarda yalnızca Driver 18 bulunması bu ayarı karşılamaz; bu rehber için Driver 17'yi de kurun.

Kurulumlar tamamlandıktan sonra PowerShell'i yeniden açın:

```powershell
git --version
py -3.12 --version
```

## 2. Projeyi GitHub'dan indirin

Kodu tutmak istediğiniz klasörde PowerShell açın:

```powershell
git clone https://github.com/Cyhnern/futbol-scouting.git
cd futbol-scouting
```

Depo özel ise GitHub hesabınızla giriş yapın. Push yapacak diğer iki ekip üyesi depo sahibi tarafından **Settings → Collaborators** üzerinden eklenmeli ve daveti kabul etmeli.

**Bundan sonraki bütün komutları `app.py` ve `requirements.txt` bulunan bu depo klasöründe çalıştırın.** GitHub'daki yapıda ayrıca `WEB_APP` klasörüne geçilmez.

## 3. Python ortamını ve paketleri hazırlayın

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Bu rehber sanal ortamdaki Python'u doğrudan çağırır; `Activate.ps1` çalıştırmanıza veya PowerShell yürütme politikasını değiştirmenize gerek yok.

ODBC kurulumunu doğrulayın:

```powershell
.\.venv\Scripts\python.exe -c "import pyodbc; print(pyodbc.drivers())"
```

Çıktıda `ODBC Driver 17 for SQL Server` bulunmalı. `pyodbc` Python paketi ile Microsoft ODBC sürücüsü ayrı kurulumlardır; ikisi de gerekir.

## 4. SQL Server bağlantısını kontrol edin

Varsayılan bağlantı ayarları `database.py` dosyasındaki `DB_CONFIG` içinde tanımlanır. `DB_SERVER`, `DB_NAME`, `DB_DRIVER`, `DB_USER`, `DB_PASSWORD` gibi ortam değişkenleriyle değiştirilebilir. Yerel Windows varsayılanı:

```python
DB_CONFIG = {
    'driver': 'ODBC Driver 17 for SQL Server',
    'server': r'localhost\SQLEXPRESS',
    'database': 'futbol_scouting_db',
    'trusted_connection': 'yes'
}
```

Windows kimlik doğrulaması kullanıldığı için ayrıca veritabanı kullanıcı adı/şifresi girilmez. Python'u çalıştırdığınız Windows hesabının SQL Server'a giriş ve ilk kurulum için veritabanı oluşturma yetkisi olmalı.

SSMS kullanıyorsanız **Server type: Database Engine**, **Server name: `localhost\SQLEXPRESS`**, **Authentication: Windows Authentication** ile bağlanın. Yerel geliştirme sunucusunda SSMS sertifika hatası verirse bağlantı ayarlarında **Trust server certificate** seçeneğini kullanabilirsiniz.

Sunucunuzu farklı bir adla kurduysanız PowerShell'de `$env:DB_SERVER = 'sunucu_adiniz'` ayarlayın veya `database.py` varsayılanını değiştirin. Uygulama, kurulum/güncelleme ve her iki demo oyuncu üretme betiği aynı bağlantı ayarını kullanır.

## 5. Veritabanını ilk kez oluşturun

**Yalnızca yeni bir bilgisayardaki ilk kurulumda:**

```powershell
.\.venv\Scripts\python.exe setup_db.py
```

Betik `DATABASE` klasörünü kendi konumuna göre bulur; başka bir kişinin bilgisayar yolunu yazmanız gerekmez. Aşağıdaki dosyaları sırayla çalıştırır:

1. `01_create_database.sql`: tablolar, ilişkiler ve kısıtlar.
2. `02_insert_seed_data.sql`: başlangıç verileri.
3. `03_create_indexes.sql`: indeksler.
4. `04_create_views.sql`: rapor görünümleri ve güncel transfer etiketleri.
5. `05_stored_procedures.sql`: scout raporu ekleme prosedürü.
6. `06_triggers.sql`: sözleşme tarihine göre transfer hedefi ve rapor ortalamasından `Genel_Not` tetikleyicileri.

`07_upgrade_existing.sql` ilk kurulumda çalışmaz; eski sürümle kurulmuş veritabanını `update_labels.py` ile güncel şemaya taşır.

Tabloların ilişkileri ve normalizasyon açıklaması: [docs/ER_DIYAGRAMI.md](docs/ER_DIYAGRAMI.md).

Başlangıç verisinde **13 oyuncu, 10 takım ve 6 scout** bulunur. `futbol_scouting_db` zaten varsa betik veri değiştirmeden durur. Bu mesaj kurulu bir bilgisayarda normaldir; sonraki adıma geçin.

SQL dosyalarını SSMS'de gelişigüzel tekrar çalıştırmayın: `01` tabloları yeniden oluşturur, `02` yalnız boş veritabanına yüklenir, kayıt varsa hata verip durur. Günlük kullanımda bunlara ihtiyaç yoktur.

### İsteğe bağlı: demo için tam 200 oyuncu üretme

Önce yukarıdaki ilk kurulumu tamamlayın. Ardından, **yalnızca örnek veriyle çalıştığınız ve mevcut oyuncu/rapor verilerini değiştirmeyi istediğiniz durumda**:

```powershell
.\.venv\Scripts\python.exe generate_real_players.py --evet
```

**Bu betik mevcut oyuncuları, scout raporlarını, maçları, maç istatistiklerini ve transfer hedeflerini silerek 200 demo oyuncusu ve raporlarını üretir.** Girilmiş çalışma verilerini korumak istiyorsanız çalıştırmayın. `generate_200_players.py` farklıdır: mevcut oyunculara 200 oyuncu daha ekler; toplamı 200 yapmak için kullanılmaz.

Demo isimleri, takımlar, puanlar ve istatistikler test içindir; doğrulanmış gerçek futbolcu verisi değildir. Rastgele üretim nedeniyle her ekip üyesinin verileri farklı olabilir. Aynı kayıtları kullanmanız gerekiyorsa ekip içinde aynı SQL Server yedeğini paylaşarak SSMS ile kendi yerel sunucunuza geri yükleyin. Yedekleri Git'e eklemeyin.

Ekrandaki **Sıra** sütunu 1'den başlar. Veritabanının otomatik kimlikleri silme/yeniden ekleme sonrası 300–500 gibi sayılarda olabilir; bunlar oyuncu sayısı değildir ve detay bağlantıları için kullanılır.

## 6. Uygulamayı çalıştırın

```powershell
.\.venv\Scripts\python.exe app.py
```

PowerShell penceresini açık tutun ve tarayıcıdan **[http://localhost:5000](http://localhost:5000)** adresini açın. Durdurmak için terminalde **Ctrl+C** kullanın. Bu komut yerel geliştirme içindir.

Kontrol için oyuncu listesini, oyuncu detayını, scout listesini ve transfer hedeflerini açın. Rapor ekleme ekranından bir rapor kaydedildiğinde oyuncunun genel notu rapor ortalamasına göre görünür.

### Transfer hedeflerine oyuncu ekleme ve çıkarma

1. Menüden **Transfer Hedefleri** sayfasını açın.
2. **Transfer Hedefi Ekle** formundan bir oyuncu seçin. Listede yalnızca henüz hedef olmayan oyuncular görünür.
3. İsterseniz önerilen bedeli (€) ve en fazla 100 karakterlik bir etiketi girin. Bedel boş bırakılabilir; `0` geçerlidir, negatif değer kabul edilmez ve en fazla iki ondalık basamak kullanılabilir.
4. **Hedeflere Ekle** düğmesine basın. Oyuncu `İzleniyor` durumuyla kaydedilir; aynı oyuncu tekrar eklenmez.
5. Çıkarmak için oyuncunun satırındaki **Hedeflerden Çıkar** düğmesine basıp onaylayın. Yalnızca ilgili transfer hedefi silinir; oyuncunun kendisi, scout raporları ve maç istatistikleri korunur. Çıkarılan oyuncuyu formdan tekrar ekleyebilirsiniz.

Ana sayfadaki aktif hedef sayısı, `İzleniyor` durumundaki hedefleri gösterir; ekleme/çıkarma sonrasında ana sayfayı açtığınızda güncellenir. İşlemler kendi bilgisayarınızdaki veritabanına kaydedilir.

Sözleşmesi altı takvim ayı içinde bitecek yeni oyuncular otomatik hedef olabilir. Bir hedefi elle çıkardıktan sonra scout raporu/not güncellemesi onu geri eklemez. Oyuncunun sözleşme bitiş tarihi gerçekten değiştirilir ve yeni tarih altı aylık aralıktaysa otomatik hedef yeniden oluşabilir.

Bu özelliğe geçerken uygulamayı durdurun, kodu güncelleyin, ardından tetikleyiciyi güncelleyip yeniden başlatın:

```powershell
git pull --ff-only origin main
.\.venv\Scripts\python.exe update_labels.py
.\.venv\Scripts\python.exe app.py
```

`update_labels.py` kayıtları silmeden `Piyarsa_Degeri` sütununu `Piyasa_Degeri` olarak yeniden adlandırır, eksik kısıtları ekler ve notları rapor ortalamasına eşitler. Raporu olmayan oyuncuların elle girilmiş notu boşalır. Yine de önce yedek alın. `setup_db.py` ile yeniden kurulum yapmayın. Formun süresi doldu mesajı alırsanız Transfer Hedefleri sayfasını yenileyin.

### Serbest SQL ekranı

`/ozel-sorgu` varsayılan olarak kapalıdır. Sunumda göstermek için Docker'da `.env` içine `ENABLE_SQL_LAB=true` yazıp yeniden başlatın; Docker'sız kullanımda PowerShell'de `$env:ENABLE_SQL_LAB = 'true'` ayarlayın. Ekrandan yapılan değişiklikler geri alınır, ancak bu tek başına güvenlik sınırı değildir. Sunumdan sonra yeniden kapatın.

## 7. Sonraki günlerde çalıştırma

Kurulumları ve veri üretimini her gün tekrar yapmayın. Yerel değişiklikleriniz varsa önce kendi dalınıza commit edin veya koruyun; ardından ana dalı güncelleyin:

```powershell
git switch main
git pull --ff-only origin main
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe update_labels.py
.\.venv\Scripts\python.exe app.py
```

`update_labels.py` mevcut tabloları veya kayıtları silmeden şemayı, görünümleri, prosedürü ve tetikleyicileri günceller. İlk kurulumun yerine geçmez. Başka bir değişiklik yeni tablo/kolon gerektirirse ilgili değişikliğin veritabanı adımlarını da uygulayın; `git pull` veritabanını kendi başına güncellemez.

## 8. Üç kişilik ekipte GitHub çalışma düzeni

Her kişi ayrı bir dalda çalışsın. Örnek:

```powershell
git switch main
git pull --ff-only origin main
git switch -c ozellik/oyuncu-filtreleri
```

Değişikliklerden sonra:

```powershell
git status
git add app.py templates/oyuncular.html
git commit -m "Oyuncu filtrelerini geliştir"
git push -u origin ozellik/oyuncu-filtreleri
```

`git add` örneğindeki dosyaları kendi değiştirdiğiniz dosyalarla değiştirin. GitHub'da **Compare & pull request** ile `main` dalına birleştirme isteği açın; ekipten biri inceleyip birleştirsin. Aynı anda aynı dosyada çalışacaksanız önceden haberleşin.

Sanal ortam (`.venv`), yerel şifreler, `__pycache__`, `.bak`, `.mdf` ve `.ldf` dosyalarını commit etmeyin. SQL şeması değişirse gerekli SQL dosyasını ve README adımlarını birlikte paylaşın. Birinizin uygulamadan eklediği rapor diğer kişinin bilgisayarında kendiliğinden görünmez.

Önerilen iş paylaşımı: bir kişi SQL ve ilişkiler, bir kişi Flask/sorgular, bir kişi arayüz ve dokümantasyon. Herkes kendi bilgisayarında uygulamayı çalıştırabilmeli.

## 9. Sık karşılaşılan sorunlar

| Hata / belirti | Kontrol / çözüm |
| --- | --- |
| `py` veya `git` bulunamadı | İlgili programın kurulumunu ve PATH ayarını kontrol edin; PowerShell'i yeniden açın. |
| `No suitable Python runtime found` | Python 3.12'yi Launcher ile kurun; `py -3.12 --version` ile kontrol edin. |
| `ModuleNotFoundError: flask` / `pyodbc` | Paket kurulumunu 3. adımda gösterilen `.venv` Python'u ile yapın ve uygulamayı aynı Python ile çalıştırın. |
| `IM002`, sürücü bulunamadı | Microsoft ODBC Driver **17 x64** kurulu mu ve `pyodbc.drivers()` içinde var mı kontrol edin. |
| `08001`, sunucu bulunamadı / zaman aşımı | Windows Hizmetler'de **SQL Server (SQLEXPRESS)** çalışıyor mu ve `server` doğru mu kontrol edin. |
| `Login failed` / yetki hatası | Aynı Windows hesabıyla SSMS'e bağlanın; bu hesaba giriş ve gerekli veritabanı yetkilerini verin. |
| `Cannot open database futbol_scouting_db` | Doğru sunucuya bağlı olduğunuzu ve 5. adımın tamamlandığını kontrol edin. |
| `Invalid object name` veya prosedür bulunamadı | İlk kurulum tamamlanmamış olabilir. SSMS'de tabloları ve `sp_yeni_scout_raporu_ekle` prosedürünü kontrol edin; mevcut veri varsa sıfırlamadan önce yedek alın. |
| İlk kurulum yarıda kaldı | `setup_db.py` komutunu yeniden çalıştırın. Veritabanı boşsa kurulum tamamlanır; tablo varsa hiçbir veriye dokunulmaz. |
| Port 5000 kullanımda | Önceki Flask terminalini Ctrl+C ile kapatın; uygulamayı tek terminalden çalıştırın. |
| Tasarım/ikonlar yüklenmiyor | Bootstrap ve ikonlar CDN'den gelir; internet bağlantısını kontrol edin. |
| Bazı oyuncularda “Rapor yok” | Scout raporu olmayan oyuncular için normaldir; rapor ekleyebilirsiniz. |
| Filtre sonucunda az/hiç oyuncu yok | Veriler ve tarihler filtreleri karşılamıyor olabilir; daha geniş filtre deneyin. |

## Arayüz ve tema

Arayüz sarı ve lacivert bir tasarım kullanır. Sol menüde aktif sayfa vurgulanır; dar ekranlarda menü düğmesiyle açılır. Oyuncu tabloları küçük ekranlarda kendi içinde yatay kaydırılır. Oyuncu Havuzu sayfasında mevki, yaş ve piyasa değeri filtreleri bulunur.

Tema `static/css/app.css`, mobil menü `static/js/app.js`, ortak sayfa düzeni `templates/base.html` dosyasındadır. Yeni bir Node.js kurulumu veya derleme adımı gerekmez. Tasarım güncellemesinden sonra tarayıcıda **Ctrl+F5** ile yenileyin. Bootstrap ve ikonlar için internet bağlantısı gerekir.

## 10. Kontroller ve dosya yapısı

Veritabanı gerektirmeyen kontroller:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Veritabanı hazırken entegrasyon kontrolü:

```powershell
$env:PYTHONPATH = '.'
.\.venv\Scripts\python.exe tests/check_database_labels.py
.\.venv\Scripts\python.exe tests/check_transfer_management.py
```

Entegrasyon kontrolleri sözleşme etiketlerini, sayfaları ve transfer hedefi ekleme/çıkarma akışını doğrular; kendi test değişikliklerini `rollback` ile geri alır.

```text
futbol-scouting/
├── app.py                     # Flask uygulaması
├── database.py                # Ortak bağlantı ve ortam değişkenleri
├── Dockerfile                 # Python + ODBC uygulama imajı
├── compose.yaml               # Uygulama + SQL Server
├── compose.external.yaml      # Harici SQL Server kullanan uygulama
├── requirements.txt           # Python bağımlılıkları
├── setup_db.py                # İlk kurulum; mevcut veritabanını korur
├── update_labels.py           # Mevcut veritabanında görünüm/tetikleyici güncellemesi
├── generate_real_players.py   # Mevcut demo verisini değiştirip 200 oyuncu üretir
├── generate_200_players.py    # Mevcutlara 200 oyuncu daha ekler
├── DATABASE/                  # SQL Server şema, veri, yordam, trigger ve yükseltme
├── QUERIES/                   # Kritik sorgu, API filtre örneği ve transaction demosu
├── static/                    # Ortak CSS teması ve mobil menü JavaScript dosyası
├── templates/                 # HTML sayfaları
└── tests/                     # Mantık ve bağlantı kontrolleri
```

## 11. Ders projesi: T-SQL, Web API ve rapor

Veritabanı dili SQL Server **T-SQL**'dir. Web API Python/Flask, onu kullanan frontend HTML/JavaScript ile yazılmıştır. Oyuncu filtreleri artık `/api/oyuncular`, rapor formu `/api/raporlar` üzerinden çalışır. JavaScript kapalıysa HTML formları kullanılabilir. Endpoint'ler, JSON örnekleri ve CSRF adımları: [API rehberi](docs/API.md).

Yordam rapor ekleme ve tetikleyicinin genel not güncellemesini aynı transaction içinde yürütür. `BEGIN TRANSACTION`, `COMMIT`, `TRY/CATCH`, `ROLLBACK` içeren SSMS gösterimi: [transaction_demo.sql](QUERIES/transaction_demo.sql). Gösterimi yalnızca ayrı demo/test veritabanında çalıştırın. Gerçek çalışma verilerini hedeflemeyin. Açıklama: [transaction rehberi](docs/TRANSACTION.md).

Mevcut kurulumda yeni yordamı almak için:

```powershell
.\.venv\Scripts\python.exe update_labels.py
```

Docker'da `docker compose up --build -d` açılışta bu güncellemeyi uygular. Sıfırdan **SSMS ile elle** kurulumda önce `DATABASE/00_create_database.sql`, sonra `01`-`06` dosyalarını sırayla çalıştırın. **01 dosyası mevcut tabloları siler; dolu veritabanında kullanmayın.** Mevcut veri için `update_labels.py` kullanın. `07_upgrade_existing.sql` sıfırdan kurulumun devamı değildir; mevcut şema yükseltmesidir.

Ek kontroller (hazır test veritabanında):

```bash
python -m tests.check_api
python -m tests.check_report_procedure
python -m tests.check_transaction_demo
python -m tests.check_target_api
python -m tests.check_contract_trigger
```

PDF raporu [output/pdf/Proje18_260260132_190260068_220260046.pdf](output/pdf/Proje18_260260132_190260068_220260046.pdf) dosyasındadır; düzenlenebilir teknik metin [docs/RAPOR.md](docs/RAPOR.md) içindedir. Gerçek SSMS veritabanı diyagramı raporun 6.3 bölümündedir. Üç öğrencinin bilgileri ve duyurudaki ders sorumlusu eklenmiştir. Teslim tarihi 27/12/2026, grup numarası 18, öğretim bilgisi I. Öğretim - Çift Numaralı Öğrenciler olarak yazılmıştır. SQL kodları PDF'ye metin olarak eklenir. Bölüm 12.2 hocanın istediği Talimat Veren, Gerçekleştiren, Kontrol Eden ve Durum sütunlarını içerir; her üyeye altı iş başlığı düşer.

PDF'yi yeniden üretmek için uygulama sanal ortamından ayrı, isteğe bağlı rapor bağımlılıklarını kurun:

```bash
python -m pip install -r requirements-report.txt
python docs/build_report.py
```

Üretici Windows'ta Times New Roman/Courier New, Linux/Mac'te DejaVu Serif/Mono fontlarını arar. `REPORT_FONT_DIR` ile `.ttf` dosyalarının klasörü belirtilebilir. Test kanıtları `docs/evidence` içindedir; yeniden üretmek testleri otomatik çalıştırmaz. Kendi denemenizin sonuç ve görsellerini yenilerseniz rapor metnindeki kanıt ortamını da kontrol edin.

Transfer hedeflerinde **Düzenle** ile bedel, durum ve etiket değiştirilebilir. JavaScript açıkken ekleme `POST /api/transfer-hedefleri`, düzenleme `PATCH /api/transfer-hedefleri/<id>`, çıkarma `DELETE /api/transfer-hedefleri/<id>` üzerinden yapılır. Oyuncu kaydı silinmez. API ve HTML yazmaları CSRF korumalıdır; ayrıntılar [API rehberindedir](docs/API.md).

Rapor, hocanın 1-13 bölümlü şablonuna göre gereksinim tablolarını, SQL eşleştirmesini, testleri ve sonuç değerlendirmesini içerir. Ekip: Azra Bozkale (260260132), Derviş İlbey (190260068), Ceyhun Eren (220260046). Kullanıcının ekip çalışması açıklamasına göre dağılım: Azra 1-6 tasarım/şema, Derviş 7-12 SQL/iş kuralları, Ceyhun 13-18 test/API/frontend/rapor/teslim başlıkları. Her üye gerçekleştiren, yönlendiren ve kontrol eden sütunlarının her birinde altı kez yer alır. Şablondaki diyagram başlığı 6.3 olarak korunmuştur; eski 6.2 referansları bu bölümü ifade eder.
