def answer(point, body):
    if len(body) != 2 or body[:1] != b'P':
        raise ValueError('无法办理抽读')
    return point.page(body[1])
