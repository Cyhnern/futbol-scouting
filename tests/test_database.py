import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch
import database


class ConnectionConfigTests(unittest.TestCase):
    def config(self, **changes):
        values = dict(database.DB_CONFIG)
        values.update(changes)
        return patch.dict(database.DB_CONFIG, values, clear=True)

    def test_windows_auth_remains_available(self):
        with self.config(trusted_connection='yes', username='', password=''):
            value = database.build_connection_string('master')
        self.assertIn('Trusted_Connection=yes;', value)
        self.assertIn('DATABASE={master};', value)
        self.assertNotIn('PWD=', value)

    def test_sql_auth_escapes_password_delimiters(self):
        with self.config(trusted_connection='no', username='sa', password='a;b}c', driver='{ODBC Driver 18 for SQL Server}', encrypt='yes'):
            value = database.build_connection_string()
        self.assertIn('DRIVER={ODBC Driver 18 for SQL Server};', value)
        self.assertIn('UID={sa};PWD={a;b}}c};', value)
        self.assertNotIn('Trusted_Connection=yes', value)

    def test_sql_auth_requires_credentials(self):
        with self.config(trusted_connection='no', username='sa', password=''):
            with self.assertRaises(ValueError):
                database.build_connection_string()

    def test_environment_defaults_to_sql_auth_when_user_is_set(self):
        with patch.dict(os.environ, {'DB_SERVER':'db,1433','DB_USER':'sa','DB_PASSWORD':'example','DB_DRIVER':'ODBC Driver 18 for SQL Server'}):
            # Isolated module execution leaves the app's imported config unchanged.
            with patch.dict(os.environ):
                os.environ.pop('DB_TRUSTED_CONNECTION', None)
                config = runpy.run_path(str(Path(database.__file__)))['DB_CONFIG']
        self.assertEqual(config['server'], 'db,1433')
        self.assertEqual(config['trusted_connection'], 'no')
