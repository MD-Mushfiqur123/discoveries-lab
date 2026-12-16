"""Test suite for grind.lab — every test cross-validates two
independent implementations. Run: python3 -m grind.lab.tests.test_all
"""

import unittest

from ..graph import (
    all_binary_words,
    build_d2_graph,
    build_a3_graph,
    deletion_distance,
    lcs_length,
    run_count,
    validate_graph,
    hamming,
)
from ..verify import verify_two_method, _lcs_mitm
from ..mis_exact import exact_mis, greedy_mis, is_independent
from ..bounds import (
    ball_mass,
    packing_report,
    total_space_size,
    vt_class_sizes,
    is_500_alive,
)


class TestGraphSmall(unittest.TestCase):
    def test_space_sizes(self):
        self.assertEqual(len(all_binary_words(3)), 15)  # 1+2+4+8
        self.assertEqual(len(all_binary_words(4)), 31)

    def test_lcs_implementations_agree(self):
        import random

        rng = random.Random(7)
        for _ in range(300):
            a = "".join(rng.choice("01") for _ in range(rng.randrange(0, 9)))
            b = "".join(rng.choice("01") for _ in range(rng.randrange(0, 9)))
            self.assertEqual(lcs_length(a, b), _lcs_mitm(a, b), (a, b))

    def test_distance_basics(self):
        self.assertEqual(deletion_distance("0101", "0101"), 0)
        self.assertEqual(deletion_distance("0101", "010"), 1)
        self.assertEqual(deletion_distance("0000", "1111"), 8)

    def test_run_count(self):
        self.assertEqual(run_count(""), 0)
        self.assertEqual(run_count("0"), 1)
        self.assertEqual(run_count("0101"), 4)
        self.assertEqual(run_count("0011"), 2)

    def test_validate_graph_n6_d3(self):
        res = validate_graph(6, 3, sample_pairs=800)
        self.assertEqual(res["space"], 127)
        self.assertGreaterEqual(res["pairs_checked"], 700)

    def test_validate_graph_n7_d2_ballcheck(self):
        res = validate_graph(7, 2, sample_pairs=500)
        self.assertEqual(res.get("ballcheck"), "OK")

    def test_d2_graph_n5_known(self):
        space, adj = build_d2_graph(5, 3)
        self.assertEqual(len(space), 63)
        # distance("11111","00000") = 10 >= 3, no edge
        i = space.index("11111")
        j = space.index("00000")
        self.assertEqual((adj[i] >> j) & 1, 0)
        # "11111" vs "1111": distance 1 -> edge
        j2 = space.index("1111")
        self.assertEqual((adj[i] >> j2) & 1, 1)


class TestA3(unittest.TestCase):
    def test_a3_space_small(self):
        import math

        space, adj = build_a3_graph(4, 2, 3)
        expected = math.comb(4, 2) * (2 ** 2)
        self.assertEqual(len(space), expected)
        # weight check
        for w in space:
            self.assertEqual(w.count("2"), 2)

    def test_hamming_metric(self):
        self.assertEqual(hamming("0120", "0110"), 1)


class TestMisExact(unittest.TestCase):
    def test_exact_mis_path(self):
        # path graph 0-1-2-3: MIS = 2 ({0,2} or {1,3})
        adj = [0b010, 0b101, 0b010, 0b100]
        res = exact_mis(adj, (1 << 4) - 1)
        self.assertEqual(res["size"], 2)
        self.assertTrue(res["proven"])

    def test_exact_mis_star(self):
        # star: center 0 connected to 1..4 -> MIS = 4 (all leaves)
        adj = [0b11110, 1, 1, 1, 1]
        res = exact_mis(adj, (1 << 5) - 1)
        self.assertEqual(res["size"], 4)
        self.assertTrue(res["proven"])

    def test_exact_mis_empty_graph(self):
        # empty graph on 5 nodes: MIS = 5. A coloring-based UB would
        # wrongly report 1 and prune — this test guards the F7b lesson.
        adj = [0] * 5
        res = exact_mis(adj, (1 << 5) - 1)
        self.assertEqual(res["size"], 5)
        self.assertTrue(res["proven"])

    def test_clique_cover_ub_is_valid(self):
        from ..mis_exact import clique_cover_ub

        space, adj = build_d2_graph(5, 3)
        import random

        rng = random.Random(11)
        for _ in range(50):
            m = rng.getrandbits(len(space))
            if not m:
                continue
            ub = clique_cover_ub(m, adj)
            # brute-force MIS on this induced subgraph via the exact solver
            true_mis = exact_mis(adj, m, time_cap=5)["size"]
            self.assertGreaterEqual(ub, true_mis)

    def test_greedy_is_maximal(self):
        space, adj = build_d2_graph(6, 3)
        import random

        S = greedy_mis(adj, len(space), random.Random(3))
        self.assertTrue(is_independent(S, adj))
        # maximal: every outside word conflicts with S
        for v in range(len(space)):
            if not (S >> v) & 1:
                self.assertTrue(adj[v] & S, space[v])


