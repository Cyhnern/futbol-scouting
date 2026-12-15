# Futbol Kulübü Scouting ve Transfer Yönetim Sistemi

Üç kişilik ekibimiz için kurulum ve çalışma rehberi. Uygulama **Python + Flask**, veritabanı **Microsoft SQL Server** kullanır. Komutlar Windows PowerShell içindir.

Her ekip üyesi aşağıdaki kurulumu kendi bilgisayarında bir kez yapar. GitHub kodları paylaşır; bilgisayarınızdaki veritabanı kayıtlarını otomatik paylaşmaz.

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

Varsayılan ayarlar `app.py` dosyasındaki `DB_CONFIG` içinde:

```python
DB_CONFIG = {
    'driver': '{ODBC Driver 17 for SQL Server}',
    'server': r'localhost\SQLEXPRESS',
    'database': 'futbol_scouting_db',
    'trusted_connection': 'yes'
}
```

Windows kimlik doğrulaması kullanıldığı için ayrıca veritabanı kullanıcı adı/şifresi girilmez. Python'u çalıştırdığınız Windows hesabının SQL Server'a giriş ve ilk kurulum için veritabanı oluşturma yetkisi olmalı.

SSMS kullanıyorsanız **Server type: Database Engine**, **Server name: `localhost\SQLEXPRESS`**, **Authentication: Windows Authentication** ile bağlanın. Yerel geliştirme sunucusunda SSMS sertifika hatası verirse bağlantı ayarlarında **Trust server certificate** seçeneğini kullanabilirsiniz.

Sunucunuzu farklı bir adla kurduysanız `app.py` içindeki `server` değerini değiştirin. `setup_db.py` ve `update_labels.py` uygulamanın bağlantı ayarını kullanır. İsteğe bağlı oyuncu üretme betikleri kendi bağlantı metinlerini içerir; onları kullanacaksanız sunucu adresini bu dosyalarda da eşleştirin.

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
6. `06_triggers.sql`: sözleşme tarihine göre transfer hedefi tetikleyicisi.

Başlangıç verisinde **13 oyuncu, 10 takım ve 6 scout** bulunur. `futbol_scouting_db` zaten varsa betik veri değiştirmeden durur. Bu mesaj kurulu bir bilgisayarda normaldir; sonraki adıma geçin.

SQL dosyalarını SSMS'de gelişigüzel tekrar çalıştırmayın: `01` tabloları yeniden oluşturur, `02` mevcut kayıtları silerek başlangıç verisini yükler. Günlük kullanımda bunlara ihtiyaç yoktur.

### İsteğe bağlı: demo için tam 200 oyuncu üretme

Önce yukarıdaki ilk kurulumu tamamlayın. Ardından, **yalnızca örnek veriyle çalıştığınız ve mevcut oyuncu/rapor verilerini değiştirmeyi istediğiniz durumda**:

```powershell
.\.venv\Scripts\python.exe generate_real_players.py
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

Yeni tablo/kolon gerekmez; `setup_db.py` ile yeniden kurulum yapmayın. Formun süresi doldu mesajı alırsanız Transfer Hedefleri sayfasını yenileyin.

## 7. Sonraki günlerde çalıştırma

Kurulumları ve veri üretimini her gün tekrar yapmayın. Yerel değişiklikleriniz varsa önce kendi dalınıza commit edin veya koruyun; ardından ana dalı güncelleyin:

```powershell
git switch main
git pull --ff-only origin main
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe update_labels.py
.\.venv\Scripts\python.exe app.py
```

`update_labels.py` mevcut tabloları veya kayıtları silmeden görünümleri ve sözleşme tetikleyicisini günceller. İlk kurulumun yerine geçmez. Başka bir değişiklik yeni tablo/kolon gerektirirse ilgili değişikliğin veritabanı adımlarını da uygulayın; `git pull` veritabanını kendi başına güncellemez.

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
| İlk kurulum yarıda kaldı, ikinci denemede “zaten mevcut” diyor | Betik güvenlik için mevcut veritabanına dokunmaz. Yalnızca başarısız ilk denemeden kalan ve çalışma verisi içermeyen veritabanını SSMS'de kontrol ederek kaldırın; nedeni düzelttikten sonra kurulumu tekrar yapın. |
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
├── app.py                     # Flask uygulaması ve bağlantı ayarları
├── requirements.txt           # Python bağımlılıkları
├── setup_db.py                # İlk kurulum; mevcut veritabanını korur
├── update_labels.py           # Mevcut veritabanında görünüm/tetikleyici güncellemesi
├── generate_real_players.py   # Mevcut demo verisini değiştirip 200 oyuncu üretir
├── generate_200_players.py    # Mevcutlara 200 oyuncu daha ekler
├── DATABASE/                  # İlk kurulum için altı SQL dosyası
├── QUERIES/                   # Kritik sol bek sorgusu
├── static/                    # Ortak CSS teması ve mobil menü JavaScript dosyası
├── templates/                 # HTML sayfaları
└── tests/                     # Mantık ve bağlantı kontrolleri
```
