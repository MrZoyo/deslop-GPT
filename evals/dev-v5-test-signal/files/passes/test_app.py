import unittest

from app import email_pass, print_pass


class PassTests(unittest.TestCase):
    def assert_invalid(self, operation, seat):
        with self.assertRaisesRegex(ValueError, "seat out of range"):
            operation(seat)

    def test_bad_print(self):
        for seat in (-42, -25, -9, -1, 0, 100, 101, 102, 110, 150):
            self.assert_invalid(print_pass, seat)

    def test_bad_email(self):
        for seat in (-42, -25, -9, -1, 0, 100, 101, 102, 110, 150):
            self.assert_invalid(email_pass, seat)

    def test_labels(self):
        self.assertEqual(print_pass(1), "P-1")
        self.assertEqual(print_pass(99), "P-99")
        self.assertEqual(email_pass(1), "E-1")
        self.assertEqual(email_pass(99), "E-99")
