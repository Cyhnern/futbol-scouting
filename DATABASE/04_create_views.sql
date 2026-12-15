-- ============================================================================
-- 04_create_views.sql - Rapor Gorunumleri (Views) (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

-- View 1: v_oyuncu_detay
CREATE OR ALTER VIEW v_oyuncu_detay AS
SELECT
    o.oyuncu_id,
    o.Ad,
    o.Soyad,
    o.Dogum_Tarihi,
    o.Boy,
    o.Kilo,
    u.Ulke_Adi AS Uyruk,
    t.Takim_Adi AS Mevcut_Takim,
    m.Mevki_Adi AS Mevki,
    o.Piyarsa_Degeri,
    o.Sozlesme_Bitis,
    o.Genel_Not
FROM Oyuncular o
JOIN Ulke u ON o.Uyruk_ulke_id = u.ulke_id
JOIN Takimlar t ON o.Takim_id = t.takim_id
JOIN Mevkiler m ON o.Mevki_id = m.mevki_id;
GO

-- View 2: v_scout_rapor_ortalama
CREATE OR ALTER VIEW v_scout_rapor_ortalama AS
SELECT
    oyuncu_id,
    COUNT(*) AS Rapor_Sayisi,
    AVG(Puan) AS Ortalama_Puan,
    MIN(Puan) AS Min_Puan,
    MAX(Puan) AS Max_Puan
FROM Scout_Raporlari
GROUP BY oyuncu_id;
GO

-- View 3: v_transfer_hedefleri_detay
CREATE OR ALTER VIEW v_transfer_hedefleri_detay AS
SELECT
    th.hedef_id,
    o.oyuncu_id,
    o.Ad,
    o.Soyad,
    m.Mevki_Adi,
    o.Piyarsa_Degeri,
    o.Sozlesme_Bitis,
    th.Onerilen_Bedel,
    th.Durum,
    CASE
        WHEN th.Etiket IN (N'Serbest Kalma / Fırsat Transferi', N'Sözleşmesi 6 Ay İçinde Bitecek') THEN
            CASE
                WHEN o.Sozlesme_Bitis < CAST(GETDATE() AS DATE) THEN N'Sözleşmesi Sona Ermiş'
                WHEN o.Sozlesme_Bitis BETWEEN CAST(GETDATE() AS DATE)
                     AND DATEADD(MONTH, 6, CAST(GETDATE() AS DATE)) THEN N'Sözleşmesi 6 Ay İçinde Bitecek'
                ELSE NULL
            END
        ELSE th.Etiket
    END AS Etiket,
    th.Eklenme_Tarihi
FROM Transfer_Hedefleri th
JOIN Oyuncular o ON th.oyuncu_id = o.oyuncu_id
JOIN Mevkiler m ON o.Mevki_id = m.mevki_id;
GO

-- View 4: v_yakin_sozlesme_bitecekler
CREATE OR ALTER VIEW v_yakin_sozlesme_bitecekler AS
SELECT
    oyuncu_id,
    Ad,
    Soyad,
    Mevki,  -- v_oyuncu_detay'dan gelen alias
    Piyarsa_Degeri,
    Sozlesme_Bitis,
    DATEDIFF(DAY, CAST(GETDATE() AS DATE), Sozlesme_Bitis) AS Kalan_Gun
FROM v_oyuncu_detay
WHERE Sozlesme_Bitis IS NOT NULL
  AND Sozlesme_Bitis <= DATEADD(MONTH, 6, CAST(GETDATE() AS DATE))
  AND Sozlesme_Bitis >= CAST(GETDATE() AS DATE);
GO

SELECT 'Views olusturuldu.' AS Mesaj;
GO