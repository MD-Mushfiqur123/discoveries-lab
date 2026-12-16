#!/usr/bin/env python3
"""Exact checker for covering designs C(v,k,t). Python 3.8+, standard library only.

A file is a (v,k,t) covering if every line (block) holds k distinct points from 1..v and every
t-subset of {1..v} lies inside at least one block. Files may be gzip-compressed (name ending .gz).

Method: each t-subset {c_1 < ... < c_t} of {0..v-1} has a unique rank
    rank = comb(c_1, 1) + comb(c_2, 2) + ... + comb(c_t, t)      (colexicographic order)
in 0 .. comb(v, t) - 1. The checker marks the rank of every t-subset of every block in a byte
array of length comb(v, t) and then counts unmarked entries. Ranks are built one point at a time,
so each t-subset costs one addition and one store.

Usage:
    python3 check_covering.py designs            check every C_v_k_t__N.txt(.gz) in the folder
    python3 check_covering.py FILE.txt ...       files named C_v_k_t__N.txt or C_v_k_t__N.txt.gz
    python3 check_covering.py V K T FILE         one file, parameters given explicitly
    python3 check_covering.py --selftest         run the built-in examples
Options:
    -j N    check N files in parallel (default 1)

Exit status 0 only if every file checked is a valid covering (and, for named files, has
exactly N blocks).
"""
import argparse
import gzip
import os
import re
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from math import comb
from typing import List, Optional, Sequence, Tuple

NAME = re.compile(r"^C_(\d+)_(\d+)_(\d+)__(\d+)\.txt(?:\.gz)?$")


def read_blocks(path: str) -> List[List[int]]:
    """One block per non-empty line, points separated by whitespace."""
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as handle:
        return [[int(x) for x in line.split()] for line in handle if line.strip()]


def check(v: int, k: int, t: int, blocks: Sequence[Sequence[int]]) -> Tuple[bool, str]:
    """Return (is_valid_covering, message)."""
    if not 1 <= t <= k <= v:
        return False, f"need 1 <= t <= k <= v, got v={v} k={k} t={t}"
    for line_no, block in enumerate(blocks, 1):
        if len(block) != k:
            return False, f"block {line_no} has {len(block)} points, expected {k}"
        if len(set(block)) != k:
            return False, f"block {line_no} repeats a point"
        if min(block) < 1 or max(block) > v:
            return False, f"block {line_no} has a point outside 1..{v}"

    total = comb(v, t)
    covered = bytearray(total)
    store = covered.__setitem__
    # binom[i][p] = comb(p, i): the contribution of 0-based point p in position i of a sorted subset.
    binom = [[comb(p, i) for p in range(v)] for i in range(t + 1)]

    for block in blocks:
        points = sorted(p - 1 for p in block)
        # by_last[j]: partial ranks of the i-subsets of this block whose largest point is points[j].
        by_last = [[p] for p in points]
        for i in range(2, t + 1):
            last_round = i == t
            column = binom[i]
            smaller: List[int] = []  # partial ranks of (i-1)-subsets with largest point before j
            next_by_last: List[List[int]] = []
            for j, p in enumerate(points):
                step = column[p]
                if last_round:
                    # C-speed loop: covered[s + step] = 1 for every s in smaller.
                    deque(map(store, map(step.__add__, smaller), repeat(1)), maxlen=0)
                else:
                    next_by_last.append([s + step for s in smaller])
                smaller += by_last[j]
            by_last = next_by_last
        if t == 1:
            for p in points:
                covered[p] = 1

    missing = total - covered.count(1)
    distinct = len({tuple(sorted(b)) for b in blocks})
    note = "" if distinct == len(blocks) else f" ({len(blocks) - distinct} repeated blocks)"
    if missing:
        return False, f"{missing} of {total} t-subsets uncovered by {len(blocks)} blocks{note}"
    return True, f"{len(blocks)} blocks cover all {total} t-subsets{note}"


