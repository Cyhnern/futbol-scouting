# Futbol Kulübü Scouting ve Transfer Yönetim Sistemi - Dönem Projesi Raporu

Grup: [GRUP NO]; Azra Bozkale - 260260132; Derviş İlbey - 190260068; Ceyhun Eren - 220260046; ders sorumlusu: Dr. Öğr. Üyesi Ertan Bütün; teslim: [GG/AA/YYYY].


## 1. GİRİŞ VE PROJE TANIMI


### 1.1 Projenin Amacı ve Kapsamı

Bu proje, futbol kulüplerinin oyuncu gözlemlerini, scout raporlarını ve transfer hedeflerini ilişkisel bir veritabanında yönetmek amacıyla geliştirilmiştir. Oyuncular mevki, yaş ve piyasa değerine göre aranır; scout değerlendirmeleri puan ve yorumlarıyla saklanır. Yönetici transfer hedefi ekleyebilir ve çıkarabilir.

Veritabanı Microsoft SQL Server, sorgu dili T-SQL, uygulama sunucusu Python/Flask, arayüz HTML/CSS/JavaScript kullanır. Docker kurulumu uygulama ile ayrı bir SQL Server Express test ortamı sağlar. İş verileri JSON dosyalarında veya tarayıcı depolamasında tutulmaz.

Bu belge, 2026_VeriTabani_Donem_Projesi_Rapor_Formati_Guncel.docx şablonunun 1-13 bölümleri esas alınarak hazırlanmıştır. Kapaktaki grup numarası ve teslim tarihi teslim öncesinde doldurulmalıdır. SQL ve tarayıcı test kanıtları ayrı Docker demo veritabanına aittir; yerel 200 oyunculuk veri kümesini temsil etmez. Bölüm 6.3’teki kullanıcı tarafından sağlanan SSMS diyagramı ise yerel SQL Server veritabanına aittir.


### 1.2 Hedef Kullanıcılar

Scoutlar oyuncu gözlemleri ve raporlarıyla; transfer sorumluları aday listesi, bedel ve durum takibiyle; teknik ekip oyuncu profili ve performans karşılaştırmasıyla ilgilenir. Bu roller kullanım senaryosudur; mevcut yerel ders demosunda ayrı kullanıcı hesabı ve rol tabanlı erişim sistemi uygulanmamıştır. Proje canlı transfer sözleşmesi, ödeme veya gerçek zamanlı veri sağlayıcısı içermez.


## 2. PROJE GEREKSİNİMLERİ


### 2.1 Fonksiyonel Gereksinimler

| ID | Gereksinim Adı | Açıklama |
| --- | --- | --- |
| FR-01 | Oyuncu arama | Mevki, yaş ve bedel filtreleriyle oyuncu listeleme. |
| FR-02 | Oyuncu detayı | Profil, scout raporları ve maç istatistiklerini gösterme. |
| FR-03 | Scout listesi | Scout, takım, uzmanlık ve rapor bilgilerini gösterme. |
| FR-04 | Rapor ekleme | Geçerli oyuncu/scout için 1-10 puanlı rapor ekleme. |
| FR-05 | Transfer hedefi CRUD | Hedef listeleme, ekleme, bedel/durum/etiket güncelleme ve hedeften çıkarma. |
| FR-06 | Kritik aday sorgusu | 23 yaşından küçük, 2 milyon altı, altı ay içinde sözleşmesi bitecek ve ortalaması 8.5 üstü sol bekleri arama. |
| FR-07 | Sözleşme uyarısı | Yeni/değişen sözleşmede uygun oyuncuyu tekil hedefe ekleme; güncel etiketi gösterme. |
| FR-08 | Genel not tutarlılığı | Rapor INSERT/UPDATE/DELETE sonrası ortalamayı güncelleme; rapor yoksa NULL. |
| FR-09 | Atomik işlem | Rapor ve genel notu birlikte commit etme; hatada rollback. |


### 2.2 Fonksiyonel Olmayan Gereksinimler

| ID | Gereksinim Adı | Açıklama |
| --- | --- | --- |
| NFR-01 | Girdi güvenliği | Parametreli SQL, CSRF ve sunucu doğrulaması. Yerel demo internete açılmaz. |
| NFR-02 | Veri bütünlüğü | PK, FK, UNIQUE, CHECK, NOT NULL ve transaction kullanımı. |
| NFR-03 | Taşınabilirlik | Windows SQL Server/ODBC veya Docker; Apple Silicon için harici x86-64 SQL Server. |
| NFR-04 | Tekrarlanabilir kurulum | Sıralı SQL dosyaları, README ve veriyi koruyan güncelleme komutu. |
| NFR-05 | Sorgu erişimi | Filtre ve ilişki alanlarında indeksler; küçük ders veri kümesi, yük testi yapılmadı. |
| NFR-06 | Hata yönetimi | SQL hatasında rollback; istemciye bağlantı ayrıntısı vermeyen hata mesajı. |


### 2.3 İş Kuralları ve Kısıtlamalar

Özgün şablonda iş kuralları için ikinci kez 2.2 kullanılmıştır; bu raporda karışıklığı önlemek için 2.3 olarak numaralandırılmıştır. Günlük otomatik yedekleme, kullanıcı girişi ve üretim yük testi mevcut özellik olarak ileri sürülmez.

- Ülke, şehir, takım, mevki, oyuncu, scout, maç, maç istatistiği, scout raporu ve transfer hedefleri ayrı tablolarda tutulmalıdır.
- Her oyuncu bir ülke, takım ve mevkiyle ilişkilendirilmelidir. Bir oyuncu için birden fazla scout raporu girilebilmelidir.
- Rapor puanı 1-10 aralığında olmalıdır. Rapor ekleme, güncelleme ve silme sonrasında oyuncunun genel notu rapor ortalamasına eşit olmalıdır; raporu olmayan oyuncunun notu NULL olmalıdır.
- Oyuncu listesi kullanıcıya 1’den başlayan görüntü sırası göstermelidir. Kalıcı oyuncu kimliği birincil anahtardır; silme ve rollback nedeniyle boşluk içerebilir.
- Bir oyuncu en fazla bir transfer hedefi olabilir. Kullanıcı hedef ekleyip çıkarabilmelidir; negatif bedel kabul edilmemelidir.
- Rapor ve genel not güncellemesi atomik olmalıdır. Başarılı işlem commit edilmeli; hata durumunda değişiklikler rollback ile geri alınmalıdır.
- Frontend, Web API üzerinden oyuncu filtrelemeli ve scout raporu kaydetmelidir. Sorgu parametreleri doğrulanmalı ve SQL değerleri parametreli gönderilmelidir.

## 3. VERİ TABANI TASARIMI - VARLIK-İLİŞKİ (E-R) MODELİ

Ülke-şehir-takım hiyerarşisi ve oyuncunun ülke, takım, mevki bağlantıları bire çoktur. Scout-oyuncu çoktan çoğa ilişkisi Scout_Raporlari, maç-oyuncu çoktan çoğa ilişkisi Mac_Istatistikleri üzerinden kurulur. Transfer hedefi ilişkisi oyuncu başına sıfır veya bir kayıttır.


### 3.1 E-R Diyagramı Görseli

![er_diyagrami](er_diyagrami.png)


## 4. İLİŞKİSEL ŞEMALAR


### 4.1 E-R'dan İlişkisel Şemalara Dönüşüm

Her varlık tabloya, her varlık kimliği birincil anahtara dönüştürülmüştür. Bire çok ilişkiler çok tarafındaki yabancı anahtarla temsil edilir. Ara tablolarda ilişkiye ait puan, tarih ve performans nitelikleri bulunur.

Ulke(ulke_id, Ulke_Adi)

Sehir(sehir_id, Sehir_Adi, ulke_id)

Takimlar(takim_id, Takim_Adi, Lig, Butce, sehir_id)

Mevkiler(mevki_id, Mevki_Adi)

Oyuncular(oyuncu_id, Ad, Soyad, Dogum_Tarihi, Boy, Kilo, Uyruk_ulke_id, Takim_id, Mevki_id, Piyasa_Degeri, Sozlesme_Bitis, Genel_Not)

Scoutlar(scout_id, Ad, Soyad, Uzmanlik_Alani, Takim_id)

Maclar(mac_id, Ev_Sahibi_takim_id, Deplasman_takim_id, Mac_Tarihi, Skor)

Mac_Istatistikleri(istatistik_id, mac_id, oyuncu_id, Calisma_Suresi, Kosu_Mesafesi, Pas_Yuzdesi, Ikili_Mucadele, Kilit_Pas, Gol, Asist)

Scout_Raporlari(rapor_id, scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum, Rapor_Tarihi)

Transfer_Hedefleri(hedef_id, oyuncu_id, Onerilen_Bedel, Durum, Etiket, Eklenme_Tarihi)

- Ulke: PK ulke_id; alternatif anahtar Ulke_Adi.
- Sehir: PK sehir_id; FK ulke_id → Ulke. Şehir adı farklı ülkelerde tekrar edebilir.
- Takimlar: PK takim_id; FK sehir_id → Sehir; takım adı, lig ve bütçe.
- Mevkiler: PK mevki_id; alternatif anahtar Mevki_Adi.
- Oyuncular: PK oyuncu_id; FK Uyruk_ulke_id → Ulke, Takim_id → Takimlar, Mevki_id → Mevkiler; ad, soyad, doğum tarihi, fiziksel özellikler, bedel, sözleşme bitişi ve genel not.
- Scoutlar: PK scout_id; FK Takim_id → Takimlar; ad, soyad ve uzmanlık alanı.
- Maclar: PK mac_id; iki ayrı FK Ev_Sahibi_takim_id ve Deplasman_takim_id → Takimlar; tarih ve skor.
- Mac_Istatistikleri: PK istatistik_id; alternatif anahtar (mac_id, oyuncu_id); iki alan da FK. Süre, mesafe, pas, mücadele, kilit pas, gol ve asist maç-oyuncu çiftine aittir.
- Scout_Raporlari: PK rapor_id; FK scout_id ve oyuncu_id. Aynı scout bir oyuncu için farklı zamanlarda rapor yazabilir; bu çift tekil değildir.
- Transfer_Hedefleri: PK hedef_id; oyuncu_id hem FK hem alternatif anahtardır. Önerilen bedel, durum, etiket ve eklenme tarihi bulunur.

