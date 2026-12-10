import secrets
import unittest
from blindlab.workload import BOOK, WITNESS, stations, terminal


class Incident(unittest.TestCase):
    def test_keeper_view(self):
        with stations(equal_pair=True) as (sites, _):
            consumed = []

            def coins(size):
                consumed.append(size)
                return secrets.token_bytes(size)

            for number in (37, 38):
                with terminal(sites, coins=coins).open(BOOK, 1, number) as opened:
                    receipt = opened.read()
                self.assertEqual((receipt.raw, receipt.span), (WITNESS, 11))
                self.assertLessEqual(receipt.received, 8192)
            first, second = sites[1].history()
            if not any(consumed) and first != second:
                print('keeper=B sessions=' + repr((first, second)), flush=True)
                self.fail('BLIND_SAMPLE_DISCLOSED')


if __name__ == '__main__':
    unittest.main(verbosity=2)
