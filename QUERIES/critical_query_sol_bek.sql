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
    o.Piyarsa_Degeri,
    o.Sozlesme_Bitis,
    ROUND(AVG(sr.Puan), 2) AS Scout_Ortalama_Puan
FROM Oyuncular o
INNER JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
INNER JOIN Scout_Raporlari sr ON o.oyuncu_id = sr.oyuncu_id
WHERE
    m.Mevki_Adi = N'Sol Bek'
    AND (DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE()) - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi) > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END) < 23
    AND o.Piyarsa_Degeri < 2000000
    AND o.Sozlesme_Bitis <= DATEADD(MONTH, 6, CAST(GETDATE() AS DATE))
    AND o.Sozlesme_Bitis >= CAST(GETDATE() AS DATE)
GROUP BY
    o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
    m.Mevki_Adi, o.Piyarsa_Degeri, o.Sozlesme_Bitis
HAVING
    AVG(sr.Puan) > 8.5
ORDER BY
    Scout_Ortalama_Puan DESC;
GO

SELECT 'Kritik sorgu çalıştırıldı.' AS Mesaj;
GO