## 5. NORMALİZASYON


### 5.1 Normalizasyon Adımları ve İşlevsel Bağımlılıklar

Başlangıçta oyuncu, ülke/şehir/takım adları ve çok sayıda rapor tek kayıt içinde tutulursa tekrar ve güncelleme anomalileri oluşur. Birinci normal form için her alan tek değer taşır, tekrarlayan rapor ve maç grupları ayrı satırlara alınır. Skor gösterim amaçlı tek metindir; gol aritmetiği gerekirse ev/deplasman gol sütunlarına ayrılmalıdır.

Temel bağımlılıklar ulke_id → Ulke_Adi; sehir_id → Sehir_Adi, ulke_id; takim_id → Takim_Adi, Lig, Butce, sehir_id; oyuncu_id → oyuncu nitelikleri ve FK’ler; scout_id → scout nitelikleri; mac_id → maç nitelikleri; rapor_id → rapor nitelikleri şeklindedir. Mac_Istatistikleri için hem istatistik_id hem (mac_id, oyuncu_id) tüm istatistikleri belirler. Transfer_Hedefleri için hem hedef_id hem oyuncu_id diğer nitelikleri belirler.

İkinci normal form değerlendirmesi yalnız tek sütunlu PK’ye dayanmaz: alternatif bileşik anahtar (mac_id, oyuncu_id) da incelenir. İstatistikler çiftin tamamına bağlıdır; oyuncunun adı veya maçın tarihi ara tabloda tutulmaz. Böylece bu aday anahtarın bir parçasına bağlı anahtar dışı nitelik bulunmaz.

Üçüncü normal form için ulke_id → Ulke_Adi, sehir_id → şehir bilgileri ve mevki_id → Mevki_Adi bağımlılıkları ayrı tablolarda tutulur. Oyuncu tablosunda ülke, şehir, takım ve mevki adları tekrar edilmez. Belirtilen iş kuralları ve aday anahtarlar altında anahtar dışı nitelikler arasında geçişli bağımlılık bulunmaz; tanımlanan belirleyiciler aday anahtardır. Yeni iş kuralları eklendiğinde BCNF değerlendirmesi yeniden yapılmalıdır.

Genel_Not, rapor ortalamasının saklanan bir özetidir. Bu, farklı tablolar arasında kontrollü veri tekrarıdır; tek başına aynı tablo içindeki 3NF işlevsel bağımlılık koşulunu ihlal ettiği anlamına gelmez. Türetilmiş değer tutarlılığı rapor tetikleyicisiyle korunur. Bütçe ve piyasa değeri farklı iş nitelikleridir; biri diğerinden türetilmez.


### 5.2 Son Normalize Edilmiş Şema

![er_diyagrami](er_diyagrami.png)


## 6. SQL SERVER VERİ TABANI ŞEMASI

INT IDENTITY kalıcı kimlikler, NVARCHAR Türkçe metin, DATE/DATETIME tarihler, DECIMAL bedel ve puanlar için kullanılmıştır. PK satır kimliğini, FK referans bütünlüğünü, UNIQUE tekilliği, CHECK alan kurallarını sağlar. NULL rapor yokluğu veya bilinmeyen sözleşme gibi durumları temsil eder.

Aşağıdaki 00-06 dosyaları boş demo veritabanı içindir. 01 mevcut tabloları DROP eder; gerçek çalışma veritabanında tekrar çalıştırılmamalıdır. Python setup_db.py dolu veritabanını korur. Mevcut veri update_labels.py ile, 07 yükseltmesi ve güncel görünüm/yordam/tetikleyiciler uygulanarak korunur.


### 6.1 Veritabanı ve Tablo Oluşturma SQL Kodları

```sql
-- SSMS üzerinden ilk kurulum için SQL Server / T-SQL.
-- Python setup_db.py bu adımı bağlantı ayarındaki veritabanı adıyla zaten yapar.
USE master;
GO
IF DB_ID(N'futbol_scouting_db') IS NULL
BEGIN
    CREATE DATABASE futbol_scouting_db;
END;
GO
```

```sql
-- ============================================================================
-- 01_create_database.sql - Tablolar (SQL Server / T-SQL)
-- Veritabani setup_db.py tarafindan olusturulur.
-- ============================================================================

USE futbol_scouting_db;
GO

IF OBJECT_ID('Transfer_Hedefleri', 'U') IS NOT NULL DROP TABLE Transfer_Hedefleri;
IF OBJECT_ID('Scout_Raporlari', 'U') IS NOT NULL DROP TABLE Scout_Raporlari;
IF OBJECT_ID('Mac_Istatistikleri', 'U') IS NOT NULL DROP TABLE Mac_Istatistikleri;
IF OBJECT_ID('Maclar', 'U') IS NOT NULL DROP TABLE Maclar;
IF OBJECT_ID('Oyuncular', 'U') IS NOT NULL DROP TABLE Oyuncular;
IF OBJECT_ID('Scoutlar', 'U') IS NOT NULL DROP TABLE Scoutlar;
IF OBJECT_ID('Mevkiler', 'U') IS NOT NULL DROP TABLE Mevkiler;
IF OBJECT_ID('Takimlar', 'U') IS NOT NULL DROP TABLE Takimlar;
IF OBJECT_ID('Sehir', 'U') IS NOT NULL DROP TABLE Sehir;
IF OBJECT_ID('Ulke', 'U') IS NOT NULL DROP TABLE Ulke;
GO

CREATE TABLE Ulke (
    ulke_id INT IDENTITY(1,1) PRIMARY KEY,
    Ulke_Adi NVARCHAR(100) NOT NULL UNIQUE
);
GO

CREATE TABLE Sehir (
    sehir_id INT IDENTITY(1,1) PRIMARY KEY,
    Sehir_Adi NVARCHAR(100) NOT NULL,
    ulke_id INT NOT NULL,
    CONSTRAINT fk_sehir_ulke FOREIGN KEY (ulke_id) REFERENCES Ulke(ulke_id)
);
GO

CREATE TABLE Takimlar (
    takim_id INT IDENTITY(1,1) PRIMARY KEY,
    Takim_Adi NVARCHAR(150) NOT NULL,
    Lig NVARCHAR(100) NOT NULL,
    Butce DECIMAL(15,2) NOT NULL DEFAULT 0,
    sehir_id INT NOT NULL,
    CONSTRAINT fk_takim_sehir FOREIGN KEY (sehir_id) REFERENCES Sehir(sehir_id)
);
GO

CREATE TABLE Mevkiler (
    mevki_id INT IDENTITY(1,1) PRIMARY KEY,
    Mevki_Adi NVARCHAR(50) NOT NULL UNIQUE
);
GO

CREATE TABLE Oyuncular (
    oyuncu_id INT IDENTITY(1,1) PRIMARY KEY,
    Ad NVARCHAR(100) NOT NULL,
    Soyad NVARCHAR(100) NOT NULL,
    Dogum_Tarihi DATE NOT NULL,
    Boy DECIMAL(4,2) NULL,
    Kilo DECIMAL(5,2) NULL,
    Uyruk_ulke_id INT NOT NULL,
    Takim_id INT NOT NULL,
    Mevki_id INT NOT NULL,
    Piyasa_Degeri DECIMAL(15,2) NOT NULL DEFAULT 0,
    Sozlesme_Bitis DATE NULL,
    Genel_Not DECIMAL(4,2) NULL,  -- rapor ortalaması; tetikleyici günceller, rapor yoksa NULL
    CONSTRAINT fk_oyuncu_uyruk FOREIGN KEY (Uyruk_ulke_id) REFERENCES Ulke(ulke_id),
    CONSTRAINT fk_oyuncu_takim FOREIGN KEY (Takim_id) REFERENCES Takimlar(takim_id),
    CONSTRAINT fk_oyuncu_mevki FOREIGN KEY (Mevki_id) REFERENCES Mevkiler(mevki_id),
    CONSTRAINT chk_piyasa CHECK (Piyasa_Degeri >= 0),
    CONSTRAINT chk_genel_not CHECK (Genel_Not >= 0 AND Genel_Not <= 10)
);
GO

CREATE TABLE Scoutlar (
    scout_id INT IDENTITY(1,1) PRIMARY KEY,
    Ad NVARCHAR(100) NOT NULL,
    Soyad NVARCHAR(100) NOT NULL,
    Uzmanlik_Alani NVARCHAR(100) NULL,
    Takim_id INT NOT NULL,
    CONSTRAINT fk_scout_takim FOREIGN KEY (Takim_id) REFERENCES Takimlar(takim_id)
);
GO

CREATE TABLE Maclar (
    mac_id INT IDENTITY(1,1) PRIMARY KEY,
    Ev_Sahibi_takim_id INT NOT NULL,
    Deplasman_takim_id INT NOT NULL,
    Mac_Tarihi DATETIME NOT NULL,
    Skor NVARCHAR(20) NULL,
    CONSTRAINT fk_mac_ev FOREIGN KEY (Ev_Sahibi_takim_id) REFERENCES Takimlar(takim_id),
    CONSTRAINT fk_mac_dep FOREIGN KEY (Deplasman_takim_id) REFERENCES Takimlar(takim_id),
    CONSTRAINT chk_takim_farki CHECK (Ev_Sahibi_takim_id <> Deplasman_takim_id)
);
GO

CREATE TABLE Mac_Istatistikleri (
    istatistik_id INT IDENTITY(1,1) PRIMARY KEY,
    mac_id INT NOT NULL,
    oyuncu_id INT NOT NULL,
    Calisma_Suresi INT NULL,
    Kosu_Mesafesi DECIMAL(6,2) NULL,
    Pas_Yuzdesi DECIMAL(5,2) NULL,
    Ikili_Mucadele DECIMAL(5,2) NULL,
    Kilit_Pas INT NULL DEFAULT 0,
    Gol INT NULL DEFAULT 0,
    Asist INT NULL DEFAULT 0,
    CONSTRAINT fk_ist_mac FOREIGN KEY (mac_id) REFERENCES Maclar(mac_id),
    CONSTRAINT fk_ist_oyuncu FOREIGN KEY (oyuncu_id) REFERENCES Oyuncular(oyuncu_id),
    CONSTRAINT uq_ist_mac_oyuncu UNIQUE (mac_id, oyuncu_id),
    CONSTRAINT chk_sure CHECK (Calisma_Suresi >= 0 AND Calisma_Suresi <= 120),
    CONSTRAINT chk_pas CHECK (Pas_Yuzdesi >= 0 AND Pas_Yuzdesi <= 100)
);
GO

CREATE TABLE Scout_Raporlari (
    rapor_id INT IDENTITY(1,1) PRIMARY KEY,
    scout_id INT NOT NULL,
    oyuncu_id INT NOT NULL,
    Puan DECIMAL(3,1) NOT NULL,
    Teknik_Yorum NVARCHAR(MAX) NULL,
    Mental_Yorum NVARCHAR(MAX) NULL,
    Rapor_Tarihi DATETIME NOT NULL DEFAULT GETDATE(),
    CONSTRAINT fk_rapor_scout FOREIGN KEY (scout_id) REFERENCES Scoutlar(scout_id),
    CONSTRAINT fk_rapor_oyuncu FOREIGN KEY (oyuncu_id) REFERENCES Oyuncular(oyuncu_id),
    CONSTRAINT chk_puan CHECK (Puan >= 1 AND Puan <= 10)
);
GO

CREATE TABLE Transfer_Hedefleri (
    hedef_id INT IDENTITY(1,1) PRIMARY KEY,
    oyuncu_id INT NOT NULL,
    Onerilen_Bedel DECIMAL(15,2) NULL,
    Durum NVARCHAR(50) NOT NULL DEFAULT N'İzleniyor',
    Etiket NVARCHAR(100) NULL,
    Eklenme_Tarihi DATETIME NOT NULL DEFAULT GETDATE(),
    CONSTRAINT fk_hedef_oyuncu FOREIGN KEY (oyuncu_id) REFERENCES Oyuncular(oyuncu_id),
    CONSTRAINT uq_hedef_oyuncu UNIQUE (oyuncu_id),
    CONSTRAINT chk_onerilen_bedel CHECK (Onerilen_Bedel >= 0)
);
GO

SELECT 'Tum tablolar basariyla olusturuldu.' AS Mesaj;
GO
```


