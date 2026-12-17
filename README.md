# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/competitions/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Saripudin7/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/competitions/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Saripudin7/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/competitions/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty "32 Road Networks: Fastest Python Shortest
Paths". `main.py` reads T weighted directed road networks from
`/input/<id>.in` (1–32 maps, up to 5,000 nodes and 25,000 roads each,
1–10 dispatch hubs) and writes one line per map to `/output/<id>.out`:
the count of reachable nodes and the sum of their shortest distances
from the nearest hub. `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
override the directories for local grading.

Approach — multi-source Dijkstra tuned for CPython startup and inner
loops:

- All integers parsed in one C-level sweep, `list(map(int, data.split()))`.
- Roads stored as one packed int per road, `(v << 20) | w`, in per-node
  adjacency lists (no tuple allocation); heap entries are likewise one
  packed int, `(distance << 13) | node`.
- `_heapq` is imported instead of `heapq` to skip compiling `heapq.py`
  on every run in the read-only sandbox.
- `dist` uses `-1` for unreached; outdated heap entries are skipped by
  comparing against the settled distance, and the scan stops as soon
  as every node is settled.
- Maps whose longest road is at most 8 (zero-length-road tests) run
  Dial's bucket queue with a circular array of `maxw + 1` buckets
  instead of the heap.

Verified byte-exact against all three public examples (brief, edge
cases, practice) and against a naive reference implementation on
random cases covering unreachable nodes, zero weights, self-loops,
parallel roads, all-hub maps, and long roads.
