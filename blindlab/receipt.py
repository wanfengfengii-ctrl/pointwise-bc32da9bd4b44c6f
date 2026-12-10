from dataclasses import dataclass
from .samples import page, span


@dataclass(frozen=True)
class Receipt:
    revision: int
    raw: bytes
    span: int
    received: int

    @classmethod
    def issue(cls, revision, raw, channels):
        total = sum(channel.received for channel in channels)
        if total > 8192:
            raise ValueError('接收额度已用尽')
        return cls(revision, page(raw), span(raw), total)
