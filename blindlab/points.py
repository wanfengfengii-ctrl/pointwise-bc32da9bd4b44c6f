from .samples import WIDTH, checked_number


class ReadPoint:
    def __init__(self, revision, image):
        self.revision = revision
        self._image = image
        self.visits = []

    def page(self, number):
        start = checked_number(number) * WIDTH
        self.visits.append(number)
        return self._image[start:start + WIDTH]
