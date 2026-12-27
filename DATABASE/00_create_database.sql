-- SSMS üzerinden ilk kurulum için SQL Server / T-SQL.
-- Python setup_db.py bu adımı bağlantı ayarındaki veritabanı adıyla zaten yapar.
USE master;
GO
IF DB_ID(N'futbol_scouting_db') IS NULL
BEGIN
    CREATE DATABASE futbol_scouting_db;
END;
GO
