# makefun-shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ahmadzaindev/makefun-shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ahmadzaindev/makefun-shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact single-source shortest-path solver in Python 3.13 (standard library
only), tuned for least CPU time. Entry for make.fun's "Shortest Path Blitz:
Fastest Solver Wins" bounty
(`u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`). One program,
`main.py`, reads the single case in `/input/<id>.in` (`N M Q`, then `M`
directed edges `u v w` with `0 <= w <= 10^12`, then `Q` queries `s t`) and
writes one exact answer per query to `/output/<id>.out`: the least total
weight from `s` to `t`, or `-1` when unreachable. Entries that pass every
hidden case are ranked by CPU time.

## Method

Written from scratch for this entry.

- **Dedupe and group.** Repeated query pairs collapse; queries group by
  source, so one Dijkstra run answers every target of that source and stops
  as soon as all of them are settled. When distinct targets are far fewer
  than distinct sources and a reversed run per target is provably no more
  work than the forward reach bound, the graph is reversed and grouped by
  target instead.
- **Two queues.** Large weights use `heapq` Dijkstra with single-int heap
  keys, `(distance << shift) | node`, which compare and unpack faster than
  tuples. Small integer weights (max edge ≤ 2048) use a bucket (Dial) queue:
  relaxations append to a per-distance bucket and a small heap holds only
  the distinct distances present, so ties and zero-weight edges cost list
  appends instead of heap operations.
- **No O(N) clearing per source.** With few sources a fresh distance array
  is allocated per run; with many sources on small components only the nodes
  a run touched are reset.
- **Fast parsing.** One bytes `split()` + `map(int, ...)`; edges and queries
  are strided slices. Answers are exact Python ints (path totals can pass
  2^53). Deterministic: no clock, no randomness; two runs write identical
  bytes.

## Local results

Measured on the build machine (Python 3.12; the grader runs 3.13), best of
several runs, against the kit examples and synthetic cases shaped like the
hidden tests in the rules (solve time, interpreter start excluded except
where noted):

- Kit examples `ex1`, `ex2`, `ex3`, `p1-practice`: all pass; practice
  (13,003 nodes / 27,207 edges / 10,000 queries, 3 sources) ~330 ms wall
  including interpreter start on a noisy shared machine.
- Random sparse 15,000/30,000, 15,000 queries, 2 sources: ~131 ms.
- Chain 20,000 nodes, weights 10^11–10^12 + shortcuts: ~98 ms.
- Fan-out 21,003/52,120, 10,001 queries: ~61 ms.
- Repeated pairs: 50,000 queries over 25 pairs: ~86 ms.
- Many ties (weights 0/1/2 + shortcuts ≤ 64): ~88 ms.
- Road grid 12,100/40,434, weights ≤ 27,692: ~95 ms.
- Many sources (291 sources, small components): ~100 ms. No edges: ~0.5 ms.

Correctness was checked against brute-force Bellman–Ford on 600 small random
graphs (6,233 queries, including zero weights, self-loops, parallel edges,
weights to 10^12) and on reversed-graph cases: 0 mismatches.

## Run locally

```sh
mkdir -p in out
cp <kit>/examples/input/p1-practice.in in/
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/p1-practice.out
```

With no environment overrides the program reads `/input` and writes
`/output`, as the grader mounts them. No dependencies, nothing to install.

## License

MIT — see `LICENSE`. SPDX-License-Identifier: MIT

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
