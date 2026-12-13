import unittest

from app import mix


class MixerTests(unittest.TestCase):
    def test_neutral_gain(self):
        self.assertEqual(mix(7, 3, live=True), 7)

    def test_active_gain(self):
        self.assertEqual(mix(7, -3, live=True, gain=-2), 13)
        self.assertEqual(mix(7, -3, live=False, gain=-2), 7)
