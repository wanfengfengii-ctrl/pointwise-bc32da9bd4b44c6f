import struct

LENGTH = struct.Struct('>I')


def pack(body):
    return LENGTH.pack(len(body)) + body


def exact(sock, size):
    data = bytearray()
    while len(data) < size:
        part = sock.recv(size - len(data))
        if not part:
            raise EOFError('连接已关闭')
        data.extend(part)
    return bytes(data)


def receive(sock):
    head = exact(sock, LENGTH.size)
    size, = LENGTH.unpack(head)
    return head + exact(sock, size)
