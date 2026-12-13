import unittest

from app import Bulletin


class BulletinTests(unittest.TestCase):
    def test_review(self):
        for reject in (False, True):
            with self.subTest(reject=reject):
                paper = Bulletin("April")
                seen = []

                def review(draft):
                    seen.append((draft, paper.read()))
                    if reject:
                        raise ValueError("rejected")

                if reject:
                    with self.assertRaises(ValueError):
                        paper.publish("May", review)
                    self.assertEqual(paper.read(), "April")
                else:
                    paper.publish("May", review)
                    self.assertEqual(paper.read(), "May")
                self.assertEqual(seen, [("May", "April")])
