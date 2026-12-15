"""Mevcut verileri koruyarak etiket görünümünü ve tetikleyiciyi günceller."""
from pathlib import Path
import re
from database import DB_CONFIG, get_db_connection


def update_labels():
    here = Path(__file__).resolve().parent
    database = here / "DATABASE" if (here / "DATABASE").is_dir() else here.parent / "DATABASE"
    conn = get_db_connection()
    try:
        for name in ("04_create_views.sql", "06_triggers.sql"):
            sql = (database / name).read_text(encoding="utf-8")
            quoted = '[' + DB_CONFIG['database'].replace(']', ']]') + ']'
            sql = re.sub(r'(?im)^USE\s+futbol_scouting_db\s*;', lambda match: f'USE {quoted};', sql)
            for batch in re.split(r"^\s*GO\s*$", sql, flags=re.MULTILINE | re.IGNORECASE):
                if batch.strip():
                    conn.execute(batch)
        conn.commit()
        print("Etiket görünümü ve tetikleyici güncellendi; mevcut veriler korundu.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    update_labels()
