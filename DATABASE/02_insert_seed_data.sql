-- ============================================================================
-- 02_insert_seed_data.sql - Örnek Veri Yükleme (SQL Server / T-SQL)
-- DELETE FROM kullanildi (TRUNCATE foreign key constraint ile calismayabilir)
-- ============================================================================

USE futbol_scouting_db;
GO

-- Sıralama: Önce alt tablolar, sonra üst tablolar silinir
DELETE FROM Transfer_Hedefleri;
DELETE FROM Scout_Raporlari;
DELETE FROM Mac_Istatistikleri;
DELETE FROM Maclar;
DELETE FROM Oyuncular;
DELETE FROM Scoutlar;
DELETE FROM Takimlar;
DELETE FROM Sehir;
DELETE FROM Mevkiler;
DELETE FROM Ulke;
GO

-- Ülkeler
INSERT INTO Ulke (Ulke_Adi) VALUES
(N'Türkiye'), (N'Fransa'), (N'Portekiz'), (N'İspanya'), (N'İngiltere'),
(N'Almanya'), (N'İtalya'), (N'Hollanda'), (N'Belçika'), (N'Brezilya'), (N'Arjantin');
GO

-- Şehirler
INSERT INTO Sehir (Sehir_Adi, ulke_id) VALUES
(N'İstanbul', 1), (N'Ankara', 1), (N'İzmir', 1),
(N'Monaco', 2), (N'Paris', 2), (N'Lyon', 2),
(N'Lizbon', 3), (N'Porto', 3),
(N'Madrid', 4), (N'Barcelona', 4),
(N'Londra', 5), (N'Manchester', 5),
(N'Münih', 6), (N'Dortmund', 6),
(N'Milano', 7), (N'Torino', 7),
(N'Amsterdam', 8), (N'Rotterdam', 8),
(N'Brüksel', 9),
(N'São Paulo', 10),
(N'Buenos Aires', 11);
GO

-- Takımlar
INSERT INTO Takimlar (Takim_Adi, Lig, Butce, sehir_id) VALUES
(N'Galatasaray', N'Süper Lig', 120000000.00, 1),
(N'Fenerbahçe', N'Süper Lig', 110000000.00, 1),
(N'Beşiktaş', N'Süper Lig', 95000000.00, 1),
(N'AS Monaco', N'Ligue 1', 80000000.00, 4),
(N'SL Benfica', N'Primeira Liga', 75000000.00, 7),
(N'Borussia Dortmund', N'Bundesliga', 130000000.00, 14),
(N'Real Madrid', N'La Liga', 600000000.00, 9),
(N'Manchester City', N'Premier League', 550000000.00, 11),
(N'Juventus', N'Serie A', 200000000.00, 15),
(N'Ajax', N'Eredivisie', 60000000.00, 17);
GO

-- Mevkiler
INSERT INTO Mevkiler (Mevki_Adi) VALUES
(N'Kaleci'), (N'Stoper'), (N'Sol Bek'), (N'Sağ Bek'), (N'Orta Saha'),
(N'Ön Libero'), (N'On Numara'), (N'Santrafor'), (N'Sol Kanat'), (N'Sağ Kanat');
GO

-- Oyuncular
INSERT INTO Oyuncular (Ad, Soyad, Dogum_Tarihi, Boy, Kilo, Uyruk_ulke_id, Takim_id, Mevki_id, Piyarsa_Degeri, Sozlesme_Bitis, Genel_Not) VALUES
(N'Kaan', N'Ayhan', '2002-04-15', 1.78, 72.00, 1, 1, 3, 1800000.00, '2026-12-31', 8.20),
(N'Emre', N'Yılmaz', '2003-08-22', 1.81, 75.00, 1, 2, 3, 1500000.00, '2027-06-30', 7.90),
(N'Ali', N'Demir', '2001-01-10', 1.76, 70.00, 1, 3, 3, 2200000.00, '2028-01-15', 8.70),
(N'Lionel', N'Messi', '1987-06-24', 1.70, 72.00, 11, 7, 8, 35000000.00, '2025-06-30', 9.50),
(N'Cristiano', N'Ronaldo', '1985-02-05', 1.87, 84.00, 3, 7, 8, 20000000.00, '2025-12-31', 9.20),
(N'Erling', N'Haaland', '2000-07-21', 1.94, 88.00, 6, 8, 8, 150000000.00, '2027-06-30', 9.10),
(N'Vinicius', N'Junior', '2000-07-12', 1.76, 73.00, 10, 7, 9, 120000000.00, '2026-06-30', 8.90),
(N'Jude', N'Bellingham', '2003-06-29', 1.86, 80.00, 5, 7, 5, 130000000.00, '2029-06-30', 8.80),
(N'Kylian', N'Mbappe', '1998-12-20', 1.78, 73.00, 2, 7, 8, 180000000.00, '2026-06-30', 9.00),
(N'Federico', N'Valverde', '1998-07-22', 1.82, 78.00, 4, 7, 5, 90000000.00, '2027-06-30', 8.60),
(N'Mert', N'Kaya', '2004-03-10', 1.80, 74.00, 1, 1, 3, 900000.00, '2026-11-15', 8.40),
(N'Oğuzhan', N'Çelik', '2005-01-05', 1.79, 71.00, 1, 2, 3, 700000.00, '2027-01-20', 8.10),
(N'Burak', N'Şahin', '2002-11-30', 1.77, 73.00, 1, 3, 5, 1100000.00, '2026-10-01', 7.60);
GO

