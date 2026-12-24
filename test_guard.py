import unittest
from datetime import datetime, timedelta, timezone
from calculator import estimate, usage, plan


class TestGuard(unittest.TestCase):
    def test_ai_accuracy(self):
        from assistant_api import answer

        result = answer(
            "What is my bill and daily budget?",
            [],
            {"total": 2694.80, "daily_allowance_kwh": 8}
        )

        self.assertIn("Rs 2,694.80", result)
        self.assertIn("8.00 kWh/day", result)
    def test_forecast(self):
        self.assertEqual(usage(12500, 12650, 10, 20, 200), (150, 15, 450, 2.5))
        self.assertEqual(usage(0, 201, 30, 0, 200)[2:], (201, 0))

    def test_invalid(self):
        for args in [(9, 8, 1, 1, 200), (0, 1, 0, 1, 200)]:
            with self.assertRaises(ValueError):
                usage(*args)
        with self.assertRaises(ValueError):
            estimate(150, "Protected", 5)

    def test_tariffs(self):
        self.assertEqual(estimate(150, "Protected", 2), (1704.50, 600))
        self.assertEqual(estimate(150, "Unprotected", 2), (4336.50, 600))
        self.assertEqual(estimate(200, "Protected", 1), (2355, 300))
        self.assertEqual(estimate(201, "Protected", 1), (6653.10, 350))

    def test_planner(self):
        self.assertEqual(plan([(1, 3), (.5, 2)], 2.5, .5), [90, 60])
        self.assertEqual(plan([(1, 2)], 1, 2), [0])

    def test_app(self):
        from streamlit.testing.v1 import AppTest
        today = datetime.now(timezone(timedelta(hours=5))).date()
        app = AppTest.from_file("app.py", default_timeout=25).run()
        app.toggle[0].set_value(False).run()
        app.number_input(key="prevFalse").set_value(12500)
        app.number_input(key="nowFalse").set_value(12650)
        app.date_input[0].set_value(today - timedelta(days=10))
        app.date_input[1].set_value(today + timedelta(days=20))
        app.run()
        app.selectbox[0].select("Protected")
        app.number_input(key="loadFalse").set_value(2.0)
        app.radio[0].set_value("Winter")
        app.multiselect[0].set_value(["Ceiling fan", "Room heater", "LED bulb"])
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["context"]["daily_allowance_kwh"], 2.5)
        self.assertEqual(app.session_state["context"]["total"], 18527.50)
        self.assertEqual(len(app.table[0].value), 2)

    def test_chat(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("app.py", default_timeout=25).run()
        with patch("assistant_api.answer", return_value="8 kWh") as mock:
            app.chat_input[0].set_value("What is my budget?").run()
            self.assertEqual(mock.call_args.args[2]["daily_allowance_kwh"], 8)
            self.assertEqual(len(app.session_state["history"]), 2)
        app.toggle[0].set_value(False).run()
        self.assertFalse(app.session_state["history"])
        with patch("assistant_api.answer", side_effect=TimeoutError):
            app.chat_input[0].set_value("What is a unit?").run()
            self.assertTrue(app.warning)
            self.assertFalse(app.exception)

    def test_roman_urdu(self):
        from assistant_api import answer

        result = answer(
            "Mera bill kitna hai aur roz kitne units use kar sakta hun?",
            [],
            {"total": 2694.80, "daily_allowance_kwh": 8}
        )

        self.assertIn("Rs 2,694.80", result)
        self.assertIn("8.00 kWh/day", result)
