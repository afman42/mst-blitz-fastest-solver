# mst-blitz-fastest-solver

[![make.fun bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/afman42/mst-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa#leaderboard)
[![Reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/afman42/mst-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa#leaderboard)

Owner: **afman42**. Original, self-contained Python 3.13 standard-library solver for **Minimum Spanning Tree Blitz: Fastest Solver Wins**.

## Run

```sh
mkdir -p out && MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Every `*.in` in the input directory produces `<stem>.out` containing one exact integer and a newline. Defaults are `/input` and `/output`. No stdin, imports beside the entrypoint, dependencies, network, or precomputed answers are needed; `python3 -P -s /absolute/path/main.py` works from `/`.

Input is `n m`, followed by `m` undirected edges `u v w` with zero-based vertices. Output is the minimum spanning tree total, `-1` for a disconnected graph, or `0` for one vertex. Negative and zero weights, parallel edges, self-loops, and arbitrarily large integers are supported.

## Algorithm

The primary algorithm is Kruskal with C-level `(weight, u, v)` tuple sorting, inlined union-find, path halving, union by size, and early completion. Bytes splitting and `map(int, ...)` parse input; self-loops are discarded.

For more than 4,096 usable edges and more than four edges per vertex, a bounded, deterministic weight sample chooses a light partition. Kruskal processes that partition first. If it does not connect the graph, union-find is flattened, heavier edges already inside a component are discarded, and all remaining component-crossing edges are sorted and processed. The sample chooses work order only: it cannot remove an edge needed for correctness. Dense graphs (`usable_edges > 32*n`) target approximately six light edges per vertex; other partitioned graphs target 1.5 light edges per vertex. When the cutoff weight occupies more than a quarter of the sample, only strictly lighter edges are tuple-sorted; the equal-weight group follows in input order. Equal-weight endpoint order cannot change the MST total. A full equality check skips sorting when all usable weights are equal.

Heap-based Prim is selected when `n <= 32` and `8*n <= usable_edges <= 4096`. It stores adjacency lists, maintains each unvisited vertex's best incoming cost, and skips stale heap entries. Benchmarks placed this crossover ahead of tuple sorting on small, moderately dense graphs; the partitioned Kruskal path wins on large dense graphs.

Worst-case complexity is `O(m log m)` time and `O(n + m)` space. CPython's cyclic collector is disabled during file processing because these graph structures are acyclic and reference counting reclaims them.

## Validation

Tests and generated data live outside the submission repository. Python 3.13.18 validation passed all seven kit references and 1,787 independent adjacency-matrix Prim cross-checks, including 100 exhaustive small spanning-tree checks. Coverage includes forced heavy-bridge fallbacks, disconnected dense blocks, mixed repeated weights, huge signed integers, and byte-identical output files across two executions from `/` with closed stdin. Both standalone algorithms and hybrid dispatch match the reference.

Kit `grade-local --driver process --worktree` passed **7/7 dev checks, 100/100 points**, with byte-for-byte reproduced results. The local run has no transcripts or priced usage, so it reports prize/efficiency eligibility as false; submission provenance is managed separately.

Median wall times over three fresh production processes, including startup, parsing, output, and cleanup:

| Graph | Vertices | Edges | Seconds | Peak RSS MiB |
|---|---:|---:|---:|---:|
| Sparse | 100,000 | 500,000 | 0.8274 | 184.2 |
| Dense | 4,000 | 1,500,000 | 1.5512 | 520.1 |
| All equal | 100,000 | 500,000 | 0.3558 | 140.4 |
| Mostly equal | 100,000 | 500,000 | 0.4026 | 141.9 |
| Near-limit | 200,000 | 1,000,000 | 1.9141 | 357.9 |
| Dense equal | 4,000 | 1,500,000 | 0.9221 | 389.0 |
| Dense 2M | 4,000 | 2,000,000 | 1.6302 | 689.7 |

These local measurements depend on machine load and input distribution; the one-second target is not reached on every large shape.

Exact example totals in kit order: `6`, `-1`, `7`, `0`, `13844065254536904701`, `-1`, `16852277187083699135348`.

Released under the existing MIT license.

Entered on [make.fun](https://make.fun/?ref=zm1eyqf3&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards
