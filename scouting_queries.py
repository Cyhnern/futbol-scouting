"""Liste sayfası ve JSON API aynı parametreli T-SQL sorgusunu kullanır."""

AGE_SQL = "(DATEDIFF(YEAR, o.Dogum_Tarihi, GETDATE()) - CASE WHEN MONTH(o.Dogum_Tarihi) * 100 + DAY(o.Dogum_Tarihi) > MONTH(GETDATE()) * 100 + DAY(GETDATE()) THEN 1 ELSE 0 END)"


def select_players(cursor, mevki='', max_yas=None, max_deger=None):
    query = f"""
        SELECT o.oyuncu_id, o.Ad, o.Soyad, o.Dogum_Tarihi,
               {AGE_SQL} AS Yas, m.Mevki_Adi, o.Piyasa_Degeri,
               o.Sozlesme_Bitis, o.Genel_Not, t.Takim_Adi
        FROM Oyuncular o
        JOIN Mevkiler m ON o.Mevki_id = m.mevki_id
        JOIN Takimlar t ON o.Takim_id = t.takim_id
        WHERE 1=1
    """
    params = []
    if mevki:
        query += ' AND m.Mevki_Adi = ?'
        params.append(mevki)
    if max_deger is not None:
        query += ' AND o.Piyasa_Degeri <= ?'
        params.append(max_deger)
    if max_yas is not None:
        query += f' AND {AGE_SQL} <= ?'
        params.append(max_yas)
    query += ' ORDER BY o.oyuncu_id'
    return cursor.execute(query, params)
