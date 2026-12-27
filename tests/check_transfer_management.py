"""Gerçek SQL Server ile ekle/çıkar akışı; tüm test yazmaları rollback ile geri alınır."""
from unittest.mock import patch
from app import app, get_db_connection


class TransactionConnection:
    def __init__(self, connection):
        self.connection = connection

    def cursor(self):
        return self.connection.cursor()

    def commit(self):
        pass  # Route commit'leri test boyunca ertelenir.

    def rollback(self):
        self.connection.rollback()

    def close(self):
        pass


app.testing = True
conn = get_db_connection()
try:
    cursor = conn.cursor()
    total_players = cursor.execute('SELECT COUNT(*) FROM Oyuncular').fetchone()[0]
    first = cursor.execute('SELECT TOP 1 oyuncu_id FROM Oyuncular ORDER BY oyuncu_id').fetchone()
    if first is None:
        raise SystemExit('ATLANDI: Oyuncular tablosu boş; bu kontrol en az bir oyuncu ister.')
    player = first[0]
    cursor.execute('UPDATE Oyuncular SET Sozlesme_Bitis=DATEADD(DAY,1,CAST(GETDATE() AS DATE)) WHERE oyuncu_id=?', player)
    cursor.execute('DELETE FROM Transfer_Hedefleri WHERE oyuncu_id=?', player)
    client = app.test_client()
    with patch('app.get_db_connection', return_value=TransactionConnection(conn)):
        assert client.get('/transfer-hedefleri').status_code == 200
        with client.session_transaction() as session:
            token = session['csrf_token']
        form = dict(csrf_token=token, oyuncu_id=str(player), onerilen_bedel='0', etiket='Manuel test hedefi')
        assert client.post('/transfer-hedefleri/ekle', data={**form, 'csrf_token': ''}).status_code == 400
        assert client.post('/transfer-hedefleri/ekle', data={**form, 'csrf_token': 'geçersiz'}).status_code == 400
        for invalid in ('-1', 'NaN', 'Infinity', '1.001', '10000000000000', 'abc'):
            assert client.post('/transfer-hedefleri/ekle', data={**form, 'onerilen_bedel': invalid}).status_code == 302
        assert cursor.execute('SELECT COUNT(*) FROM Transfer_Hedefleri WHERE oyuncu_id=?', player).fetchone()[0] == 0
        assert client.post('/transfer-hedefleri/ekle', data={**form,'oyuncu_id':'99999999999999999999'}).status_code == 302
        assert client.post('/transfer-hedefleri/ekle', data=form).status_code == 302
        row = cursor.execute('SELECT hedef_id, Onerilen_Bedel, Durum, Etiket FROM Transfer_Hedefleri WHERE oyuncu_id=?', player).fetchone()
        assert row and row[1] == 0 and row[2] == 'İzleniyor' and row[3] == form['etiket']
        target = row[0]
        assert client.post('/transfer-hedefleri/ekle', data=form).status_code == 302
        assert cursor.execute('SELECT COUNT(*) FROM Transfer_Hedefleri WHERE oyuncu_id=?', player).fetchone()[0] == 1
        assert client.get(f'/transfer-hedefleri/{target}/cikar').status_code == 405
        assert client.post(f'/transfer-hedefleri/{target}/cikar', data={'csrf_token':token}).status_code == 302
        assert cursor.execute('SELECT COUNT(*) FROM Transfer_Hedefleri WHERE oyuncu_id=?', player).fetchone()[0] == 0
        # Scout raporu Genel_Not alanını güncelleyebilir; çıkarılan hedef geri gelmemeli.
        cursor.execute('UPDATE Oyuncular SET Genel_Not=Genel_Not WHERE oyuncu_id=?', player)
        cursor.execute('UPDATE Oyuncular SET Sozlesme_Bitis=Sozlesme_Bitis WHERE oyuncu_id=?', player)
        assert cursor.execute('SELECT COUNT(*) FROM Transfer_Hedefleri WHERE oyuncu_id=?', player).fetchone()[0] == 0
        assert cursor.execute('SELECT COUNT(*) FROM Oyuncular').fetchone()[0] == total_players
        assert client.post('/transfer-hedefleri/ekle', data={**form,'onerilen_bedel':'','etiket':''}).status_code == 302
        row = cursor.execute('SELECT Onerilen_Bedel, Etiket FROM Transfer_Hedefleri WHERE oyuncu_id=?', player).fetchone()
        assert row[0] is None and row[1] is None
        print('PASS: add, duplicate, remove, player preservation, re-add, optional values, validation, CSRF, no trigger re-add')
finally:
    conn.rollback()
    conn.close()
    print('Test changes rolled back.')