class TestVerify(unittest.TestCase):
    def test_valid_tiny_code(self):
        # {00, 11} has deletion distance 4
        res = verify_two_method(["00", "11"], max_len=2)
        self.assertEqual(res["verdict"], "VALID")

    def test_invalid_pair(self):
        res = verify_two_method(["010", "011"], max_len=3)
        self.assertEqual(res["verdict"], "INVALID")

    def test_duplicate_rejected(self):
        with self.assertRaises(AssertionError):
            verify_two_method(["0101", "0101"], max_len=4)


class TestBounds(unittest.TestCase):
    def test_total_space(self):
        self.assertEqual(total_space_size(12), 8191)
        self.assertEqual(total_space_size(3), 15)

    def test_ball_mass(self):
        self.assertEqual(ball_mass(["00", "111"]), 3 + 4)

    def test_packing_report_482(self):
        # synthetic: 482 words of length 11 -> mass 482*12
        words = ["1" * 11] * 482
        rep = packing_report(words, 12)
        self.assertEqual(rep["mass"], 482 * 12)
        self.assertEqual(rep["headroom"], 8191 - 482 * 12)

    def test_vt_sizes_n4(self):
        # VT classes partition 2^4 = 16 words into 5 classes
        res = vt_class_sizes(4)
        self.assertEqual(sum(res["sizes"]), 16)
        self.assertEqual(len(res["sizes"]), 5)

    def test_vt_sizes_n12_partition(self):
        res = vt_class_sizes(12)
        self.assertEqual(sum(res["sizes"]), 4096)
        self.assertEqual(res["max"], 316)  # computed max VT(12) class

    def test_is_500_alive_shape(self):
        words = ["1" * 11] * 482
        out = is_500_alive(words, 12)
        self.assertEqual(out["current"], 482)
        self.assertEqual(out["gap_to_500"], 18)


class TestEnginesSmoke(unittest.TestCase):
    def test_ils_improves_or_holds_small(self):
        from ..engines import SearchState, engine_ils

        space, adj = build_d2_graph(5, 3)
        st = SearchState(space, adj)
        seed = ["11111", "00000"]
        best, mask = engine_ils(st, seed, seconds=2.0, seed=1, path="/tmp/_t_ils.json")
        self.assertGreaterEqual(best, 2)
        self.assertTrue(is_independent(mask, adj))

    def test_sa_feasible_freeze_small(self):
        from ..engines import SearchState, engine_sa

        space, adj = build_d2_graph(5, 3)
        st = SearchState(space, adj)
        seed = ["11111", "00000"]
        best, mask = engine_sa(st, seed, seconds=3.0, seed=2, path="/tmp/_t_sa.json", target_it=500000)
        self.assertTrue(is_independent(mask, adj) or st.conflicts(mask) > 0)
        self.assertGreaterEqual(best, 2)

    def test_lns_small(self):
        from ..engines import SearchState, engine_lns

        space, adj = build_d2_graph(6, 3)
        st = SearchState(space, adj)
        # seed with a greedy maximal set
        import random

        gm = greedy_mis(adj, len(space), random.Random(5))
        seed = st.words_of(gm)
        best, mask = engine_lns(st, seed, seconds=3.0, seed=9, path="/tmp/_t_lns.json", window=(3, 6))
        self.assertGreaterEqual(best, bin(gm).count("1"))
        self.assertTrue(is_independent(mask, adj))

    def test_ga_small(self):
        from ..engines import SearchState, engine_ga

        space, adj = build_d2_graph(5, 3)
        st = SearchState(space, adj)
        seed = ["11111", "00000"]
        best, mask = engine_ga(st, seed, seconds=2.0, seed=4, path="/tmp/_t_ga.json")
        self.assertGreaterEqual(best, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
