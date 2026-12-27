"""DATABASE klasöründeki .sql dosyalarını GO ayraçlarına bölerek çalıştırır."""
from pathlib import Path
import re


def sql_folder():
    here = Path(__file__).resolve().parent
    return here / "DATABASE" if (here / "DATABASE").is_dir() else here.parent / "DATABASE"


def run_script(conn, sql, database):
    # SQL dosyaları sabit proje veritabanını kullanır; ayardaki adla eşleştir.
    quoted = "[" + database.replace("]", "]]") + "]"
    sql = re.sub(r"(?im)^USE\s+futbol_scouting_db\s*;", lambda match: f"USE {quoted};", sql)
    for batch in re.split(r"^\s*GO\s*$", sql, flags=re.MULTILINE | re.IGNORECASE):
        if batch.strip():
            cursor = conn.execute(batch)
            # Bütün sonuçları tüket; yoksa sonraki komutların hatası gizli kalabilir.
            while cursor.nextset() is True:
                pass
