import socket
from . import frames


class Channel:
    def __init__(self, address):
        self.sock = socket.create_connection(address, timeout=10)
        self.received = 0

    def call(self, body):
        self.sock.sendall(frames.pack(body))
        incoming = frames.receive(self.sock)
        self.received += len(incoming)
        return incoming[frames.LENGTH.size:]

    def close(self):
        self.sock.close()
