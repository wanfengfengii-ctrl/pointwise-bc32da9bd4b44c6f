import os
import struct
import zlib

PAGE = 4096
HEADER = struct.Struct('>4sQ')
CRC = struct.Struct('>I')


def sync_dir(root):
    fd = os.open(root, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write(path, tag, body, half):
    header = HEADER.pack(tag, len(body))
    used = len(header) + len(body) + CRC.size
    record = header + body + bytes(-used % PAGE) + CRC.pack(zlib.crc32(header + body))
    with path.open('wb') as out:
        out.write(record[:PAGE // 2])
        out.flush()
        os.fsync(out.fileno())
        half()
        out.write(record[PAGE // 2:])
        out.flush()
        os.fsync(out.fileno())


def read(path, tag, allow_short=False):
    raw = path.read_bytes()
    if len(raw) < HEADER.size:
        if allow_short:
            return None
        raise ValueError('短卷头')
    kind, size = HEADER.unpack_from(raw)
    if kind != tag:
        raise ValueError('卷型错误')
    needed = HEADER.size + size + CRC.size
    expected = needed + (-needed % PAGE)
    if len(raw) < expected and allow_short:
        return None
    if len(raw) != expected:
        raise ValueError('卷长错误')
    end = HEADER.size + size
    if CRC.unpack(raw[-CRC.size:])[0] != zlib.crc32(raw[:end]):
        raise ValueError('卷校验错误')
    return raw[HEADER.size:end]