### 6.3 Veri Tabanı Diyagramı

Aşağıdaki görüntü, kullanıcı tarafından paylaşılan SSMS veritabanı diyagramıdır. Yerel futbol_scouting_db veritabanının 10 uygulama tablosu ve yabancı anahtar bağlantıları genel görünümde gösterilir. Ayrıntılı alanlar Bölüm 3, Bölüm 5.2 ve tablo oluşturma SQL kodlarında verilmiştir.

![ssms_database_diagram](evidence/ssms_database_diagram.png)


### 6.4 Mevcut Veritabanını Yükseltme

```sql
-- ============================================================================
-- 07_upgrade_existing.sql - Önceki sürümle kurulmuş veritabanını günceller.
-- update_labels.py tarafından 04, 05 ve 06'dan ÖNCE çalıştırılır.
-- Kayıt silmez; tekrar çalıştırılabilir. Yeni kurulumda bir şey değiştirmez.
-- ============================================================================
USE futbol_scouting_db;
GO

-- 1) Yazım hatası: Piyarsa_Degeri -> Piyasa_Degeri
IF COL_LENGTH('dbo.Oyuncular', 'Piyarsa_Degeri') IS NOT NULL
   AND OBJECT_ID('dbo.chk_piyarsa', 'C') IS NOT NULL
    ALTER TABLE dbo.Oyuncular DROP CONSTRAINT chk_piyarsa;
GO
IF COL_LENGTH('dbo.Oyuncular', 'Piyarsa_Degeri') IS NOT NULL
    EXEC sp_rename 'dbo.Oyuncular.Piyarsa_Degeri', 'Piyasa_Degeri', 'COLUMN';
GO
IF OBJECT_ID('dbo.chk_piyasa', 'C') IS NULL
    ALTER TABLE dbo.Oyuncular ADD CONSTRAINT chk_piyasa CHECK (Piyasa_Degeri >= 0);
GO

-- 2) Genel_Not varsayılanı 0 idi; raporu olmayan oyuncunun notu NULL olmalı.
DECLARE @sql NVARCHAR(400);
SELECT @sql = N'ALTER TABLE dbo.Oyuncular DROP CONSTRAINT ' + QUOTENAME(dc.name)
FROM sys.default_constraints dc
JOIN sys.columns c ON c.object_id = dc.parent_object_id AND c.column_id = dc.parent_column_id
WHERE dc.parent_object_id = OBJECT_ID('dbo.Oyuncular') AND c.name = 'Genel_Not';
IF @sql IS NOT NULL EXEC sp_executesql @sql;
GO

-- 3) Eksik kısıtlar. Mevcut veri kurala uymuyorsa kayıt silinmez, uyarı verilir.
IF OBJECT_ID('dbo.uq_hedef_oyuncu', 'UQ') IS NULL
BEGIN
    IF EXISTS (SELECT oyuncu_id FROM Transfer_Hedefleri GROUP BY oyuncu_id HAVING COUNT(*) > 1)
        PRINT N'UYARI: Tekrarlı transfer hedefi var; uq_hedef_oyuncu eklenmedi.';
    ELSE
        ALTER TABLE Transfer_Hedefleri ADD CONSTRAINT uq_hedef_oyuncu UNIQUE (oyuncu_id);
END
GO
IF OBJECT_ID('dbo.chk_onerilen_bedel', 'C') IS NULL
BEGIN
    IF EXISTS (SELECT 1 FROM Transfer_Hedefleri WHERE Onerilen_Bedel < 0)
        PRINT N'UYARI: Negatif bedel var; chk_onerilen_bedel eklenmedi.';
    ELSE
        ALTER TABLE Transfer_Hedefleri ADD CONSTRAINT chk_onerilen_bedel CHECK (Onerilen_Bedel >= 0);
END
GO
IF OBJECT_ID('dbo.uq_ist_mac_oyuncu', 'UQ') IS NULL
BEGIN
    IF EXISTS (SELECT mac_id FROM Mac_Istatistikleri GROUP BY mac_id, oyuncu_id HAVING COUNT(*) > 1)
        PRINT N'UYARI: Aynı maçta tekrarlı oyuncu istatistiği var; uq_ist_mac_oyuncu eklenmedi.';
    ELSE
        ALTER TABLE Mac_Istatistikleri ADD CONSTRAINT uq_ist_mac_oyuncu UNIQUE (mac_id, oyuncu_id);
END
GO
```


## 7. ÖRNEK VERİLER


### 7.1 Veri Ekleme Komutları (INSERT)

Başlangıç dosyası ilişkili ülke, şehir, takım, mevki, oyuncu, scout, maç, istatistik ve rapor örnekleri içerir. İlk kurulumda 13 oyuncu vardır. İsteğe bağlı 200 oyunculuk üretici ayrı ve veri değiştiren bir demo aracıdır; mevcut çalışma verilerinde çalıştırılmaz. Bu belgedeki kanıtlar ilk kurulum verisini kullanan izole test ortamındandır.

