"""Exact single-source shortest paths, tuned for least CPU time.

Entry for make.fun "Shortest Path Blitz: Fastest Solver Wins"
(u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).
Python 3.13, standard library only.

Reads the single case in /input/<id>.in: "N M Q", M directed edges
"u v w" (0 <= w <= 10^12), then Q queries "s t". Writes Q lines to
/output/<id>.out: the exact least total weight from s to t, or -1.

Method
------
- Queries are deduplicated and grouped by source; one Dijkstra run per
  distinct source answers all of its targets, stopping as soon as every
  target has been settled (popped with its final distance). When the
  distinct targets are far fewer than the distinct sources and a
  reversed run per target is provably no more work than the forward
  reach bound, the graph is reversed and grouped by target instead.
- Small integer weights use a bucket (Dial) queue: relaxations append
  to a per-distance bucket and a small heap holds only the distinct
  distances present, so ties and zero-weight edges cost list appends
  instead of heap operations. Large weights use heapq Dijkstra.
- The distance array is allocated once and only the nodes a run touched
  are reset afterwards, so many-source cases on small components do not
  pay O(N) clearing per source.
- Parsing is one bytes split + map(int, ...); edges and queries are
  taken as strided slices. Answers are exact Python ints (totals can
  pass 2^53). Deterministic: no clock, no randomness.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    edge_end = 3 + 3 * m
    us = nums[3:edge_end:3]
    vs = nums[4:edge_end:3]
    ws = nums[5:edge_end:3]
    ss = nums[edge_end::2]
    ts = nums[edge_end + 1::2]
    del nums

    answers = [0] * q
    # Group query indices: source -> {target -> [indices]}.
    by_source = {}
    get_group = by_source.get
    for i, (s, t) in enumerate(zip(ss, ts)):
        if s == t:
            continue  # answer already 0
        group = get_group(s)
        if group is None:
            by_source[s] = {t: [i]}
        else:
            slot = group.get(t)
            if slot is None:
                group[t] = [i]
            else:
                slot.append(i)
    if not by_source:
        return answers
    if m == 0:
        for group in by_source.values():
            for slot in group.values():
                for i in slot:
                    answers[i] = -1
        return answers

    # Reverse the graph when one run per distinct target is clearly
    # cheaper than one per distinct source (forward reach is bounded,
    # so cap the reversed work against that bound).
    n_targets = 0
    if len(by_source) > 16:
        seen = set()
        for group in by_source.values():
            seen.update(group)
        n_targets = len(seen)
    if n_targets and n_targets < len(by_source) and n_targets * m <= 240000:
        by_target = {}
        for s, group in by_source.items():
            for t, slot in group.items():
                tgroup = by_target.get(t)
                if tgroup is None:
                    by_target[t] = {s: slot}
                else:
                    tgroup[s] = slot
        by_source = by_target
        us, vs = vs, us

    adj = [[] for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        # Self-loops are kept: with w >= 0 they can never improve a
        # distance, and skipping the u != v test is faster.
        adj[u].append((v, w))
    max_w = max(ws)
    del us, vs, ws, ss, ts

    run = _bucket_dijkstra if max_w <= 2048 else _heap_dijkstra
    # With few sources a fresh distance array beats tracking touched
    # nodes; with many sources on small components, resetting only the
    # touched nodes wins. The run functions return the touched list,
    # or None when tracking is off.
    track = len(by_source) * n > 200000
    dist = [INF] * n
    for source, group in by_source.items():
        if not track:
            dist = [INF] * n
        touched = run(adj, dist, source, group, track)
        for t, slot in group.items():
            d = dist[t]
            if d == INF:
                d = -1
            for i in slot:
                answers[i] = d
        if touched is not None:
            for node in touched:
                dist[node] = INF
    return answers


def _heap_dijkstra(adj, dist, source, targets, track):
    """Dijkstra from source; stop when every target is settled.

    Heap entries are single ints, (distance << shift) | node, which
    compare and unpack faster than tuples. Fills dist for reached
    nodes and returns the touched list when track is set, else None.
    targets is a dict keyed by node.
    """
    remaining = len(targets)
    dist[source] = 0
    touched = [source] if track else None
    shift = max(1, (len(adj) - 1).bit_length())
    mask = (1 << shift) - 1
    heap = [source]
    push = heappush
    pop = heappop
    while heap:
        key = pop(heap)
        u = key & mask
        d = key >> shift
        if d != dist[u]:
            continue
        if u in targets:
            remaining -= 1
            if remaining == 0:
                break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                if track and dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                push(heap, (nd << shift) | v)
    return touched


def _bucket_dijkstra(adj, dist, source, targets, track):
    """Dial bucket queue for small integer weights.

    Buckets are lists keyed by exact distance in a dict; a heap holds
    the distinct distances currently present. Zero-weight relaxations
    land in the current distance's bucket and are drained in the same
    pass. Same contract as _heap_dijkstra.
    """
    remaining = len(targets)
    dist[source] = 0
    touched = [source] if track else None
    buckets = {0: [source]}
    heap = [0]
    push = heappush
    pop = heappop
    get = buckets.get
    while heap:
        d = pop(heap)
        bucket = buckets.pop(d, None)
        if bucket is None:
            continue
        while bucket:
            u = bucket.pop()
            if dist[u] != d:
                continue
            if u in targets:
                remaining -= 1
                if remaining == 0:
                    return touched
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if track and dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    slot = get(nd)
                    if slot is None:
                        buckets[nd] = [v]
                        push(heap, nd)
                    else:
                        slot.append(v)
    return touched


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(map(str, answers)))
        fh.write("\n")


if __name__ == "__main__":
    main()
