"""DATABASE klasöründeki .sql dosyalarını GO ayraçlarına bölerek çalıştırır."""
from pathlib import Path
import re


def sql_folder():
    here = Path(__file__).resolve().parent
    return here / "DATABASE" if (here / "DATABASE").is_dir() else here.parent / "DATABASE"


def run_script(conn, sql, database, on_result=None):
    # SQL dosyaları sabit proje veritabanını kullanır; ayardaki adla eşleştir.
    quoted = "[" + database.replace("]", "]]") + "]"
    sql = re.sub(r"(?im)^USE\s+futbol_scouting_db\s*;", lambda match: f"USE {quoted};", sql)
    for batch in re.split(r"^\s*GO\s*$", sql, flags=re.MULTILINE | re.IGNORECASE):
        if batch.strip():
            cursor = conn.execute(batch)
            # Bütün sonuçları tüket; yoksa sonraki komutların hatası gizli kalabilir.
            while True:
                if on_result is not None and cursor.description:
                    columns = [column[0] for column in cursor.description]
                    on_result(columns, cursor.fetchall())
                if cursor.nextset() is not True:
                    break
