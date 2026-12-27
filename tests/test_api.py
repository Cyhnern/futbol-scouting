import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pyodbc
from app import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.client = app.test_client()
        with self.client.session_transaction() as state:
            state['csrf_token'] = 'api-test-token'
        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value
        self.cursor.execute.return_value = self.cursor
        self.cursor.description = [(key,) for key in ('oyuncu_id', 'Ad', 'Piyasa_Degeri', 'Dogum_Tarihi', 'Genel_Not')]
        self.cursor.fetchall.return_value = [(313, 'Ali', Decimal('1200000.25'), date(2005, 1, 20), None)]
        self.cursor.fetchone.return_value = (Decimal('8.50'),)
        self.patch = patch('api.get_db_connection', return_value=self.connection)
        self.connect = self.patch.start()
        self.addCleanup(self.patch.stop)

    def post(self, **changes):
        body = dict(scout_id=1, oyuncu_id=313, puan='8.5', teknik_yorum='Teknik gözlem', mental_yorum='')
        body.update(changes)
        return self.client.post('/api/raporlar', json=body, headers={'X-CSRF-Token': 'api-test-token'})

    def test_player_filters_are_parameters_and_values_are_portable_json(self):
        response = self.client.get('/api/oyuncular?mevki=Sol+Bek&max_yas=23&max_deger=2000000.25')
        self.assertEqual(response.status_code, 200)
        row = response.json['data'][0]
        self.assertEqual(row['Piyasa_Degeri'], '1200000.25')
        self.assertEqual(row['Dogum_Tarihi'], '2005-01-20')
        self.assertIsNone(row['Genel_Not'])
        sql, params = self.cursor.execute.call_args.args
        self.assertNotIn('Sol Bek', sql)
        self.assertEqual(params, ['Sol Bek', Decimal('2000000.25'), 23])

    def test_invalid_filters_never_open_database(self):
        for query in ('max_yas=abc', 'max_yas=-1', 'max_deger=NaN', 'max_deger=1.001'):
            response = self.client.get('/api/oyuncular?' + query)
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json['error']['code'], 'INVALID_FILTER')
        self.connect.assert_not_called()

    def test_zero_filter_is_applied(self):
        self.assertEqual(self.client.get('/api/oyuncular?max_deger=0').status_code, 200)
        self.assertEqual(self.cursor.execute.call_args.args[1], [Decimal('0')])

    def test_valid_report_calls_sql_and_commits(self):
        response = self.post()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['data'], {'oyuncu_id': 313, 'genel_not': '8.50'})
        self.assertEqual(self.cursor.execute.call_args.args[1], (1, 313, Decimal('8.5'), 'Teknik gözlem', None))
        self.connection.commit.assert_called_once()
        self.connection.rollback.assert_not_called()
        self.connection.close.assert_called_once()

    def test_invalid_report_values_are_rejected_before_sql(self):
        for body in ({'puan':'8.55'}, {'puan':'NaN'}, {'puan':'0'}, {'oyuncu_id':True},
                     {'oyuncu_id':1.5}, {'teknik_yorum':[]}, {'mental_yorum':123}):
            self.assertEqual(self.post(**body).status_code, 400, body)
        self.connect.assert_not_called()

    def test_csrf_and_json_content_type_are_required(self):
        response = self.client.post('/api/raporlar', json={'puan':'8.5'})
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json)
        response = self.client.post('/api/raporlar', data='not-json', headers={'X-CSRF-Token':'api-test-token'})
        self.assertEqual(response.status_code, 415)
        self.connect.assert_not_called()

    def test_database_failure_rolls_back_and_hides_details(self):
        self.cursor.execute.side_effect = pyodbc.Error('HYT00', 'internal SQL connection details')
        with self.assertLogs(app.logger, 'ERROR'):
            response = self.post()
        self.assertEqual(response.status_code, 503)
        self.assertNotIn('internal SQL', response.get_data(as_text=True))
        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()

    def test_unknown_reference_is_404_and_rolled_back(self):
        self.cursor.execute.side_effect = pyodbc.Error('42000', 'Oyuncu bulunamadı (50003)')
        self.assertEqual(self.post().status_code, 404)
        self.connection.rollback.assert_called_once()

    def test_missing_player_and_route_return_json_404(self):
        self.cursor.fetchall.return_value = []
        self.assertEqual(self.client.get('/api/oyuncular/313').status_code, 404)
        response = self.client.get('/api/bilinmeyen')
        self.assertEqual(response.status_code, 404)
        self.assertIn('error', response.json)

    def test_csrf_token_is_session_bound_and_not_cached(self):
        response = self.client.get('/api/csrf')
        self.assertEqual(response.json['csrf_token'], 'api-test-token')
        self.assertEqual(response.headers['Cache-Control'], 'no-store')

    def target_request(self, method, body=None, path='/api/transfer-hedefleri/9'):
        return self.client.open(path, method=method, json=body,
                                headers={'X-CSRF-Token': 'api-test-token'})

    def test_target_create_commits_and_returns_201(self):
        self.cursor.fetchone.return_value = (9,)
        response = self.target_request('POST', {'oyuncu_id':313, 'onerilen_bedel':'0', 'etiket':'Öncelikli'}, '/api/transfer-hedefleri')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.cursor.execute.call_args_list[0].args[1], (Decimal('0'), 'İzleniyor', 'Öncelikli', 313))
        self.connection.commit.assert_called_once()

    def test_target_patch_is_partial_parameterized_and_can_clear_values(self):
        response = self.target_request('PATCH', {'etiket':None, 'onerilen_bedel':'0'})
        self.assertEqual(response.status_code, 200)
        sql, params = self.cursor.execute.call_args_list[0].args
        self.assertIn('Onerilen_Bedel=?', sql)
        self.assertIn('Etiket=?', sql)
        self.assertNotIn('Durum=?', sql)
        self.assertEqual(params, (Decimal('0'), None, 9))
        self.connection.commit.assert_called_once()

    def test_target_invalid_payload_never_writes(self):
        for body in ({}, {'durum':'Bilinmeyen'}, {'oyuncu_id':1}, {'etiket':'x'*101},
                     {'onerilen_bedel':'-1'}, {'onerilen_bedel':'1.001'}, {'onerilen_bedel':True},
                     {'onerilen_bedel':'NaN'}, {'durum':None}, {'etiket':[]}, []):
            self.assertEqual(self.target_request('PATCH', body).status_code, 400, body)
        self.connect.assert_not_called()

    def test_target_writes_require_csrf(self):
        for method, path in [('POST','/api/transfer-hedefleri'), ('PATCH','/api/transfer-hedefleri/9'), ('DELETE','/api/transfer-hedefleri/9')]:
            self.assertEqual(self.client.open(path, method=method, json={}).status_code, 400)
        self.connect.assert_not_called()

    def test_target_missing_patch_and_delete_roll_back(self):
        self.cursor.fetchone.return_value = None
        for method in ('PATCH', 'DELETE'):
            self.assertEqual(self.target_request(method, {'durum':'İzleniyor'}).status_code, 404)
        self.assertEqual(self.connection.rollback.call_count, 2)
        self.connection.commit.assert_not_called()

    def test_target_delete_only_deletes_target(self):
        self.assertEqual(self.target_request('DELETE').status_code, 200)
        sql, params = self.cursor.execute.call_args.args
        self.assertIn('DELETE FROM Transfer_Hedefleri', sql)
        self.assertNotIn('DELETE FROM Oyuncular', sql)
        self.assertEqual(params, (9,))
        self.connection.commit.assert_called_once()

    def test_target_create_duplicate_and_missing_player(self):
        for existing, status in [((1,),409), (None,404)]:
            self.cursor.fetchone.side_effect = [None, existing]
            self.assertEqual(self.target_request('POST', {'oyuncu_id':313}, '/api/transfer-hedefleri').status_code, status)
        self.connection.commit.assert_not_called()

    def test_target_sql_errors_roll_back_and_hide_details(self):
        self.cursor.execute.side_effect = pyodbc.Error('HYT00', 'private SQL connection')
        for method in ('PATCH','DELETE'):
            with self.assertLogs(app.logger, 'ERROR'):
                response = self.target_request(method, {'durum':'Anlaşıldı'})
            self.assertEqual(response.status_code, 503)
            self.assertNotIn('private SQL', response.get_data(as_text=True))
        self.assertEqual(self.connection.rollback.call_count, 2)

    def test_target_out_of_range_id_never_opens_connection(self):
        for target in ('0', '2147483648'):
            self.assertEqual(self.target_request('DELETE', path='/api/transfer-hedefleri/'+target).status_code, 404)
        self.connect.assert_not_called()