```sql
-- ============================================================================
-- 02_insert_seed_data.sql - Örnek Veri Yükleme (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

SET DATEFORMAT ymd;  -- Türkçe oturum dilinde de tarihler doğru okunsun
GO

-- Örnek veri sabit kimliklere (1, 2, 3...) dayanır; yalnız boş veritabanına yüklenir.
-- Dolu veritabanında hiçbir kaydı silmeden durur.
IF EXISTS (SELECT 1 FROM Ulke)
BEGIN
    RAISERROR(N'Veritabanında kayıt var; örnek veri yüklenmedi.', 16, 1);
    SET NOEXEC ON;
END
GO

-- Ülkeler
INSERT INTO Ulke (Ulke_Adi) VALUES
(N'Türkiye'), (N'Fransa'), (N'Portekiz'), (N'İspanya'), (N'İngiltere'),
(N'Almanya'), (N'İtalya'), (N'Hollanda'), (N'Belçika'), (N'Brezilya'), (N'Arjantin'), (N'Norveç');
GO

-- Şehirler
INSERT INTO Sehir (Sehir_Adi, ulke_id) VALUES
(N'İstanbul', 1), (N'Ankara', 1), (N'İzmir', 1),
(N'Monaco', 2), (N'Paris', 2), (N'Lyon', 2),
(N'Lizbon', 3), (N'Porto', 3),
(N'Madrid', 4), (N'Barcelona', 4),
(N'Londra', 5), (N'Manchester', 5),
(N'Münih', 6), (N'Dortmund', 6),
(N'Milano', 7), (N'Torino', 7),
(N'Amsterdam', 8), (N'Rotterdam', 8),
(N'Brüksel', 9),
(N'São Paulo', 10),
(N'Buenos Aires', 11);
GO

-- Takımlar
INSERT INTO Takimlar (Takim_Adi, Lig, Butce, sehir_id) VALUES
(N'Galatasaray', N'Süper Lig', 120000000.00, 1),
(N'Fenerbahçe', N'Süper Lig', 110000000.00, 1),
(N'Beşiktaş', N'Süper Lig', 95000000.00, 1),
(N'AS Monaco', N'Ligue 1', 80000000.00, 4),
(N'SL Benfica', N'Primeira Liga', 75000000.00, 7),
(N'Borussia Dortmund', N'Bundesliga', 130000000.00, 14),
(N'Real Madrid', N'La Liga', 600000000.00, 9),
(N'Manchester City', N'Premier League', 550000000.00, 12),
(N'Juventus', N'Serie A', 200000000.00, 16),
(N'Ajax', N'Eredivisie', 60000000.00, 17);
GO

-- Mevkiler
INSERT INTO Mevkiler (Mevki_Adi) VALUES
(N'Kaleci'), (N'Stoper'), (N'Sol Bek'), (N'Sağ Bek'), (N'Orta Saha'),
(N'Ön Libero'), (N'On Numara'), (N'Santrafor'), (N'Sol Kanat'), (N'Sağ Kanat');
GO

-- Oyuncular
-- Genel_Not girilmez: rapor ortalamasından hesaplanır (06_triggers.sql).
INSERT INTO Oyuncular (Ad, Soyad, Dogum_Tarihi, Boy, Kilo, Uyruk_ulke_id, Takim_id, Mevki_id, Piyasa_Degeri, Sozlesme_Bitis) VALUES
(N'Kaan', N'Ayhan', '2002-04-15', 1.78, 72.00, 1, 1, 3, 1800000.00, '2026-12-31'),
(N'Emre', N'Yılmaz', '2003-08-22', 1.81, 75.00, 1, 2, 3, 1500000.00, '2027-06-30'),
(N'Ali', N'Demir', '2001-01-10', 1.76, 70.00, 1, 3, 3, 2200000.00, '2028-01-15'),
(N'Lionel', N'Messi', '1987-06-24', 1.70, 72.00, 11, 7, 8, 35000000.00, '2025-06-30'),
(N'Cristiano', N'Ronaldo', '1985-02-05', 1.87, 84.00, 3, 7, 8, 20000000.00, '2025-12-31'),
(N'Erling', N'Haaland', '2000-07-21', 1.94, 88.00, 12, 8, 8, 150000000.00, '2027-06-30'),
(N'Vinicius', N'Junior', '2000-07-12', 1.76, 73.00, 10, 7, 9, 120000000.00, '2026-06-30'),
(N'Jude', N'Bellingham', '2003-06-29', 1.86, 80.00, 5, 7, 5, 130000000.00, '2029-06-30'),
(N'Kylian', N'Mbappe', '1998-12-20', 1.78, 73.00, 2, 7, 8, 180000000.00, '2026-06-30'),
(N'Federico', N'Valverde', '1998-07-22', 1.82, 78.00, 4, 7, 5, 90000000.00, '2027-06-30'),
(N'Mert', N'Kaya', '2004-03-10', 1.80, 74.00, 1, 1, 3, 900000.00, '2026-11-15'),
(N'Oğuzhan', N'Çelik', '2005-01-05', 1.79, 71.00, 1, 2, 3, 700000.00, '2027-06-15'),
(N'Burak', N'Şahin', '2002-11-30', 1.77, 73.00, 1, 3, 5, 1100000.00, '2026-10-01');
GO

-- Scoutlar
INSERT INTO Scoutlar (Ad, Soyad, Uzmanlik_Alani, Takim_id) VALUES
(N'Ahmet', N'Yılmaz', N'Savunma ve Bekler', 1),
(N'Mehmet', N'Demir', N'Forvet ve Kanat Oyuncuları', 2),
(N'Ali', N'Kaya', N'Orta Saha ve Yaratıcılık', 3),
(N'Fatma', N'Şahin', N'Genç Oyuncular ve Altyapı', 4),
(N'Zeynep', N'Öztürk', N'Savunma Organizasyonu', 5),
(N'Can', N'Arslan', N'Fizik ve Hızlı Oyuncular', 6);
GO

-- Maçlar
INSERT INTO Maclar (Ev_Sahibi_takim_id, Deplasman_takim_id, Mac_Tarihi, Skor) VALUES
(1, 2, '2026-09-15 20:00:00', '2-1'),
(4, 5, '2026-09-18 21:00:00', '1-1'),
(6, 8, '2026-09-20 18:30:00', '3-2'),
(7, 9, '2026-09-22 20:45:00', '5-0'),
(10, 3, '2026-09-25 19:00:00', '0-2'),
(2, 1, '2026-10-02 20:00:00', '1-3');
GO

-- Maç İstatistikleri
INSERT INTO Mac_Istatistikleri (mac_id, oyuncu_id, Calisma_Suresi, Kosu_Mesafesi, Pas_Yuzdesi, Ikili_Mucadele, Kilit_Pas, Gol, Asist) VALUES
(1, 1, 90, 10.50, 85.50, 65.00, 3, 0, 1),
(1, 2, 90, 11.20, 82.30, 70.00, 2, 0, 0),
(4, 4, 90, 9.80, 88.00, 60.00, 5, 1, 1),
(4, 5, 90, 10.10, 90.20, 55.00, 4, 0, 1),
(3, 6, 90, 11.50, 84.70, 75.00, 6, 2, 0),
(4, 7, 90, 10.90, 86.50, 50.00, 7, 3, 1),
(4, 8, 85, 10.30, 89.10, 68.00, 3, 0, 2),
(4, 9, 90, 11.00, 83.40, 62.00, 4, 1, 0);
GO

-- Scout Raporları
INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum, Rapor_Tarihi) VALUES
(1, 1, 8.5, N'Çok iyi fizik ve top sürme.', N'Sakin ve odaklı.', '2026-10-01 10:00:00'),
(1, 1, 8.8, N'İkinci observasyonda daha iyi.', N'Liderlik özelliği var.', '2026-10-10 10:00:00'),
(2, 4, 9.5, N'Driblingde ustalaşmış.', N'Büyük maçlarda serin.', '2026-10-02 11:00:00'),
(3, 8, 8.8, N'Pas rangeı geniş.', N'Sorumluluk duyarı yüksek.', '2026-10-03 12:00:00'),
(4, 11, 8.4, N'Genç ve gelişim potansiyeli yüksek.', N'Çalışkan.', '2026-10-04 09:00:00'),
(4, 12, 8.7, N'Hızlı ve cesur.', N'Bazen heyecanlanır.', '2026-10-05 09:00:00'),
(5, 13, 7.9, N'Ortalama pas.', N'Daha odaklanmalı.', '2026-10-06 10:00:00'),
(6, 1, 8.2, N'Fiziksel olarak güçlü.', N'Stresle iyi başa çıkar.', '2026-10-07 10:00:00');
GO

-- Transfer Hedefleri
INSERT INTO Transfer_Hedefleri (oyuncu_id, Onerilen_Bedel, Durum, Etiket, Eklenme_Tarihi) VALUES
(1, 2500000.00, N'Teklif Yapıldı', N'Öncelikli Sol Bek', '2026-10-05 09:00:00'),
(4, 40000000.00, N'Anlaşıldı', N'Forvet Hedefi', '2026-09-20 08:00:00'),
(11, 1200000.00, N'İzleniyor', N'Altyapı Fırsatı', '2026-10-06 10:00:00');
GO

SELECT 'Örnek veriler başarıyla yüklendi.' AS Mesaj;
GO

SET NOEXEC OFF;
GO
```


## 8. SQL KOMUTLARI VE SCRIPT DOSYALARI


### 8.1 Gereksinim Bazlı SQL Komutları ve Script Dosyaları

| Gereksinim | SQL / Script Dosyası | İşlem ve Açıklama |
| --- | --- | --- |
| FR-01 | QUERIES/player_api_example.sql | JOIN ve yaş/bedel/mevki koşulları; API SELECT sorgusu. |
| FR-02, FR-03 | QUERIES/requirements_read.sql | Oyuncu profili, rapor geçmişi ve scout rapor sayıları. |
| FR-04, FR-09 | DATABASE/05_stored_procedures.sql; QUERIES/transaction_demo.sql | EXEC ile rapor ekleme; OUTPUT, COMMIT ve ROLLBACK. |
| FR-05 | QUERIES/transfer_crud_demo.sql; api.py | SELECT, INSERT, UPDATE, DELETE; API parametreleriyle aynı hedef işlemleri. |
| FR-06 | QUERIES/critical_query_sol_bek.sql | JOIN, GROUP BY ve HAVING ile aday seçme. |
| FR-07 | DATABASE/06_triggers.sql; DATABASE/04_create_views.sql | Sözleşme tetikleyicisi ve tarihe bağlı görünüm etiketi. |
| FR-08 | DATABASE/06_triggers.sql; QUERIES/requirements_read.sql | Rapor ortalamasını güncelleme ve tutarlılık sorgusu. |

Görünümler oyuncu detayı ve transfer listesi gibi tekrarlanan JOIN işlemlerini düzenler. Kritik sorgu sol bek adaylarını yaş, bedel ve rapor ölçütleriyle arar. API filtre örneğinde yaş, doğum günü dikkate alınarak hesaplanır. API uygulamasında kullanıcı değerleri ? parametreleriyle bağlanır; metin birleştirmesiyle SQL oluşturulmaz.

```sql
-- ============================================================================
-- 03_create_indexes.sql - Index Optimizasyonları (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

-- Index 1: Oyuncular üzerinde Mevki ve Piyasa_Degeri composite index
CREATE INDEX idx_oyuncu_mevki_degeri ON Oyuncular(Mevki_id, Piyasa_Degeri);
GO

-- Index 2: Oyuncular üzerinde Sözleşme bitiş tarihi
CREATE INDEX idx_oyuncu_sozlesme_bitis ON Oyuncular(Sozlesme_Bitis);
GO

-- Index 3: Scout_Raporları üzerinde oyuncu_id
CREATE INDEX idx_rapor_oyuncu ON Scout_Raporlari(oyuncu_id);
GO

-- Index 4: Scout_Raporları üzerinde scout_id ve oyuncu_id
CREATE INDEX idx_rapor_scout_oyuncu ON Scout_Raporlari(scout_id, oyuncu_id);
GO

-- Index 5: Oyuncular üzerinde Takim_id ve Piyasa_Degeri
CREATE INDEX idx_oyuncu_takim_deger ON Oyuncular(Takim_id, Piyasa_Degeri);
GO

-- Performans karşılaştırması için EXPLAIN eşdeğeri:
-- SET STATISTICS IO ON;
-- SET STATISTICS TIME ON;

SELECT oyuncu_id, Ad, Soyad, Piyasa_Degeri
FROM Oyuncular
WHERE Mevki_id = 3
  AND Piyasa_Degeri < 2000000;
GO

SELECT 'Indexler oluşturuldu.' AS Mesaj;
GO
```

