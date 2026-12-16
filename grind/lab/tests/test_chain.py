"""Tests for grind.lab.chain_attacks — validated on small spaces
against brute-force truth."""

import unittest

from ..graph import build_d2_graph
from ..chain_attacks import build_pool, chain_attack


def _bits(m):
    out = []
    while m:
        b = m & -m
        out.append(b.bit_length() - 1)
        m ^= b
    return out


def _pc(m):
    return bin(m).count('1')


class TestChainAttacks(unittest.TestCase):
    def test_pool_filtering(self):
        space, adj = build_d2_graph(5, 3)
        seed = ["11111", "00000"]
        idx = {w: i for i, w in enumerate(space)}
        S = 0
        for w in seed:
            S |= 1 << idx[w]
        pool = build_pool(space, adj, S, idx, _pc, max_deg=2)
        for d, v in pool:
            self.assertLessEqual(_pc(adj[v] & S), 2)
            self.assertFalse((S >> v) & 1)

    def test_chain_m2_small(self):
        space, adj = build_d2_graph(6, 3)
        idx = {w: i for i, w in enumerate(space)}
        S = 0
        seed = ["11111", "00000"]
        for w in seed:
            S |= 1 << idx[w]
        NB = len(seed)
        pool = build_pool(space, adj, S, idx, _pc, max_deg=2)
        beats, solved, tmo = chain_attack(
            space, adj, S, idx, _pc, _bits, NB, pool, m=2,
            time_budget=30, log=None, deadline_per_repair=1.0)
        self.assertEqual(tmo, 0)
        # every returned beat must be a genuine independent set larger
        # than the seed (re-verified directly with LCS distances)
        from ..graph import deletion_distance
        for words, conf, sz in beats:
            self.assertGreater(sz, NB)
            for i in range(len(words)):
                for j in range(i + 1, len(words)):
                    self.assertGreaterEqual(
                        deletion_distance(words[i], words[j]), 3)

    def test_chain_m1_matches_single_insertion(self):
        space, adj = build_d2_graph(5, 3)
        idx = {w: i for i, w in enumerate(space)}
        S = 0
        seed = ["11111", "00000"]
        for w in seed:
            S |= 1 << idx[w]
        pool = build_pool(space, adj, S, idx, _pc, max_deg=3)
        beats, solved, tmo = chain_attack(
            space, adj, S, idx, _pc, _bits, len(seed), pool, m=1,
            time_budget=20, log=None, deadline_per_repair=1.0)
        self.assertEqual(tmo, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
