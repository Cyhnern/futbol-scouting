from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
import pyodbc
from datetime import date
from decimal import Decimal, InvalidOperation
import secrets
import hmac
import os
from database import DB_CONFIG, get_db_connection


def calculate_age(birth_date, today=None):
    if birth_date is None:
        return None
    today = today or date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))


AGE_SQL = "(DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE()) - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi) > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END)"

app = Flask(__name__)
app.jinja_env.filters['age'] = calculate_age
app.secret_key = os.getenv('FLASK_SECRET_KEY') or secrets.token_hex(32)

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
        cursor.execute("SELECT COUNT(DISTINCT Takim_id) AS toplam FROM Oyuncular")
        toplam_takim = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) AS toplam FROM Scoutlar")
        toplam_scout = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) AS toplam FROM Transfer_Hedefleri WHERE Durum = N'İzleniyor'")
        aktif_hedef = cursor.fetchone()[0]
        cursor.execute("""
            SELECT TOP 5 o.oyuncu_id, o.Ad, o.Soyad, m.Mevki_Adi, o.Piyasa_Degeri,
                   o.Genel_Not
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
    max_yas, max_deger = parse_player_filters()

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = """
            SELECT o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
                   m.Mevki_Adi, o.Piyasa_Degeri, o.Sozlesme_Bitis,
                   o.Genel_Not, t.Takim_Adi
            FROM Oyuncular o
            JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
            JOIN Takimlar t ON o.Takim_id = t.takim_id
            WHERE 1=1
        """
        params = []
        if mevki:
            query += " AND m.Mevki_Adi = ?"
            params.append(mevki)
        if max_deger is not None:
            query += " AND o.Piyasa_Degeri <= ?"
            params.append(max_deger)
        if max_yas is not None:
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
                           secili_max_deger=request.args.get('max_deger', ''),
                           secili_max_yas=request.args.get('max_yas', ''))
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


def get_csrf_token():
    return session.setdefault('csrf_token', secrets.token_urlsafe(32))


def validate_csrf():
    expected = session.get('csrf_token', '')
    supplied = request.form.get('csrf_token', '')
    if not expected or not hmac.compare_digest(expected.encode('utf-8'), supplied.encode('utf-8')):
        abort(400, description='Formun süresi dolmuş. Sayfayı yenileyip tekrar deneyin.')


def parse_id(text):
    value = int(text or '')
    if not 0 < value <= 2147483647:
        raise ValueError
    return value


def parse_score(text):
    """1-10 arası, en fazla bir ondalıklı puan; veritabanındaki DECIMAL(3,1) ile aynı kural."""
    value = Decimal(text or '')
    if not value.is_finite() or not 1 <= value <= 10 or value != value.quantize(Decimal('0.1')):
        raise ValueError
    return value


def parse_player_filters():
    """Yaş ve değer filtrelerini okur; geçersiz filtre uyarıyla yok sayılır."""
    max_yas = max_deger = None
    yas_text = request.args.get('max_yas', '').strip()
    deger_text = request.args.get('max_deger', '').strip()
    if yas_text:
        try:
            max_yas = int(yas_text)
            if not 0 <= max_yas <= 150:
                raise ValueError
        except ValueError:
            max_yas = None
            flash('Yaş filtresi tam sayı olmalı; filtre uygulanmadı.', 'error')
    if deger_text:
        try:
            max_deger = Decimal(deger_text)
            if not max_deger.is_finite() or not 0 <= max_deger <= Decimal('9999999999999.99'):
                raise ValueError
        except (ValueError, InvalidOperation):
            max_deger = None
            flash('Piyasa değeri filtresi geçerli bir sayı olmalı; filtre uygulanmadı.', 'error')
    return max_yas, max_deger


# OUTPUT parametresi yerel değişkene alınır, sonra SELECT ile okunur.
ADD_REPORT_SQL = """
    SET NOCOUNT ON;
    DECLARE @yeni_not DECIMAL(4,2);
    EXEC sp_yeni_scout_raporu_ekle ?, ?, ?, ?, ?, @yeni_not OUTPUT;
    SELECT @yeni_not AS Yeni_Genel_Not;
"""


@app.route('/rapor-ekle', methods=['GET', 'POST'])
def rapor_ekle():
    if request.method == 'POST':
        validate_csrf()
    conn = get_db_connection()
    try:
        if request.method == 'POST':
            try:
                scout_id = parse_id(request.form.get('scout_id'))
                oyuncu_id = parse_id(request.form.get('oyuncu_id'))
                puan = parse_score(request.form.get('puan'))
            except (ValueError, InvalidOperation):
                flash('Scout ve oyuncu seçin; puan 1-10 arasında ve en fazla bir ondalıklı olmalı.', 'error')
            else:
                teknik_yorum = request.form.get('teknik_yorum', '').strip() or None
                mental_yorum = request.form.get('mental_yorum', '').strip() or None
                try:
                    yeni_not = conn.cursor().execute(
                        ADD_REPORT_SQL, (scout_id, oyuncu_id, puan, teknik_yorum, mental_yorum)
                    ).fetchone()[0]
                    conn.commit()
                    flash(f'Scout raporu eklendi. Oyuncunun yeni genel notu: {yeni_not:.2f}', 'success')
                    return redirect(url_for('oyuncu_detay', oyuncu_id=oyuncu_id))
                except pyodbc.Error:
                    conn.rollback()
                    app.logger.exception('Scout raporu eklenemedi')
                    flash('Rapor kaydedilemedi. Scout, oyuncu ve puanı kontrol edip tekrar deneyin.', 'error')
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.scout_id, s.Ad, s.Soyad, t.Takim_Adi
            FROM Scoutlar s JOIN Takimlar t ON t.takim_id = s.Takim_id
            ORDER BY s.Ad, s.Soyad, s.scout_id
        """)
        scoutlar = rows_to_dicts(cursor, cursor.fetchall())
        cursor.execute("""
            SELECT o.oyuncu_id, o.Ad, o.Soyad, t.Takim_Adi
            FROM Oyuncular o JOIN Takimlar t ON t.takim_id = o.Takim_id
            ORDER BY o.Ad, o.Soyad, o.oyuncu_id
        """)
        oyuncular_list = rows_to_dicts(cursor, cursor.fetchall())
    finally:
        conn.close()
    return render_template('rapor_ekle.html', scoutlar=scoutlar, oyuncular=oyuncular_list,
                           form=request.form, csrf_token=get_csrf_token())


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
    return render_template('transfer_hedefi.html', hedefler=hedefler,
                           uygun_oyuncular=uygun_oyuncular, csrf_token=get_csrf_token())