```sql
-- ============================================================================
-- 04_create_views.sql - Rapor Gorunumleri (Views) (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

-- View 1: v_oyuncu_detay
CREATE OR ALTER VIEW v_oyuncu_detay AS
SELECT
    o.oyuncu_id,
    o.Ad,
    o.Soyad,
    o.Dogum_Tarihi,
    o.Boy,
    o.Kilo,
    u.Ulke_Adi AS Uyruk,
    t.Takim_Adi AS Mevcut_Takim,
    m.Mevki_Adi AS Mevki,
    o.Piyasa_Degeri,
    o.Sozlesme_Bitis,
    o.Genel_Not
FROM Oyuncular o
JOIN Ulke u ON o.Uyruk_ulke_id = u.ulke_id
JOIN Takimlar t ON o.Takim_id = t.takim_id
JOIN Mevkiler m ON o.Mevki_id = m.mevki_id;
GO

-- View 2: v_scout_rapor_ortalama
CREATE OR ALTER VIEW v_scout_rapor_ortalama AS
SELECT
    oyuncu_id,
    COUNT(*) AS Rapor_Sayisi,
    AVG(Puan) AS Ortalama_Puan,
    MIN(Puan) AS Min_Puan,
    MAX(Puan) AS Max_Puan
FROM Scout_Raporlari
GROUP BY oyuncu_id;
GO

-- View 3: v_transfer_hedefleri_detay
CREATE OR ALTER VIEW v_transfer_hedefleri_detay AS
SELECT
    th.hedef_id,
    o.oyuncu_id,
    o.Ad,
    o.Soyad,
    m.Mevki_Adi,
    o.Piyasa_Degeri,
    o.Sozlesme_Bitis,
    th.Onerilen_Bedel,
    th.Durum,
    CASE
        WHEN th.Etiket IN (N'Serbest Kalma / Fırsat Transferi', N'Sözleşmesi 6 Ay İçinde Bitecek') THEN
            CASE
                WHEN o.Sozlesme_Bitis < CAST(GETDATE() AS DATE) THEN N'Sözleşmesi Sona Ermiş'
                WHEN o.Sozlesme_Bitis BETWEEN CAST(GETDATE() AS DATE)
                     AND DATEADD(MONTH, 6, CAST(GETDATE() AS DATE)) THEN N'Sözleşmesi 6 Ay İçinde Bitecek'
                ELSE NULL
            END
        ELSE th.Etiket
    END AS Etiket,
    th.Eklenme_Tarihi
FROM Transfer_Hedefleri th
JOIN Oyuncular o ON th.oyuncu_id = o.oyuncu_id
JOIN Mevkiler m ON o.Mevki_id = m.mevki_id;
GO

-- View 4: v_yakin_sozlesme_bitecekler
CREATE OR ALTER VIEW v_yakin_sozlesme_bitecekler AS
SELECT
    oyuncu_id,
    Ad,
    Soyad,
    Mevki,  -- v_oyuncu_detay'dan gelen alias
    Piyasa_Degeri,
    Sozlesme_Bitis,
    DATEDIFF(DAY, CAST(GETDATE() AS DATE), Sozlesme_Bitis) AS Kalan_Gun
FROM v_oyuncu_detay
WHERE Sozlesme_Bitis IS NOT NULL
  AND Sozlesme_Bitis <= DATEADD(MONTH, 6, CAST(GETDATE() AS DATE))
  AND Sozlesme_Bitis >= CAST(GETDATE() AS DATE);
GO

SELECT 'Views olusturuldu.' AS Mesaj;
GO
```

```sql
-- ============================================================================
-- QUERIES/critical_query_sol_bek.sql - Kritik Senaryo Sorgusu (SQL Server / T-SQL)
--
-- Senaryo: "Yaşı 23'ün altında, piyasa değeri 2 milyon €'nun altında,
--          sözleşmesi 6 ay içinde bitecek ve scout rapor ortalaması 8.5'in
--          üzerinde olan sol bekleri listeleyin."
-- ============================================================================

USE futbol_scouting_db;
GO

SELECT
    o.oyuncu_id,
    o.Ad,
    o.Soyad,
    (DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE()) - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi) > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END) AS Yas,
    m.Mevki_Adi,
    o.Piyasa_Degeri,
    o.Sozlesme_Bitis,
    ROUND(AVG(sr.Puan), 2) AS Scout_Ortalama_Puan
FROM Oyuncular o
INNER JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
INNER JOIN Scout_Raporlari sr ON o.oyuncu_id = sr.oyuncu_id
WHERE
    m.Mevki_Adi = N'Sol Bek'
    AND (DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE()) - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi) > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END) < 23
    AND o.Piyasa_Degeri < 2000000
    AND o.Sozlesme_Bitis <= DATEADD(MONTH, 6, CAST(GETDATE() AS DATE))
    AND o.Sozlesme_Bitis >= CAST(GETDATE() AS DATE)
GROUP BY
    o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
    m.Mevki_Adi, o.Piyasa_Degeri, o.Sozlesme_Bitis
HAVING
    AVG(sr.Puan) > 8.5
ORDER BY
    Scout_Ortalama_Puan DESC;
GO

SELECT 'Kritik sorgu çalıştırıldı.' AS Mesaj;
GO
```

```sql
-- Oyuncu API sorgusunun SSMS üzerinde çalıştırılabilir T-SQL örneği.
USE futbol_scouting_db;
GO
DECLARE @Mevki NVARCHAR(50) = N'Sol Bek';
DECLARE @MaxYas INT = 23;
DECLARE @MaxDeger DECIMAL(15,2) = 2000000;

SELECT o.oyuncu_id, o.Ad, o.Soyad, m.Mevki_Adi, t.Takim_Adi,
       o.Piyasa_Degeri, o.Genel_Not,
       DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE())
       - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi)
                   > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END AS Yas
FROM dbo.Oyuncular AS o
INNER JOIN dbo.Mevkiler AS m ON m.mevki_id = o.Mevki_id
INNER JOIN dbo.Takimlar AS t ON t.takim_id = o.Takim_id
WHERE (@Mevki IS NULL OR m.Mevki_Adi = @Mevki)
  AND (@MaxDeger IS NULL OR o.Piyasa_Degeri <= @MaxDeger)
  AND (@MaxYas IS NULL OR
       DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE())
       - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi)
                   > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END <= @MaxYas)
ORDER BY o.oyuncu_id;
GO
```

```sql
-- FR-02: Oyuncu detay bilgisi ve rapor gecmisi (salt okunur).
USE futbol_scouting_db;
GO
DECLARE @OyuncuId INT = (SELECT MIN(oyuncu_id) FROM dbo.Oyuncular);
SELECT * FROM dbo.v_oyuncu_detay WHERE oyuncu_id=@OyuncuId;
SELECT r.rapor_id,r.Puan,r.Teknik_Yorum,r.Mental_Yorum,r.Rapor_Tarihi,
       s.Ad AS Scout_Ad,s.Soyad AS Scout_Soyad
FROM dbo.Scout_Raporlari r
JOIN dbo.Scoutlar s ON s.scout_id=r.scout_id
WHERE r.oyuncu_id=@OyuncuId
ORDER BY r.Rapor_Tarihi DESC;
GO
-- FR-03: Scout ve rapor sayilari.
SELECT s.scout_id,s.Ad,s.Soyad,s.Uzmanlik_Alani,t.Takim_Adi,
       COUNT(r.rapor_id) AS Rapor_Sayisi
FROM dbo.Scoutlar s
JOIN dbo.Takimlar t ON t.takim_id=s.Takim_id
LEFT JOIN dbo.Scout_Raporlari r ON r.scout_id=s.scout_id
GROUP BY s.scout_id,s.Ad,s.Soyad,s.Uzmanlik_Alani,t.Takim_Adi;
GO
-- FR-07: Alti ay icinde bitecek sozlesmeler.
SELECT * FROM dbo.v_yakin_sozlesme_bitecekler ORDER BY Kalan_Gun;
GO
-- FR-08: Saklanan genel not / hesaplanan ortalama tutarlilik kontrolu.
SELECT o.oyuncu_id,o.Genel_Not,v.Ortalama_Puan,v.Rapor_Sayisi
FROM dbo.Oyuncular o
LEFT JOIN dbo.v_scout_rapor_ortalama v ON v.oyuncu_id=o.oyuncu_id;
GO
```

```sql
-- FR-05: Yalniz ayri DEMO veritabaninda. Tum degisiklikler ROLLBACK edilir.
-- API ayni is kurallarini parametreli SQL ile uygular; demo kalici hedef birakmaz.
USE futbol_scouting_db;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;
IF @@TRANCOUNT <> 0 THROW 51020, N'Acik transaction olmamali.', 1;
BEGIN TRY
    BEGIN TRANSACTION;
    DECLARE @OyuncuId INT = (SELECT MIN(oyuncu_id) FROM dbo.Oyuncular);
    IF @OyuncuId IS NULL THROW 51021, N'Ornek oyuncu gerekir.', 1;
    -- Mevcut hedef yalniz bu demo transaction'i icinde kaldirilir.
    DELETE FROM dbo.Transfer_Hedefleri WHERE oyuncu_id=@OyuncuId;
    INSERT INTO dbo.Transfer_Hedefleri (oyuncu_id,Onerilen_Bedel,Durum,Etiket)
    VALUES (@OyuncuId,0,N'İzleniyor',N'Demo');
    DECLARE @HedefId INT = CONVERT(INT,SCOPE_IDENTITY());
    SELECT N'Ekleme' AS Islem,* FROM dbo.Transfer_Hedefleri WHERE hedef_id=@HedefId;
    UPDATE dbo.Transfer_Hedefleri
    SET Onerilen_Bedel=1250000.50,Durum=N'Teklif Yapıldı',Etiket=N'Güncel hedef'
    WHERE hedef_id=@HedefId;
    SELECT N'Guncelleme' AS Islem,* FROM dbo.Transfer_Hedefleri WHERE hedef_id=@HedefId;
    DELETE FROM dbo.Transfer_Hedefleri WHERE hedef_id=@HedefId;
    SELECT N'Hedef silindi, oyuncu korundu' AS Islem,oyuncu_id
    FROM dbo.Oyuncular WHERE oyuncu_id=@OyuncuId;
    ROLLBACK TRANSACTION;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO
```


## 9. SAKLI YORDAM VE TETİKLEYİCİ


### 9.1 sp_yeni_scout_raporu_ekle (Stored Procedure)


### 9.1.1 Saklı Yordamın Amacı ve Parametreleri

sp_yeni_scout_raporu_ekle scout kimliği, oyuncu kimliği, puan ve iki yorum alır. Puanı ve referans kayıtlarını doğrular. Raporu ekler; aynı işlemde tetikleyici genel notu yeniler. @p_yeni_not OUTPUT ile güncel ortalama çağırana döner. Yordam dış transaction varsa savepoint kullanır ve dış işlemi kendiliğinden commit etmez.


