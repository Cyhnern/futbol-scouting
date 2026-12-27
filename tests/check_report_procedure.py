"""Gerçek SQL Server'da saklı yordam, OUTPUT ve not tetikleyicisi; yazmalar geri alınır."""
from decimal import Decimal
import pyodbc
from app import ADD_REPORT_SQL, get_db_connection


def saved_score(cursor, player):
    return cursor.execute("SELECT Genel_Not FROM Oyuncular WHERE oyuncu_id=?", player).fetchone()[0]


def average(cursor, player):
    return cursor.execute("SELECT CAST(ROUND(AVG(Puan),2) AS DECIMAL(4,2)) FROM Scout_Raporlari WHERE oyuncu_id=?", player).fetchone()[0]


conn = get_db_connection()
try:
    cursor = conn.cursor()
    player = cursor.execute("SELECT TOP 1 oyuncu_id FROM Oyuncular ORDER BY oyuncu_id").fetchone()
    scout = cursor.execute("SELECT TOP 1 scout_id FROM Scoutlar ORDER BY scout_id").fetchone()
    if player is None or scout is None:
        raise SystemExit("ATLANDI: en az bir oyuncu ve bir scout gerekir.")
    player, scout = player[0], scout[0]

    count = "SELECT COUNT(*) FROM Scout_Raporlari WHERE oyuncu_id=?"
    before = cursor.execute(count, player).fetchone()[0]
    returned = cursor.execute(ADD_REPORT_SQL, (scout, player, Decimal("9.5"), "Test", None)).fetchone()[0]
    assert cursor.execute(count, player).fetchone()[0] == before + 1
    assert returned == saved_score(cursor, player) == average(cursor, player)

    cursor.execute("UPDATE Scout_Raporlari SET Puan=1 WHERE oyuncu_id=?", player)
    assert saved_score(cursor, player) == 1
    cursor.execute("DELETE FROM Scout_Raporlari WHERE oyuncu_id=?", player)
    assert saved_score(cursor, player) is None
    print("PASS: rapor ekleme, OUTPUT, düzeltme ve silme sonrası not")
finally:
    conn.rollback()
    conn.close()

for name, args in (("puan", (scout, player, Decimal("10.1"), None, None)),
                   ("scout", (-1, player, Decimal("5"), None, None)),
                   ("oyuncu", (scout, -1, Decimal("5"), None, None))):
    conn = get_db_connection()
    try:
        conn.cursor().execute(ADD_REPORT_SQL, args).fetchone()
        raise AssertionError(f"Geçersiz {name} kabul edildi")
    except pyodbc.Error:
        print("PASS: geçersiz", name, "reddedildi")
    finally:
        conn.rollback()
        conn.close()
