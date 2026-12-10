import multiprocessing
import signal
from .worker import serve


class Station:
    def __init__(self, directory, book):
        self.directory = str(directory)
        self.book = book
        self.start()

    def start(self):
        ctx = multiprocessing.get_context('spawn')
        self.pipe, child = ctx.Pipe()
        self.process = ctx.Process(target=serve, args=(self.directory, self.book, child))
        self.process.start()
        child.close()
        try:
            self.address = self._receive()
        except BaseException:
            self.close()
            raise

    def _receive(self):
        if not self.pipe.poll(15):
            raise TimeoutError('保管所未回执')
        return self.pipe.recv()

    def call(self, op, arg=None):
        self.pipe.send((op, arg))
        ok, result = self._receive()
        if not ok:
            raise RuntimeError(result)
        return result

    def commit(self, changes):
        return self.call('commit', changes)

    def compact(self):
        return self.call('compact')

    def join(self):
        return self.call('join', 'compact')

    def history(self):
        return self.call('history')

    def interrupt(self):
        self.process.kill()
        self.process.join(10)
        status = self.process.exitcode
        self.pipe.close()
        if status != -signal.SIGKILL:
            raise RuntimeError(f'强停失败，退出状态 {status}')
        return signal.Signals(-status).name

    def close(self):
        try:
            if self.process.is_alive():
                self.call('stop')
                self.process.join(5)
        finally:
            if self.process.is_alive():
                self.process.kill()
                self.process.join()
            self.pipe.close()
