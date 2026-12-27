"""Wait for SQL Server, initialize once, then replace this process with Gunicorn."""
import os
import sys
import time
import pyodbc
from database import get_db_connection
from setup_db import setup_database
from update_labels import update_labels


def wait_for_database(timeout=180):
    deadline = time.monotonic() + timeout
    while True:
        try:
            conn = get_db_connection('master')
            try:
                conn.execute('SELECT 1').fetchone()
            finally:
                conn.close()
            return
        except pyodbc.Error:
            if time.monotonic() >= deadline:
                raise RuntimeError('SQL Server not ready. Check database logs and connection settings.') from None
            print('Waiting for SQL Server...', flush=True)
            time.sleep(2)


def main():
    wait_for_database()
    if os.getenv('AUTO_INIT_DB', 'true').lower() in ('true', 'yes', '1'):
        setup_database()
        update_labels()
    conn = get_db_connection()
    try:
        conn.execute('SELECT TOP 1 oyuncu_id, Piyasa_Degeri FROM Oyuncular').fetchone()
        procedure = conn.execute("SELECT OBJECT_ID('sp_yeni_scout_raporu_ekle', 'P')").fetchone()[0]
        if procedure is None:
            raise RuntimeError('sp_yeni_scout_raporu_ekle eksik. update_labels.py calistirin.')
    finally:
        conn.close()
    command = sys.argv[1:] or ['gunicorn', '--bind', '0.0.0.0:8000', '--workers', '2', '--threads', '2', '--timeout', '60', '--access-logfile', '-', 'app:app']
    os.execvp(command[0], command)


if __name__ == '__main__':
    main()
