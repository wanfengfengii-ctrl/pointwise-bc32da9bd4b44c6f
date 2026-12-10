import unittest
from blindlab.workload import BOOK, ZERO, draw, stations, terminal


class Storage(unittest.TestCase):
    def test_online_and_reopen(self):
        with stations() as (sites, pages):
            left, right = sites
            with terminal(sites).open(BOOK, 1, 37) as old:
                left.call('arm', 'compact.half')
                left.compact()
                left.call('wait')
                self.assertEqual(left.commit({37: ZERO}), 2)
                with self.assertRaisesRegex(ValueError, '版次不可用'):
                    draw(sites, 2, 37)
                self.assertEqual(right.commit({37: ZERO}), 2)
                self.assertEqual(old.read().raw, pages[37])
                self.assertEqual(draw(sites, 2, 37).raw, ZERO)
            left.interrupt()
            left.start()
            for site in sites:
                site.compact()
                site.join()
                site.close()
                site.start()
            self.assertEqual(draw(sites, 1, 37).raw, pages[37])
            self.assertEqual(draw(sites, 2, 37).raw, ZERO)
            for site in sites:
                self.assertEqual(site.commit({38: pages[37]}), 3)
            self.assertEqual(draw(sites, 3, 38).span, 11)

    def test_interrupted_batch(self):
        for phase, durable in [('batch.half', False), ('batch.durable', True)]:
            with self.subTest(phase=phase), stations() as (sites, pages):
                left, right = sites
                changes = {37: ZERO, 38: pages[37]}
                self.assertEqual(right.commit(changes), 2)
                left.call('arm', phase)
                left.call('background_commit', changes)
                left.call('wait')
                left.interrupt()
                left.start()
                for number in changes:
                    self.assertEqual(draw(sites, 1, number).raw, pages[number])
                if not durable:
                    with self.assertRaisesRegex(ValueError, '版次不可用'):
                        draw(sites, 2, 38)
                    self.assertEqual(left.commit(changes), 2)
                for number, raw in changes.items():
                    self.assertEqual(draw(sites, 2, number).raw, raw)
                for site in sites:
                    site.compact()
                    site.join()
                    self.assertEqual(site.commit({0: ZERO}), 3)
                self.assertEqual(draw(sites, 3, 0).raw, ZERO)
