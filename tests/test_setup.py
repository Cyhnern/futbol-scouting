import unittest
from unittest.mock import MagicMock, patch
import setup_db


class SetupTests(unittest.TestCase):
    @patch("setup_db.get_db_connection")
    @patch("setup_db.pyodbc.connect")
    def test_existing_database_is_untouched(self, connect, get_connection):
        master = connect.return_value
        master.execute.return_value.fetchone.return_value = [1]
        setup_db.setup_database()
        self.assertEqual(master.execute.call_count, 1)
        get_connection.assert_not_called()
        master.close.assert_called_once()

    @patch("setup_db.get_db_connection")
    @patch("setup_db.pyodbc.connect")
    def test_first_setup_runs_all_files(self, connect, get_connection):
        master = connect.return_value
        master.execute.return_value.fetchone.return_value = [None]
        conn = get_connection.return_value
        setup_db.setup_database()
        statements = [call.args[0] for call in conn.execute.call_args_list]
        self.assertTrue(any("CREATE TABLE Oyuncular" in sql for sql in statements))
        self.assertTrue(any("CREATE PROCEDURE sp_yeni_scout_raporu_ekle" in sql for sql in statements))
        self.assertTrue(any("CREATE OR ALTER TRIGGER" in sql for sql in statements))
        self.assertFalse(any("DROP DATABASE" in str(call) for call in master.execute.call_args_list))
        conn.commit.assert_called_once()
        conn.rollback.assert_not_called()
        conn.close.assert_called_once()

    @patch("setup_db.get_db_connection")
    @patch("setup_db.pyodbc.connect")
    def test_failed_setup_rolls_back(self, connect, get_connection):
        connect.return_value.execute.return_value.fetchone.return_value = [None]
        conn = get_connection.return_value
        conn.execute.side_effect = RuntimeError("test SQL failure")
        with self.assertRaises(RuntimeError):
            setup_db.setup_database()
        conn.rollback.assert_called_once()
        conn.commit.assert_not_called()
        conn.close.assert_called_once()
