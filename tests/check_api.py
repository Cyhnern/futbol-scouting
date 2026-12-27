"""Gerçek SQL Server üzerinde JSON API; rapor ekleme yazması test sonunda geri alınır."""
from decimal import Decimal
from unittest.mock import patch

from app import app
from database import get_db_connection


class TestConnection:
    def __init__(self, connection):
        self.connection = connection

    def cursor(self):
        return self.connection.cursor()

    def commit(self):
        pass

    def rollback(self):
        self.connection.rollback()

    def close(self):
        pass


app.testing = True
conn = get_db_connection()
try:
    player = conn.execute('SELECT TOP 1 oyuncu_id FROM Oyuncular ORDER BY oyuncu_id').fetchone()[0]
    scout = conn.execute('SELECT TOP 1 scout_id FROM Scoutlar ORDER BY scout_id').fetchone()[0]
    before = conn.execute('SELECT COUNT(*) FROM Scout_Raporlari WHERE oyuncu_id=?', player).fetchone()[0]
    client = app.test_client()
    with patch('api.get_db_connection', return_value=TestConnection(conn)):
        csrf = client.get('/api/csrf').json['csrf_token']
        players = client.get('/api/oyuncular?max_yas=23')
        assert players.status_code == 200 and players.is_json
        assert all(row['Yas'] <= 23 for row in players.json['data'])
        assert client.get(f'/api/oyuncular/{player}').status_code == 200
        assert client.get('/api/transfer-hedefleri').status_code == 200
        assert client.get('/api/oyuncular?max_yas=abc').status_code == 400
        payload = dict(scout_id=scout, oyuncu_id=player, puan='9.5', teknik_yorum='API entegrasyon testi')
        assert client.post('/api/raporlar', json=payload).status_code == 400
        response = client.post('/api/raporlar', json=payload, headers={'X-CSRF-Token':csrf})
        assert response.status_code == 201, response.get_data(as_text=True)
        assert conn.execute('SELECT COUNT(*) FROM Scout_Raporlari WHERE oyuncu_id=?', player).fetchone()[0] == before + 1
        saved = conn.execute('SELECT Genel_Not FROM Oyuncular WHERE oyuncu_id=?', player).fetchone()[0]
        assert Decimal(response.json['data']['genel_not']) == saved
    print('PASS: JSON list/detail/targets, validated filters, CSRF and report procedure via API')
finally:
    conn.rollback()
    conn.close()
    print('API test writes rolled back.')
