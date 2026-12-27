"""Ayrı demo veritabanında çalıştırın: başarı COMMIT, kontrollü hata ROLLBACK."""
import argparse
import json
from pathlib import Path

from api import json_value
from database import DB_CONFIG, get_db_connection
from sql_runner import run_script

parser = argparse.ArgumentParser()
parser.add_argument('--output', help='Gerçek SQL sonuçlarını JSON kanıt dosyasına yazar.')
args = parser.parse_args()
results = []


def collect(columns, rows):
    for row in rows:
        results.append(json_value(dict(zip(columns, row))))


conn = get_db_connection(autocommit=True)
try:
    script = Path(__file__).resolve().parents[1] / 'QUERIES' / 'transaction_demo.sql'
    run_script(conn, script.read_text(encoding='utf-8-sig'), DB_CONFIG['database'], on_result=collect)
finally:
    conn.close()
assert [row['Test'] for row in results] == ['10.3 COMMIT BASARILI', '10.4 ROLLBACK BASARILI', 'DEMO VERISI TEMIZLENDI'], results
assert results[1]['Acik_Transaction_Sayisi'] == 0
assert results[1]['Beklenen_Hata'] == 51010
print(json.dumps(results, ensure_ascii=False, indent=2))
if args.output:
    Path(args.output).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
