"""Gerçek SQL Server CRUD kanıtları; tüm yazmalar finally rollback ile geri alınır."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch
from app import app
from api import json_value
from database import get_db_connection

parser = argparse.ArgumentParser()
parser.add_argument('--output')
options = parser.parse_args()
evidence = []
conn = get_db_connection()


class TestConnection:
    def cursor(self): return conn.cursor()
    def commit(self): pass
    def close(self): pass
    def rollback(self): conn.rollback()


try:
    player = conn.execute('SELECT TOP 1 oyuncu_id FROM Oyuncular ORDER BY oyuncu_id').fetchone()[0]
    count = conn.execute('SELECT COUNT(*) FROM Oyuncular').fetchone()[0]
    conn.execute('DELETE FROM Transfer_Hedefleri WHERE oyuncu_id=?', player)
    client = app.test_client()
    with patch('api.get_db_connection', return_value=TestConnection()):
        csrf = client.get('/api/csrf').json['csrf_token']
        headers = {'X-CSRF-Token':csrf}
        response = client.post('/api/transfer-hedefleri', json={'oyuncu_id':player, 'onerilen_bedel':'0', 'etiket':'API CRUD testi'}, headers=headers)
        assert response.status_code == 201, response.json
        target = response.json['data']['hedef_id']
        evidence.append({'Test':'POST ekleme', 'HTTP':201, 'Bedel':response.json['data']['Onerilen_Bedel'], 'Sonuc':'GECTI'})
        response = client.patch(f'/api/transfer-hedefleri/{target}', json={'durum':'Teklif Yapıldı','onerilen_bedel':'1250000.50','etiket':'Güncel hedef'}, headers=headers)
        assert response.status_code == 200, response.json
        saved = conn.execute('SELECT Durum, Onerilen_Bedel, Etiket FROM Transfer_Hedefleri WHERE hedef_id=?', target).fetchone()
        assert saved[0] == 'Teklif Yapıldı' and str(saved[1]) == '1250000.50' and saved[2] == 'Güncel hedef'
        evidence.append({'Test':'PATCH güncelleme', 'HTTP':200, 'Durum':saved[0], 'Bedel':saved[1], 'Sonuc':'GECTI'})
        response = client.patch(f'/api/transfer-hedefleri/{target}', json={'etiket':None}, headers=headers)
        assert response.status_code == 200 and response.json['data']['Etiket'] is None
        assert response.json['data']['Durum'] == 'Teklif Yapıldı'
        for body in ({'durum':'Geçersiz'},{'onerilen_bedel':'1.001'}, {'oyuncu_id':2}):
            assert client.patch(f'/api/transfer-hedefleri/{target}', json=body, headers=headers).status_code == 400
        assert client.delete(f'/api/transfer-hedefleri/{target}').status_code == 400
        assert any(row['hedef_id']==target for row in client.get('/api/transfer-hedefleri').json['data'])
        assert client.delete(f'/api/transfer-hedefleri/{target}', headers=headers).status_code == 200
        assert conn.execute('SELECT COUNT(*) FROM Transfer_Hedefleri WHERE hedef_id=?',target).fetchone()[0] == 0
        assert conn.execute('SELECT COUNT(*) FROM Oyuncular').fetchone()[0] == count
        evidence.append({'Test':'DELETE hedef silme', 'HTTP':200, 'Oyuncu_Sayisi':count, 'Oyuncu_Korundu':True, 'Sonuc':'GECTI'})
        assert client.delete(f'/api/transfer-hedefleri/{target}', headers=headers).status_code == 404
        evidence.append({'Test':'Silinmiş hedef / CSRF / geçersiz veri', 'HTTP':'404 / 400 / 400', 'Sonuc':'GECTI'})
        # JavaScript kapalı HTML düzenleme yolu da aynı kuralları uygular.
        # 404 yolu test bağlantısının dış transaction'ını da geri aldığı için
        # başlangıçtaki olası hedefi bu yeni test transaction'ında gizle.
        conn.execute('DELETE FROM Transfer_Hedefleri WHERE oyuncu_id=?', player)
        target = conn.execute('''INSERT INTO Transfer_Hedefleri (oyuncu_id)
            OUTPUT inserted.hedef_id VALUES (?)''', player).fetchone()[0]
        with patch('app.get_db_connection', return_value=TestConnection()):
            response = client.post(f'/transfer-hedefleri/{target}/guncelle', data={
                'csrf_token':csrf, 'onerilen_bedel':'0', 'durum':'Vazgeçildi', 'etiket':'HTML test'})
            assert response.status_code == 302
            saved = conn.execute('SELECT Onerilen_Bedel,Durum FROM Transfer_Hedefleri WHERE hedef_id=?',target).fetchone()
            assert saved[0] == 0 and saved[1] == 'Vazgeçildi'
        evidence.append({'Test':'JavaScript kapalı HTML güncelleme', 'HTTP':302, 'Durum':saved[1], 'Sonuc':'GECTI'})
finally:
    conn.rollback()
    conn.close()
print(json.dumps(json_value(evidence), ensure_ascii=False, indent=2))
if options.output:
    Path(options.output).write_text(json.dumps(json_value(evidence), ensure_ascii=False, indent=2), encoding='utf-8')
