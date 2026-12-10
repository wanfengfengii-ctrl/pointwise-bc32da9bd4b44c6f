import struct

from .samples import MASK, checked_number

REV = struct.Struct('>Q')
TAG = b'P'


def request(book, revision):
    if type(revision) is not int or not 1 <= revision < 1 << 64:
        raise ValueError('版次不可用')
    return b'O' + REV.pack(revision) + book.encode('utf-8')


def bind(store, body):
    if body[:1] != b'O' or len(body) <= 1 + REV.size:
        raise ValueError('版次不可用')
    revision, = REV.unpack_from(body, 1)
    return store.open(body[1 + REV.size:].decode('utf-8'), revision)


def split_mask(number, random):
    """Split the unit vector of ``number`` into two uniformly random masks.

    Returns ``(first, second)`` with ``first ^ second`` equal to the unit
    vector of ``number``.  Drawing ``first`` uniformly and setting
    ``second = first ^ unit(number)`` makes each mask on its own uniform over
    every 256-bit string, so neither site can associate the mask it sees with
    a sample number -- and fresh coins per inspection keep the masks across a
    sequence of inspections independent of the chosen numbers too.
    """
    checked_number(number)
    first = random(MASK)
    if not isinstance(first, bytes) or len(first) != MASK:
        raise ValueError('终端随机字节不足')
    unit = bytearray(MASK)
    unit[number // 8] = 1 << (number % 8)
    second = bytes(left ^ right for left, right in zip(first, unit))
    return first, second


def query(mask):
    if not isinstance(mask, bytes) or len(mask) != MASK:
        raise ValueError('无法办理抽读')
    return TAG + mask
