"""Tests for grind.lab.yasunaga — cross-validates the enumeration-based
I_q(n,t) against hand-computable values and checks the bound's sanity.
Run: python3 -m grind.lab.tests.test_yasunaga
"""

import unittest

from ..yasunaga import (
    insertion_ball_size,
    theorem1_bound,
    theorem2_bound,
    is_subsequence,
)


class TestYasunaga(unittest.TestCase):
    def test_single_insertion_ball_hand_value(self):
        # |I_1(x)| for binary length n: every length-(n+1) word containing x.
        # n=2, x=00: {000,001,010,100} -> 4;  x=01: {001,010,011,101} -> 4.
        self.assertEqual(insertion_ball_size(2, 1), 4)
        # n=3, x=000: {0000,0001,0010,0100,1000} -> 5
        self.assertEqual(insertion_ball_size(3, 1), 5)

    def test_zero_insertions(self):
        self.assertEqual(insertion_ball_size(5, 0), 1)

    def test_subsequence_helper(self):
        self.assertTrue(is_subsequence("00", "0100"))
        self.assertFalse(is_subsequence("11", "0100"))

    def test_theorem1_small(self):
        # n=3, d=5: t = 5//2-1 = 1, bound = 2^4 / I_2(3,1)
        b = theorem1_bound(3, 5)
        self.assertEqual(b, 16 // insertion_ball_size(3, 1))

    def test_theorem2_never_below_enumerated_max_for_tiny_case(self):
        # n=3: three codewords at pairwise Lev distance >=5 exist
        # (000, 111 has dist 6; a third word must be within dist<=4 of one of them, so max is 2 for exact MIS... we only check the BOUND is an integer >= 2)
        b, _ = theorem2_bound(3, 5)
        self.assertGreaterEqual(b, 2)

    def test_theorem2_inapplicable_when_d_ge_2n(self):
        self.assertEqual(theorem2_bound(2, 5), (None, []))


if __name__ == "__main__":
    unittest.main()
