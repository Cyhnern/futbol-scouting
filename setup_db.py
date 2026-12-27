"""İlk kurulum: veritabanı zaten varsa hiçbir veriyi değiştirmeden durur."""
import pyodbc
from database import DB_CONFIG, get_db_connection, build_connection_string
from sql_runner import run_script, sql_folder

FILES = (
    "01_create_database.sql", "02_insert_seed_data.sql", "03_create_indexes.sql",
    "04_create_views.sql", "05_stored_procedures.sql", "06_triggers.sql",
)


def setup_database():
    base = sql_folder()
    # Dosyaların tamamını bağlantı kurmadan önce doğrula.
    scripts = [(name, (base / name).read_text(encoding="utf-8-sig")) for name in FILES]
    master = pyodbc.connect(build_connection_string('master'), autocommit=True, timeout=10)
    database = DB_CONFIG["database"]
    try:
        # Veritabanı adını SQL identifier olarak kaçır.
        quoted = "[" + database.replace("]", "]]") + "]"
        if master.execute("SELECT DB_ID(?)", database).fetchone()[0] is None:
            master.execute(f"CREATE DATABASE {quoted}")
        elif master.execute(f"SELECT COUNT(*) FROM {quoted}.sys.tables").fetchone()[0]:
            print(f"{database} zaten mevcut. Veriler degistirilmedi.")
            print("Guncel semaya gecmek icin: python update_labels.py")
            return
        else:
            print(f"{database} bos; yarim kalan kurulum tamamlaniyor.")
    finally:
        master.close()

    conn = get_db_connection()
    try:
        for name, sql in scripts:
            run_script(conn, sql, database)
            print(f"Hazir: {name}")
        conn.commit()
    except Exception:
        conn.rollback()
        print("Kurulum tamamlanamadi; tablo/veri islemleri geri alindi. Sorunu giderip komutu tekrar calistirin.")
        raise
    finally:
        conn.close()
    print(f"Kurulum tamamlandi: {DB_CONFIG['server']} / {database}")


if __name__ == "__main__":
    setup_database()
