from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
import pyodbc
from datetime import date
from decimal import Decimal, InvalidOperation
import secrets
import hmac


def calculate_age(birth_date, today=None):
    if birth_date is None:
        return None
    today = today or date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))


AGE_SQL = "(DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE()) - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi) > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END)"

app = Flask(__name__)
app.jinja_env.filters['age'] = calculate_age
app.secret_key = 'futbol_scouting_gizli_anahtar_2026'

DB_CONFIG = {
    'driver': '{ODBC Driver 17 for SQL Server}',
    'server': r'localhost\SQLEXPRESS',
    'database': 'futbol_scouting_db',
    'trusted_connection': 'yes'
}


def get_db_connection():
    conn_str = (
        f"DRIVER={DB_CONFIG['driver']};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"Trusted_Connection={DB_CONFIG['trusted_connection']};"
    )
    return pyodbc.connect(conn_str)


def row_to_dict(cursor, row):
    if row is None:
        return None
    columns = [column[0] for column in cursor.description]
    return dict(zip(columns, row))


def rows_to_dicts(cursor, rows):
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in rows]
@app.route('/')
def index():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS toplam FROM Oyuncular")
        toplam_oyuncu = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) AS toplam FROM Takimlar")
        toplam_takim = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) AS toplam FROM Scoutlar")
        toplam_scout = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) AS toplam FROM Transfer_Hedefleri WHERE Durum = N'İzleniyor'")
        aktif_hedef = cursor.fetchone()[0]
        cursor.execute("""
            SELECT TOP 5 o.oyuncu_id, o.Ad, o.Soyad, m.Mevki_Adi, o.Piyarsa_Degeri,
                   (SELECT AVG(sr.Puan) FROM Scout_Raporlari sr WHERE sr.oyuncu_id=o.oyuncu_id) AS Genel_Not
            FROM Oyuncular o
            JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
            ORDER BY o.oyuncu_id DESC
        """)
        son_oyuncular = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('index.html',
                           toplam_oyuncu=toplam_oyuncu,
                           toplam_takim=toplam_takim,
                           toplam_scout=toplam_scout,
                           aktif_hedef=aktif_hedef,
                           son_oyuncular=son_oyuncular)


@app.route('/oyuncular')
def oyuncular():
    mevki = request.args.get('mevki', '')
    max_deger = request.args.get('max_deger', '')
    max_yas = request.args.get('max_yas', '')

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = """
            SELECT o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
                   m.Mevki_Adi, o.Piyarsa_Degeri, o.Sozlesme_Bitis,
                   (SELECT AVG(sr.Puan) FROM Scout_Raporlari sr WHERE sr.oyuncu_id=o.oyuncu_id) AS Genel_Not, t.Takim_Adi
            FROM Oyuncular o
            JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
            JOIN Takimlar t ON o.Takim_id = t.takim_id
            WHERE 1=1
        """
        params = []
        if mevki:
            query += " AND m.Mevki_Adi = ?"
            params.append(mevki)
        if max_deger:
            query += " AND o.Piyarsa_Degeri <= ?"
            params.append(max_deger)
        if max_yas:
            query += f" AND {AGE_SQL} <= ?"
            params.append(max_yas)
        query += " ORDER BY o.oyuncu_id"
        cursor.execute(query, params)
        oyuncular_listesi = rows_to_dicts(cursor, cursor.fetchall())
        cursor.execute("SELECT Mevki_Adi FROM Mevkiler ORDER BY Mevki_Adi")
        mevkiler = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('oyuncular.html',
                           oyuncular=oyuncular_listesi,
                           mevkiler=mevkiler,
                           secili_mevki=mevki,
                           secili_max_deger=max_deger,
                           secili_max_yas=max_yas)
