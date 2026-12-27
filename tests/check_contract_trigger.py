"""Sözleşme tetikleyicisi: çok satırlı INSERT/UPDATE ve manuel çıkarma; rollback."""
import argparse
import json
from pathlib import Path
from database import get_db_connection

parser = argparse.ArgumentParser()
parser.add_argument('--output')
options = parser.parse_args()
results = []
conn = get_db_connection()
try:
    cursor = conn.cursor()
    players = [row[0] for row in cursor.execute('''SET NOCOUNT ON;
        DECLARE @NewPlayers TABLE (oyuncu_id INT);
        INSERT INTO Oyuncular (Ad,Soyad,Dogum_Tarihi,Uyruk_ulke_id,Takim_id,Mevki_id,Sozlesme_Bitis)
        OUTPUT inserted.oyuncu_id INTO @NewPlayers
        SELECT TOP 2 N'Trigger',N'Demo',Dogum_Tarihi,Uyruk_ulke_id,Takim_id,Mevki_id,
               DATEADD(MONTH,6,CAST(GETDATE() AS DATE)) FROM Oyuncular ORDER BY oyuncu_id;
        SELECT oyuncu_id FROM @NewPlayers ORDER BY oyuncu_id;''').fetchall()]
    assert len(players) == 2
    ids = tuple(players)
    def targets():
        return cursor.execute('SELECT oyuncu_id,Etiket FROM v_transfer_hedefleri_detay WHERE oyuncu_id IN (?,?) ORDER BY oyuncu_id', ids).fetchall()
    assert len(targets()) == 2 and all(row[1] == 'Sözleşmesi 6 Ay İçinde Bitecek' for row in targets())
    results.append({'Test':'Çok satırlı INSERT / tam 6 ay sınırı', 'Oyuncu':2, 'Hedef':2, 'Sonuc':'GECTI'})
    cursor.execute('UPDATE Oyuncular SET Sozlesme_Bitis=Sozlesme_Bitis WHERE oyuncu_id IN (?,?)', ids)
    assert len(targets()) == 2
    results.append({'Test':'Değişmeyen sözleşme / tekillik', 'Hedef':2, 'Sonuc':'GECTI'})
    cursor.execute('DELETE FROM Transfer_Hedefleri WHERE oyuncu_id IN (?,?)', ids)
    cursor.execute('UPDATE Oyuncular SET Genel_Not=Genel_Not WHERE oyuncu_id IN (?,?)', ids)
    assert not targets()
    results.append({'Test':'Manuel çıkarma + ilgisiz güncelleme', 'Hedef':0, 'Sonuc':'GECTI'})
    cursor.execute('UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(YEAR,2,GETDATE()) WHERE oyuncu_id IN (?,?)', ids)
    assert not targets()
    cursor.execute('UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(DAY,1,CAST(GETDATE() AS DATE)) WHERE oyuncu_id IN (?,?)', ids)
    assert len(targets()) == 2
    results.append({'Test':'Gerçek sözleşme değişimi / yeniden aday', 'Hedef':2, 'Sonuc':'GECTI'})
    cursor.execute('UPDATE Oyuncular SET Sozlesme_Bitis=NULL WHERE oyuncu_id IN (?,?)', ids)
    assert all(row[1] is None for row in targets())
    results.append({'Test':'Bilinmeyen tarih / görünüm etiketi', 'Etiket':None, 'Sonuc':'GECTI'})
finally:
    conn.rollback()
    conn.close()
print(json.dumps(results, ensure_ascii=False, indent=2))
if options.output:
    Path(options.output).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
