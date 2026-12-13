import unittest

from app import Bulletin


class Review:
    def __init__(self, paper, reject):
        self.paper = paper
        self.reject = reject
        self.events = []
        self.drafts = []
        self.calls = 0

    def __call__(self, draft):
        self.calls += 1
        self.drafts.append(draft)
        self.events.append((draft, self.paper.read()))
        if self.reject:
            raise ValueError("rejected")


class BulletinTests(unittest.TestCase):
    def test_success(self):
        paper = Bulletin("April")
        review = Review(paper, False)
        paper.publish("May", review)
        self.assertEqual(review.calls, 1)
        self.assertEqual(review.drafts, ["May"])
        self.assertEqual(review.events, [("May", "April")])
        self.assertEqual(paper.read(), "May")

    def test_failure(self):
        paper = Bulletin("April")
        review = Review(paper, True)
        with self.assertRaises(ValueError):
            paper.publish("May", review)
        self.assertEqual(review.calls, 1)
        self.assertEqual(review.drafts, ["May"])
        self.assertEqual(review.events, [("May", "April")])
        self.assertEqual(paper.read(), "April")
