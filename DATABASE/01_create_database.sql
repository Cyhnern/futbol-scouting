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