A3(9,4,8) algebraic (cyclic-orbit) construction — exact negative result (2025-12-19)

Structure: words = length-9 ternary, exactly one 0 (weight 8); N=2304.
Cyclic group C9 (coordinate rotation) splits the 2304 words into exactly
256 orbits, all of size 9 (no periodic words). 198 orbits are internally
valid codes (all pairs dist>=4).

Union-of-full-orbits construction: build conflict graph on the 198 valid
orbits (edge = any cross-orbit pair at dist<4) and compute the exact
maximum independent set with exactmis B&B:

    orbit948.adj: N=198, 13389 conflict edges
    exactmis: best=5 nodes=31723 time_up=no  (EXACT, search exhausted)

=> max cyclic-orbit code = 5*9 = 45 words << 58. The cyclic-algebraic
   route cannot reach the 58/63 region.

Divisibility argument: any full-orbit construction under a symmetry of
order 3 or 9 gives code sizes 9a+3b <= 57 < 58, so the optimum (58..63)
is necessarily far from symmetric. This is why the literature uses
tabu/penalty search for these lower bounds.
