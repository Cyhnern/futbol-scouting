"""Mevcut arayüzün kullandığı JSON Web API; iş verileri SQL Server'dadır."""
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import hmac
import secrets

import pyodbc
from flask import Blueprint, abort, current_app, jsonify, request, session
from werkzeug.exceptions import HTTPException

from database import get_db_connection
from report_sql import ADD_REPORT_SQL
from scouting_queries import select_players
from validation import parse_id, parse_score
from transfer_rules import target_changes

api = Blueprint('api', __name__, url_prefix='/api')


def json_value(value):
    if isinstance(value, Decimal):
        return format(value, 'f')
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(item) for item in value]
    return value


def records(cursor):
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def error(message, status, code):
    return jsonify(error={'code': code, 'message': message}), status


def http_error(exc):
    if request.path.startswith('/api/'):
        return error(str(exc.description), exc.code, f'HTTP_{exc.code}')
    return exc


def register_api(app):
    app.register_blueprint(api)
    app.register_error_handler(HTTPException, http_error)


def require_csrf():
    expected = session.get('csrf_token', '')
    supplied = request.headers.get('X-CSRF-Token', '')
    if not expected or not hmac.compare_digest(expected.encode(), supplied.encode()):
        abort(400, description='Formun süresi dolmuş. Sayfayı yenileyin.')


@api.get('/csrf')
def csrf():
    response = jsonify(csrf_token=session.setdefault('csrf_token', secrets.token_urlsafe(32)))
    response.headers['Cache-Control'] = 'no-store'
    return response


