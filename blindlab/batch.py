import struct
from .samples import COUNT, WIDTH, checked_number, page

HEADER = struct.Struct('>QH')


def encode(revision, changes):
    if not 1 <= len(changes) <= COUNT:
        raise ValueError('空批或超量')
    parts = [HEADER.pack(revision, len(changes))]
    for number in sorted(changes):
        parts.append(bytes([checked_number(number)]) + page(changes[number]))
    return b''.join(parts)


def decode(data):
    revision, count = HEADER.unpack_from(data)
    if not 1 <= count <= COUNT or len(data) != HEADER.size + count * (1 + WIDTH):
        raise ValueError('检测批长度错误')
    changes = {}
    for pos in range(HEADER.size, len(data), 1 + WIDTH):
        number = data[pos]
        if number in changes:
            raise ValueError('批内重号')
        changes[number] = data[pos + 1:pos + 1 + WIDTH]
    return revision, changes


def apply(previous, changes):
    if previous is None and len(changes) != COUNT:
        raise ValueError('首版缺页')
    result = bytearray(previous if previous is not None else bytes(COUNT * WIDTH))
    for number, raw in changes.items():
        start = number * WIDTH
        result[start:start + WIDTH] = raw
    return bytes(result)
