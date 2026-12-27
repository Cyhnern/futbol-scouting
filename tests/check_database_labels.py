"""Canlı veritabanında işlem sonunda geri alınan entegrasyon kontrolü."""
from app import app, get_db_connection

conn = get_db_connection()
try:
    cursor = conn.cursor()
    first = cursor.execute("SELECT TOP 1 oyuncu_id FROM Oyuncular ORDER BY oyuncu_id").fetchone()
    if first is None:
        raise SystemExit("ATLANDI: Oyuncular tablosu boş; bu kontrol en az bir oyuncu ister.")
    player = first[0]
    # Tarih zaten altı ay sonrasıysa tetikleyici çalışmaz; önce aralık dışına al.
    cursor.execute("UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(YEAR,2,GETDATE()) WHERE oyuncu_id=?", player)
    # Mevcut hedefler sadece bu işlem içinde gizlenir; finally rollback hepsini geri getirir.
    cursor.execute("DELETE FROM Transfer_Hedefleri WHERE oyuncu_id=?", player)
    cursor.execute("UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(MONTH,6,CAST(GETDATE() AS DATE)) WHERE oyuncu_id=?", player)
    def label():
        rows = cursor.execute("SELECT Etiket FROM v_transfer_hedefleri_detay WHERE oyuncu_id=?", player).fetchall()
        assert len(rows) == 1, rows
        return rows[0][0]
    assert label() == "Sözleşmesi 6 Ay İçinde Bitecek"
    cursor.execute("UPDATE Oyuncular SET Genel_Not=Genel_Not WHERE oyuncu_id=?", player)
    assert label() == "Sözleşmesi 6 Ay İçinde Bitecek"
    cursor.execute("UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(MONTH,7,GETDATE()) WHERE oyuncu_id=?", player)
    assert label() is None
    cursor.execute("UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(DAY,-1,GETDATE()) WHERE oyuncu_id=?", player)
    assert label() == "Sözleşmesi Sona Ermiş"
    cursor.execute("UPDATE Oyuncular SET Sozlesme_Bitis=NULL WHERE oyuncu_id=?", player)
    assert label() is None
    cursor.execute("UPDATE Transfer_Hedefleri SET Etiket=N'Öncelikli Sol Bek' WHERE oyuncu_id=?", player)
    cursor.execute("UPDATE Oyuncular SET Sozlesme_Bitis=GETDATE() WHERE oyuncu_id=?", player)
    assert label() == "Öncelikli Sol Bek"
    print("PASS: six calendar months, duplicate prevention, renewal, expiry, unknown date, manual label")
finally:
    conn.rollback()
    conn.close()

app.testing = True
client = app.test_client()
conn = get_db_connection()
try:
    player = conn.execute("SELECT TOP 1 oyuncu_id FROM Oyuncular").fetchone()[0]
    first_scout = conn.execute("SELECT TOP 1 scout_id FROM Scoutlar").fetchone()
    if first_scout is None:
        raise SystemExit("ATLANDI: Scoutlar tablosu boş; sayfa kontrolü en az bir scout ister.")
    scout = first_scout[0]
finally:
    conn.close()
for path in ("/", "/oyuncular", f"/oyuncu/{player}", "/scoutlar", f"/scout-detay/{scout}", "/transfer-hedefleri", "/kritik-sorgu", "/kritik-sorgu?max_yas=23&max_deger=2000000", "/rapor-ekle"):
    response = client.get(path)
    assert response.status_code == 200, (path, response.status_code)
    print("PASS:", path)