@app.route('/oyuncu/<int:oyuncu_id>')
def oyuncu_detay(oyuncu_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT o.*, m.Mevki_Adi, t.Takim_Adi, u.Ulke_Adi
            FROM Oyuncular o
            JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
            JOIN Takimlar t ON o.Takim_id = t.takim_id
            JOIN Ulke u ON o.Uyruk_ulke_id = u.ulke_id
            WHERE o.oyuncu_id = ?
        """, (oyuncu_id,))
        row = cursor.fetchone()
        oyuncu = row_to_dict(cursor, row)
        if oyuncu:
            oyuncu['Genel_Not'] = cursor.execute(
                "SELECT AVG(Puan) FROM Scout_Raporlari WHERE oyuncu_id = ?", (oyuncu_id,)
            ).fetchone()[0]
        if not oyuncu:
            flash('Oyuncu bulunamadı.', 'error')
            return redirect(url_for('oyuncular'))
        cursor.execute("""
            SELECT sr.rapor_id, sr.Puan, sr.Teknik_Yorum, sr.Mental_Yorum, sr.Rapor_Tarihi,
                   s.Ad AS Scout_Ad, s.Soyad AS Scout_Soyad
            FROM Scout_Raporlari sr
            JOIN Scoutlar s ON sr.scout_id = s.scout_id
            WHERE sr.oyuncu_id = ?
            ORDER BY sr.Rapor_Tarihi DESC
        """, (oyuncu_id,))
        raporlar = rows_to_dicts(cursor, cursor.fetchall())
        cursor.execute("""
            SELECT mi.Calisma_Suresi, mi.Kosu_Mesafesi, mi.Pas_Yuzdesi,
                   mi.Ikili_Mucadele, mi.Kilit_Pas, mi.Gol, mi.Asist,
                   mac.Mac_Tarihi
            FROM Mac_Istatistikleri mi
            JOIN Maclar mac ON mi.mac_id = mac.mac_id
            WHERE mi.oyuncu_id = ?
            ORDER BY mac.Mac_Tarihi DESC
        """, (oyuncu_id,))
        istatistikler = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('oyuncu_detay.html',
                           oyuncu=oyuncu,
                           raporlar=raporlar,
                           istatistikler=istatistikler)


@app.route('/rapor-ekle', methods=['GET', 'POST'])
def rapor_ekle():
    conn = get_db_connection()
    try:
        if request.method == 'POST':
            scout_id = request.form.get('scout_id')
            oyuncu_id = request.form.get('oyuncu_id')
            puan = request.form.get('puan')
            teknik_yorum = request.form.get('teknik_yorum')
            mental_yorum = request.form.get('mental_yorum')
            if not scout_id or not oyuncu_id or not puan:
                flash('Lütfen zorunlu alanları doldurun.', 'error')
            else:
                try:
                    scout_id = int(scout_id)
                    oyuncu_id = int(oyuncu_id)
                    puan = float(puan)
                except ValueError:
                    flash('Geçersiz sayı formatı!', 'error')
                    return render_template('rapor_ekle.html',
                                           scoutlar=rows_to_dicts(conn.cursor(),
                                                                  conn.cursor().execute("SELECT scout_id, Ad, Soyad FROM Scoutlar ORDER BY Ad, Soyad").fetchall()),
                                           oyuncular=rows_to_dicts(conn.cursor(),
                                                                   conn.cursor().execute("SELECT oyuncu_id, Ad, Soyad FROM Oyuncular ORDER BY Ad, Soyad").fetchall()))
                cursor = conn.cursor()
                cursor.execute("EXEC sp_yeni_scout_raporu_ekle ?, ?, ?, ?, ?",
                               (scout_id, oyuncu_id, puan, teknik_yorum, mental_yorum))
                conn.commit()
                flash('Scout raporu başarıyla eklendi!', 'success')
                return redirect(url_for('oyuncu_detay', oyuncu_id=oyuncu_id))
        cursor = conn.cursor()
        cursor.execute("SELECT scout_id, Ad, Soyad FROM Scoutlar ORDER BY Ad, Soyad")
        scoutlar = rows_to_dicts(cursor, cursor.fetchall())
        cursor.execute("SELECT oyuncu_id, Ad, Soyad FROM Oyuncular ORDER BY Ad, Soyad")
        oyuncular_list = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('rapor_ekle.html', scoutlar=scoutlar, oyuncular=oyuncular_list)
@app.route('/transfer-hedefleri')
def transfer_hedefleri():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM v_transfer_hedefleri_detay
            ORDER BY Eklenme_Tarihi DESC
        """)
        hedefler = rows_to_dicts(cursor, cursor.fetchall())
        cursor.execute("""
            SELECT o.oyuncu_id, o.Ad, o.Soyad, t.Takim_Adi, m.Mevki_Adi
            FROM Oyuncular o
            JOIN Takimlar t ON t.takim_id=o.Takim_id
            JOIN Mevkiler m ON m.mevki_id=o.Mevki_id
            WHERE NOT EXISTS (SELECT 1 FROM Transfer_Hedefleri th WHERE th.oyuncu_id=o.oyuncu_id)
            ORDER BY o.Ad, o.Soyad, o.oyuncu_id
        """)
        uygun_oyuncular = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    token = session.setdefault('transfer_csrf', secrets.token_urlsafe(32))
    return render_template('transfer_hedefi.html', hedefler=hedefler,
                           uygun_oyuncular=uygun_oyuncular, csrf_token=token)


