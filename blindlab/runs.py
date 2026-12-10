import os
from . import blocks
from .samples import COUNT, WIDTH

IMAGE = COUNT * WIDTH


class Runs:
    def __init__(self, root):
        self.root = root
        self.live = root / 'versions.run'

    def load(self):
        if not self.live.exists():
            return []
        data = blocks.read(self.live, b'RUN1')
        if len(data) % IMAGE:
            raise ValueError('历史版缺页')
        return [data[pos:pos + IMAGE] for pos in range(0, len(data), IMAGE)]

    def publish(self, images, cut):
        pending = self.root / 'versions.build'
        blocks.write(pending, b'RUN1', b''.join(images), lambda: cut('compact.half'))
        os.replace(pending, self.live)
        blocks.sync_dir(self.root)
