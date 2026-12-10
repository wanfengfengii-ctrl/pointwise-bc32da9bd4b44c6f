import secrets
from contextlib import ExitStack
from .channel import Channel
from .opening import request
from .receipt import Receipt
from .samples import checked_number


class Inspection:
    def __init__(self, addresses, book, revision, number, coins):
        self.number = checked_number(number)
        self.revision = revision
        self.coins = coins
        self.stack = ExitStack()
        self.channels = []
        self.done = False
        opening = request(book, revision)
        try:
            for address in addresses:
                link = Channel(address)
                self.stack.callback(link.close)
                self.channels.append(link)
                if link.call(opening) != b'OK':
                    raise ValueError('版次不可用')
        except BaseException:
            self.stack.close()
            raise

    def read(self):
        if self.done:
            raise ValueError('本次已交样')
        self.done = True
        pages = [link.call(b'P' + bytes([self.number])) for link in self.channels]
        if pages[0] != pages[1]:
            raise ValueError('两所留样不一致')
        return Receipt.issue(self.revision, pages[0], self.channels)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.stack.close()


class Terminal:
    def __init__(self, addresses, coins=secrets.token_bytes):
        self.addresses = tuple(addresses)
        if len(self.addresses) != 2:
            raise ValueError('需要两所')
        self.coins = coins

    def open(self, book, revision, number):
        return Inspection(self.addresses, book, revision, number, self.coins)
