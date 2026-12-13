def peak(db):
    return db.execute("SELECT MAX(score) FROM readings").fetchone()[0]
