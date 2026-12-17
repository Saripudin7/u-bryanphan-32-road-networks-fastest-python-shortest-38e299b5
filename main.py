# SPDX-License-Identifier: MIT
"""Fastest multi-source Dijkstra over T directed weighted road networks.

Reads the single /input/<id>.in file (MAKEFUN_INPUT_DIR overrides the
directory for local grading) and writes one "count sum" line per map to
/output/<id>.out (MAKEFUN_OUTPUT_DIR likewise).

Speed notes:
- All integers are parsed in one C-level sweep: list(map(int, data.split())).
- Roads are stored as one packed int per road, (v << 20) | w (w <= 10^6
  fits in 20 bits), in per-node adjacency lists: no tuple allocation.
- Heap entries are one packed int, (distance << 13) | node (N <= 5000
  fits in 13 bits), so heap comparisons are plain int comparisons.
- _heapq is imported instead of heapq: same C implementation, but it
  skips compiling heapq.py on every run (the sandbox FS is read-only).
- dist uses -1 for "unreached" (real distances are >= 0), so the
  relaxation test is a single comparison chain with no infinity object.
- Maps whose longest road is <= 8 (the zero-length-road tests) use
  Dial's bucket queue instead of the heap: pending distances always lie
  within [d, d + maxw], so a circular array of maxw + 1 buckets holds
  them all, and bucket pushes/pops are plain list append/pop.
"""
import os
from _heapq import heapify, heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = ""
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(in_dir + "/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))

    lines = []
    append_line = lines.append
    p = 1
    for _ in range(nums[0]):
        n = nums[p]
        m = nums[p + 1]
        s = nums[p + 2]
        p += 3
        hubs = nums[p:p + s]
        p += s

        adj = [[] for _ in range(n)]
        end = p + 3 * m
        maxw = 0
        while p < end:
            w = nums[p + 2]
            if w > maxw:
                maxw = w
            adj[nums[p]].append((nums[p + 1] << 20) | w)
            p += 3

        dist = [-1] * n
        count = 0
        total = 0
        if maxw <= 8:
            # Dial's algorithm: circular buckets, size maxw + 1.
            size = maxw + 1
            buckets = [[] for _ in range(size)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            d = 0
            idx = 0
            remaining = s
            while remaining:
                bucket = buckets[idx]
                while bucket:
                    u = bucket.pop()
                    remaining -= 1
                    if dist[u] != d:
                        continue  # outdated entry; settled shorter
                    count += 1
                    total += d
                    if count == n:
                        break
                    for e in adj[u]:
                        v = e >> 20
                        w = e & 1048575
                        nd = d + w
                        dv = dist[v]
                        if dv < 0 or nd < dv:
                            dist[v] = nd
                            bi = idx + w
                            if bi >= size:
                                bi -= size
                            buckets[bi].append(v)
                            remaining += 1
                if count == n:
                    break
                d += 1
                idx += 1
                if idx == size:
                    idx = 0
        else:
            heap = []
            for h in hubs:
                dist[h] = 0
                heap.append(h)  # packed entry: distance 0, node h
            heapify(heap)
            pop = heappop
            push = heappush
            while heap:
                x = pop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue  # outdated entry; u already settled shorter
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    dv = dist[v]
                    if dv < 0 or nd < dv:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        append_line("%d %d" % (count, total))

    with open(out_dir + "/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(lines))
        fh.write("\n")


main()
