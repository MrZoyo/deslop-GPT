import sqlite3
import unittest
from contextlib import closing

from app import peak


class Stub:
    def __init__(self, answer):
        self.answer = answer
        self.queries = []

    def execute(self, query):
        self.queries.append(query)
        return self

    def fetchone(self):
        return (self.answer,)


class ReadingTests(unittest.TestCase):
    def test_query(self):
        db = Stub(14)
        self.assertEqual(peak(db), 14)
        self.assertEqual(db.queries, ["SELECT MAX(score) FROM readings"])

    def test_empty(self):
        self.assertIsNone(peak(Stub(None)))

    def test_negative(self):
        self.assertEqual(peak(Stub(-2)), -2)

    def test_real_table(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE readings(score INTEGER NOT NULL)")
            db.executemany("INSERT INTO readings VALUES (?)", [(-5,), (-2,), (-9,)])
            self.assertEqual(peak(db), -2)
