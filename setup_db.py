"""İlk kurulum: veritabanı zaten varsa hiçbir veriyi değiştirmeden durur."""
from pathlib import Path
import re
import pyodbc
from database import DB_CONFIG, get_db_connection, build_connection_string

FILES = (
    "01_create_database.sql", "02_insert_seed_data.sql", "03_create_indexes.sql",
    "04_create_views.sql", "05_stored_procedures.sql", "06_triggers.sql",
)


def setup_database():
    here = Path(__file__).resolve().parent
    base = here / "DATABASE" if (here / "DATABASE").is_dir() else here.parent / "DATABASE"
    # Dosyaların tamamını bağlantı kurmadan önce doğrula.
    scripts = [(name, (base / name).read_text(encoding="utf-8-sig")) for name in FILES]
    master = pyodbc.connect(build_connection_string('master'), autocommit=True, timeout=10)
    database = DB_CONFIG["database"]
    try:
        if master.execute("SELECT DB_ID(?)", database).fetchone()[0] is not None:
            print(f"{database} zaten mevcut. Veriler degistirilmedi.")
            print("Uygulamayi baslatin; etiket guncellemesi icin: python update_labels.py")
            return
        # Veritabanı adını SQL identifier olarak kaçır.
        quoted = "[" + database.replace("]", "]]") + "]"
        master.execute(f"CREATE DATABASE {quoted}")
    finally:
        master.close()

    conn = get_db_connection()
    try:
        for name, sql in scripts:
            # SQL dosyaları sabit proje veritabanını kullanır; ayarla eşleştir.
            sql = re.sub(r"(?im)^USE\s+futbol_scouting_db\s*;", lambda match: f"USE {quoted};", sql)
            for batch in re.split(r"^\s*GO\s*$", sql, flags=re.MULTILINE | re.IGNORECASE):
                if batch.strip():
                    conn.execute(batch)
            print(f"Hazir: {name}")
        conn.commit()
    except Exception:
        conn.rollback()
        print("Kurulum tamamlanamadi; tablo/veri islemleri geri alindi. Olusturulan veritabani kalabilir.")
        raise
    finally:
        conn.close()
    print(f"Kurulum tamamlandi: {DB_CONFIG['server']} / {database}")


if __name__ == "__main__":
    setup_database()
