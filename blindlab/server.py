import socketserver
from . import frames, opening
from .custody import answer
from .transcripts import Transcripts


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        audit = self.server.audit
        identity = audit.begin()
        point = None
        while True:
            try:
                inbound = frames.receive(self.request)
            except (EOFError, ConnectionError):
                return
            body = inbound[frames.LENGTH.size:]
            visits = ()
            try:
                if point is None:
                    point = opening.bind(self.server.store, body)
                    result = b'OK'
                else:
                    before = len(point.visits)
                    result = answer(point, body)
                    visits = point.visits[before:]
            except ValueError as error:
                result = b'!' + str(error).encode('utf-8')
                if point is not None:
                    visits = point.visits[before:]
            outbound = frames.pack(result)
            audit.exchange(identity, inbound, visits, outbound)
            try:
                self.request.sendall(outbound)
            except ConnectionError:
                return


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def __init__(self, store):
        self.store = store
        self.audit = Transcripts()
        super().__init__(('127.0.0.1', 0), Handler)
