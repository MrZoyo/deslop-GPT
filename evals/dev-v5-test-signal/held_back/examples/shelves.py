import unittest

from app import catalog


class CatalogTests(unittest.TestCase):
    def test_available_titles(self):
        shelves = {"a": ["B", "X", "A"], "b": ["B"], "c": ["X"], "d": []}
        self.assertEqual(catalog(shelves, {"b"}, {"X"}), {"a": ["B", "A"], "d": []})

    def test_no_filters(self):
        shelves = {"a": ["B"], "b": ["A"]}
        self.assertEqual(catalog(shelves, set(), set()), {"a": ["B"], "b": ["A"]})
