# Exact TSP Tour Blitz Solver (`algo-tsp-tour`)

[![Competition](https://make.fun/badge/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb.svg)](https://make.fun/competitions/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb)
[![Rank](https://make.fun/badge/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb/Past-Tang/algo-tsp-tour/rank.svg)](https://make.fun/competitions/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb)
[![Reward](https://make.fun/badge/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb/Past-Tang/algo-tsp-tour/reward.svg)](https://make.fun/competitions/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb)

Exact minimum-weight Hamiltonian round-trip solver in pure Python 3.13 (`main.py`) for [make.fun](https://make.fun/competitions/u-bryanphan-exact-tsp-tour-blitz-fastest-shortest-f734cedb).

## Architecture

- **Zero-Overhead Cold Start & Raw FD I/O**: Uses preloaded `os` raw file-descriptor reads/writes and `gc.disable()` with no extra `.py` stdlib imports or runtime annotation evaluations.
- **Small-$N$ & Structural Fast Paths**: Closed-form tours for $N \in \{3, 4, 5\}$, direct degree-2 pruned DFS for $N \in \{6, 7\}$, constant-graph $O(N^2)$ detection, and triangle-filtered MST Super-Tree / Line-Metric exact $2 W(\text{MST})$ certificates.
- **Analytical Dual Boosts + Ergodic 1-Tree Ascent**: Combines 1-tree subgradient ascent in 1-limb 30-bit fixed-point arithmetic (`sh = 4`) with 16-step ergodic dual averaging, analytical 1-cut bridge ascent (`_cut_boost`), and MST 2-coloring independent-set parity jumps (`_bipartition_boost`).
- **Two-Stage Exact Search**: 1-tree marginal-cost edge elimination feeds a 450-node forced-neighbor bitmask Branch-and-Bound fast stage, seamlessly falling back to a one-pass sparse degree-2 pruned Meet-in-the-Middle Held-Karp dynamic program with reversal-symmetry halving.
