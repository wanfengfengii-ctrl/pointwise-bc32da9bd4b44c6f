import struct

REV = struct.Struct('>Q')


def request(book, revision):
    if type(revision) is not int or not 1 <= revision < 1 << 64:
        raise ValueError('版次不可用')
    return b'O' + REV.pack(revision) + book.encode('utf-8')


def bind(store, body):
    if body[:1] != b'O' or len(body) <= 1 + REV.size:
        raise ValueError('版次不可用')
    revision, = REV.unpack_from(body, 1)
    return store.open(body[1 + REV.size:].decode('utf-8'), revision)
