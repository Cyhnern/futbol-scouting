-- FR-02: Oyuncu detay bilgisi ve rapor gecmisi (salt okunur).
USE futbol_scouting_db;
GO
DECLARE @OyuncuId INT = (SELECT MIN(oyuncu_id) FROM dbo.Oyuncular);
SELECT * FROM dbo.v_oyuncu_detay WHERE oyuncu_id=@OyuncuId;
SELECT r.rapor_id,r.Puan,r.Teknik_Yorum,r.Mental_Yorum,r.Rapor_Tarihi,
       s.Ad AS Scout_Ad,s.Soyad AS Scout_Soyad
FROM dbo.Scout_Raporlari r
JOIN dbo.Scoutlar s ON s.scout_id=r.scout_id
WHERE r.oyuncu_id=@OyuncuId
ORDER BY r.Rapor_Tarihi DESC;
GO
-- FR-03: Scout ve rapor sayilari.
SELECT s.scout_id,s.Ad,s.Soyad,s.Uzmanlik_Alani,t.Takim_Adi,
       COUNT(r.rapor_id) AS Rapor_Sayisi
FROM dbo.Scoutlar s
JOIN dbo.Takimlar t ON t.takim_id=s.Takim_id
LEFT JOIN dbo.Scout_Raporlari r ON r.scout_id=s.scout_id
GROUP BY s.scout_id,s.Ad,s.Soyad,s.Uzmanlik_Alani,t.Takim_Adi;
GO
-- FR-07: Alti ay icinde bitecek sozlesmeler.
SELECT * FROM dbo.v_yakin_sozlesme_bitecekler ORDER BY Kalan_Gun;
GO
-- FR-08: Saklanan genel not / hesaplanan ortalama tutarlilik kontrolu.
SELECT o.oyuncu_id,o.Genel_Not,v.Ortalama_Puan,v.Rapor_Sayisi
FROM dbo.Oyuncular o
LEFT JOIN dbo.v_scout_rapor_ortalama v ON v.oyuncu_id=o.oyuncu_id;
GO