### 9.1.2 Saklı Yordam SQL Kodu

```sql
-- SQL Server / T-SQL: atomik scout raporu ekleme.
USE futbol_scouting_db;
GO

CREATE OR ALTER PROCEDURE dbo.sp_yeni_scout_raporu_ekle
    @p_scout_id      INT,
    @p_oyuncu_id     INT,
    @p_puan          DECIMAL(3,1),
    @p_teknik_yorum  NVARCHAR(MAX) = NULL,
    @p_mental_yorum  NVARCHAR(MAX) = NULL,
    @p_yeni_not      DECIMAL(4,2) = NULL OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @baslangic_tran_sayisi INT = @@TRANCOUNT;
    DECLARE @kayit_noktasi BIT = 0;
    SET @p_yeni_not = NULL;

    BEGIN TRY
        IF @p_puan IS NULL OR @p_puan < 1 OR @p_puan > 10
            THROW 50001, N'Puan 1 ile 10 arasında olmalıdır.', 1;
        IF NOT EXISTS (SELECT 1 FROM dbo.Scoutlar WHERE scout_id = @p_scout_id)
            THROW 50002, N'Scout bulunamadı.', 1;
        IF NOT EXISTS (SELECT 1 FROM dbo.Oyuncular WHERE oyuncu_id = @p_oyuncu_id)
            THROW 50003, N'Oyuncu bulunamadı.', 1;

        -- Doğrudan çağrıda kendi transaction'ını yönetir.
        -- Python veya üst bir SQL işlemi transaction açtıysa savepoint kullanır.
        IF @baslangic_tran_sayisi = 0
            BEGIN TRANSACTION;
        ELSE
        BEGIN
            SAVE TRANSACTION ScoutReportSave;
            SET @kayit_noktasi = 1;
        END;

        INSERT INTO dbo.Scout_Raporlari
            (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum)
        VALUES
            (@p_scout_id, @p_oyuncu_id, @p_puan, @p_teknik_yorum, @p_mental_yorum);

        -- INSERT tetikleyicisi aynı transaction içinde Oyuncular.Genel_Not'u günceller.
        SELECT @p_yeni_not = Genel_Not
        FROM dbo.Oyuncular
        WHERE oyuncu_id = @p_oyuncu_id;

        IF @baslangic_tran_sayisi = 0
            COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @baslangic_tran_sayisi = 0 AND XACT_STATE() <> 0
            ROLLBACK TRANSACTION;
        ELSE IF @kayit_noktasi = 1 AND XACT_STATE() = 1
            ROLLBACK TRANSACTION ScoutReportSave;
        -- XACT_STATE()=-1 iken savepoint'e dönülemez; dış işlem sahibi tam ROLLBACK yapar.
        SET @p_yeni_not = NULL;
        THROW;
    END CATCH;
END;
GO
```


### 9.1.3 Test Senaryoları ve Sonuçları

![procedure_test](evidence/procedure_test.png)


### 9.2 Tetikleyiciler (Trigger)


### 9.2.1 Amaç ve Tetikleme Koşulu

trg_scout_raporu_genel_not INSERT, UPDATE ve DELETE sonrası ilgili oyuncuların puan ortalamasını hesaplar. inserted/deleted kümeleri kullanıldığı için çok satırlı işlemleri kapsar. Hiç rapor kalmazsa genel not NULL olur. Sözleşme tetikleyicisi, ilgili sözleşme alanı gerçekten değiştiğinde veya yeni oyuncu girildiğinde uygun oyuncuyu transfer listesine tekil ekler; genel not değişimini sözleşme değişimi saymaz.


### 9.2.2 Tetikleyici SQL Kodları

```sql
-- Sözleşme uyarıları: takvim ayı kullanılır, mevcut hedef tekrar eklenmez.
USE futbol_scouting_db;
GO
DROP TRIGGER IF EXISTS trg_sozlesme_bitisi_uyarisi_update;
GO
CREATE OR ALTER TRIGGER trg_sozlesme_bitisi_uyarisi
ON Oyuncular
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    -- Rapor/not gibi alakasız güncellemeler elle çıkarılan hedefi geri eklemez.
    IF NOT UPDATE(Sozlesme_Bitis) RETURN;
    INSERT INTO Transfer_Hedefleri (oyuncu_id, Onerilen_Bedel, Durum, Etiket)
    SELECT i.oyuncu_id, i.Piyasa_Degeri, N'İzleniyor', N'Sözleşmesi 6 Ay İçinde Bitecek'
    FROM inserted i
    WHERE i.Sozlesme_Bitis BETWEEN CAST(GETDATE() AS DATE)
          AND DATEADD(MONTH, 6, CAST(GETDATE() AS DATE))
      AND NOT EXISTS (
          SELECT 1 FROM deleted d
          WHERE d.oyuncu_id=i.oyuncu_id AND d.Sozlesme_Bitis=i.Sozlesme_Bitis
      )
      AND NOT EXISTS (
          SELECT 1 FROM Transfer_Hedefleri th WITH (UPDLOCK, HOLDLOCK)
          WHERE th.oyuncu_id = i.oyuncu_id
      );
END
GO


-- Genel_Not, scout raporlarının ortalamasıdır. Rapor hangi yoldan eklenirse,
-- düzeltilirse veya silinirse silinsin bu tetikleyici notu eşit tutar.
CREATE OR ALTER TRIGGER trg_scout_raporu_genel_not
ON Scout_Raporlari
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE o
    SET Genel_Not = (SELECT ROUND(AVG(sr.Puan), 2)
                     FROM Scout_Raporlari sr
                     WHERE sr.oyuncu_id = o.oyuncu_id)
    FROM Oyuncular o
    WHERE o.oyuncu_id IN (SELECT oyuncu_id FROM inserted
                          UNION
                          SELECT oyuncu_id FROM deleted);
END
GO

-- Tetikleyiciden önce girilmiş kayıtları eşitle; raporu olmayan oyuncuda NULL kalır.
UPDATE o
SET Genel_Not = (SELECT ROUND(AVG(sr.Puan), 2)
                 FROM Scout_Raporlari sr
                 WHERE sr.oyuncu_id = o.oyuncu_id)
FROM Oyuncular o;
GO
```


### 9.2.3 Test Senaryoları ve Sonuçları

![trigger_test](evidence/trigger_test.png)

Sözleşme tetikleyicisi için daha önce gerçek SQL Server üzerinde tests/check_database_labels.py çalıştırılmıştır: altı takvim ayı sınırı, tekrar hedef oluşmaması, sözleşme yenileme, geçmiş tarih, bilinmeyen tarih ve manuel etiketin korunması kontrolleri geçmiştir. Bu kontrolün çıktısı PASS: six calendar months, duplicate prevention, renewal, expiry, unknown date, manual label şeklindedir. Yazmalar test sonunda rollback ile geri alınmıştır.

tests/check_contract_trigger.py ayrı SQL Server 2025 Express Docker ortamında çalıştırılmıştır. Çok satırlı INSERT, altı ay sınırı, tekillik, manuel çıkarma sonrası ilgisiz güncelleme, gerçek sözleşme değişimi ve NULL tarih kontrolleri geçmiştir; tüm test yazmaları rollback ile geri alınmıştır.

![contract_trigger_test](evidence/contract_trigger_test.png)


## 10. TRANSACTION YÖNETİMİ


### 10.1 İş Senaryosu ve Atomiklik

Rapor kaydı ile oyuncunun genel notu birlikte değişir. Yalnız rapor veya yalnız ortalama kalırsa veri tutarsız olur. Yordam bağımsız çağrıda BEGIN TRANSACTION/COMMIT yönetir; Python bağlantısı veya üst SQL bloğu transaction açmışsa işlem sahipliği çağıranda kalır. Hata halinde TRY/CATCH, XACT_STATE ve ROLLBACK kullanılır. SET XACT_ABORT ON ile yürütme hataları başarısız transaction olarak ele alınır.


### 10.2 COMMIT ve ROLLBACK Gösterimi SQL Kodu

Bu dosya yalnız ayrı demo/test veritabanında çalıştırılır. İlk blok gerçekten commit eder. İkinci blok rapor ekledikten sonra bilinçli 51010 hatası üretip rollback yapar. Son blok yalnız benzersiz işaretli ilk demo raporunu temizleyip başlangıç sayı/notunu doğrular. Üretim veritabanında veya açık bir transaction içinde çalıştırılmamalıdır. IDENTITY boşlukları rollback başarısızlığı değildir.

