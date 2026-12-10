import struct

COUNT = 256
FORM = struct.Struct('<24h')
WIDTH = FORM.size
MASK = (COUNT + 7) // 8


def checked_number(number):
    if type(number) is not int or not 0 <= number < COUNT:
        raise ValueError('样号无效')
    return number


def page(raw):
    if not isinstance(raw, bytes) or len(raw) != WIDTH:
        raise ValueError('检测页须为48字节')
    return raw


def span(raw):
    values = FORM.unpack(page(raw))
    return max(values) - min(values)
