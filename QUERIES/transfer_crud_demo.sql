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