```sql
-- SQL Server / T-SQL - dersin 10.3 ve 10.4 transaction testleri.
-- Yalnızca ayrı DEMO/TEST veritabanında çalıştırın. Başarı testi gerçekten COMMIT eder.
-- En sondaki temizlik sadece bu çalıştırmanın benzersiz etiketli örnek raporunu siler.
-- Identity sayacı ROLLBACK ile geri dönmez; kimlikte boşluk oluşması normaldir.
USE futbol_scouting_db;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;

IF @@TRANCOUNT <> 0
    THROW 51000, N'Demoyu açık transaction olmayan ayrı bir oturumda çalıştırın.', 1;

DECLARE @oyuncu INT = (SELECT TOP (1) oyuncu_id FROM dbo.Oyuncular ORDER BY oyuncu_id);
DECLARE @scout INT = (SELECT TOP (1) scout_id FROM dbo.Scoutlar ORDER BY scout_id);
IF @oyuncu IS NULL OR @scout IS NULL
    THROW 51001, N'Demo için en az bir oyuncu ve scout gerekir.', 1;

DECLARE @baslangic_adet INT = (SELECT COUNT(*) FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu);
DECLARE @baslangic_not DECIMAL(4,2) = (SELECT Genel_Not FROM dbo.Oyuncular WHERE oyuncu_id = @oyuncu);
DECLARE @yeni_not DECIMAL(4,2);
DECLARE @etiket NVARCHAR(100) = N'TRANSACTION_DEMO_' + CONVERT(NVARCHAR(36), NEWID());

-- 10.3 Başarılı senaryo: rapor ve türetilmiş not birlikte kalıcı olur.
BEGIN TRY
    BEGIN TRANSACTION;
    EXEC dbo.sp_yeni_scout_raporu_ekle
        @scout, @oyuncu, 9.0, @etiket, N'COMMIT örneği', @yeni_not OUTPUT;
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;

IF (SELECT COUNT(*) FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu) <> @baslangic_adet + 1
    THROW 51002, N'COMMIT testi başarısız.', 1;

SELECT N'10.3 COMMIT BASARILI' AS Test,
       @baslangic_adet AS Onceki_Rapor_Sayisi,
       (SELECT COUNT(*) FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu) AS Sonraki_Rapor_Sayisi,
       @yeni_not AS Yeni_Genel_Not;

DECLARE @commit_not DECIMAL(4,2) = (SELECT Genel_Not FROM dbo.Oyuncular WHERE oyuncu_id = @oyuncu);
DECLARE @hata_numarasi INT;

-- 10.4 Hata senaryosu: ilk işlem başarılı olduktan sonra kontrollü hata oluşturulur.
BEGIN TRY
    BEGIN TRANSACTION;
    EXEC dbo.sp_yeni_scout_raporu_ekle
        @scout, @oyuncu, 1.0, N'Geri alınacak örnek rapor', NULL, @yeni_not OUTPUT;
    THROW 51010, N'Test amacıyla rapor eklendikten sonra hata oluşturuldu.', 1;
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    SET @hata_numarasi = ERROR_NUMBER();
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    IF @hata_numarasi <> 51010 THROW;
END CATCH;

IF (SELECT COUNT(*) FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu) <> @baslangic_adet + 1
    THROW 51011, N'ROLLBACK rapor kaydını geri alamadı.', 1;
IF EXISTS (SELECT Genel_Not FROM dbo.Oyuncular WHERE oyuncu_id = @oyuncu EXCEPT SELECT @commit_not)
    THROW 51012, N'ROLLBACK genel notu geri alamadı.', 1;

SELECT N'10.4 ROLLBACK BASARILI' AS Test,
       @hata_numarasi AS Beklenen_Hata,
       (SELECT COUNT(*) FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu) AS Rapor_Sayisi,
       (SELECT Genel_Not FROM dbo.Oyuncular WHERE oyuncu_id = @oyuncu) AS Korunan_Genel_Not,
       @@TRANCOUNT AS Acik_Transaction_Sayisi;

-- Yalnız bu demo çalıştırmasının COMMIT edilen kaydını temizler.
DELETE FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu AND Teknik_Yorum = @etiket;
IF (SELECT COUNT(*) FROM dbo.Scout_Raporlari WHERE oyuncu_id = @oyuncu) <> @baslangic_adet
    THROW 51013, N'Demo temizliği başarısız.', 1;
IF EXISTS (SELECT Genel_Not FROM dbo.Oyuncular WHERE oyuncu_id = @oyuncu EXCEPT SELECT @baslangic_not)
    THROW 51014, N'Demo sonrası genel not farklı.', 1;
SELECT N'DEMO VERISI TEMIZLENDI' AS Test, @baslangic_adet AS Rapor_Sayisi;
GO
```


### 10.3 Başarılı Senaryo Testi

![transaction_commit](evidence/transaction_commit.png)


### 10.4 Hata Senaryosu ve ROLLBACK Testi

![transaction_rollback](evidence/transaction_rollback.png)


## 11. WEB API VE FRONTEND UYGULAMASI


### 11.1 Uygulamanın Genel Yapısı

İstek akışı tarayıcı → Flask JSON API → pyodbc → parametreli T-SQL → SQL Server şeklindedir. api.py JSON endpoint’lerini, scouting_queries.py ortak SELECT sorgusunu, report_sql.py ortak EXEC çağrısını içerir. İş verilerinin tek kalıcı kaynağı SQL Server’dır. GET endpoint’leri veri okur; POST /api/raporlar saklı yordamla yazar ve başarılıysa bağlantıyı commit eder; hatada rollback uygular.

- GET /api/csrf: oturum CSRF anahtarı; Cache-Control: no-store.
- GET /api/oyuncular: mevki, max_yas ve max_deger filtreleriyle liste.
- GET /api/oyuncular/<id>: tek oyuncu; bulunamazsa 404.
- GET /api/transfer-hedefleri: mevcut hedef listesi (FR-05).
- POST /api/transfer-hedefleri: oyuncu, bedel, durum ve etiketle hedef ekleme; 201 (FR-05).
- PATCH /api/transfer-hedefleri/<id>: bedel, durum veya etiketi kısmen güncelleme; 200 (FR-05).
- DELETE /api/transfer-hedefleri/<id>: yalnız hedef kaydını silme, oyuncuyu koruma; 200 (FR-05).
- POST /api/raporlar: scout_id, oyuncu_id, puan, teknik_yorum, mental_yorum içeren JSON; başarılıysa 201.
Tarihler ISO 8601, DECIMAL değerler hassasiyeti koruyan JSON metni ve bilinmeyen alanlar null olarak döner. Geçersiz veri/CSRF 400, yanlış içerik türü 415, büyük istek 413, bulunamayan kayıt 404 ve veritabanı hatası 503 ile bildirilir. JSON hata cevaplarında sunucu bağlantı bilgileri gösterilmez. CSRF kullanıcı yetkilendirmesi değildir; internet hizmetine dönüştürülürse kullanıcı girişi ve yetkiler ayrıca tasarlanmalıdır.


### 11.2 Web API ve Veri Tabanı Entegrasyonu

GET oyuncu uç noktaları FR-01/FR-02 için SELECT/JOIN kullanır; POST rapor FR-04/FR-09 için Bölüm 9.1 yordamını çağırır. Transfer POST/PATCH/DELETE FR-05 için INSERT/UPDATE/DELETE uygular. Değerler pyodbc parametreleriyle bağlanır; PATCH sütunları yalnız sabit izin listesinden seçilir. Bölüm 8.1 ilgili SQL dosyalarını listeler. Yazma başarıyla tamamlanırsa commit, SQL hatasında rollback uygulanır. Var olmayan hedef 404, aynı oyuncuyu tekrar ekleme 409 döndürür.

static/js/api.js oyuncu filtrelerini fetch GET isteğine, rapor formunu fetch POST isteğine dönüştürür. POST aynı oturum çerezini ve X-CSRF-Token başlığını kullanır. Sonuçlar sayfa yenilenmeden gösterilir; kayıt sırasında düğme devre dışı kalır. Hata halinde girilen rapor korunur. JavaScript devre dışıysa mevcut Flask HTML yolları çalışmaya devam eder. İsimler DOM textContent üzerinden gösterilir.

```javascript
const response = await fetch('/api/oyuncular?max_yas=23');
const body = await response.json();
// body.data: oyuncu listesi; body.count: sonuc sayisi

const tokenResponse = await fetch('/api/csrf');
const { csrf_token } = await tokenResponse.json();
await fetch('/api/raporlar', {
  method: 'POST',
  credentials: 'same-origin',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRF-Token': csrf_token
  },
  body: JSON.stringify({scout_id: 1, oyuncu_id: 1, puan: '8.7'})
});
```

Önceki tarayıcı testinde en fazla 23 yaş filtresi 4 oyuncu döndürmüş ve tüm sonuç yaşları koşulu karşılamıştır. Rapor formu API üzerinden 201 cevabı almış, güncel genel notu göstermiş ve yalnız başarıdan sonra temizlenmiştir. Güncel sürümde 39 birim testi geçmiştir. Kanıtların JSON kayıtları docs/evidence klasöründedir; test ortamı uygulamadan ayrıdır.


### 11.3 Frontend Arayüzü ve Veri Tabanı İşlemlerinin Test Edilmesi

Transfer sayfasında Hedeflere Ekle formu POST, her hedefin Düzenle formu PATCH, Hedeflerden Çıkar düğmesi DELETE API isteği gönderir. Başarı sonrası güncel liste yeniden açılır; hatada girilen değerler korunur. JavaScript kapalıyken HTML POST yolları aynı işlemleri destekler. Silme yalnız Transfer_Hedefleri satırını kaldırır. Gerçek SQL Server CRUD kontrolü tests/check_target_api.py ile geçmiştir: POST 201, PATCH 200, DELETE 200; oyuncu sayısı 13 olarak korunmuştur. Aşağıdaki örnek çıktılar gerçek API/SQL testinden alınmıştır.

![target_api_test](evidence/target_api_test.png)

![frontend_filters](evidence/frontend_filters.jpg)

![frontend_report](evidence/frontend_report.jpg)

Chrome tarayıcısında Ali Demir, Chrome API testi etiketiyle hedeflere eklenmiş; bedeli 1.250.000,50 € ve durumu Teklif Yapıldı olarak düzenlenmiş; ardından hedeften çıkarılmıştır. Ekleme/güncelleme/çıkarma başarı mesajları görülmüştür. Sunucu erişim günlüğünde POST /api/transfer-hedefleri 201, PATCH /api/transfer-hedefleri/10 200 ve DELETE /api/transfer-hedefleri/10 200 istekleri doğrulanmıştır. Bunlar yalnız geçici demo veritabanındaki işlemlerdir.

![frontend_target_add](evidence/frontend_target_add.png)

![frontend_target_update](evidence/frontend_target_update.png)

![frontend_target_updated_row](evidence/frontend_target_updated_row.png)

![frontend_target_delete](evidence/frontend_target_delete.png)


## 12. TAKIM ÇALIŞMASI VE GÖREV DAĞILIMI


### 12.1 Takım Üyeleri ve Rolleri

Geliştirme ve entegrasyon Ceyhun Eren tarafından yürütülmüştür. Ekip içi teknik inceleme, sunum ve proje bakım sorumlulukları üç üyeye eşit sayıda iş başlığıyla dağıtılmıştır. Aşağıdaki roller sorumluluk atamasını belirtir; bir incelemenin yapıldığına veya ortak geliştirme katkısına ilişkin tamamlanma beyanı değildir. Sunumda her üye tüm sistemi açıklayabilmeli, kendi sorumluluk alanındaki ayrıntıları ayrıca sunabilmelidir.

