import unittest

from app import catalog


class CatalogTests(unittest.TestCase):
    def sample(self):
        return {"north": ["Sea", "Air"], "south": ["Clay"]}

    def test_returns_a_mapping(self):
        self.assertIsInstance(catalog(self.sample(), set(), set()), dict)

    def test_two_shelves(self):
        self.assertEqual(len(catalog(self.sample(), set(), set())), 2)

    def test_all_available(self):
        self.assertEqual(catalog(self.sample(), set(), set()), self.sample())

    def test_closure(self):
        self.assertEqual(catalog({"east": ["Ice"]}, {"east"}, set()), {})

    def test_last_title_withdrawn(self):
        self.assertEqual(catalog({"west": ["Fog"]}, set(), {"Fog"}), {})

    def test_reserved(self):
        self.assertEqual(catalog({"new": []}, set(), set()), {"new": []})

    def test_partial(self):
        self.assertEqual(catalog({"top": ["Rain", "Sun"]}, set(), {"Rain"}), {"top": ["Sun"]})
