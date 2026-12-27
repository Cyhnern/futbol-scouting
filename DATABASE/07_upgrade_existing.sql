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
