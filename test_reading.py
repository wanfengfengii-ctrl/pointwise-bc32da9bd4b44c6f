import struct
import unittest
from blindlab.workload import BOOK, draw, stations, terminal


class Reading(unittest.TestCase):
    def test_full_lot(self):
        with stations() as (sites, pages):
            receipts = []
            for number, expected in pages.items():
                item = draw(sites, 1, number)
                receipts.append(item)
                samples = struct.unpack('<24h', expected)
                self.assertEqual((item.revision, item.raw, item.span), (1, expected, max(samples) - min(samples)))
            totals = [0] * len(receipts)
            for site in sites:
                sessions = site.history()
                self.assertEqual(len(sessions), len(receipts))
                for index, exchanges in enumerate(sessions):
                    totals[index] += sum(len(outgoing) for incoming, visits, outgoing in exchanges)
            for item, measured in zip(receipts, totals):
                self.assertEqual(item.received, measured)
                self.assertLessEqual(measured, 8192)

    def test_rejects(self):
        with stations() as (sites, _):
            for number in (-1, 256):
                with self.assertRaisesRegex(ValueError, '样号无效'):
                    terminal(sites).open(BOOK, 1, number)
            self.assertTrue(all(not site.history() for site in sites))
            with self.assertRaisesRegex(ValueError, '版次不可用'):
                draw(sites, 2, 0)