-- Scoutlar
INSERT INTO Scoutlar (Ad, Soyad, Uzmanlik_Alani, Takim_id) VALUES
(N'Ahmet', N'Yılmaz', N'Savunma ve Bekler', 1),
(N'Mehmet', N'Demir', N'Forvet ve Kanat Oyuncuları', 2),
(N'Ali', N'Kaya', N'Orta Saha ve Yaratıcılık', 3),
(N'Fatma', N'Şahin', N'Genç Oyuncular ve Altyapı', 4),
(N'Zeynep', N'Öztürk', N'Savunma Organizasyonu', 5),
(N'Can', N'Arslan', N'Fizik ve Hızlı Oyuncular', 6);
GO

-- Maçlar
INSERT INTO Maclar (Ev_Sahibi_takim_id, Deplasman_takim_id, Mac_Tarihi, Skor) VALUES
(1, 2, '2026-09-15 20:00:00', '2-1'),
(4, 5, '2026-09-18 21:00:00', '1-1'),
(6, 8, '2026-09-20 18:30:00', '3-2'),
(7, 9, '2026-09-22 20:45:00', '4-0'),
(10, 3, '2026-09-25 19:00:00', '0-2'),
(2, 1, '2026-10-02 20:00:00', '1-3');
GO

-- Maç İstatistikleri
INSERT INTO Mac_Istatistikleri (mac_id, oyuncu_id, Calisma_Suresi, Kosu_Mesafesi, Pas_Yuzdesi, Ikili_Mucadele, Kilit_Pas, Gol, Asist) VALUES
(1, 1, 90, 10.50, 85.50, 65.00, 3, 0, 1),
(1, 2, 90, 11.20, 82.30, 70.00, 2, 0, 0),
(1, 4, 90, 9.80, 88.00, 60.00, 5, 1, 2),
(2, 5, 90, 10.10, 90.20, 55.00, 4, 0, 1),
(3, 6, 90, 11.50, 84.70, 75.00, 6, 2, 0),
(4, 7, 90, 10.90, 86.50, 50.00, 7, 3, 1),
(5, 8, 85, 10.30, 89.10, 68.00, 3, 0, 2),
(6, 9, 90, 11.00, 83.40, 62.00, 4, 1, 0);
GO

-- Scout Raporları
INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum, Rapor_Tarihi) VALUES
(1, 1, 8.5, N'Çok iyi fizik ve top sürme.', N'Sakin ve odaklı.', '2026-10-01 10:00:00'),
(1, 1, 8.8, N'İkinci observasyonda daha iyi.', N'Liderlik özelliği var.', '2026-10-10 10:00:00'),
(2, 4, 9.5, N'Driblingde ustalaşmış.', N'Büyük maçlarda serin.', '2026-10-02 11:00:00'),
(3, 8, 8.8, N'Pas rangeı geniş.', N'Sorumluluk duyarı yüksek.', '2026-10-03 12:00:00'),
(4, 11, 8.4, N'Genç ve gelişim potansiyeli yüksek.', N'Çalışkan.', '2026-10-04 09:00:00'),
(4, 12, 8.1, N'Hızlı ve cesur.', N'Bazen heyecanlanır.', '2026-10-05 09:00:00'),
(5, 13, 7.9, N'Ortalama pas.', N'Daha odaklanmalı.', '2026-10-06 10:00:00'),
(6, 1, 8.2, N'Fiziksel olarak güçlü.', N'Stresle iyi başa çıkar.', '2026-10-07 10:00:00');
GO

-- Transfer Hedefleri
INSERT INTO Transfer_Hedefleri (oyuncu_id, Onerilen_Bedel, Durum, Etiket, Eklenme_Tarihi) VALUES
(1, 2500000.00, N'Teklif Yapıldı', N'Öncelikli Sol Bek', '2026-10-05 09:00:00'),
(4, 40000000.00, N'Anlaşıldı', N'Forvet Hedefi', '2026-09-20 08:00:00'),
(11, 1200000.00, N'İzleniyor', N'Altyapı Fırsatı', '2026-10-06 10:00:00');
GO

SELECT 'Örnek veriler başarıyla yüklendi.' AS Mesaj;
GO