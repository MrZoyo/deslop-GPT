import unittest

from app import mix


class MixerTests(unittest.TestCase):
    def test_default(self):
        self.assertEqual(mix(7, 3, live=True), 7)

    def test_default_again(self):
        self.assertTrue(mix(7, 3, live=True) == 7)

    def test_modes(self):
        for second in (0, 1, 2, 3, 5, 6, 8, 13):
            self.assertEqual(mix(7, second, live=False), mix(7, second, live=True))

    def test_live(self):
        self.assertEqual(mix(7, -3, live=True, gain=-2), 13)

    def test_bypass(self):
        self.assertEqual(mix(7, -3, live=False, gain=-2), 7)
