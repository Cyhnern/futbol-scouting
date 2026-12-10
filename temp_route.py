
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
    
    return render_template('ozel_sorgu.html', 
                           sonuclar=sonuclar, 
                           kolonlar=kolonlar, 
                           sorgu_metni=sorgu_metni)

