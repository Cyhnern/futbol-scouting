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
