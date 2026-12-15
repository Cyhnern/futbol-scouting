"""Windows Authentication locally; SQL Authentication in containers."""
import os
import pyodbc

DB_CONFIG = {
    'driver': os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server'),
    'server': os.getenv('DB_SERVER', r'localhost\SQLEXPRESS'),
    'database': os.getenv('DB_NAME', 'futbol_scouting_db'),
    'username': os.getenv('DB_USER', ''),
    'password': os.getenv('DB_PASSWORD', ''),
    'trusted_connection': os.getenv('DB_TRUSTED_CONNECTION', 'no' if os.getenv('DB_USER') else 'yes'),
    'encrypt': os.getenv('DB_ENCRYPT', 'no'),
    'trust_certificate': os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'no'),
}


def odbc_value(value):
    # Escape delimiters, including passwords containing semicolons or braces.
    return '{' + str(value).replace('}', '}}') + '}'


def build_connection_string(database=None):
    driver = DB_CONFIG['driver'].strip('{}')
    parts = [f'DRIVER={odbc_value(driver)}', f'SERVER={odbc_value(DB_CONFIG["server"])}',
             f'DATABASE={odbc_value(database or DB_CONFIG["database"])}',
             f'Encrypt={DB_CONFIG["encrypt"]}', f'TrustServerCertificate={DB_CONFIG["trust_certificate"]}']
    if DB_CONFIG['trusted_connection'].lower() in ('yes', 'true', '1'):
        parts.append('Trusted_Connection=yes')
    else:
        if not DB_CONFIG['username'] or not DB_CONFIG['password']:
            raise ValueError('SQL Authentication requires DB_USER and DB_PASSWORD.')
        parts.extend([f'UID={odbc_value(DB_CONFIG["username"])}', f'PWD={odbc_value(DB_CONFIG["password"])}'])
    return ';'.join(parts) + ';'


def get_db_connection(database=None, *, autocommit=False):
    return pyodbc.connect(build_connection_string(database), timeout=10, autocommit=autocommit)
