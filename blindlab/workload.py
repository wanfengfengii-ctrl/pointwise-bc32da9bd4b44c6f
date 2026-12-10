from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from .samples import COUNT, FORM
from .station import Station
from .terminal import Terminal

BOOK = '仲裁卷T6'
WITNESS = FORM.pack(-4, 7, *([0] * 22))
ZERO = bytes(FORM.size)


def lot(equal_pair=False):
    pages = {i: FORM.pack(*(i * 51 - j * 313 for j in range(24))) for i in range(COUNT)}
    pages[0] = FORM.pack(-32768, 32767, *([0] * 22))
    pages[37] = WITNESS
    if equal_pair:
        pages[38] = WITNESS
    return pages


@contextmanager
def stations(equal_pair=False):
    with TemporaryDirectory() as directory, ExitStack() as cleanup:
        sites = []
        pages = lot(equal_pair)
        for name in ('甲', '乙'):
            site = Station(Path(directory) / name, BOOK)
            cleanup.callback(site.close)
            sites.append(site)
            if site.commit(pages) != 1:
                raise RuntimeError('试验卷未确认首版')
        yield tuple(sites), pages


def terminal(sites, **options):
    return Terminal([site.address for site in sites], **options)


def draw(sites, revision, number):
    with terminal(sites).open(BOOK, revision, number) as opened:
        return opened.read()
