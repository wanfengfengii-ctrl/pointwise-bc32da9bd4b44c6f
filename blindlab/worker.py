from concurrent.futures import ThreadPoolExecutor
from threading import Thread
from .cuts import Cut
from .server import Server
from .store import Store


def serve(directory, book, pipe):
    cut = Cut()
    store = Store(directory, book, cut)
    with Server(store) as server, ThreadPoolExecutor(max_workers=2) as pool:
        network = Thread(target=server.serve_forever, daemon=True)
        network.start()
        jobs = {}
        pipe.send(server.server_address)
        try:
            while True:
                op, arg = pipe.recv()
                try:
                    if op == 'stop':
                        cut.release.set()
                        pipe.send((True, None))
                        break
                    if op == 'commit':
                        value = store.commit(arg)
                    elif op in ('compact', 'background_commit'):
                        if op in jobs:
                            raise ValueError('操作尚未领取')
                        jobs[op] = pool.submit(store.compact) if op == 'compact' else pool.submit(store.commit, arg)
                        value = None
                    elif op == 'join':
                        value = jobs.pop(arg).result(timeout=10)
                    elif op == 'arm':
                        value = cut.arm(arg)
                    elif op == 'wait':
                        if not cut.hit.wait(10):
                            raise TimeoutError('未到达实写停顿')
                        value = True
                    elif op == 'release':
                        value = cut.release.set()
                    elif op == 'history':
                        value = server.audit.export()
                    else:
                        raise ValueError('未知管理请求')
                    pipe.send((True, value))
                except Exception as error:
                    pipe.send((False, repr(error)))
        finally:
            cut.release.set()
            server.shutdown()
            network.join()
            pipe.close()