def validate_transfer_csrf():
    expected = session.get('transfer_csrf', '')
    supplied = request.form.get('csrf_token', '')
    if not expected or not hmac.compare_digest(expected.encode('utf-8'), supplied.encode('utf-8')):
        abort(400, description='Formun süresi dolmuş. Sayfayı yenileyip tekrar deneyin.')


@app.route('/transfer-hedefleri/ekle', methods=['POST'])
def transfer_hedefi_ekle():
    validate_transfer_csrf()
    try:
        oyuncu_id = int(request.form.get('oyuncu_id', ''))
        if not 0 < oyuncu_id <= 2147483647:
            raise ValueError
        etiket = request.form.get('etiket', '').strip()
        if len(etiket) > 100:
            raise ValueError
        bedel_text = request.form.get('onerilen_bedel', '').strip()
        bedel = Decimal(bedel_text) if bedel_text else None
        if bedel is not None and (not bedel.is_finite() or bedel < 0 or bedel > Decimal('9999999999999.99') or bedel != bedel.quantize(Decimal('0.01'))):
            raise ValueError
    except (ValueError, InvalidOperation):
        flash('Geçerli bir oyuncu, en fazla 100 karakterlik etiket ve negatif olmayan, en fazla iki ondalıklı bedel girin.', 'error')
        return redirect(url_for('transfer_hedefleri'))

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Transfer_Hedefleri (oyuncu_id, Onerilen_Bedel, Durum, Etiket)
            SELECT o.oyuncu_id, ?, N'İzleniyor', ? FROM Oyuncular o
            WHERE o.oyuncu_id=? AND NOT EXISTS (
                SELECT 1 FROM Transfer_Hedefleri th WITH (UPDLOCK, HOLDLOCK)
                WHERE th.oyuncu_id=o.oyuncu_id
            )
        """, (bedel, etiket or None, oyuncu_id))
        added = cursor.rowcount
        conn.commit()
        if added:
            flash('Oyuncu transfer hedeflerine eklendi.', 'success')
        else:
            flash('Oyuncu bulunamadı veya zaten transfer hedeflerinde.', 'error')
    except pyodbc.Error:
        conn.rollback()
        app.logger.exception('Transfer hedefi eklenemedi')
        flash('Transfer hedefi kaydedilemedi. Lütfen tekrar deneyin.', 'error')
    finally:
        conn.close()
    return redirect(url_for('transfer_hedefleri'))


@app.route('/transfer-hedefleri/<int:hedef_id>/cikar', methods=['POST'])
def transfer_hedefi_cikar(hedef_id):
    validate_transfer_csrf()
    if hedef_id > 2147483647:
        abort(404)
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM Transfer_Hedefleri WHERE hedef_id=?', (hedef_id,))
        removed = cursor.rowcount
        conn.commit()
        flash('Oyuncu transfer hedeflerinden çıkarıldı.' if removed else 'Transfer hedefi zaten çıkarılmış veya bulunamadı.',
              'success' if removed else 'error')
    except pyodbc.Error:
        conn.rollback()
        app.logger.exception('Transfer hedefi çıkarılamadı')
        flash('Transfer hedefi çıkarılamadı. Lütfen tekrar deneyin.', 'error')
    finally:
        conn.close()
    return redirect(url_for('transfer_hedefleri'))


@app.route('/kritik-sorgu')
def kritik_sorgu():
    secili_mevki = request.args.get('mevki', '')
    max_yas = request.args.get('max_yas', '')
    max_deger = request.args.get('max_deger', '')

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = f"""
            SELECT o.oyuncu_id, o.Ad, o.Soyad,
                   {AGE_SQL} AS Yas,
                   m.Mevki_Adi, o.Piyarsa_Degeri, o.Sozlesme_Bitis,
                   ROUND(AVG(sr.Puan), 2) AS Scout_Ortalama_Puan
            FROM Oyuncular o
            INNER JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
            LEFT JOIN Scout_Raporlari sr ON o.oyuncu_id = sr.oyuncu_id
            WHERE 1=1
        """
        params = []
        if secili_mevki:
            query += " AND m.Mevki_Adi = ?"
            params.append(secili_mevki)
        if max_yas:
            query += f" AND {AGE_SQL} <= ?"
            params.append(int(max_yas))
        if max_deger:
            query += " AND o.Piyarsa_Degeri <= ?"
            params.append(int(max_deger))
        query += """
            GROUP BY o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
                     m.Mevki_Adi, o.Piyarsa_Degeri, o.Sozlesme_Bitis
            ORDER BY Scout_Ortalama_Puan DESC
        """
        cursor.execute(query, params)
        sonuclar = rows_to_dicts(cursor, cursor.fetchall())

        cursor.execute("SELECT Mevki_Adi FROM Mevkiler ORDER BY Mevki_Adi")
        mevkiler = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('kritik_sorgu.html',
                           sonuclar=sonuclar,
                           mevkiler=mevkiler,
                           secili_mevki=secili_mevki,
                           secili_max_yas=max_yas,
                           secili_max_deger=max_deger)




@app.route('/ozel-sorgu', methods=['GET', 'POST'])
def ozel_sorgu():
    sonuclar = None
    kolonlar = None
    sorgu_metni = ''
    
    if request.method == 'POST':
        sorgu_metni = request.form.get('sorgu', '').strip()
        if sorgu_metni:
            conn = get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute(sorgu_metni)
                if cursor.description:
                    kolonlar = [column[0] for column in cursor.description]
                    rows = cursor.fetchall()
                    sonuclar = [dict(zip(kolonlar, row)) for row in rows]
                else:
                    conn.commit()
                    flash('Sorgu basarili calistirildi (etkilenen satir var).', 'success')
            except Exception as e:
                flash(f'Hata: {str(e)}', 'error')
            finally:
                conn.close()
    
    return render_template('ozel_sorgu.html', sonuclar=sonuclar, kolonlar=kolonlar, sorgu_metni=sorgu_metni)

@app.route('/scout-detay/<int:scout_id>')
def scout_detay(scout_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.scout_id, s.Ad, s.Soyad, s.Uzmanlik_Alani, t.Takim_Adi
            FROM Scoutlar s
            LEFT JOIN Takimlar t ON s.Takim_id = t.takim_id
            WHERE s.scout_id = ?
        """, (scout_id,))
        scout = row_to_dict(cursor, cursor.fetchone())
        
        if not scout:
            flash('Scout bulunamadı.', 'error')
            return redirect(url_for('scoutlar'))
        
        cursor.execute("""
            SELECT o.oyuncu_id, o.Ad, o.Soyad, m.Mevki_Adi,
                   sr.Puan, sr.Rapor_Tarihi, sr.Teknik_Yorum, sr.Mental_Yorum
            FROM Scout_Raporlari sr
            JOIN Oyuncular o ON sr.oyuncu_id = o.oyuncu_id
            JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
            WHERE sr.scout_id = ?
            ORDER BY sr.Rapor_Tarihi DESC
        """, (scout_id,))
        oyuncular_listesi = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('scout_detay.html', scout=scout, oyuncular=oyuncular_listesi)

@app.route('/scoutlar')
def scoutlar():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.scout_id, s.Ad, s.Soyad, s.Uzmanlik_Alani,
                   t.Takim_Adi,
                   COUNT(sr.rapor_id) AS Rapor_Sayisi,
                   ROUND(AVG(sr.Puan), 2) AS Ortalama_Puan
            FROM Scoutlar s
            LEFT JOIN Takimlar t ON s.Takim_id = t.takim_id
            LEFT JOIN Scout_Raporlari sr ON s.scout_id = sr.scout_id
            GROUP BY s.scout_id, s.Ad, s.Soyad, s.Uzmanlik_Alani, t.Takim_Adi
            ORDER BY s.scout_id
        """)
        scoutlar_listesi = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('scoutlar.html', scoutlar=scoutlar_listesi)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