def check_file(job: Tuple[str, int, int, int, Optional[int]]) -> Tuple[bool, str]:
    path, v, k, t, expected = job
    label = f"C({v},{k},{t}) {os.path.basename(path)}"
    try:
        blocks = read_blocks(path)
    except (OSError, ValueError, EOFError) as err:
        return False, f"FAIL {label}: cannot read ({err})"
    ok, message = check(v, k, t, blocks)
    if ok and expected is not None and len(blocks) != expected:
        ok, message = False, f"file name says {expected} blocks, file has {len(blocks)}"
    return ok, f"{'OK  ' if ok else 'FAIL'} {label}: {message}"


def jobs_from_paths(paths: Sequence[str]) -> List[Tuple[str, int, int, int, Optional[int]]]:
    files: List[str] = []
    for path in paths:
        if os.path.isdir(path):
            files += sorted(os.path.join(path, n) for n in os.listdir(path) if NAME.match(n))
        else:
            files.append(path)
    jobs = []
    for path in files:
        match = NAME.match(os.path.basename(path))
        if not match:
            sys.exit(f"cannot read v, k, t from the name {path!r}; use: V K T FILE")
        v, k, t, n = (int(x) for x in match.groups())
        jobs.append((path, v, k, t, n))
    return jobs


def selftest() -> bool:
    example = [[1, 2, 3], [1, 4, 5], [2, 4, 5], [3, 4, 5]]  # C(5,3,2) = 4
    fano = [[1, 2, 4], [2, 3, 5], [3, 4, 6], [4, 5, 7], [5, 6, 1], [6, 7, 2], [7, 1, 3]]
    quads = [[a, b, c, d] for a in range(1, 7) for b in range(a + 1, 7)
             for c in range(b + 1, 7) for d in range(c + 1, 7)]
    cases = [
        ("C(5,3,2) example is a covering", check(5, 3, 2, example)[0], True),
        ("C(5,3,2) without its last block is not", check(5, 3, 2, example[:3])[0], False),
        ("Fano plane is a (7,3,2) covering", check(7, 3, 2, fano)[0], True),
        ("Fano plane is not a (7,3,3) covering", check(7, 3, 3, fano)[0], False),
        ("point out of range is rejected", check(5, 3, 2, example[:3] + [[3, 4, 6]])[0], False),
        ("repeated point is rejected", check(5, 3, 2, example[:3] + [[3, 4, 4]])[0], False),
        ("all 4-subsets of 1..6 form a (6,4,3) covering", check(6, 4, 3, quads)[0], True),
        ("dropping the three 4-subsets that contain {1,2,3} breaks it",
         check(6, 4, 3, [q for q in quads if q[:3] != [1, 2, 3]])[0], False),
        ("t = 1: blocks must cover every point", check(4, 2, 1, [[1, 2], [2, 3]])[0], False),
    ]
    for name, got, want in cases:
        print(f"{'ok  ' if got == want else 'FAIL'} {name}")
    return all(got == want for _, got, want in cases)


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Exact checker for covering designs C(v,k,t).")
    parser.add_argument("args", nargs="*", help="folder or files named C_v_k_t__N.txt(.gz), or V K T FILE")
    parser.add_argument("-j", "--jobs", type=int, default=1, help="files checked in parallel")
    parser.add_argument("--selftest", action="store_true", help="run the built-in examples")
    opts = parser.parse_args(argv)
    if opts.selftest:
        return 0 if selftest() else 1
    if not opts.args:
        parser.print_help()
        return 2
    if len(opts.args) == 4 and all(a.isdigit() for a in opts.args[:3]):
        v, k, t = (int(a) for a in opts.args[:3])
        jobs = [(opts.args[3], v, k, t, None)]
    else:
        jobs = jobs_from_paths(opts.args)
    if not jobs:
        print("no files named C_v_k_t__N.txt or C_v_k_t__N.txt.gz found")
        return 2
    if opts.jobs > 1:
        with ProcessPoolExecutor(max_workers=opts.jobs) as pool:
            results = pool.map(check_file, jobs)
            passed = 0
            for ok, line in results:
                print(line, flush=True)
                passed += ok
    else:
        passed = 0
        for job in jobs:
            ok, line = check_file(job)
            print(line, flush=True)
            passed += ok
    print(f"{passed} of {len(jobs)} files are valid coverings")
    return 0 if passed == len(jobs) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
