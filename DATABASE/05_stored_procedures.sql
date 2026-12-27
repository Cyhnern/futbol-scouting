-- ============================================================================
-- 05_stored_procedures.sql - Stored Procedure'ler (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

-- Prosedür: sp_yeni_scout_raporu_ekle
-- Girdileri denetler, raporu ekler ve oyuncunun yeni genel notunu
-- OUTPUT parametresiyle döndürür. Genel_Not alanını
-- trg_scout_raporu_genel_not tetikleyicisi günceller (06_triggers.sql).
--
-- Örnek kullanım:
--   DECLARE @not DECIMAL(4,2);
--   EXEC sp_yeni_scout_raporu_ekle 1, 2, 8.5, N'Teknik', N'Mental', @not OUTPUT;
--   SELECT @not AS Yeni_Genel_Not;
CREATE OR ALTER PROCEDURE sp_yeni_scout_raporu_ekle
    @p_scout_id      INT,
    @p_oyuncu_id     INT,
    @p_puan          DECIMAL(3,1),
    @p_teknik_yorum  NVARCHAR(MAX) = NULL,
    @p_mental_yorum  NVARCHAR(MAX) = NULL,
    @p_yeni_not      DECIMAL(4,2) = NULL OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @v_ortalama DECIMAL(4,2);

    IF @p_puan IS NULL OR @p_puan < 1 OR @p_puan > 10
    BEGIN
        ;THROW 50001, N'Puan 1 ile 10 arasında olmalıdır.', 1;
    END
    ELSE IF NOT EXISTS (SELECT 1 FROM Scoutlar WHERE scout_id = @p_scout_id)
    BEGIN
        ;THROW 50002, N'Scout bulunamadı.', 1;
    END
    ELSE IF NOT EXISTS (SELECT 1 FROM Oyuncular WHERE oyuncu_id = @p_oyuncu_id)
    BEGIN
        ;THROW 50003, N'Oyuncu bulunamadı.', 1;
    END
    ELSE
    BEGIN
        INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum)
        VALUES (@p_scout_id, @p_oyuncu_id, @p_puan, @p_teknik_yorum, @p_mental_yorum);

        SELECT @v_ortalama = ROUND(AVG(Puan), 2)
        FROM Scout_Raporlari
        WHERE oyuncu_id = @p_oyuncu_id;

        SET @p_yeni_not = @v_ortalama;
    END
END
GO

SELECT 'Stored Procedure sp_yeni_scout_raporu_ekle oluşturuldu.' AS Mesaj;
GO
