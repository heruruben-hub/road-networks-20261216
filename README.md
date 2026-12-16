# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/heruruben-hub/road-networks-20261216/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/heruruben-hub/road-networks-20261216/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty
[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5).

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file — `T` maps, each `N M S`, then `S` hub indices,
then `M` directed roads `u v w` — and writes `/output/<id>.out` with
one `<reachable count> <sum of shortest distances>` line per map,
distances measured from the nearest hub.

How it stays fast:

- Integers are parsed lazily with `map(int, bytes.split())` and
  consumed three at a time via `zip(it, it, it)` bounded by `islice`,
  avoiding one giant intermediate list of every number.
- Roads are packed into single ints, `(v << 20) | w`, in per-node
  adjacency lists; self-loops are dropped (they can never improve a
  distance when `w >= 0`).
- When `M > 4*N*N`, parallel roads are first collapsed to the minimum
  length per directed pair (at most `N*N` pairs exist).
- Dijkstra runs from all hubs at once with packed heap entries
  `(distance << 13) | node`, so `heapq` compares plain ints; stale
  entries are skipped against the distance array, and the reachable
  count and distance sum accumulate as nodes settle.
- If every surviving road length is at most 5, Dial's circular-bucket
  queue replaces the heap.

## License

MIT — see [LICENSE](LICENSE).
