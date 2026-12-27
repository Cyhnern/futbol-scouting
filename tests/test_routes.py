import unittest
from decimal import Decimal
from unittest.mock import MagicMock, patch
import pyodbc
from app import app


class FakeCursor:
    """Sorguya göre küçük, sabit sonuçlar döndürür."""
    def __init__(self, log, fail):
        self.log, self.fail, self.description, self.rows = log, fail, None, []

    def execute(self, sql, params=()):
        self.log.append((sql, tuple(params)))
        if "sp_yeni_scout_raporu_ekle" in sql:
            if self.fail:
                raise pyodbc.Error("42000", "Scout bulunamadı.")
            names, self.rows = ["Yeni_Genel_Not"], [(Decimal("8.50"),)]
        elif "FROM Scoutlar" in sql:
            names, self.rows = ["scout_id", "Ad", "Soyad", "Takim_Adi"], [(1, "Ayşe", "Kaya", "A")]
        elif "SELECT o.oyuncu_id, o.Ad, o.Soyad, t.Takim_Adi" in sql:
            names, self.rows = ["oyuncu_id", "Ad", "Soyad", "Takim_Adi"], [(2, "Ali", "Demir", "B")]
        else:
            names, self.rows = ["x", "x"], []
        self.description = [(name,) for name in names]
        return self

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchmany(self, size):
        return [(1, 2)]


class RouteTests(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.log = []
        self.fail = False
        self.conn = MagicMock()
        self.conn.cursor.side_effect = lambda: FakeCursor(self.log, self.fail)
        patcher = patch("app.get_db_connection", return_value=self.conn)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.client = app.test_client()
        with self.client.session_transaction() as session:
            session["csrf_token"] = "belirtec"

    def report(self, **changes):
        form = dict(csrf_token="belirtec", scout_id="1", oyuncu_id="2", puan="8.5",
                    teknik_yorum="Uzun yorum", mental_yorum="")
        form.update(changes)
        return self.client.post("/rapor-ekle", data=form)

    def procedure_calls(self):
        return [params for sql, params in self.log if "sp_yeni_scout_raporu_ekle" in sql]

    def test_valid_report_is_committed(self):
        for score in ("1", "8.5", "10"):
            self.assertEqual(self.report(puan=score).status_code, 302)
        self.assertEqual(self.procedure_calls()[1], (1, 2, Decimal("8.5"), "Uzun yorum", None))
        self.assertEqual(self.conn.commit.call_count, 3)

    def test_invalid_report_keeps_form_and_never_reaches_sql(self):
        for score in ("", "abc", "0", "10.1", "NaN", "Infinity", "8.55"):
            response = self.report(puan=score)
            self.assertEqual(response.status_code, 200, score)
            self.assertIn("Uzun yorum", response.get_data(as_text=True))
            self.assertIn('value="2" selected', response.get_data(as_text=True))
        self.assertEqual(self.report(scout_id="").status_code, 200)
        self.assertEqual(self.procedure_calls(), [])
        self.conn.commit.assert_not_called()

    def test_database_error_rolls_back(self):
        self.fail = True
        with self.assertLogs(app.logger, "ERROR"):
            response = self.report()
        self.assertEqual(response.status_code, 200)
        self.assertIn("Rapor kaydedilemedi", response.get_data(as_text=True))
        self.conn.rollback.assert_called_once()
        self.conn.commit.assert_not_called()

    def test_report_requires_csrf(self):
        self.assertEqual(self.report(csrf_token="").status_code, 400)
        self.assertEqual(self.log, [])

    def test_bad_filters_show_message(self):
        for path in ("/oyuncular", "/kritik-sorgu"):
            for query in ("max_yas=abc", "max_yas=1.5", "max_deger=x", "max_deger=NaN"):
                response = self.client.get(f"{path}?{query}")
                self.assertEqual(response.status_code, 200)
                self.assertIn("filtre uygulanmadı", response.get_data(as_text=True))
            self.assertEqual(self.client.get(f"{path}?max_deger=1.5").status_code, 200)

    def test_left_back_scenario_uses_course_conditions(self):
        self.assertEqual(self.client.get("/kritik-sorgu?senaryo=sol_bek").status_code, 200)
        sql, params = self.log[0]
        self.assertEqual(params, ("Sol Bek",))
        for condition in ("< 23", "Piyasa_Degeri < 2000000", "HAVING AVG(sr.Puan) > 8.5"):
            self.assertIn(condition, sql)

    def test_sql_lab_is_closed_by_default_and_never_commits(self):
        with patch.dict("os.environ"):
            import os
            os.environ.pop("ENABLE_SQL_LAB", None)
            self.assertEqual(self.client.get("/ozel-sorgu").status_code, 404)
        with patch.dict("os.environ", {"ENABLE_SQL_LAB": "true"}):
            self.assertEqual(self.client.post("/ozel-sorgu", data={"sorgu": "SELECT 1"}).status_code, 400)
            html = self.client.post("/ozel-sorgu", data={"sorgu": "SELECT 1 x, 2 x", "csrf_token": "belirtec"}).get_data(as_text=True)
            self.assertIn("<td>1</td><td>2</td>", html)
        self.conn.commit.assert_not_called()
        self.conn.rollback.assert_called()
