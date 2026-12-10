import pyodbc
import os

BASE = r"C:\Users\Ceyhun\OneDrive\Masaüstü\veritabanilab\DATABASE"

FILES = [
    "01_create_database.sql",
    "02_insert_seed_data.sql",
    "03_create_indexes.sql",
    "04_create_views.sql",
    "05_stored_procedures.sql",
    "06_triggers.sql",
]

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=master;"
    "Trusted_Connection=yes;"
)

conn = pyodbc.connect(conn_str)
conn.autocommit = True
cursor = conn.cursor()

# Veritabani varsa sil ve yeniden olustur
cursor.execute("IF DB_ID('futbol_scouting_db') IS NOT NULL DROP DATABASE futbol_scouting_db")
print("Eski veritabani silindi (varsa).")

cursor.execute("CREATE DATABASE futbol_scouting_db")
print("Yeni veritabani olusturuldu: futbol_scouting_db")

# Veritabani ile baglanti kur
conn.close()
conn_str_db = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=futbol_scouting_db;"
    "Trusted_Connection=yes;"
)
conn = pyodbc.connect(conn_str_db)
conn.autocommit = True
cursor = conn.cursor()

for fname in FILES:
    path = os.path.join(BASE, fname)
    print(f"Calistiriliyor: {fname}")
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()

    batches = [b.strip() for b in sql.split("GO") if b.strip()]
    for batch in batches:
        cursor.execute(batch)

    print(f"Tamamlandi: {fname}")

cursor.close()
conn.close()
print("\nTum SQL dosyalari basariyla calistirildi!")
print("Veritabani: futbol_scouting_db")
print("Sunucu: localhost\\SQLEXPRESS")