@api.get('/oyuncular')
def player_list():
    try:
        age_text = request.args.get('max_yas', '').strip()
        money_text = request.args.get('max_deger', '').strip()
        max_age = int(age_text) if age_text else None
        max_value = Decimal(money_text) if money_text else None
        if max_age is not None and not 0 <= max_age <= 150:
            raise ValueError
        if max_value is not None and (not max_value.is_finite() or not 0 <= max_value <= Decimal('9999999999999.99')
                                      or max_value != max_value.quantize(Decimal('0.01'))):
            raise ValueError
        position = request.args.get('mevki', '').strip()
        if len(position) > 50:
            raise ValueError
    except (ValueError, InvalidOperation):
        return error('Yaş 0-150 arasında tam sayı; bedel negatif olmayan, en fazla iki ondalıklı sayı olmalı.', 400, 'INVALID_FILTER')
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        select_players(cursor, position, max_age, max_value)
        data = records(cursor)
        return jsonify(data=json_value(data), count=len(data))
    except pyodbc.Error:
        current_app.logger.exception('Oyuncu API sorgusu başarısız')
        return error('Oyuncular alınamadı. Lütfen tekrar deneyin.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()


@api.get('/oyuncular/<int:oyuncu_id>')
def player_detail(oyuncu_id):
    if not 0 < oyuncu_id <= 2147483647:
        abort(404, description='Oyuncu bulunamadı.')
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM v_oyuncu_detay WHERE oyuncu_id=?', (oyuncu_id,))
        data = records(cursor)
        if not data:
            return error('Oyuncu bulunamadı.', 404, 'PLAYER_NOT_FOUND')
        return jsonify(data=json_value(data[0]))
    except pyodbc.Error:
        current_app.logger.exception('Oyuncu detay API sorgusu başarısız')
        return error('Oyuncu alınamadı.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()


@api.get('/transfer-hedefleri')
def target_list():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM v_transfer_hedefleri_detay ORDER BY Eklenme_Tarihi DESC')
        data = records(cursor)
        return jsonify(data=json_value(data), count=len(data))
    except pyodbc.Error:
        current_app.logger.exception('Transfer API sorgusu başarısız')
        return error('Transfer hedefleri alınamadı.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()


def target_row(cursor, target_id):
    cursor.execute('SELECT * FROM v_transfer_hedefleri_detay WHERE hedef_id=?', (target_id,))
    return records(cursor)[0]


@api.post('/transfer-hedefleri')
def add_target():
    require_csrf()
    body = request.get_json()
    try:
        values = target_changes(body, creating=True)
        player_id = parse_id(body.get('oyuncu_id'))
    except (ValueError, TypeError, InvalidOperation):
        return error('Oyuncu, bedel, durum veya etiket geçersiz.', 400, 'INVALID_TARGET')
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        row = cursor.execute('''
            SET NOCOUNT ON;
            INSERT INTO Transfer_Hedefleri (oyuncu_id, Onerilen_Bedel, Durum, Etiket)
            OUTPUT inserted.hedef_id
            SELECT o.oyuncu_id, ?, ?, ? FROM Oyuncular o
            WHERE o.oyuncu_id=? AND NOT EXISTS (
                SELECT 1 FROM Transfer_Hedefleri th WITH (UPDLOCK, HOLDLOCK)
                WHERE th.oyuncu_id=o.oyuncu_id
            )
        ''', (values['Onerilen_Bedel'], values['Durum'], values['Etiket'], player_id)).fetchone()
        if row is None:
            exists = cursor.execute('SELECT 1 FROM Oyuncular WHERE oyuncu_id=?', (player_id,)).fetchone()
            conn.rollback()
            return error('Oyuncu zaten hedeflerde.' if exists else 'Oyuncu bulunamadı.',
                         409 if exists else 404, 'TARGET_EXISTS' if exists else 'PLAYER_NOT_FOUND')
        data = target_row(cursor, row[0])
        conn.commit()
        return jsonify(data=json_value(data), message='Oyuncu transfer hedeflerine eklendi.'), 201
    except pyodbc.Error as exc:
        if conn is not None:
            conn.rollback()
        if '2601' in str(exc) or '2627' in str(exc):
            return error('Oyuncu zaten hedeflerde.', 409, 'TARGET_EXISTS')
        current_app.logger.exception('Transfer hedefi API ekleme işlemi geri alındı')
        return error('Transfer hedefi kaydedilemedi; işlem geri alındı.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()


@api.patch('/transfer-hedefleri/<int:target_id>')
def update_target(target_id):
    require_csrf()
    if not 0 < target_id <= 2147483647:
        abort(404, description='Transfer hedefi bulunamadı.')
    try:
        changes = target_changes(request.get_json())
    except (ValueError, TypeError, InvalidOperation):
        return error('En az bir geçerli bedel, durum veya etiket gönderin.', 400, 'INVALID_TARGET')
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # Column names come only from target_changes' fixed whitelist.
        assignments = ', '.join(f'{column}=?' for column in changes)
        row = cursor.execute(f'''SET NOCOUNT ON;
            UPDATE Transfer_Hedefleri SET {assignments}
            OUTPUT inserted.hedef_id WHERE hedef_id=?''', (*changes.values(), target_id)).fetchone()
        if row is None:
            conn.rollback()
            return error('Transfer hedefi bulunamadı.', 404, 'TARGET_NOT_FOUND')
        data = target_row(cursor, target_id)
        conn.commit()
        return jsonify(data=json_value(data), message='Transfer hedefi güncellendi.')
    except pyodbc.Error:
        if conn is not None:
            conn.rollback()
        current_app.logger.exception('Transfer hedefi API güncellemesi geri alındı')
        return error('Güncelleme yapılamadı; işlem geri alındı.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()


@api.delete('/transfer-hedefleri/<int:target_id>')
def delete_target(target_id):
    require_csrf()
    if not 0 < target_id <= 2147483647:
        abort(404, description='Transfer hedefi bulunamadı.')
    conn = None
    try:
        conn = get_db_connection()
        row = conn.cursor().execute('''SET NOCOUNT ON;
            DELETE FROM Transfer_Hedefleri OUTPUT deleted.hedef_id WHERE hedef_id=?''', (target_id,)).fetchone()
        if row is None:
            conn.rollback()
            return error('Transfer hedefi bulunamadı.', 404, 'TARGET_NOT_FOUND')
        conn.commit()
        return jsonify(data={'hedef_id': target_id}, message='Oyuncu hedeflerden çıkarıldı; oyuncu kaydı korundu.')
    except pyodbc.Error:
        if conn is not None:
            conn.rollback()
        current_app.logger.exception('Transfer hedefi API silmesi geri alındı')
        return error('Hedef çıkarılamadı; işlem geri alındı.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()


@api.post('/raporlar')
def add_report():
    require_csrf()
    if request.content_length and request.content_length > 1_000_000:
        abort(413, description='Rapor isteği çok büyük.')
    body = request.get_json()
    if not isinstance(body, dict):
        return error('JSON nesnesi gönderilmeli.', 400, 'INVALID_BODY')
    try:
        scout_id = parse_id(body.get('scout_id'))
        player_id = parse_id(body.get('oyuncu_id'))
        score = parse_score(body.get('puan'))
        comments = []
        for key in ('teknik_yorum', 'mental_yorum'):
            value = body.get(key)
            if value is None:
                value = ''
            if not isinstance(value, str) or len(value) > 10000:
                raise ValueError
            comments.append(value.strip() or None)
    except (ValueError, TypeError, InvalidOperation):
        return error('Geçerli scout/oyuncu kimliği, 1-10 arasında en fazla bir ondalıklı puan ve metin yorum gönderin.', 400, 'INVALID_REPORT')
    conn = None
    try:
        conn = get_db_connection()
        new_score = conn.cursor().execute(ADD_REPORT_SQL, (scout_id, player_id, score, *comments)).fetchone()[0]
        conn.commit()
        return jsonify(data=json_value({'oyuncu_id': player_id, 'genel_not': new_score}), message='Scout raporu kaydedildi.'), 201
    except pyodbc.Error as exc:
        if conn is not None:
            conn.rollback()
        if '50002' in str(exc) or '50003' in str(exc):
            return error('Scout veya oyuncu bulunamadı.', 404, 'REFERENCE_NOT_FOUND')
        if '50001' in str(exc):
            return error('Puan 1-10 arasında olmalı.', 400, 'INVALID_SCORE')
        current_app.logger.exception('Rapor API işlemi geri alındı')
        return error('Rapor kaydedilemedi; işlem geri alındı.', 503, 'DATABASE_UNAVAILABLE')
    finally:
        if conn is not None:
            conn.close()
