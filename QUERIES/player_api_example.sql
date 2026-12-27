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
