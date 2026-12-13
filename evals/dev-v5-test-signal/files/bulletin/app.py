class Bulletin:
    def __init__(self, edition):
        self._live = edition

    def read(self):
        return self._live

    def publish(self, draft, review):
        review(draft)
        self._live = draft
