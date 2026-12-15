-- ============================================================================
-- 03_create_indexes.sql - Index Optimizasyonları (SQL Server / T-SQL)
-- ============================================================================

USE futbol_scouting_db;
GO

-- Index 1: Oyuncular üzerinde Mevki ve Piyarsa_Degeri composite index
CREATE INDEX idx_oyuncu_mevki_degeri ON Oyuncular(Mevki_id, Piyarsa_Degeri);
GO

-- Index 2: Oyuncular üzerinde Sözleşme bitiş tarihi
CREATE INDEX idx_oyuncu_sozlesme_bitis ON Oyuncular(Sozlesme_Bitis);
GO

-- Index 3: Scout_Raporları üzerinde oyuncu_id
CREATE INDEX idx_rapor_oyuncu ON Scout_Raporlari(oyuncu_id);
GO

-- Index 4: Scout_Raporları üzerinde scout_id ve oyuncu_id
CREATE INDEX idx_rapor_scout_oyuncu ON Scout_Raporlari(scout_id, oyuncu_id);
GO

-- Index 5: Oyuncular üzerinde Takim_id ve Piyarsa_Degeri
CREATE INDEX idx_oyuncu_takim_deger ON Oyuncular(Takim_id, Piyarsa_Degeri);
GO

-- Performans karşılaştırması için EXPLAIN eşdeğeri:
-- SET STATISTICS IO ON;
-- SET STATISTICS TIME ON;

SELECT oyuncu_id, Ad, Soyad, Piyarsa_Degeri
FROM Oyuncular
WHERE Mevki_id = 3
  AND Piyarsa_Degeri < 2000000;
GO

SELECT 'Indexler oluşturuldu.' AS Mesaj;
GO