@app.route('/transfer-hedefleri/ekle', methods=['POST'])
def transfer_hedefi_ekle():
    validate_csrf()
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
    validate_csrf()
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
    senaryo = request.args.get('senaryo') == 'sol_bek'
    max_yas, max_deger = (None, None) if senaryo else parse_player_filters()
    if senaryo:
        secili_mevki = 'Sol Bek'

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = f"""
            SELECT o.oyuncu_id, o.Ad, o.Soyad,
                   {AGE_SQL} AS Yas,
                   m.Mevki_Adi, o.Piyasa_Degeri, o.Sozlesme_Bitis,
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
        if max_yas is not None:
            query += f" AND {AGE_SQL} <= ?"
            params.append(max_yas)
        if max_deger is not None:
            query += " AND o.Piyasa_Degeri <= ?"
            params.append(max_deger)
        if senaryo:  # QUERIES/critical_query_sol_bek.sql ile aynı koşullar
            query += f""" AND {AGE_SQL} < 23 AND o.Piyasa_Degeri < 2000000
                AND o.Sozlesme_Bitis BETWEEN CAST(GETDATE() AS DATE)
                    AND DATEADD(MONTH, 6, CAST(GETDATE() AS DATE))"""
        query += """
            GROUP BY o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
                     m.Mevki_Adi, o.Piyasa_Degeri, o.Sozlesme_Bitis
        """
        if senaryo:
            query += " HAVING AVG(sr.Puan) > 8.5"
        query += """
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
                           senaryo=senaryo,
                           secili_max_yas='' if senaryo else request.args.get('max_yas', ''),
                           secili_max_deger='' if senaryo else request.args.get('max_deger', ''))




# Serbest SQL ekranı yalnız ENABLE_SQL_LAB=true iken açılır (ders sunumu için).
# Değişiklikler geri alınır, ancak tek başına güvenlik sınırı değildir: gerçek koruma
# için uygulamayı kısıtlı yetkili bir SQL hesabıyla çalıştırın.
SQL_LAB_MAX_ROWS = 500


@app.route('/ozel-sorgu', methods=['GET', 'POST'])
def ozel_sorgu():
    if os.getenv('ENABLE_SQL_LAB', 'false').lower() not in ('true', 'yes', '1'):
        abort(404)
    sonuclar = kolonlar = None
    sorgu_metni = ''
    if request.method == 'POST':
        validate_csrf()
        sorgu_metni = request.form.get('sorgu', '').strip()
        if sorgu_metni:
            conn = get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute(sorgu_metni)
                if cursor.description:
                    kolonlar = [column[0] for column in cursor.description]
                    sonuclar = [tuple(row) for row in cursor.fetchmany(SQL_LAB_MAX_ROWS)]
                else:
                    flash('Komut çalıştı ancak bu ekranda değişiklikler kaydedilmez, geri alındı.', 'warning')
            except pyodbc.Error as e:
                flash(f'Hata: {e}', 'error')
            finally:
                conn.rollback()
                conn.close()
    return render_template('ozel_sorgu.html', sonuclar=sonuclar, kolonlar=kolonlar,
                           sorgu_metni=sorgu_metni, csrf_token=get_csrf_token())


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
    app.run(debug=os.getenv('FLASK_DEBUG', '0') == '1', host='127.0.0.1', port=5000)

