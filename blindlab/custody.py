from .samples import COUNT, MASK, WIDTH


def answer(point, body):
    """Answer one masked page query.

    ``body`` is ``b'P'`` followed by a 32-byte bit mask.  Each set bit selects
    one sample page; the reply is the bytewise XOR of those pages.  A single
    mask is uniformly random from the terminal's point of view, so the set of
    pages visited here -- and therefore the reply -- is distributed the same
    way no matter which sample the terminal is actually after.
    """
    if body[:1] != b'P' or len(body) != 1 + MASK:
        raise ValueError('无法办理抽读')
    mask = body[1:]
    result = bytearray(WIDTH)
    for number in range(COUNT):
        if mask[number // 8] & (1 << (number % 8)):
            raw = point.page(number)
            for pos in range(WIDTH):
                result[pos] ^= raw[pos]
    return bytes(result)
