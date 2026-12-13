import sqlite3
import unittest
from contextlib import closing

from app import peak


class ReadingTests(unittest.TestCase):
    def test_scores(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE readings(score INTEGER NOT NULL)")
            self.assertIsNone(peak(db))
            db.executemany("INSERT INTO readings VALUES (?)", [(-5,), (-2,), (-9,)])
            self.assertEqual(peak(db), -2)
