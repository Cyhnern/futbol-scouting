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
