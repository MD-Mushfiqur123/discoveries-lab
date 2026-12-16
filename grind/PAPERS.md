# PAPERS.md — 10-paper library behind the msfq2 redesign

Downloaded to /tmp/grind/papers (PDFs, 2.6MB). Index and engineering
impact below.

| # | File | Source | Key takeaway | Where it landed |
|---|------|--------|--------------|-----------------|
| 1 | parallel_tempering.pdf | arXiv physics/0508111 | Swap configurations between fixed-temperature replicas instead of one cooling schedule | msfq2 core: 5-replica PT chain |
| 2 | variable_annealing_parallelism.pdf | arXiv 1709.02877 | Annealing length should vary per temperature | msfq2 per-replica fixed temps + sweeps |
| 3 | reactive_tabu.pdf | arXiv 0712.0451 (Battiti reactive search) | Stagnation -> adaptive diversity escalation | msfq2 reactive heat kick after 400k stalled iterations |
| 4 | single_deletion_codes.pdf | arXiv math/0207197 | VT codes = optimal colorings of deletion graphs; run structure matters | run-count move bias retained from msfq1 |
| 5 | two_deletion_codes.pdf | arXiv 1806.09240 | Higher-order VT generalizations; rate-1 extension open | context for the 482/500 frontier |
| 6 | upper_bounds_deletions.pdf | arXiv 1001.1600 (Kulkarni-Kiyavash line) | Improved nonasymptotic deletion-ball bounds | bounds.py packing identity checks |
| 7 | hybrid_lns.pdf | arXiv cs/0404001 | Exact-heuristic hybridization discipline | Exact-LNS + BnB repair architecture |
| 8 | parallel_mis.pdf | jshun.csail.mit.edu/mis.pdf | Greedy MIS structure and parallelism | greedy_build initialization |
| 9 | metropolis_lower_bounds.pdf | arXiv 2312.13554 | Metropolis time lower bounds | tempered expectations: SA needs diverse basins, hence PT |
| 10 | funsearch.pdf | arXiv 2504.00613 (DeepMind) | LLM-driven search rediscovers VT only | validation that our frontier is genuinely open |

Engineering rule enforced from the library: any candidate above 482
leaves an engine only after external 2-method verification (LCS DP +
subsequence enumeration).
