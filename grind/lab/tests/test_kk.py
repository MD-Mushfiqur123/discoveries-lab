"""Tests for grind.lab.kk_bound — hand-checkable values of the
Kulkarni-Kiyavash closed form. Run: python3 -m grind.lab.tests.test_kk
"""

import unittest

from ..kk_bound import kk_cap, ceiling_report


class TestKKBound(unittest.TestCase):
    def test_hand_values(self):
        self.assertEqual(kk_cap(0), 1)
        self.assertEqual(kk_cap(1), 1)
        self.assertEqual(kk_cap(2), 2)      # {00,11} or {01,10}, exact
        self.assertEqual(kk_cap(3), 3)      # VT classes of size 3 exist, exact
        self.assertEqual(kk_cap(12), 372)   # (4096-2)/11 floor

    def test_total_ceiling(self):
        _, tot_kk, _ = ceiling_report()
        self.assertEqual(tot_kk, 839)
        self.assertLess(tot_kk, 1023, "KK ceiling must beat published 1023")
        self.assertGreater(tot_kk, 482, "ceiling must stay above our witness")

    def test_witness_within_caps(self):
        from collections import Counter
        import json, os
        p = "/tmp/grind/frozen_witness.json"
        if not os.path.exists(p):
            self.skipTest("frozen witness absent in this environment")
        w = json.load(open(p))
        code = w["code"] if isinstance(w, dict) and "code" in w else w
        lens = Counter(len(x) for x in code)
        for l, n in lens.items():
            self.assertLessEqual(n, kk_cap(l), f"slice L={l} exceeds KK cap")


if __name__ == "__main__":
    unittest.main()
