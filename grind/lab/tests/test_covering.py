"""Tests for grind.lab.covering — checked against classical values."""

import unittest

from ..covering import (
    block_count_report,
    greedy_covering,
    schoenheim,
    star_completion_feasible,
    uncovered_pairs,
)


class TestSchoenheim(unittest.TestCase):
    def test_fano(self):
        # C(7,3,2) = 7 (Fano plane), Schoenheim is tight here
        self.assertEqual(schoenheim(7, 3, 2), 7)

    def test_trivial_cases(self):
        self.assertEqual(schoenheim(7, 7, 2), 1)
        self.assertEqual(schoenheim(6, 3, 2), 6)  # ceil(6/3*ceil(5/2)) = 6

    def test_monotone_in_v(self):
        prev = 0
        for v in range(8, 40):
            s = schoenheim(v, 6, 2)
            self.assertGreaterEqual(s, prev)
            prev = s


class TestLeave(unittest.TestCase):
    def test_fano_has_empty_leave(self):
        fano = [
            (0, 1, 2), (0, 3, 4), (0, 5, 6),
            (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5),
        ]
        self.assertEqual(uncovered_pairs(fano, 7), [])

    def test_leave_count(self):
        # two blocks {0,1,2}, {0,1,3} cover 5 distinct pairs; C(4,2)=6
        blocks = [(0, 1, 2), (0, 1, 3)]
        self.assertEqual(len(uncovered_pairs(blocks, 4)), 1)
        rep = block_count_report(blocks, 4, 3)
        self.assertEqual(rep["covered_pairs"], 5)
        self.assertEqual(rep["leave_size"], 1)


class TestGreedy(unittest.TestCase):
    def test_greedy_meets_fano_count(self):
        blocks = greedy_covering(7, 3, 2, seed=1)
        self.assertLessEqual(len(blocks), 8)

    def test_greedy_valid_cover(self):
        blocks = greedy_covering(9, 4, 2, seed=2)
        self.assertEqual(uncovered_pairs(blocks, 9), [])


class TestStarCompletion(unittest.TestCase):
    def test_hub_free_case(self):
        # every pair through hub 0 is covered -> needs 0 new blocks
        blocks = [(0, 1, 2), (0, 3, 4), (0, 5, 1), (1, 3, 5), (2, 4, 5)]
        res = star_completion_feasible(blocks, 6, 3, hub=0)
        self.assertEqual(res["hub_uncovered"], 0)
        self.assertEqual(res["hub_blocks_needed"], 0)

    def test_infeasible_argument(self):
        # hub 0 has all 5 partners uncovered, k=3: needs ceil(5/2)=3
        # blocks, demand 6 co-slots vs capacity v-1=5 -> infeasible
        blocks = [(1, 2, 3)]
        res = star_completion_feasible(blocks, 6, 3, hub=0)
        self.assertEqual(res["hub_blocks_needed"], 3)
        self.assertEqual(res["verdict"], "infeasible-by-this-argument")


if __name__ == "__main__":
    unittest.main(verbosity=2)