| Takım Üyesi | Öğrenci No | Temel Rol ve Sorumluluk Alanı |
| --- | --- | --- |
| Azra Bozkale | 260260132 | Veri tabanı tasarımı sorumlusu: gereksinimler, E-R modeli, ilişkisel şemalar, normalizasyon, SQL Server şeması ve PK/FK yapısının inceleme ve sunumu (1-6). |
| Derviş İlbey | 190260068 | SQL ve iş kuralları sorumlusu: alan kısıtları, örnek veriler, sorgular, saklı yordam, tetikleyiciler ve transaction kodunun inceleme ve sunumu (7-12). |
| Ceyhun Eren | 220260046 | Geliştirme ve entegrasyon sorumlusu: COMMIT/ROLLBACK testleri, Web API, frontend, uygulama testleri, rapor ve teslim koordinasyonu (13-18). |


### 12.2 Gerçekleştirilen İşler ve Sorumluluk Matrisi

Şablondaki talimat veren, gerçekleştiren, kontrol eden ve durum sütunları aşağıda verilmiştir. Gerçekleştiren sütunu bildirilen geliştirme katkısını, kontrol eden sütunu atanmış inceleme sorumluluğunu gösterir. Bir kontrolün tamamlandığı ayrıca bildirilmediği için görev ataması tamamlanmış inceleme olarak sunulmaz. Teknik çıktıların hazır olması ile ekip incelemesinin tamamlanması farklı durumlardır.

| No | Yapılan İş / Özellik | Talimat Veren | Gerçekleştiren | Kontrol Eden | Durum |
| --- | --- | --- | --- | --- | --- |
| 1 | Gereksinimlerin belirlenmesi | Ceyhun Eren | Ceyhun Eren | Azra Bozkale (atanan) | Çıktı hazır |
| 2 | E-R diyagramı | Ceyhun Eren | Ceyhun Eren | Azra Bozkale (atanan) | Çıktı hazır |
| 3 | İlişkisel şemalar | Ceyhun Eren | Ceyhun Eren | Azra Bozkale (atanan) | Çıktı hazır |
| 4 | Normalizasyon | Ceyhun Eren | Ceyhun Eren | Azra Bozkale (atanan) | Çıktı hazır |
| 5 | SQL Server şeması | Ceyhun Eren | Ceyhun Eren | Azra Bozkale (atanan) | Çıktı hazır |
| 6 | PK/FK tanımları | Ceyhun Eren | Ceyhun Eren | Azra Bozkale (atanan) | Çıktı hazır |
| 7 | Nitelik kısıtlamaları | Ceyhun Eren | Ceyhun Eren | Derviş İlbey (atanan) | Çıktı hazır |
| 8 | Örnek veriler | Ceyhun Eren | Ceyhun Eren | Derviş İlbey (atanan) | Çıktı hazır |
| 9 | SQL sorgu dosyaları | Ceyhun Eren | Ceyhun Eren | Derviş İlbey (atanan) | Çıktı hazır |
| 10 | Saklı yordam | Ceyhun Eren | Ceyhun Eren | Derviş İlbey (atanan) | Çıktı hazır |
| 11 | Tetikleyiciler | Ceyhun Eren | Ceyhun Eren | Derviş İlbey (atanan) | Çıktı hazır |
| 12 | Transaction kodu | Ceyhun Eren | Ceyhun Eren | Derviş İlbey (atanan) | Çıktı hazır |
| 13 | COMMIT/ROLLBACK testleri | Ceyhun Eren | Ceyhun Eren | Ceyhun Eren (atanan) | Çıktı hazır |
| 14 | Web API entegrasyonu | Ceyhun Eren | Ceyhun Eren | Ceyhun Eren (atanan) | Çıktı hazır |
| 15 | Frontend geliştirme | Ceyhun Eren | Ceyhun Eren | Ceyhun Eren (atanan) | Çıktı hazır |
| 16 | Uygulama testleri | Ceyhun Eren | Ceyhun Eren | Ceyhun Eren (atanan) | Çıktı hazır |
| 17 | Rapor ve dokümantasyon | Ceyhun Eren | Ceyhun Eren | Ceyhun Eren (atanan) | Çıktı hazır |
| 18 | Son kontrol ve teslim | Ceyhun Eren | Teslim koordinasyonu: Ceyhun Eren | Ceyhun Eren (atanan) | Grup no ve tarih girilecek |


### 12.3 Dengeli İnceleme, Sunum ve Bakım Görevleri

Her üye altı başlıkta asıl sorumlu, altı başlıkta yönlendiren ve altı başlıkta çapraz kontrol sorumlusudur. Bu eşit dağılım görev atamasıdır; geçmiş geliştirme katkısını değiştirmez.

| No | Çalışma Başlığı | Yönlendirme (atanan) | Asıl Sorumlu (atanan) | Çapraz Kontrol (atanan) |
| --- | --- | --- | --- | --- |
| 1 | Gereksinimlerin belirlenmesi | Derviş İlbey | Azra Bozkale | Ceyhun Eren |
| 2 | E-R diyagramı | Derviş İlbey | Azra Bozkale | Ceyhun Eren |
| 3 | İlişkisel şemalar | Derviş İlbey | Azra Bozkale | Ceyhun Eren |
| 4 | Normalizasyon | Derviş İlbey | Azra Bozkale | Ceyhun Eren |
| 5 | SQL Server şeması | Derviş İlbey | Azra Bozkale | Ceyhun Eren |
| 6 | PK/FK tanımları | Derviş İlbey | Azra Bozkale | Ceyhun Eren |
| 7 | Nitelik kısıtlamaları | Ceyhun Eren | Derviş İlbey | Azra Bozkale |
| 8 | Örnek veriler | Ceyhun Eren | Derviş İlbey | Azra Bozkale |
| 9 | SQL sorgu dosyaları | Ceyhun Eren | Derviş İlbey | Azra Bozkale |
| 10 | Saklı yordam | Ceyhun Eren | Derviş İlbey | Azra Bozkale |
| 11 | Tetikleyiciler | Ceyhun Eren | Derviş İlbey | Azra Bozkale |
| 12 | Transaction kodu | Ceyhun Eren | Derviş İlbey | Azra Bozkale |
| 13 | COMMIT/ROLLBACK testleri | Azra Bozkale | Ceyhun Eren | Derviş İlbey |
| 14 | Web API entegrasyonu | Azra Bozkale | Ceyhun Eren | Derviş İlbey |
| 15 | Frontend geliştirme | Azra Bozkale | Ceyhun Eren | Derviş İlbey |
| 16 | Uygulama testleri | Azra Bozkale | Ceyhun Eren | Derviş İlbey |
| 17 | Rapor ve dokümantasyon | Azra Bozkale | Ceyhun Eren | Derviş İlbey |
| 18 | Son kontrol ve teslim | Azra Bozkale | Ceyhun Eren | Derviş İlbey |


## 13. SONUÇ VE DEĞERLENDİRME

Proje ilişkisel modelleme, anahtar/kısıt tasarımı ve T-SQL iş mantığını çalışan bir web uygulamasına bağlamaktadır. Kalıcı kimlik ile ekrandaki sıra numarasının ayrılması, doğum gününe göre yaş hesabı ve rapor ortalamasının tetikleyiciyle korunması veri tutarlılığı açısından temel kazanımlardır. Transaction sahipliği ve savepoint kullanımı, Python ve SSMS çağrılarında işlemin yanlışlıkla erken commit edilmesini önler. Docker ortamıyla çalışma verisinden bağımsız doğrulama yapılabilmiştir.

Karşılaşılan sorunlar arasında eski sütun adının yükseltilmesi, manuel çıkarılan hedefin ilgisiz not değişiminde tekrar eklenmesi ve çok platformlu SQL Server kurulumu yer almıştır. Çözümler sırasıyla veri koruyan şema yükseltmesi, sözleşme değişimini denetleyen tetikleyici ve Apple Silicon için harici SQL Server seçeneğidir. Transfer CRUD ve çok satırlı sözleşme testlerinin gerçek SQL doğrulaması ve Chrome üzerinden arayüz kontrolü tamamlanmıştır. Teknik çıktıların inceleme ve sunum sorumlulukları Bölüm 12’de dengeli biçimde atanmıştır. Kapaktaki grup numarası ve teslim tarihi tamamlanarak son teslim dosyası hazırlanır.


## EK A. KURULUM, DOĞRULAMA VE KAYNAKLAR

Üç ekip üyesinin kurulum ve GitHub çalışma adımları README.md içindedir. Windows’ta SQL Server Express/SSMS ve ODBC ile yerel kurulum; Docker’da uygulama ve SQL Server birlikte kullanılabilir. Apple Silicon için ARM uygulama konteyneri ve harici x86-64 SQL Server yolu belgelenmiştir. Docker volume verisi ve GitHub kodu farklıdır; git pull veritabanı kayıtlarını eşitlemez.

Birim testleri: python -m unittest discover -s tests -v. Gerçek SQL Server kontrolleri: python -m tests.check_api; python -m tests.check_report_procedure; python -m tests.check_transaction_demo. Sonuncusu yalnız ayrı demo veritabanı içindir. Test kanıtları raporda gerçek çalıştırma değerleriyle kullanılmıştır; yeniden çalıştırıldığında kimlik, tarih, ortalama ve sayılar değişebilir.

Proje kaynakları: DATABASE/00-07 SQL dosyaları, QUERIES/*.sql, app.py, api.py, static/js/api.js ve tests/. Teknik kullanım belgeleri docs/API.md ve docs/TRANSACTION.md. Bu PDF docs/build_report.py ile üretilir; SQL dosyaları görsel yerine metin olarak doğrudan kaynaklardan alınır. Kullanılan rapor şablonu: https://docs.google.com/document/d/1Xd5wLy7C5nlyUkEL2zyCXnO3zLSpLD1P/edit .

Başvuru kaynakları: Microsoft Learn, BEGIN TRANSACTION (Transact-SQL), https://learn.microsoft.com/en-us/sql/t-sql/language-elements/begin-transaction-transact-sql ; Microsoft Learn, TRY...CATCH (Transact-SQL), https://learn.microsoft.com/en-us/sql/t-sql/language-elements/try-catch-transact-sql ; Flask, JavaScript, fetch and JSON, https://flask.palletsprojects.com/en/stable/patterns/javascript/ .
