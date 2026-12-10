from . import batch, blocks


class Journal:
    def __init__(self, root):
        self.root = root

    def entries(self):
        return sorted((int(p.stem), p) for p in self.root.glob('*.wal'))

    def append(self, revision, changes, cut):
        path = self.root / f'{revision:016d}.wal'
        blocks.write(path, b'BAT1', batch.encode(revision, changes), lambda: cut('batch.half'))
        blocks.sync_dir(self.root)
        cut('batch.durable')

    def after(self, revision):
        for number, path in self.entries():
            if number <= revision:
                continue
            data = blocks.read(path, b'BAT1', allow_short=True)
            if data is not None:
                stored, changes = batch.decode(data)
                if stored != number:
                    raise ValueError('日志版次错误')
                yield stored, changes

    def retire(self, through):
        for number, path in self.entries():
            if number <= through:
                path.unlink()
        blocks.sync_dir(self.root)
