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
