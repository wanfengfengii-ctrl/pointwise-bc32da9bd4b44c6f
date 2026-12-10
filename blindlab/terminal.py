import secrets
from contextlib import ExitStack
from .channel import Channel
from .opening import query, request, split_mask
from .receipt import Receipt
from .samples import WIDTH, checked_number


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
        # Split the desired sample's unit vector into two uniformly random
        # masks.  Each site answers one mask with the XOR of the pages it
        # selects, so neither site sees the sample number and only the
        # terminal can recombine the two replies.
        first, second = split_mask(self.number, self.coins)
        pages = [
            self.channels[0].call(query(first)),
            self.channels[1].call(query(second)),
        ]
        if any(len(page) != WIDTH for page in pages):
            raise ValueError('两所留样不一致')
        raw = bytes(left ^ right for left, right in zip(*pages))
        return Receipt.issue(self.revision, raw, self.channels)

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
