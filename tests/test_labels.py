import unittest
from datetime import date
from app import app, calculate_age


class LabelTests(unittest.TestCase):
    def test_birthday_boundary(self):
        self.assertEqual(calculate_age(date(2004, 12, 16), date(2026, 12, 15)), 21)
        self.assertEqual(calculate_age(date(2004, 12, 15), date(2026, 12, 15)), 22)
        self.assertEqual(calculate_age(date(2004, 12, 14), date(2026, 12, 15)), 22)
        self.assertEqual(calculate_age(date(2004, 2, 29), date(2027, 2, 28)), 22)
        self.assertIsNone(calculate_age(None))

    def test_score_boundaries_and_missing_report(self):
        with app.app_context():
            score = app.jinja_env.get_template("macros.html").module.score
            self.assertIn("Rapor yok", score(None))
            for value, color in ((0, "danger"), (6.9, "danger"), (7, "warning"), (8.4, "warning"), (8.5, "success"), (10, "success")):
                self.assertIn("text-" + color, score(value))

    def test_zero_bid_and_rejected_status(self):
        from datetime import datetime
        with app.test_request_context():
            from flask import render_template
            row = dict(hedef_id=1, oyuncu_id=340, Ad="Test", Soyad="Oyuncu", Mevki_Adi="Sol Bek", Piyarsa_Degeri=0,
                       Sozlesme_Bitis=None, Onerilen_Bedel=0, Durum="Vazgeçildi", Etiket=None, Eklenme_Tarihi=datetime.now())
            html = render_template("transfer_hedefi.html", hedefler=[row])
            self.assertIn("€ 0.00", html)
            self.assertIn("badge bg-secondary", html)
