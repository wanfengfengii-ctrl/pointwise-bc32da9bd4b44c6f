from .batch import apply


def load(runs, journal):
    images = runs.load()
    for number, changes in journal.after(len(images)):
        if number != len(images) + 1:
            raise ValueError('已确认版次不连续')
        previous = images[-1] if images else None
        images.append(apply(previous, changes))
    return images
