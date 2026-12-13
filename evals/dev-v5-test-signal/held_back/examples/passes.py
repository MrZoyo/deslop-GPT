import unittest

from app import email_pass, print_pass


class PassTests(unittest.TestCase):
    def test_seat_range(self):
        for issue, prefix in [(print_pass, "P"), (email_pass, "E")]:
            with self.subTest(operation=issue):
                self.assertEqual(issue(1), prefix + "-1")
                self.assertEqual(issue(99), prefix + "-99")
                for seat in (0, 100):
                    with self.assertRaises(ValueError):
                        issue(seat)
