import os
from pathlib import Path
from .blocks import sync_dir


def open_book(directory, book):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    name = book.encode('utf-8')
    if not name or len(name) > 255:
        raise ValueError('卷号长度错误')
    catalog = root / 'book.id'
    if catalog.exists():
        if catalog.read_bytes() != name:
            raise ValueError('卷号不匹配')
    else:
        pending = root / 'book.new'
        with pending.open('wb') as file:
            file.write(name)
            file.flush()
            os.fsync(file.fileno())
        os.replace(pending, catalog)
        sync_dir(root)
    return root
