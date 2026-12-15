-- ============================================================================
-- 05_stored_procedures.sql - Stored Procedure'ler (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

-- Prosedür: sp_yeni_scout_raporu_ekle
-- Yeni scout raporu eklendiğinde oyuncunun Genel_Not alanını otomatik günceller.
IF OBJECT_ID('sp_yeni_scout_raporu_ekle', 'P') IS NOT NULL
    DROP PROCEDURE sp_yeni_scout_raporu_ekle;
GO

CREATE PROCEDURE sp_yeni_scout_raporu_ekle
    @p_scout_id    INT,
    @p_oyuncu_id   INT,
    @p_puan        DECIMAL(3,1),
    @p_teknik_yorum NVARCHAR(MAX) = NULL,
    @p_mental_yorum NVARCHAR(MAX) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    -- 1. Yeni scout raporunu ekle
    INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum)
    VALUES (@p_scout_id, @p_oyuncu_id, @p_puan, @p_teknik_yorum, @p_mental_yorum);

    -- 2. Oyuncunun tüm raporlarının ortalamasını hesapla ve Genel_Not'u güncelle
    UPDATE Oyuncular
    SET Genel_Not = ROUND((
        SELECT AVG(Puan)
        FROM Scout_Raporlari
        WHERE oyuncu_id = @p_oyuncu_id
    ), 2)
    WHERE oyuncu_id = @p_oyuncu_id;

    -- 3. Güncellenmiş genel notu geri döndür
    SELECT oyuncu_id, Genel_Not AS Yeni_Genel_Not
    FROM Oyuncular
    WHERE oyuncu_id = @p_oyuncu_id;
END
GO

SELECT 'Stored Procedure sp_yeni_scout_raporu_ekle oluşturuldu.' AS Mesaj;
GO