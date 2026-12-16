"""grind.lab — combinatorial code search laboratory.

Components:
    graph     — conflict-graph builders for insertion/deletion and
                constant-weight ternary spaces, with independent
                implementations that cross-validate each other.
    verify    — two-method witness verification (LCS DP + subsequence
                enumeration) for deletion-code beat claims.
    mis_exact — exact maximum independent set via branch-and-bound with
                greedy-coloring upper bounds; used as a repair oracle.
    bounds    — computable upper bounds: Levenshtein sphere packing,
                Kulkarni-Kiyavash style refinements, VT class sizes.
"""

__version__ = "0.3.0"

from .graph import build_d2_graph, build_a3_graph, lcs_length, deletion_distance
from .verify import verify_d2_witness, verify_two_method
from .mis_exact import exact_mis
from .bounds import deletion_ball_size, sphere_packing_bound, vt_class_sizes

__all__ = [
    "build_d2_graph",
    "build_a3_graph",
    "lcs_length",
    "deletion_distance",
    "verify_d2_witness",
    "verify_two_method",
    "exact_mis",
    "deletion_ball_size",
    "sphere_packing_bound",
    "vt_class_sizes",
]
