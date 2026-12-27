"""Rapor formu ve JSON API'nin ortak T-SQL yordam çağrısı."""

ADD_REPORT_SQL = """
    SET NOCOUNT ON;
    DECLARE @yeni_not DECIMAL(4,2);
    EXEC dbo.sp_yeni_scout_raporu_ekle ?, ?, ?, ?, ?, @yeni_not OUTPUT;
    SELECT @yeni_not AS Yeni_Genel_Not;
"""
