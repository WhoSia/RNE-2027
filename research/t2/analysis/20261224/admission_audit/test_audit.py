from collections import deque
import unittest
import audit


class AdmissionAudit(unittest.TestCase):
    def test_predicates_on_partial_full_empty(self):
        sl = audit.sl
        link = sl.base.ReceivingCells(sl.base.LinkConfig(cells=2))
        q = deque([(2, 0)])
        for lane in sl.LANES:
            self.assertTrue(audit.exact(lane, q, [link]))
            self.assertTrue(audit.LEGACY(lane, q, [link]))
        link.accept((0, 0, 0))
        for lane in sl.LANES:
            self.assertFalse(audit.exact(lane, q, [link]))
            self.assertTrue(audit.LEGACY(lane, q, [link]))
        link.tick(0)
        link.accept((1, 0, 1))
        for lane in sl.LANES:
            self.assertFalse(audit.exact(lane, q, [link]))
            self.assertFalse(audit.LEGACY(lane, q, [link]))

    def test_legacy_parity(self):
        for lane in audit.sl.LANES:
            for rule in ("g0", "g1"):
                args = (rule, lane, .5, "one_block", 5, 500, 4, 450)
                got = audit.simulate("legacy", *args)
                raw = audit.sl.simulate(rule, audit.SLOT, *args[1:])
                self.assertEqual(raw, {k: got[k] for k in raw})
                self.assertIs(audit.sl.choose, audit.CHOOSE)
                self.assertIs(audit.sl.can_send, audit.LEGACY)


if __name__ == "__main__":
    unittest.main()
