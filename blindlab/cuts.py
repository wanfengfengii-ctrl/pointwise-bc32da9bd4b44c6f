from threading import Event, Lock


class Cut:
    def __init__(self):
        self.lock = Lock()
        self.phase = None
        self.hit = Event()
        self.release = Event()

    def arm(self, phase):
        if phase not in ('batch.half', 'batch.durable', 'compact.half'):
            raise ValueError('未知停顿位置')
        with self.lock:
            self.phase = phase
            self.hit.clear()
            self.release.clear()

    def __call__(self, phase):
        with self.lock:
            if self.phase != phase:
                return
            self.phase = None
            self.hit.set()
        self.release.wait()
