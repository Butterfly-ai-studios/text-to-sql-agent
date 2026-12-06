import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlagent.agent import TextToSqlAgent
from sqlagent.guard import UnsafeQueryError, guard


class GuardTest(unittest.TestCase):
    def test_select_passes_and_gets_limit(self):
        self.assertTrue(guard("SELECT * FROM orders").endswith("LIMIT 100"))

    def test_delete_is_blocked(self):
        with self.assertRaises(UnsafeQueryError):
            guard("DELETE FROM orders")

    def test_drop_is_blocked(self):
        with self.assertRaises(UnsafeQueryError):
            guard("SELECT * FROM orders; DROP TABLE orders")

    def test_oversized_limit_is_clamped(self):
        self.assertIn("LIMIT 100", guard("SELECT * FROM orders LIMIT 5000"))


class AgentTest(unittest.TestCase):
    def setUp(self):
        self.agent = TextToSqlAgent()

    def test_top_customer(self):
        result = self.agent.ask("Who is the top customer by money spent?")
        self.assertEqual(result["rows"][0]["name"], "Rahim Uddin")

    def test_revenue(self):
        result = self.agent.ask("What is the total revenue?")
        self.assertAlmostEqual(result["rows"][0]["revenue"], 305.47, places=2)

    def test_customer_count(self):
        result = self.agent.ask("How many customers are there?")
        self.assertEqual(result["rows"][0]["customers"], 4)


if __name__ == "__main__":
    unittest.main()
