from .workload import BOOK, ZERO, draw, stations, terminal


def show(label, receipt, expected):
    print(f'{label} revision={receipt.revision} peak={receipt.span}', flush=True)
    print(f'raw={receipt.raw.hex()} received={receipt.received}', flush=True)
    if receipt.raw != expected or not 0 < receipt.received <= 8192:
        raise AssertionError('抽读结果或接收量错误')


def main():
    with stations() as (sites, pages):
        left, right = sites
        with terminal(sites).open(BOOK, 1, 37) as old:
            left.call('arm', 'compact.half')
            left.compact()
            left.call('wait')
            if (left.commit({37: ZERO}), right.commit({37: ZERO})) != (2, 2):
                raise AssertionError('补测未确认')
            show('old', old.read(), pages[37])
            show('new', draw(sites, 2, 37), ZERO)
        status = left.interrupt()
        print(f'interrupted phase=compact.half exit={status}', flush=True)
        left.start()
        show('reopened', draw(sites, 2, 37), ZERO)
        show('archived', draw(sites, 1, 37), pages[37])
        for site in sites:
            site.commit({38: pages[0]})
            site.compact()
            site.join()
        show('continued', draw(sites, 3, 38), pages[0])


if __name__ == '__main__':
    main()
