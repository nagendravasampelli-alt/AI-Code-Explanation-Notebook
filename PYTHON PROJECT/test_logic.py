import unittest
from notebook_app.logic import new_record, check_python, search_records, summary, update_record

class LogicTests(unittest.TestCase):
    def test_create_and_summary(self):
        r = new_record("Demo", "Learning", "Python", "Medium")
        self.assertEqual(r["status"], "Draft")
        self.assertEqual(summary([r])["total"], 1)
    def test_validation(self):
        with self.assertRaises(ValueError):
            new_record("", "Learning", "Python", "Low")
        with self.assertRaises(ValueError):
            new_record("Demo", "Learning", "Python", "Low", "2026-99-99")
    def test_syntax(self):
        self.assertTrue(check_python("print('hello')")["ok"])
        self.assertFalse(check_python("def broken(:")["ok"])
    def test_search(self):
        r = new_record("Array refactor", "Refactoring", "Python", "High")
        self.assertEqual(len(search_records([r], "array")), 1)
        self.assertEqual(len(search_records([r], "missing")), 0)
    def test_update(self):
        r = new_record("Demo", "Learning", "Python", "Low")
        self.assertEqual(update_record(r, status="Passed")["status"], "Passed")

if __name__ == "__main__": unittest.main()
