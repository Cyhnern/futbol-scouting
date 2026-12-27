"""Mevcut kurulumu, kayıtları silmeden güncel şemaya taşır."""
from database import DB_CONFIG, get_db_connection
from sql_runner import run_script, sql_folder

FILES = ("07_upgrade_existing.sql", "04_create_views.sql",
         "05_stored_procedures.sql", "06_triggers.sql")


def update_labels():
    scripts = [(sql_folder() / name).read_text(encoding="utf-8-sig") for name in FILES]
    conn = get_db_connection()
    try:
        for sql in scripts:
            run_script(conn, sql, DB_CONFIG["database"])
        conn.commit()
        print("Şema, görünümler, prosedür ve tetikleyiciler güncellendi; kayıtlar silinmedi.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    update_labels()
