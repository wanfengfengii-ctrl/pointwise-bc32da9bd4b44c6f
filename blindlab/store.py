from threading import Lock
from .batch import apply, encode
from .catalog import open_book
from .journal import Journal
from .points import ReadPoint
from .recovery import load
from .runs import Runs


class Store:
    def __init__(self, directory, book, cut=lambda phase: None):
        root = open_book(directory, book)
        self.book = book
        self.journal = Journal(root)
        self.runs = Runs(root)
        self.images = load(self.runs, self.journal)
        self.cut = cut
        self.writers = Lock()
        self.state = Lock()
        self.builders = Lock()

    def commit(self, changes):
        with self.writers:
            with self.state:
                revision = len(self.images) + 1
                previous = self.images[-1] if self.images else None
            encode(revision, changes)
            image = apply(previous, changes)
            self.journal.append(revision, changes, self.cut)
            with self.state:
                self.images.append(image)
            return revision

    def open(self, book, revision):
        with self.state:
            if book != self.book or not 1 <= revision <= len(self.images):
                raise ValueError('版次不可用')
            return ReadPoint(revision, self.images[revision - 1])

    def compact(self):
        with self.builders:
            with self.state:
                images = tuple(self.images)
            self.runs.publish(images, self.cut)
            self.journal.retire(len(images))
