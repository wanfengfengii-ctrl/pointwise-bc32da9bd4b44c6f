from threading import Lock


class Transcripts:
    def __init__(self):
        self.lock = Lock()
        self.sessions = []

    def begin(self):
        with self.lock:
            index = len(self.sessions)
            self.sessions.append([])
            return index

    def exchange(self, index, inbound, visits, outbound):
        with self.lock:
            self.sessions[index].append((inbound, tuple(visits), outbound))

    def export(self):
        with self.lock:
            return tuple(tuple(session) for session in self.sessions)
